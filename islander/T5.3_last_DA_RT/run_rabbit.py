import json
import os
import sys

import numpy as np
import pyomo.environ as pe
import yaml
from amqpstorm import Connection
from amqpstorm.exception import AMQPConnectionError
from pyomo.opt import SolverFactory

from da_algorithm import optimiser_da
from rt_algorithm import optimiser_rt_bat_bin_intraday
from utils import read_data, utils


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

        if algorithm == 'DA':
            algoritm_da(input.channel, exchange_name)
        elif algorithm == 'RT':
            algoritm_rt(input.channel, exchange_name)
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


def publish_rabbit_da(rabbit_channel, model, exchange, num_offers_hour, routing_key=''):
    t_range = getattr(model, "period_range")

    model_result = {
        "da": list(np.array(utils.get_variable_1_dimension(model, "da_market", t_range)) * num_offers_hour),
        "affr_down": list(np.array(utils.get_variable_1_dimension(model, "affr_down", t_range)) * num_offers_hour),
        "affr_up": list(np.array(utils.get_variable_1_dimension(model, "affr_up", t_range)) * num_offers_hour),
        "fcr": list(np.array(utils.get_variable_1_dimension(model, "fcr", t_range)) * num_offers_hour)
    }

    message = {
        "algorithm": "DA",
        "da_bids": model_result
    }
    message_json = json.dumps(message)
    rabbit_channel.basic.publish(exchange=exchange, routing_key=routing_key, body=message_json)
    print(" [x] Sent to RabbitMQ!'")


def publish_rabbit_rt(rabbit_channel, model, data_dict, exchange, routing_key=''):

    energy_market = utils.building_market_total_power(model)
    percentage_market = utils.building_percentage_market_intraday(model, data_dict)
    settlement = utils.calculate_settlement(model, data_dict)

    model_result = {
        "market": {
            "total_power": energy_market,
            "percentage_power": percentage_market,
            "settlement": settlement
        }
    }

    message = {
        "algorithm": "RT",
        "da_bids": model_result
    }
    message_json = json.dumps(message)
    rabbit_channel.basic.publish(exchange=exchange, routing_key=routing_key, body=message_json)
    print(" [x] Sent to RabbitMQ!'")



def algoritm_da(rabbit_channel, exchange_publish):
    days = 2
    num_prosumers = 3
    num_offers_hour = 4  # 1 means one value every hour, 4 means one value every 15 minutes

    data_dict = read_data.read_da_data(days, num_prosumers, num_offers_hour)

    model = optimiser_da.da_model(days=days, num_prosumers=num_prosumers, data_dict=data_dict,
                                  num_offers_hour=num_offers_hour)

    solver = SolverFactory('scip')
    solver.solve(model, tee=True)

    print(f"fo: {pe.value(model.objective)}")

    publish_rabbit_da(rabbit_channel, model, exchange_publish, num_offers_hour)


def algoritm_rt(rabbit_channel, exchange_publish):
    days = 0.21 # 0.21 = 5 hours
    num_prosumers = 3
    num_offers_hour = 4  # 1 means one value every hour, 4 means one value every 15 minutes
    init_hour = 144

    data_dict = read_data.read_rt_data(days, num_prosumers, init_hour, num_offers_hour)

    model = optimiser_rt_bat_bin_intraday.rt_model(days=days, num_prosumers=num_prosumers, data_dict=data_dict,
                                                   num_offers_hour=num_offers_hour)

    solver = SolverFactory('scip')
    solver.solve(model, tee=True)

    print(f"fo: {pe.value(model.objective)}")

    publish_rabbit_rt(rabbit_channel, model, data_dict, exchange_publish)


if __name__ == '__main__':
    main()
