import json
import os
import sys

import numpy as np
import pyomo.environ as pe
import yaml
from amqpstorm import Connection
from amqpstorm.exception import AMQPConnectionError
from pyomo.opt import SolverFactory, SolverStatus, TerminationCondition

from da_algorithm import optimiser_da
from rt_algorithm import optimiser_rt_bat_bin_intraday
from utils import read_data, util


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
                                  rabbit_credentials):
    connection = rabbit_config(rabbit_credentials)
    if connection is None:
        return None

    channel = connection.channel()
    channel.queue.declare(rabbit_listener_queue, durable=True)
    channel.queue.declare(rabbit_result_queue, durable=True)
    channel.exchange.declare(rabbit_result_exchange, exchange_type='fanout', durable=True)

    channel.basic.consume(queue=rabbit_listener_queue,
                          callback=lambda msg: callback(msg, rabbit_result_exchange))

    return channel


def callback(input, exchange_name):
    print(" [x] Received ")

    try:
        input.ack()
        message = json.loads(input.body)
        algorithm = message.get('algorithm')
        data = message.get('data')
        date = message.get('date')
        id_ex = message.get('id')
        config = message.get('config')

        if algorithm == 'DA':
            algorithm_da(data, config, date, id_ex, input.channel, exchange_name)
        elif algorithm == 'RT':
            algorithm_rt(data, config, date, id_ex, input.channel, exchange_name)
        else:
            print(f"Algorithm not recognised: {algorithm}")

    except json.JSONDecodeError:
        print("Error decoding message")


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


def publish_rabbit_da(rabbit_channel, model, exchange, num_offers_hour, date, id_da, routing_key=''):
    t_range = getattr(model, "period_range")

    model_result = {  # energy * granularity = power
        "da": list(np.array(util.get_variable_1_dimension(model, "da_market", t_range)) * num_offers_hour),
        "affr_down": list(np.array(util.get_variable_1_dimension(model, "affr_down", t_range)) * num_offers_hour),
        "affr_up": list(np.array(util.get_variable_1_dimension(model, "affr_up", t_range)) * num_offers_hour),
        "fcr": list(np.array(util.get_variable_1_dimension(model, "fcr", t_range)) * num_offers_hour)
    }

    message = {
        "algorithm": "DA",
        "date": date,
        "id": id_da,
        "da_bids": model_result
    }
    message_json = json.dumps(message)
    rabbit_channel.basic.publish(exchange=exchange, routing_key=routing_key, body=message_json)
    print(" [x] Sent to RabbitMQ!'")


def publish_rabbit_rt(rabbit_channel, model, data_dict, date, id_rt, exchange, routing_key=''):
    energy_market = util.building_market_total_power(model)
    percentage_market = util.building_percentage_market_intraday(model, data_dict)
    settlement = util.calculate_settlement(model, data_dict)

    model_result = {
        "market": {
            "total_power": energy_market,
            "percentage_power": percentage_market,
            "settlement": settlement
        }
    }

    message = {
        "algorithm": "RT",
        "date": date,
        "id": id_rt,
        "buildings_id": data_dict["buildings_id"],
        "da_bids": model_result
    }
    message_json = json.dumps(message)
    rabbit_channel.basic.publish(exchange=exchange, routing_key=routing_key, body=message_json)
    print(" [x] Sent to RabbitMQ!'")


def publish_rabbit_error(error, error_text, algorithm, date, id_ex, rabbit_channel, exchange, routing_key=''):
    message = {
        "algorithm": algorithm,
        "date": date,
        "id": id_ex,
        "error": error,
        "error_text": error_text
    }
    message_json = json.dumps(message)
    rabbit_channel.basic.publish(exchange=exchange, routing_key=routing_key, body=message_json)
    print("ERROR Sent to RabbitMQ!'")


def algorithm_da(data_json, config_json, date, id_da, rabbit_channel, exchange_publish):
    """
    It reads the input data, runs the model and returns the solution by Rabbit.
    """
    try:  # Controls error when reading input data
        data_dict = read_data.read_da_data(data_json, config_json)
    except Exception as e:
        publish_rabbit_error("Error occurred when reading data from JSON input", str(e), "DA", date, id_da, rabbit_channel,
                             exchange_publish)
        return e

    try:  # Controls error when solving the model
        model = optimiser_da.da_model(days=data_dict["days"], num_prosumers=data_dict["num_prosumers"],
                                      data_dict=data_dict,
                                      num_offers_hour=data_dict["num_offers_hour"])

        solver = SolverFactory('scip')
        result = solver.solve(model, tee=True)

        print(f"fo: {pe.value(model.objective)}")

    except Exception as e:
        publish_rabbit_error("Error occurred when solving the DA model", str(e), "DA", date, id_da, rabbit_channel,
                             exchange_publish)
        return e

    if (result.solver.status == SolverStatus.ok) and (
            result.solver.termination_condition == TerminationCondition.optimal):
        publish_rabbit_da(rabbit_channel, model, exchange_publish, data_dict["num_offers_hour"], date, id_da)
        return "ok"
    else:
        publish_rabbit_error("No optimal solution was found", "", "DA", date, id_da, rabbit_channel,
                             exchange_publish)
        return "No solution"


def algorithm_rt(data_json, config_json, date, id_rt, rabbit_channel, exchange_publish):
    """
    It reads the input data, runs the model and returns the solution by Rabbit.
    """
    try:  # Controls error when reading input data
        data_dict = read_data.read_rt_data(data_json, config_json)
    except Exception as e:
        publish_rabbit_error("Error occurred when reading data from JSON input", str(e), "RT", date, id_rt, rabbit_channel,
                             exchange_publish)
        return e

    try:  # Controls error when solving the model
        model = optimiser_rt_bat_bin_intraday.rt_model(days=data_dict["days"], num_prosumers=data_dict["num_prosumers"],
                                                       data_dict=data_dict,
                                                       num_offers_hour=data_dict["num_offers_hour"])

        solver = SolverFactory('scip')
        result = solver.solve(model, tee=True)

        print(f"fo: {pe.value(model.objective)}")
    except Exception as e:
        publish_rabbit_error("Error occurred when solving the DA model", str(e), "RT", date, id_rt, rabbit_channel,
                             exchange_publish)
        return e

    if (result.solver.status == SolverStatus.ok) and (
            result.solver.termination_condition == TerminationCondition.optimal):

        publish_rabbit_rt(rabbit_channel, model, data_dict, date, id_rt, exchange_publish)
        return "ok"

    else:
        publish_rabbit_error("No optimal solution was found", "", "RT", date, id_rt, rabbit_channel,
                             exchange_publish)
        return "No solution"


if __name__ == '__main__':
    main()
