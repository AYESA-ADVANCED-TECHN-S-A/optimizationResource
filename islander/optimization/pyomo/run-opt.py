import datetime
import json
import os
import random
import sys
from datetime import datetime, timedelta
from time import time

import pandas as pd
import pika
import pytz
import redis
import yaml
from pika.exchange_type import ExchangeType
from pymongo import MongoClient

from plot.optimization import plot_operational_results, plot_generation_results, \
    plot_storage_results, plot_operational_results_generation_vs_consumption, plot_operational_results_mpl
from sizing.optimization import get_model, solve_model
from sizing.save import save_sizing_results_to_csv, \
    save_operational_results_to_csv, save_sizing_results_to_json, save_operational_results_to_json


def load_config(file_path):
    with open(file_path, 'r') as file:
        return yaml.safe_load(file)


def redis_config(config):
    redis_client = redis.Redis(host=config['redis']['host'], port=config['redis']['port'],
                               password=config['redis']['password'])

    return redis_client, config['redis']['hash']


def mongodb_config(config):
    mongo_client = MongoClient(host=config['mongodb']['host'], username=config['mongodb']['username'],
                               password=config['mongodb']['password'], authSource=config['mongodb']['database'],
                               authMechanism='SCRAM-SHA-256')

    mongo_db = mongo_client[config['mongodb']['database']]

    return mongo_db, config['mongodb']['collection']


def rabbit_config(config):
    credentials = pika.PlainCredentials(config['rabbit']['username'], config['rabbit']['password'])

    parameters = pika.ConnectionParameters(
        host=config['rabbit']['host'],
        port=config['rabbit']['port'],
        virtual_host=config['rabbit']['virtual_host'],
        credentials=credentials)

    return pika.BlockingConnection(parameters)


def rabbit_declare_infraestructure(rabbit_listener_queue, rabbit_result_queue, rabbit_result_exchange,
                                   rabbit_credentials, redis_db, mongo_db):
    queue = rabbit_listener_queue

    connection = rabbit_config(rabbit_credentials)
    channel = connection.channel()
    channel.queue_declare(queue=queue)
    channel.queue_declare(queue=rabbit_result_queue)
    channel.exchange_declare(exchange=rabbit_result_exchange, exchange_type=ExchangeType.fanout, durable=True)
    channel.basic_consume(queue=queue,
                          on_message_callback=lambda ch, method, properties, body: callback(ch, method, properties,
                                                                                            body,
                                                                                            rabbit_result_exchange,
                                                                                            redis_db, mongo_db))

    return channel


def save_to_mongo_collection(mongo_client, collection_name, exec_id, user_id):
    f_time = datetime.now().astimezone(pytz.utc).isoformat()

    mongo_object = {
        "exec_id": exec_id,
        "user_id": user_id,
        "f_time": f_time
    }

    collection = mongo_client[collection_name]

    collection.insert_one(mongo_object)


def save_to_redis_hash(redis_client, hash_name, exec_id, user_id):
    f_time = datetime.now().astimezone(pytz.utc).isoformat()

    redis_object = {
        "exec_id": exec_id,
        "user_id": user_id,
        "f_time": f_time
    }

    redis_key = hash_name + ':' + str(exec_id) + '_' + str(user_id)
    redis_client.hset(redis_key, mapping=redis_object)


def callback(ch, method, properties, body, exchange_name, redis_db, mongo_db):
    print(" [x] Received %r" % body)

    # Generar un número aleatorio de 6 cifras
    algorithm_exec_id = random.randint(100000, 999999)

    try:
        # Marcar el mensaje como recibido
        ch.basic_ack(delivery_tag=method.delivery_tag)

        # Decodificar los bytes a una cadena
        input_json = json.loads(body)
        result = algorithm_input(input_json, redis_db, mongo_db, algorithm_exec_id)

        # Publish result
        publish_rabbit(ch, result, exchange_name)

    except Exception as e:

        # Manejar cualquier excepción
        print(f"Se produjo un error: {e}, Algorithm Execution ID: {algorithm_exec_id}")


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_file_path = os.path.join(script_dir, 'config', 'config.yml')
    config_data = load_config(config_file_path)

    environment = sys.argv[1] if len(sys.argv) > 1 else 'prod'
    infrastructure = config_data[environment]

    redis_db = redis_config(infrastructure)
    mongo_db = mongodb_config(infrastructure)

    queue = config_data['queue']
    result_queue = config_data['result_queue']
    result_exchange = config_data['result_exchange']
    channel = rabbit_declare_infraestructure(queue, result_queue, result_exchange, infrastructure, redis_db, mongo_db)

    print('Listener ready to receive messages!')
    channel.start_consuming()


def publish_rabbit(rabbit_channel, algorihtm_result, exchange, routing_key=''):
    message = {
        "sequenceNumber": algorihtm_result[2],
        "userId": algorihtm_result[1],
        "executionParams": algorihtm_result[0]
    }

    # Convertir el objeto a formato JSON
    message_json = json.dumps(message)

    rabbit_channel.basic_publish(exchange=exchange,
                                 routing_key=routing_key,
                                 body=message_json)

    print(" [x] Sent to RabbitMQ!'")


def algorithm_input(rabbit_input, redis_db, mongo_db, algorithm_exec_id):
    """
        Entry point for the island (energy-hub) sizing optimization model. .csv files with input data are required.
        A config file in .json format with all the specific is also required.
        Saves the sizing optimization results and operational results graphics in the specified path.
        """

    start = time()

    # opts = open(os.path.join("config", 'config_pyomo.json'))
    # opts = json.load(opts)

    user_id = rabbit_input['userId']

    #redis[0]-> python redis db client redis[1]-> redis hash name
    save_to_redis_hash(redis_db[0], redis_db[1], algorithm_exec_id, user_id)

    # mongo_db[0]-> python mongo_db db client mongo_db[1]-> mongo_db collection name
    save_to_mongo_collection(mongo_db[0], mongo_db[1], algorithm_exec_id, user_id)

    opts = rabbit_input

    starting_day = pd.to_datetime(opts["starting_day"])
    timesteps_number = opts["timesteps_number"]
    hours_per_timestep = opts["hours_per_timestep"]
    # Because now it is working up to one year
    timesteps_number = min(timesteps_number, 365 * 24 // hours_per_timestep)
    # Get the model
    model = get_model(starting_day=starting_day,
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
                      data_folder=opts["data_folder"],
                      consumption_file=opts["consumption_file"],
                      wind_file=opts["wind_file"],
                      irradiance_file=opts["irradiance_file"],
                      panel_temperature_file=opts["panel_temperature_file"],
                      transportation_percentages_file=opts['transportation_percentages_file']
                      )
    # Solve the model and obtain  the results
    model, results = solve_model(model=model, solver=opts["solver"], verbose=opts["verbose"])
    # Plot the results
    plot_operational_results(model=model, starting_hour=starting_day.date())
    plot_operational_results_mpl(model=model, starting_hour=starting_day.date())
    plot_generation_results(model=model, starting_hour=starting_day.date())
    plot_storage_results(model=model, starting_hour=starting_day.date())
    plot_operational_results_generation_vs_consumption(model=model, starting_hour=starting_day.date())

    # Save the sizing solution
    save_sizing_results_to_csv(model=model,
                               starting_day=starting_day)
    result = save_sizing_results_to_json(model=model,
                                         starting_day=starting_day)
    # Save the operational solution
    save_operational_results_to_csv(model=model,
                                    starting_day=starting_day)
    save_operational_results_to_json(model=model,
                                     starting_day=starting_day)
    end = time()

    elapsed_time = int(end - start)  # Seconds
    print('Elapsed time', str(timedelta(seconds=elapsed_time)))
    print('Characteristics of the model')
    model.compute_statistics()
    print('Variables of the model =', model.statistics.number_of_variables)
    print('Constraints of the model =', model.statistics.number_of_constraints)
    print('Objectives of the model =', model.statistics.number_of_objectives)
    return result, user_id, algorithm_exec_id


if __name__ == '__main__':
    main()
