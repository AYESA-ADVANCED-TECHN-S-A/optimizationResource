import json
import os
import sys
import pyomo

import yaml
from amqpstorm import Connection
from amqpstorm.exception import AMQPConnectionError
from pyomo.opt import SolverStatus, TerminationCondition

from optimization import optimizer, save_solution
from load_json import *
import datetime


def calculate_SOC(model, subperiod_timesteps):
    """Calculate the storage charge at the end of a period """
    initial_storage = model.initial_charge * model.pci_h2
    charging = sum([sum([model.hydrogen_charging[e][t].value * model.hydrogen_charging_efficiency[e] for e in
                         model.electrolyzer_num_range]) for t in range(round(subperiod_timesteps))])
    discharging = sum([model.hydrogen_discharging[t].value * model.hydrogen_discharging_efficiency for t in
                       range(round(subperiod_timesteps))])
    print("carga---", str(charging))
    return (initial_storage + charging - discharging) / 33.33


def merge_dataFiles_forecast(opts):
    """Get all the files (historical and forecast) and merge them one by one"""

    # Read different electrolyzers
    electrolizadores = []
    for l in opts["electrolyzers"]:
        electrolizadores.append(l)

    # Read the files and save it in a dictionary
    data_dict = load_scheduling_data(opts)

    forecast_date = pd.to_datetime(data_dict["forecast_date"])
    electrolyzer_dicts = []
    for e in electrolizadores:
        data_dict_e = load_scheduling_data_electrolyzer(electrolyzer=e, f_date=forecast_date)
        electrolyzer_dicts.append(data_dict_e)

    # Read each file and forecast to fuse them
    new_dict = dict()
    new_dict["consumption"] = fusion_file_forecast(data_dict['consumption'], data_dict['consumption_forecast'],
                                                   data_dict['forecast_date'])
    new_dict["energy_cost"] = fusion_file_forecast(data_dict['energy_cost'], data_dict['energy_cost_forecast'],
                                                   data_dict['forecast_date'])
    new_dict["len_forecast"] = data_dict["len_forecast"]

    new_dict["starting_forecast_date"] = data_dict["forecast_date"]

    new_dict["energy_cost_electrolyzers"] = []
    for e in range(len(electrolizadores)):
        aux = fusion_file_forecast(electrolyzer_dicts[e]['energy_cost'], electrolyzer_dicts[e]['energy_cost_forecast'],
                                   data_dict['forecast_date'])
        new_dict["energy_cost_electrolyzers"].append(aux)

    new_dict["renewable_energy_electrolyzer"] = []
    for e in range(len(electrolizadores)):
        aux = fusion_file_forecast(electrolyzer_dicts[e]['renewable_energy'],
                                   electrolyzer_dicts[e]['renewable_energy_forecast'], data_dict['forecast_date'])
        new_dict["renewable_energy_electrolyzer"].append(aux)

    new_dict["renewable_energy"] = np.array(
        [sum(new_dict["renewable_energy_electrolyzer"][e][i] for e in range(len(electrolizadores))) for i in
         range(len(new_dict["renewable_energy_electrolyzer"][0]))])

    return new_dict


def fusion_file_forecast(file_data, forecast, forecast_date):
    """Get the historical file and the forecast file and mege it in order to generate an annual forecast file"""

    # The list position have been archived by the date
    dt = pd.to_datetime(forecast_date)
    beginning_of_year = datetime.datetime(dt.year, 1, 1, tzinfo=dt.tzinfo)
    forecast_position_annual_list = int((dt - beginning_of_year).total_seconds() // 3600)
    file_data = list(file_data)

    if forecast_position_annual_list + len(list(forecast)) < len(file_data):
        """If the forecast  don´t take the end of the year and the first of the year"""
        final_data = list(forecast) + file_data[(forecast_position_annual_list + len(list(forecast))):] + file_data[
                                                                                                          0:forecast_position_annual_list]
    else:
        """If the forecast take the end of the year and the first of the year"""
        days_next_year = (forecast_position_annual_list + len(list(forecast))) - len(file_data)
        final_data = list(forecast) + file_data[days_next_year:forecast_position_annual_list]

    return np.array(final_data)


############################################### RABBIT ############################################

def load_config(file_path):
    with open(file_path, 'r') as file:
        return yaml.safe_load(file)


def rabbit_config(config):
    try:
        connection = Connection(hostname=config['rabbit']['host'], username=config['rabbit']['username'],
            password=config['rabbit']['password'], port=config['rabbit']['port'],
            virtual_host=config['rabbit']['virtual_host'], heartbeat=30)
        return connection
    except AMQPConnectionError as e:
        print(f"Error connecting to RabbitMQ: {e}")
        return None


def rabbit_declare_infrastructure(rabbit_listener_queue, rabbit_result_queue, rabbit_result_exchange,
                                  rabbit_credentials):

    connection = rabbit_config(rabbit_credentials)
    if connection is None:
        return None

    channel = connection.channel()
    channel.queue.declare(rabbit_listener_queue, durable=True)
    channel.queue.declare(rabbit_result_queue, durable=True)
    channel.exchange.declare(rabbit_result_exchange, exchange_type='fanout', durable=True)

    channel.basic.consume(queue=rabbit_listener_queue, callback=lambda msg: callback(msg, rabbit_result_exchange))

    return channel


def publish_rabbit(rabbit_channel, model, date, id_hy, exchange, routing_key=''):

    objective = pyomo.environ.value(model.Total_Cost)
    charging = [[model.hydrogen_charging[i][t].value for i in model.electrolyzer_num_range] for t in
                model.timesteps_range]
    discharging = [model.hydrogen_discharging[t].value for t in model.timesteps_range]

    model_result = {"objective": objective,
                    "charging": charging,
                    "discharging": discharging}

    message = {
        "algorithm": "HYDROGEN",
        "date": date,
        "id": id_hy,
        "result": model_result}

    message_json = json.dumps(message)
    rabbit_channel.basic.publish(exchange=exchange, routing_key=routing_key, body=message_json)
    print("[x] Sent to RabbitMQ!'")


def publish_rabbit_error(error, error_text, algorithm, date, id_ex, rabbit_channel, exchange, routing_key=''):
    message = {"algorithm": algorithm, "date": date, "id": id_ex, "error": error, "error_text": error_text}
    message_json = json.dumps(message)
    rabbit_channel.basic.publish(exchange=exchange, routing_key=routing_key, body=message_json)
    print("ERROR Sent to RabbitMQ!'")


def callback(input, exchange_name):
    print(" [x] Received ")

    try:  # Controls error when reading input data
        input.ack()
        message = json.loads(input.body)
        date = message.get('date')
        id_ex = message.get('id')

        # Read JSON file
        opts = read_input_json_file(config_json_name='config_scheduling_model.json', data_json=message)

    except Exception as e:
        publish_rabbit_error("Error occurred when reading data from JSON input", str(e), "HYDROGEN", date, id_ex,
                             input.channel,
                             exchange_name)
        return e

    try:  # Controls error when solving the model
        # Read the files of data and forecast and generate the new files
        data_dict = merge_dataFiles_forecast(opts)

        # Run the model
        model, result = optimizer(opts, data_dict)
    except Exception as e:
        publish_rabbit_error("Error occurred when solving the DA model", str(e), "HYDROGEN", date, id_ex, input.channel,
                             exchange_name)
        return e

    if (result.solver.status == SolverStatus.ok) and (
            result.solver.termination_condition == TerminationCondition.optimal):
        publish_rabbit(input.channel, model, exchange_name, data_dict["num_offers_hour"], date, id_ex)
        return "ok"
    else:
        publish_rabbit_error("No optimal solution was found", "", "DA", date, id_ex, input.channel,
                             exchange_name)
        return "No solution"


################################################ MAIN ##################################################################


# Read JSON file
opts = read_input_json(config_json='config.json', data_json='input_data.json')

# Read the files of data and forecast and generate the new files
data_dict = merge_dataFiles_forecast(opts)

# Run the model
model, result = optimizer(opts, data_dict)
save_solution(model, result, opts, 11)


# save_solution_forecast(model, result, data_dict)
# break_time_test(model)


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_file_path = os.path.join(script_dir, 'config.yml')
    config_data = load_config(config_file_path)

    environment = sys.argv[1] if len(sys.argv) > 1 else 'demo'
    infrastructure = config_data[environment]

    queue = config_data['queue']
    result_queue = config_data['result_queue']
    result_exchange = config_data['result_exchange']
    channel = rabbit_declare_infrastructure(queue, result_queue, result_exchange, infrastructure)

    if channel:
        print('Listener ready to receive messages!')
        channel.start_consuming()
    else:
        print('Failed to initialize RabbitMQ channel')


if __name__ == '__main__':
    main()
