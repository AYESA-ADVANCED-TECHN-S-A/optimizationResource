import datetime
import json
import os
import sys
from time import time

import pandas as pd
import pika
import yaml

from islander.util.config import get_opts_config
from plot.optimization import plot_operational_results, plot_generation_results, \
    plot_storage_results, plot_operational_results_generation_vs_consumption, plot_operational_results_mpl
from sizing.optimization import get_model, solve_model
from sizing.save import save_sizing_results_to_csv, \
    save_operational_results_to_csv, save_sizing_results_to_json, save_operational_results_to_json


def load_config(file_path):

    with open(file_path, 'r') as file:
        return yaml.safe_load(file)


def rabbit_config(config):
    credentials = pika.PlainCredentials(config['username'], config['password'])

    parameters = pika.ConnectionParameters(
        host=config['host'],
        port=config['port'],
        virtual_host=config['virtual_host'],
        credentials=credentials)

    return pika.BlockingConnection(parameters)


def rabbit_declare_infraestructure(rabbit_listener_queue,rabbit_credentials):

    queue = rabbit_listener_queue

    connection = rabbit_config(rabbit_credentials)
    channel = connection.channel()
    channel.queue_declare(queue=queue)
    channel.basic_consume(queue=queue, on_message_callback=callback)
    return channel



def callback(ch, method, properties, body):
    print(" [x] Received %r" % body)

    try:
        # Marcar el mensaje como recibido
        ch.basic_ack(delivery_tag=method.delivery_tag)

        # Decodificar los bytes a una cadena
        input_json = json.loads(body)
        algorithm_input(input_json)

    except Exception as e:

        # Manejar cualquier excepción
        print("Se produjo un error:", e)


def main():

    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_file_path = os.path.join(script_dir, 'config', 'config.yml')
    config_data = load_config(config_file_path)

    environment = sys.argv[1] if len(sys.argv) > 1 else 'prod'
    credentials = config_data[environment]
    queue = config_data['queue']

    channel = rabbit_declare_infraestructure(queue,credentials)

    # connection = connect_to_rabbit(credentials)
    # channel = connection.channel()
    # channel.queue_declare(queue=queue)
    # channel.basic_consume(queue=queue, on_message_callback=callback)
    print('Listener ready to receive messages!')
    channel.start_consuming()


def algorithm_input(rabbit_input):
    """
        Entry point for the island (energy-hub) sizing optimization model. .csv files with input data are required.
        A config file in .json format with all the specific is also required.
        Saves the sizing optimization results and operational results graphics in the specified path.
        """
    start = time()

    # opts = open(os.path.join("config", 'config_pyomo.json'))
    # opts = json.load(opts)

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
    save_sizing_results_to_json(model=model,
                                starting_day=starting_day)
    # Save the operational solution
    save_operational_results_to_csv(model=model,
                                    starting_day=starting_day)
    save_operational_results_to_json(model=model,
                                     starting_day=starting_day)
    end = time()

    elapsed_time = int(end - start)  # Seconds
    print('Elapsed time', str(datetime.timedelta(seconds=elapsed_time)))
    print('Characteristics of the model')
    model.compute_statistics()
    print('Variables of the model =', model.statistics.number_of_variables)
    print('Constraints of the model =', model.statistics.number_of_constraints)
    print('Objectives of the model =', model.statistics.number_of_objectives)


if __name__ == '__main__':
    main()
