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


def plot_operational_results(model, starting_hour, ev_model=None,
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
    if model.flags['prosumer'] is True:
        prosumer_solar_generation = model.table_of_operational_results[
            'prosumer_solar_generation']
        plt.plot(prosumer_solar_generation, label='spros_sol_gen')
        prosumer_battery_level = model.table_of_operational_results['prosumer_battery_level']
        plt.plot(prosumer_battery_level, label='spros_battery')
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


def plot_scheduling_results(model, starting_hour,
                            folder=os.path.join('optimization_results', 'scheduling',
                                                'images'),
                            filename='Results_scheduling_problem'):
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
    if model.flags['prosumer'] is True:
        prosumer_solar_generation = model.table_of_operational_results[
            'prosumer_solar_generation']
        plt.plot(prosumer_solar_generation, label='spros_sol_gen')
        prosumer_battery_level = model.table_of_operational_results['prosumer_battery_level']
        plt.plot(prosumer_battery_level, label='spros_battery')
    if model.flags['onshore'] is True:
        onshore_generation = model.table_of_operational_results['Onshore_generation']
        plt.plot(onshore_generation, label='onshore')
    if model.flags['offshore_floating'] is True:
        offshore_floating_generation = model.table_of_operational_results['Offshore_floating_generation']
        plt.plot(offshore_floating_generation, label='floating')
    if model.flags['offshore_foundation'] is True:
        offshore_foundation_generation = model.table_of_operational_results['Offshore_foundation_generation']
        plt.plot(offshore_foundation_generation, label='foundation')
    plt.plot(consumption, label='consumption')
    interconnection = model.table_of_operational_results['Interconnection']
    plt.plot(interconnection, label='intercon')

    plt.xlabel('Hours')
    plt.ylabel('kWh')

    plt.legend()
    plt.title('Scheduling results')
    plt.suptitle('Objective: ' + str(round(pyo.value(model.obj), 1) * model.hours_per_timestep) + ' kWh')
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    long_filename = now_str + filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.timesteps_range))
    if model.hours_per_timestep > 1:
        long_filename = long_filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, long_filename))
    plt.clf()


def plot_ev_results(model, ev_model, starting_hour,
                    folder=os.path.join('optimization_results',
                                        'images'),
                    filename='EV_results'):
    """
    To use only if ev_flag = True
    Plot a graphic of ev fleet behaviour.
    """
    ev_model.inhabitant_vehicle_charging_percentage = max(0.0, math.atan(
        model.population_density - ev_model.ev_population_density_limit))

    driving_percentage = np.array(ev_model.ev_driving_percentage)
    inhabitants_charging_percentage = np.array(ev_model.ev_inhabitants_charging_percentage)
    urban_services_charging_percentage = np.array(ev_model.ev_urban_services_charging_percentage)
    tourists_charging_percentage = np.array(ev_model.ev_tourists_charging_percentage)

    ev_inhabitants_vehicles = np.array(ev_model.ev_inhabitants_vehicles)
    ev_tourists_vehicles = np.array(ev_model.ev_tourists_vehicles)
    ev_urban_services_vehicles = np.array(ev_model.ev_urban_services_vehicles)

    hours_per_timestep = model.hours_per_timestep

    plt.figure('ev')
    plt.plot(driving_percentage * (ev_tourists_vehicles + ev_urban_services_vehicles + ev_inhabitants_vehicles),
             label='driving')
    plt.plot(
        inhabitants_charging_percentage * ev_model.inhabitant_vehicle_charging_percentage * ev_inhabitants_vehicles,
        label='inhabitants_charging')
    plt.plot(urban_services_charging_percentage * ev_urban_services_vehicles, label='urban_services_charging')
    plt.plot(tourists_charging_percentage * ev_tourists_vehicles, label='tourists_charging')
    # plt.plot(general_parked_percentage * (ev_tourists_vehicles + ev_urban_services_vehicles), label='parked')

    plt.xlabel('Hours')
    plt.ylabel('Vehicles')

    plt.legend()
    plt.suptitle('EV results: Tourists + Urban Services')
    plt.title(str(hours_per_timestep) + ' Hours per timestep. Total charging points: ' + str(int(
        pyo.value(ev_model.ev_total_fast_charge_stations) + pyo.value(ev_model.ev_total_slow_charge_stations))))
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + str(starting_hour)
    if model.hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()


def plot_generation_results(model, starting_hour,
                            folder=os.path.join('optimization_results',
                                                'images'),
                            filename='Generation_sizing_problem'):
    """
    Plot only the generation timeseries from the table_of_operational_results.
    """
    consumption = model.table_of_operational_results['Consumption']
    hours_per_timestep = model.hours_per_timestep
    plt.figure('generation')
    if model.flags['solar_park'] is True:
        pv_park_generation = model.table_of_operational_results['Solar_park_generation']
        plt.plot(pv_park_generation, label='pv park')
    if model.flags['prosumer'] is True:
        prosumer_solar_generation = model.table_of_operational_results[
            'prosumer_solar_generation']
        plt.plot(prosumer_solar_generation, label='spros_sol_gen')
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
    plt.plot(consumption, label='consumption')

    plt.xlabel('Hours')
    plt.ylabel('kWh')

    plt.legend()
    plt.suptitle('Generation results. Obj: ' + str(round(pyo.value(model.obj), 2)))
    plt.title(str(hours_per_timestep) + ' Hours per timestep')
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    long_filename = now_str + filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.timesteps_range))
    if model.hours_per_timestep > 1:
        long_filename = long_filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, long_filename))
    plt.clf()


def plot_storage_results(model, starting_hour,
                         folder=os.path.join('optimization_results',
                                             'images'),
                         filename='Storage_sizing_problem'):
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
    if model.flags['prosumer'] is True:
        prosumer_battery_level = model.table_of_operational_results['prosumer_battery_level']
        plt.plot(prosumer_battery_level, label='spros_battery')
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
