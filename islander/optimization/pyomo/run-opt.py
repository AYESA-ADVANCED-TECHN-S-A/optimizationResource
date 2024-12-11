import os
import sys
import json
import base64
import threading
from io import StringIO
from time import time
from datetime import timedelta, datetime
import yaml
import pandas as pd
from amqpstorm import Connection
from amqpstorm.exception import AMQPConnectionError

from plot.optimization import plot_operational_results, plot_generation_results, \
    plot_storage_results, plot_operational_results_generation_vs_consumption, plot_operational_results_mpl
from sizing.optimization import get_model, solve_model
from sizing.save import save_sizing_results_to_csv, \
    save_operational_results_to_csv, save_sizing_results_to_json, save_operational_results_to_json


def load_config(file_path):
    with open(file_path, 'r') as file:
        return yaml.safe_load(file)


def rabbit_config(config):
    try:
        connection = Connection(
            hostname=config['rabbit']['host'],
            username=config['rabbit']['username'],
            password=config['rabbit']['password'],
            port=config['rabbit']['port'],
            virtual_host=config['rabbit']['virtual_host'],
            heartbeat=30
        )
        return connection
    except AMQPConnectionError as e:
        print(f"Error connecting to RabbitMQ: {e}")
        return None


def rabbit_declare_infrastructure(rabbit_listener_queue, rabbit_result_queue, rabbit_result_exchange,
                                  rabbit_credentials, max_time_steps):
    connection = rabbit_config(rabbit_credentials)
    if connection is None:
        return None

    channel = connection.channel()
    channel.queue.declare(rabbit_listener_queue, durable=True)
    channel.queue.declare(rabbit_result_queue, durable=True)
    channel.exchange.declare(rabbit_result_exchange, exchange_type='fanout', durable=True)

    channel.basic.consume(queue=rabbit_listener_queue,
                          callback=lambda msg: callback(msg, rabbit_result_exchange, max_time_steps))

    return channel


def decode_CSV_content_base_64(content_base64: str):
    if content_base64 is not None:
        content_bytes = base64.b64decode(content_base64)
        content_str = content_bytes.decode('utf-8').replace('"', '')
        return StringIO(content_str)


def callback(message, exchange_name, max_time_steps):
    print(" [x] Received ")
    input_json = json.loads(message.body)
    algorithm_exec_id = input_json["sequenceNumber"]

    try:
        message.ack()
        algorithm_input(input_json, algorithm_exec_id, max_time_steps, exchange_name, message.channel)

    except Exception as e:
        print(f"Error: {e}, Algorithm Execution ID: {algorithm_exec_id}")


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_file_path = os.path.join(script_dir, 'config', 'config.yml')
    config_data = load_config(config_file_path)

    environment = sys.argv[1] if len(sys.argv) > 1 else 'prod'
    infrastructure = config_data[environment]

    queue = config_data['queue']
    result_queue = config_data['result_queue']
    result_exchange = config_data['result_exchange']
    max_time_steps = config_data[environment]['max_time_steps']
    channel = rabbit_declare_infrastructure(queue, result_queue, result_exchange, infrastructure, max_time_steps)

    if channel:
        print('Listener ready to receive messages!')
        channel.start_consuming()
    else:
        print('Failed to initialize RabbitMQ channel')


def publish_rabbit(algorithm_exec_id, rabbit_channel, algorithm_result, exchange, routing_key=''):
    message = {
        "sequenceNumber": algorithm_exec_id,
        "response": algorithm_result
    }
    message_json = json.dumps(message)
    rabbit_channel.basic.publish(exchange=exchange, routing_key=routing_key, body=message_json)
    print(" [x] Sent to RabbitMQ!'")


def csv_to_dataframe(csv_content):
    seps = [';', ',']
    out_df = pd.DataFrame()
    # Trying with different separators
    try:
        for sep in seps:
            try:
                csv_content.seek(
                    0)  # string object has a flow beahavior: after trying to read it, it modifies its shape. This takes back the original value
                out_df = pd.read_csv(csv_content, sep=sep, index_col='date', parse_dates=True)
                break
            except:
                continue
    except:
        out_df = pd.DataFrame()
    return out_df


def check_df_column_type(df, column_name, column_types):
    if df[column_name].dtype in column_types:
        return True
    return False


def algorithm_input(rabbit_input, algorithm_exec_id, max_time_steps, exchange_publish, channel):
    start = time()

    user_id = rabbit_input['userId']
    opts = json.loads(rabbit_input['executionParams'])

    csv_content = decode_CSV_content_base_64(opts['csv'])
    data_df = csv_to_dataframe(csv_content)

    if data_df.empty is True:
        raise Exception('Issues decoding csv field, please check input file')

    correct_type = all([check_df_column_type(df=data_df, column_name=col, column_types=['float64', 'int64']) for col in
                        data_df.columns])

    if correct_type is False:
        print(f'Not all dataframe (from csv) columns have the correct format. They should all be float64 or int64.')

    starting_day = data_df.index[0]
    datetime_starting_day = check_datetime(input_data=starting_day)

    timesteps_number = opts['timesteps_number']
    hours_per_timestep = opts["hours_per_timestep"]

    timesteps_number = min(timesteps_number, max_time_steps)

    model = get_model(
        timesteps_number=timesteps_number,
        hours_per_timestep=hours_per_timestep,
        population_density=opts["population_density"],
        plot_input=opts["plot_input"],
        oversizing_percentage=opts["oversizing_percentage"],
        onshore_flag=opts["onshore_flag"],
        onshore_parameters=opts["onshore_parameters"],
        offshore_floating_flag=opts["offshore_floating_flag"],
        offshore_floating_parameters=opts["offshore_floating_parameters"],
        offshore_foundation_flag=opts["offshore_foundation_flag"],
        offshore_foundation_parameters=opts["offshore_foundation_parameters"],
        solar_park_flag=opts["solar_park_flag"],
        solar_park_parameters=opts["solar_park_parameters"],
        prosumer_flag=opts["prosumer_flag"],
        prosumer_parameters=opts["prosumer_parameters"],
        battery_flag=opts["battery_flag"],
        battery_parameters=opts["battery_parameters"],
        hydrogen_flag=opts["hydrogen_flag"],
        hydrogen_parameters=opts["hydrogen_parameters"],
        existing_interconnection_flag=opts["existing_interconnection_flag"],
        existing_interconnection_parameters=opts["existing_interconnection_parameters"],
        new_interconnection_flag=opts["new_interconnection_flag"],
        new_interconnection_parameters=opts["new_interconnection_parameters"],
        ev_flag=opts['ev_flag'],
        ev_parameters=opts['ev_parameters'],
        data_df=data_df
    )

    model, results = solve_model(model=model, solver=opts["solver"], verbose=opts["verbose"], show_all_variables=False)

    # TODO: manage plots in local execution
    # plot_operational_results(model=model, starting_hour=datetime_starting_day.date())
    # plot_operational_results_mpl(model=model, starting_hour=datetime_starting_day.date())
    # plot_generation_results(model=model, starting_hour=datetime_starting_day.date())
    # plot_storage_results(model=model, starting_hour=datetime_starting_day.date())
    # plot_operational_results_generation_vs_consumption(model=model, starting_hour=datetime_starting_day.date())

    save_sizing_results_to_csv(model=model, starting_day=datetime_starting_day)
    result = save_sizing_results_to_json(model=model, starting_day=datetime_starting_day, exec_id=algorithm_exec_id)
    save_operational_results_to_csv(model=model, starting_day=datetime_starting_day)
    save_operational_results_to_json(model=model, starting_day=datetime_starting_day)

    end = time()
    elapsed_time = int(end - start)

    print('Elapsed time', str(timedelta(seconds=elapsed_time)))
    print('Characteristics of the model')
    model.compute_statistics()
    print('Variables of the model =', model.statistics.number_of_variables)
    print('Constraints of the model =', model.statistics.number_of_constraints)
    print('Objectives of the model =', model.statistics.number_of_objectives)

    publish_rabbit(algorithm_exec_id, channel, result, exchange_publish)
    print(" done ")
    return result, user_id, algorithm_exec_id


def check_datetime(input_data):
    if isinstance(input_data, str):
        out_data = datetime.strptime(input_data, '%d/%m/%Y %H:%M')
    else:
        out_data = input_data
    return out_data


if __name__ == '__main__':
    main()
