import math
import os

import numpy as np
import pyomo.environ as pyo
import matplotlib.pyplot as plt
import datetime as dt


def plot_input_data(consumption, wind_speed, irradiance, temperature, problem_name='',
                    filename='Input_data', folder=os.path.join('images', 'sizing_optimization')):
    """
    Plot the input data, the y-axes cannot have a uniform unit of measure.
    """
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
    """
    Plot the timeseries from the table_of_operational_results.
    """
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
    if model.flags['simplified_prosumer'] is True:
        simplified_prosumer_solar_generation = model.table_of_operational_results[
            'Simplified_prosumer_solar_generation']
        plt.plot(simplified_prosumer_solar_generation, label='spros_sol_gen')
        simplified_prosumer_battery_level = model.table_of_operational_results['Simplified_prosumer_battery_level']
        plt.plot(simplified_prosumer_battery_level, label='spros_battery')
    if model.flags['prosumer'] is True:
        solar_domestic_prosumer_generation = model.table_of_operational_results['Solar_domestic_prosumer_generation']
        plt.plot(solar_domestic_prosumer_generation, label='sol_domestic_gen')
        pv_domestic_prosumer_battery = model.table_of_operational_results['Domestic_prosumer_battery_level']
        plt.plot(pv_domestic_prosumer_battery, label='domestic_bat')
        solar_industrial_prosumer_generation = model.table_of_operational_results[
            'Solar_industrial_prosumer_generation']
        plt.plot(solar_industrial_prosumer_generation, label='sol_industrial_gen')
        pv_industrial_prosumer_battery = model.table_of_operational_results['Industrial_prosumer_battery_level']
        plt.plot(pv_industrial_prosumer_battery, label='industrial_bat')
    if model.flags['onshore'] is True:
        onshore_generation = model.table_of_operational_results['Onshore_generation']
        plt.plot(onshore_generation, label='onshore')
    if model.flags['offshore_floating'] is True:
        offshore_floating_generation = model.table_of_operational_results['Offshore_floating_generation']
        plt.plot(offshore_floating_generation, label='floating')
    if model.flags['offshore_foundation'] is True:
        offshore_foundation_generation = model.table_of_operational_results['Offshore_foundation_generation']
        plt.plot(offshore_foundation_generation, label='foundation')
    if model.flags['existing_interconnection'] is True:
        existing_interconnection = model.table_of_operational_results['Existing_net']
        plt.plot(existing_interconnection, label='ex_intercon')
    if model.flags['new_interconnection'] is True:
        new_interconnection = model.table_of_operational_results['New_net']
        plt.plot(new_interconnection, label='new_intercon')
    if model.flags['ev'] is True:
        slow_charge = [model.table_of_operational_results['EV_slow_charge'][t] * model.ev_slow_charge_max_power for t in
                       model.timesteps_range]
        fast_charge = [model.table_of_operational_results['EV_fast_charge'][t] * model.ev_fast_charge_max_power for t in
                       model.timesteps_range]
        plt.plot(slow_charge, label='EV_slow_ch')
        plt.plot(fast_charge, label='EV_fast_ch')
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
    if model.flags['ev'] is True:
        plot_ev_results(model=model, starting_hour=starting_hour, folder=folder)


def plot_prosumer2grid_results(model, starting_hour,
                               folder=os.path.join('optimization_results',
                                                   'images'),
                               filename='Results_sizing_problem'):
    """
    To use only if prosumer_flag = True
    Plot a graphic of prosumer domestic/industrial to see how it is covered.
    """
    domestic_consumption = model.table_of_operational_results['Domestic_consumption']
    industrial_consumption = model.table_of_operational_results['Industrial_consumption']
    other_consumption = model.table_of_operational_results['Other_consumption']
    hours_per_timestep = model.hours_per_timestep
    plt.figure('p2g')
    plt.plot(domestic_consumption, label='domestic_cons', ls='--')
    plt.plot(industrial_consumption, label='industrial_cons', ls='-.')
    plt.plot(other_consumption, label='other_cons')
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
    if model.flags['existing_interconnection'] is True:
        existing_interconnection = model.table_of_operational_results['Existing_net']
        plt.plot(existing_interconnection, label='ex_intercon')
    if model.flags['new_interconnection'] is True:
        new_interconnection = model.table_of_operational_results['New_net']
        plt.plot(new_interconnection, label='new_intercon')
    solar_domestic_prosumer_generation = model.table_of_operational_results['Solar_domestic_prosumer_generation']
    plt.plot(solar_domestic_prosumer_generation, label='sol_domestic_gen')
    solar_industrial_prosumer_generation = model.table_of_operational_results['Solar_industrial_prosumer_generation']
    plt.plot(solar_industrial_prosumer_generation, label='sol_industrial_gen')
    pv_domestic_prosumer_battery = model.table_of_operational_results['Domestic_prosumer_battery_level']
    plt.plot(pv_domestic_prosumer_battery, label='domestic_bat')
    pv_industrial_prosumer_battery = model.table_of_operational_results['Industrial_prosumer_battery_level']
    plt.plot(pv_industrial_prosumer_battery, label='industrial_bat')
    domestic_prosumer2grid = model.table_of_operational_results['Domestic_prosumer2grid']
    plt.plot(domestic_prosumer2grid, label='d2g_net')
    industrial_prosumer2grid = model.table_of_operational_results['Industrial_prosumer2grid']
    plt.plot(industrial_prosumer2grid, label='i2g_net')

    plt.xlabel('Hours')
    plt.ylabel('kWh')

    plt.legend()
    plt.suptitle('P2G results. Obj: ' + str(round(pyo.value(model.obj), 2)))
    plt.title(str(hours_per_timestep) + ' Hours per timestep')
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_P2G_results_start_' + str(starting_hour) + '_length_' + str(
        len(model.timesteps_range))
    if model.hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()


def plot_ev_results(model, starting_hour,
                    folder=os.path.join('optimization_results',
                                        'images'),
                    filename='EV_results'):
    """
    To use only if ev_flag = True
    Plot a graphic of ev fleet behaviour.
    """
    model.inhabitant_vehicle_charging_percentage = max(0.0, math.atan(
        model.population_density - model.ev_population_density_limit))

    driving_percentage = np.array(model.ev_driving_percentage)
    inhabitants_charging_percentage = np.array(model.ev_inhabitants_charging_percentage)
    urban_services_charging_percentage = np.array(model.ev_urban_services_charging_percentage)
    tourists_charging_percentage = np.array(model.ev_tourists_charging_percentage)

    ev_inhabitants_vehicles = np.array(model.ev_inhabitants_vehicles)
    ev_tourists_vehicles = np.array(model.ev_tourists_vehicles)
    ev_urban_services_vehicles = np.array(model.ev_urban_services_vehicles)

    hours_per_timestep = model.hours_per_timestep

    plt.figure('ev')
    plt.plot(driving_percentage * (ev_tourists_vehicles + ev_urban_services_vehicles + ev_inhabitants_vehicles),
             label='driving')
    plt.plot(inhabitants_charging_percentage * model.inhabitant_vehicle_charging_percentage * ev_inhabitants_vehicles,
             label='inhabitants_charging')
    plt.plot(urban_services_charging_percentage * ev_urban_services_vehicles, label='urban_services_charging')
    plt.plot(tourists_charging_percentage * ev_tourists_vehicles, label='tourists_charging')
    # plt.plot(general_parked_percentage * (ev_tourists_vehicles + ev_urban_services_vehicles), label='parked')

    plt.xlabel('Hours')
    plt.ylabel('Vehicles')

    plt.legend()
    plt.suptitle('EV results: Tourists + Urban Services')
    plt.title(str(hours_per_timestep) + ' Hours per timestep. Total charging points: ' + str(int(
        pyo.value(model.ev_total_fast_charge_stations) + pyo.value(model.ev_total_slow_charge_stations))))
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + str(starting_hour)
    if model.hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()
