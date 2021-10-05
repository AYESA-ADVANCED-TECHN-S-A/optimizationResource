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


def plot_operational_results(model, starting_hour,
                             folder=os.path.join('optimization_results',
                                                    'images'),
                             filename='Results_sizing_problem'):

    consumption = model.table_of_operational_results['Consumption']
    hours_per_timestep = model.hours_per_timestep
    plt.figure('results')
    if model.flags['battery'] is True:
        lithium = model.table_of_operational_results['Battery_level']
        plt.plot(lithium, label='battery')
    if model.flags['hydrogen'] is True:
        hydrogen = model.table_of_operational_results['Hydrogen_level']
        plt.plot(hydrogen, label='H2')
    if model.flags['solar_park'] is True:
        pv_park_generation = model.table_of_operational_results['Solar_park_generation']
        plt.plot(pv_park_generation, label='pv park')
    if model.flags['prosumer'] is True:
        solar_prosumer_generation = model.table_of_operational_results['Solar_prosumer_generation']
        plt.plot(solar_prosumer_generation, label='sol_prosumer_gen')
        pv_prosumer_battery = model.table_of_operational_results['Prosumer_battery_level']
        plt.plot(pv_prosumer_battery, label='prosumer_bat')
    if model.flags['onshore'] is True:
        onshore_generation = model.table_of_operational_results['Onshore_generation']
        plt.plot(onshore_generation, label='onshore')
    if model.flags['offshore_floating'] is True:
        offshore_floating_generation = model.table_of_operational_results['Offshore_floating_generation']
        plt.plot(offshore_floating_generation, label='floating')
    if model.flags['offshore_foundation'] is True:
        offshore_foundation_generation = model.table_of_operational_results['Offshore_foundation_generation']
        plt.plot(offshore_foundation_generation, label='foundation')
    if model.flags['interconnection'] is True:
        interconnection = model.table_of_operational_results['Net']
        plt.plot(interconnection, label='intercon')
    plt.plot(consumption, label='consumption')

    plt.xlabel('Hours')
    plt.ylabel('kWh')

    plt.legend()
    plt.suptitle('Sizing results. Obj: ' + str(round(pyo.value(model.obj), 2)))
    plt.title(str(hours_per_timestep) + ' Hours per timestep')
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    long_filename = now_str + filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.timesteps_range))
    if model.hours_per_timestep > 1:
        long_filename = long_filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, long_filename))
    plt.clf()
    if model.flags['prosumer'] is True:
        plot_prosumer2grid_results(model=model, starting_hour=starting_hour, folder=folder, filename=filename)


def plot_prosumer2grid_results(model, starting_hour,
                             folder=os.path.join('optimization_results',
                                                    'images'),
                             filename='Results_sizing_problem'):
    """To use only if prosumer_flag = True"""
    domestic_consumption = model.table_of_operational_results['Domestic_consumption']
    other_consumption = model.table_of_operational_results['Other_consumption']
    hours_per_timestep = model.hours_per_timestep
    plt.figure('p2g')
    plt.plot(domestic_consumption, label='domestic_cons')
    plt.plot(other_consumption, label='other_cons', ls='--')
    other_generation = [0 for t in range(model.timesteps_number * model.hours_per_timestep - 1)]
    if model.flags['solar_park'] is True:
        pv_park_generation = model.table_of_operational_results['Solar_park_generation']
        for t in range(model.timesteps_number * model.hours_per_timestep - 1):
            other_generation[t] += pv_park_generation[t]
    if model.flags['onshore'] is True:
        onshore_generation = model.table_of_operational_results['Onshore_generation']
        for t in range(model.timesteps_number * model.hours_per_timestep - 1):
            other_generation[t] += onshore_generation[t]
    if model.flags['offshore_floating'] is True:
        offshore_floating_generation = model.table_of_operational_results['Offshore_floating_generation']
        for t in range(model.timesteps_number * model.hours_per_timestep - 1):
            other_generation[t] += offshore_floating_generation[t]
    if model.flags['offshore_foundation'] is True:
        offshore_foundation_generation = model.table_of_operational_results['Offshore_foundation_generation']
        for t in range(model.timesteps_number * model.hours_per_timestep - 1):
            other_generation[t] += offshore_foundation_generation[t]
    plt.plot(other_generation, label='other_gen')
    if model.flags['interconnection'] is True:
        interconnection = model.table_of_operational_results['Net']
        plt.plot(interconnection, label='intercon')
    solar_prosumer_generation = model.table_of_operational_results['Solar_prosumer_generation']
    plt.plot(solar_prosumer_generation, label='sol_prosumer_gen')
    pv_prosumer_battery = model.table_of_operational_results['Prosumer_battery_level']
    plt.plot(pv_prosumer_battery, label='prosumer_bat')
    prosumer2grid = model.table_of_operational_results['Prosumer2grid']
    plt.plot(prosumer2grid, label='p2g_net')

    plt.xlabel('Hours')
    plt.ylabel('kWh')

    plt.legend()
    plt.suptitle('P2G results. Obj: ' + str(round(pyo.value(model.obj), 2)))
    plt.title(str(hours_per_timestep) + ' Hours per timestep')
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_P2G_results_start_' + str(starting_hour) + '_length_' + str(len(model.timesteps_range))
    if model.hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()
    if model.flags['prosumer'] is True:
        plot_prosumer2grid_results(model=model, starting_hour=starting_hour, folder=folder, filename=filename)


def plot_prosumer2grid_results(model, starting_hour,
                             folder=os.path.join('optimization_results',
                                                    'images'),
                             filename='Results_sizing_problem'):

    domestic_consumption = model.table_of_operational_results['Domestic_consumption']
    other_consumption = model.table_of_operational_results['Other_consumption']
    hours_per_timestep = model.hours_per_timestep
    plt.figure('p2g')
    plt.plot(domestic_consumption, label='domestic_cons')
    plt.plot(other_consumption, label='other_cons')
    other_generation = [0 for t in model.timesteps_range]
    if model.flags['solar_park'] is True:
        pv_park_generation = model.table_of_operational_results['Solar_park_generation']
        for t in model.timesteps_range:
            other_generation[t] += pv_park_generation[t]
    if model.flags['onshore'] is True:
        onshore_generation = model.table_of_operational_results['Onshore_generation']
        for t in model.timesteps_range:
            other_generation[t] += onshore_generation[t]
    if model.flags['offshore_floating'] is True:
        offshore_floating_generation = model.table_of_operational_results['Offshore_floating_generation']
        for t in model.timesteps_range:
            other_generation[t] += offshore_floating_generation[t]
    if model.flags['offshore_foundation'] is True:
        offshore_foundation_generation = model.table_of_operational_results['Offshore_foundation_generation']
        for t in model.timesteps_range:
            other_generation[t] += offshore_foundation_generation[t]
    plt.plot(other_generation, label='other_gen')
    if model.flags['interconnection'] is True:
        interconnection = model.table_of_operational_results['Net']
        plt.plot(interconnection, label='intercon')
    solar_prosumer_generation = model.table_of_operational_results['Solar_prosumer_generation']
    plt.plot(solar_prosumer_generation, label='sol_prosumer_gen')
    pv_prosumer_battery = model.table_of_operational_results['Prosumer_battery_level']
    plt.plot(pv_prosumer_battery, label='prosumer_bat')
    prosumer2grid = model.table_of_operational_results['Prosumer2grid']
    plt.plot(prosumer2grid, label='p2g_net')

    plt.xlabel('Hours')
    plt.ylabel('kWh')

    plt.legend()
    plt.suptitle('P2G results. Obj: ' + str(round(pyo.value(model.obj), 2)))
    plt.title(str(hours_per_timestep) + ' Hours per timestep')
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_P2G_results_start_' + str(starting_hour) + '_length_' + str(len(model.timesteps_range))
    if model.hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()
