import datetime
import os
import random
import sys
from datetime import datetime, timedelta
from time import time

import pandas as pd
import pika
import yaml
from pika.exchange_type import ExchangeType

import base64
import json
from io import StringIO
import threading


from plot.optimization import plot_operational_results, plot_generation_results, \
    plot_storage_results, plot_operational_results_generation_vs_consumption, plot_operational_results_mpl
from sizing.optimization import get_model, solve_model
from sizing.save import save_sizing_results_to_csv, \
    save_operational_results_to_csv, save_sizing_results_to_json, save_operational_results_to_json


def load_config(file_path):
    with open(file_path, 'r') as file:
        return yaml.safe_load(file)


def rabbit_config(config):
    credentials = pika.PlainCredentials(config['rabbit']['username'], config['rabbit']['password'])

    parameters = pika.ConnectionParameters(
        host=config['rabbit']['host'],
        port=config['rabbit']['port'],
        virtual_host=config['rabbit']['virtual_host'],
        credentials=credentials)

    return pika.BlockingConnection(parameters)


def rabbit_declare_infraestructure(rabbit_listener_queue, rabbit_result_queue, rabbit_result_exchange,
                                   rabbit_credentials,max_time_steps):
    queue = rabbit_listener_queue

    connection = rabbit_config(rabbit_credentials)
    channel = connection.channel()
    channel.queue_declare(queue=queue, durable=True)
    channel.queue_declare(queue=rabbit_result_queue, durable=True)
    channel.exchange_declare(exchange=rabbit_result_exchange, exchange_type=ExchangeType.fanout, durable=True)
    channel.basic_consume(queue=queue,
                          on_message_callback=lambda ch, method, properties, body: callback(ch, method, properties,
                                                                                            body,
                                                                                            rabbit_result_exchange,max_time_steps))

    return channel


def decode_CSV_content_base_64(content_base64: str):
    if content_base64 is not None:
        content_bytes = base64.b64decode(content_base64)
        content_str = content_bytes.decode('utf-8')
        return StringIO(content_str)


def callback(ch, method, properties, body, exchange_name,max_time_steps):
    print(" [x] Received " )

    input_json = json.loads(body)
    algorithm_exec_id = input_json["sequenceNumber"]

    try:
        # Marcar el mensaje como recibido
        ch.basic_ack(delivery_tag=method.delivery_tag)

        thread = threading.Thread(target=algorithm_input, args=(input_json, algorithm_exec_id, max_time_steps,exchange_name,ch))

        thread.start()

        # result = algorithm_input(input_json, algorithm_exec_id,max_time_steps)
        #
        # # Publish result
        # publish_rabbit(ch, result, exchange_name)

    except Exception as e:

        # Manejar cualquier excepción
        print(f"Se produjo un error: {e}, Algorithm Execution ID: {algorithm_exec_id}")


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
    channel = rabbit_declare_infraestructure(queue, result_queue, result_exchange, infrastructure,max_time_steps)

    print('Listener ready to receive messages!')
    channel.start_consuming()


def publish_rabbit(algorithm_exec_id,rabbit_channel, algorihtm_result, exchange, routing_key=''):
    # message = {
    #     "sequenceNumber": algorihtm_result[2],
    #     "response": algorihtm_result[0]
    # }

    message = {
        "sequenceNumber": algorithm_exec_id,
        "response": algorihtm_result
    }

    # Convertir el objeto a formato JSON
    message_json = json.dumps(message)

    rabbit_channel.basic_publish(exchange=exchange,
                                 routing_key=routing_key,
                                 body=message_json)

    print(" [x] Sent to RabbitMQ!'")


def csv_to_dataframe(csv_content):
    df = pd.read_csv(csv_content,
                     sep=';', index_col='date', parse_dates=True)
    return df


def algorithm_input(rabbit_input, algorithm_exec_id,max_time_steps,exchange_publish,channel):
    """
        Entry point for the island (energy-hub) sizing optimization model. .csv files with input data are required.
        A config file in .json format with all the specific is also required.
        Saves the sizing optimization results and operational results graphics in the specified path.
        """

    start = time()

    # opts = open(os.path.join("config", 'config_pyomo.json'))
    # opts = json.load(opts)

    user_id = rabbit_input['userId']

    opts = json.loads(rabbit_input['executionParams'])
    # opts = rabbit_input

    data_df = csv_to_dataframe(decode_CSV_content_base_64(opts['csv']))

    starting_day = data_df.index[0]

    timesteps_number = opts['timesteps_number']
    hours_per_timestep = opts["hours_per_timestep"]

    # Because now it is working up to one year
    timesteps_number = min(timesteps_number, max_time_steps)

    # Get the model
    model = get_model(timesteps_number=timesteps_number,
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


    publish_rabbit(algorithm_exec_id,channel,result,exchange_publish)
    print(" done ")
    return result, user_id, algorithm_exec_id


if __name__ == '__main__':
    main()
