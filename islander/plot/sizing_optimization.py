import os
import pyomo.environ as pyo
import matplotlib.pyplot as plt
import datetime as dt


def plot_input_data(consumption, wind_speed, irradiance, temperature, problem_name='',
                    filename='Input_data', folder=os.path.join('images', 'sizing_optimization')):
    if len(consumption) != len(wind_speed) != len(irradiance) != len(temperature):
        raise ValueError(
            "Inputs do not have the same length."
            "Found lengths are: {cons_length}, {wind_speed_length}, {irr_length} and {temp_length}".format(
                cons_length=len(consumption), wind_speed_length=len(wind_speed),
                irr_length=len(irradiance), temp_length=len(temperature)))
    plt.figure('data')
    plt.title('Input_data ' + problem_name)
    plt.plot(consumption)
    plt.plot(wind_speed)
    plt.plot(irradiance)
    plt.plot(temperature)
    plt.legend(['consumption', 'wind_speed', 'irradiance', 'temperature'])
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()


def plot_results_sizing_problem(model, starting_hour, initial_stored_energy=0.0,
                                initial_stored_hydrogen=0.0,
                                folder=os.path.join('optimization_results',
                                                    'images'),
                                filename='Results_sizing_problem'):
    lithium = model.table_of_operational_results['Battery_level']
    hydrogen = model.table_of_operational_results['Hydrogen_level']
    pv_park_generation = model.table_of_operational_results['Solar_park_generation']
    pv_prosumers_generation = model.table_of_operational_results['Solar_prosumers_generation']
    onshore_generation = model.table_of_operational_results['Onshore_generation']
    offshore_floating_generation = model.table_of_operational_results['Offshore_floating_generation']
    offshore_foundation_generation = model.table_of_operational_results['Offshore_foundation_generation']
    interconnection = model.table_of_operational_results['Net']
    consumption = model.consumption
    hours_per_timestep = model.hours_per_timestep
    initial_stored_energy = initial_stored_energy
    initial_stored_hydrogen = initial_stored_hydrogen

    timesteps = range(len(lithium))
    plt.figure('results')
    if model.flags['battery'] is True:
        plt.plot([initial_stored_energy + lithium[t] for t in timesteps], label='battery')
    if model.flags['hydrogen'] is True:
        plt.plot([initial_stored_hydrogen + hydrogen[t] for t in timesteps], label='H2')
    if model.flags['solar_park'] is True:
        plt.plot(pv_park_generation, label='pv park')
    if model.flags['solar_prosumers'] is True:
        plt.plot(pv_prosumers_generation, label='prosumers')
    if model.flags['onshore'] is True:
        plt.plot(onshore_generation, label='onshore')
    if model.flags['offshore_floating'] is True:
        plt.plot(offshore_floating_generation, label='floating')
    if model.flags['offshore_foundation'] is True:
        plt.plot(offshore_foundation_generation, label='foundation')
    if model.flags['interconnection'] is True:
        plt.plot(interconnection, label='intercon')
    plt.plot(consumption, label='consumption')

    if hours_per_timestep <= 0:
        raise ValueError("hours_per_timestep should be a positive integer")
    elif hours_per_timestep > 1:
        plt.xlabel(str(hours_per_timestep) + ' Hours')
    else:
        plt.xlabel('Hours')
    plt.ylabel('kWh')

    plt.legend()
    plt.title('Sizing results. Obj: ' + str(round(pyo.value(model.obj), 2)))
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.lithium_net))
    if model.hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()
