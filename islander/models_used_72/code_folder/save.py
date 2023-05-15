import json
import math
import os
import numpy as np
import pandas as pd
import pyomo.environ as pyo
import datetime as dt
from islander.models_used_72.code_folder.load import disaggregate_hours


def get_table_results(model):
    """
    This functions process the results and save into tables.
    """
    model = get_sizing_results(model)
    model = get_operational_results(model)
    return model


def get_operational_results(model):
    """
    Add a dictionary with the operational results.
    """


    # Add the date of each row

    data_array = [(model.starting_day + dt.timedelta(hours=h)).strftime('%Y-%m-%d %H:%M:%S') for h in
                  range(0, model.timesteps_number*model.hours_per_timestep, model.hours_per_timestep)]
    model.table_of_operational_results.update(
        {'Data': data_array
         })

    # Add all the results
    model.table_of_operational_results.update({
        'Consumption': disaggregate_hours(model.consumption, model.hours_per_timestep)})
    if model.flags['battery'] is True:
        model.table_of_operational_results.update({'Battery_operation': disaggregate_hours([
            (- pyo.value(model.lithium_net[i]))
            for i in
            model.timesteps_range], model.hours_per_timestep),
            'E_k': disaggregate_hours([
                - pyo.value(model.lithium_net[i]) / model.hours_per_timestep
                for i in model.timesteps_range], model.hours_per_timestep),
            'Battery_level': ([model.lithium_initial_stored_energy
                                        - model.lithium_efficiency * sum(
                [pyo.value(model.lithium_net[i]) for i in range(t)]) for t in
                                        model.timesteps_range])})

    if model.flags['solar_park'] is True:
        model.table_of_operational_results.update({'Solar_park_generation': disaggregate_hours([
            model.pv_park_generation_coefficient[i] * pyo.value(model.solar_park_installed_power) for i in
            model.timesteps_range], model.hours_per_timestep)})
    if model.flags['existing_interconnection'] is True:
        model.table_of_operational_results.update(
            {'Existing_net': disaggregate_hours([pyo.value(model.existing_interconnection_net[t]) for t in
                                                 model.timesteps_range],
                                                model.hours_per_timestep)
             })

    #Test to check the correct functioning of the buying and selling process
    #######
    # b = ([pyo.value(model.existing_interconnection_auxiliary[t]) for t in model.timesteps_range], model.hours_per_timestep)
    # s = ([pyo.value(model.existing_interconnection_auxiliary_sell[t]) for t in model.timesteps_range], model.hours_per_timestep)
    # t = ([pyo.value(model.existing_interconnection_net[t]) for t in model.timesteps_range], model.hours_per_timestep)
    # data = list(zip(t[0], b[0], s[0]))
    # dfz = pd.DataFrame(data, columns=['t', 'b', 's'])
    #######


    return model


def get_sizing_results(model):
    """
    Add dictionary with the sizing results.
    """
    model.table_of_sizing_results.update({
        'Objective': pyo.value(model.obj)
    })
    if model.flags['battery'] is True:
        model.table_of_sizing_results.update({'E_max_battery': pyo.value(model.battery_size)})
    if model.flags['solar_park'] is True:
        model.table_of_sizing_results.update({
            'P_max_solar_park': pyo.value(model.solar_park_installed_power),
            'number_of_solar_panels':
                math.ceil(pyo.value(model.solar_park_installed_power) / model.solar_panel_peak_power)})

    return model


def save_sizing_results_to_csv(model, starting_day=pd.to_datetime('2019-01-01'),
                               folder=os.path.join('optimization_results',
                                                   'sizing_optimization'),
                               filename='Table_of_sizing_results'):
    os.makedirs(folder, exist_ok=True)
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_day.date()) + '_length_' + str(
        model.timesteps_number) + '.csv'
    table_of_sizing_results_df = pd.DataFrame(model.table_of_sizing_results, index=[0])
    table_of_sizing_results_df.to_csv(
        os.path.abspath(os.path.join(folder, filename)),
        index=False, sep=';', decimal=',')


def save_operational_results_to_csv(model, starting_day=pd.to_datetime('2019-01-01'),
                                    folder=os.path.join('optimization_results',
                                                        'sizing_optimization'),
                                    filename='Table_of_operational_results'):
    os.makedirs(folder, exist_ok=True)
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_day.date()) + '_length_' + str(
        model.timesteps_number) + '.csv'
    table_of_operational_results_df = pd.DataFrame(model.table_of_operational_results)
    table_of_operational_results_df.to_csv(
        os.path.abspath(os.path.join(folder, filename)),
        index=False, sep=';', decimal=',')


def save_sizing_results_to_json(model, starting_day=pd.to_datetime('2019-01-01'),
                                folder=os.path.join('optimization_results',
                                                    'sizing_optimization'),
                                filename='Table_of_sizing_results'):
    os.makedirs(folder, exist_ok=True)
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_day.date()) + '_length_' + str(
        model.timesteps_number) + '.json'
    with open(os.path.abspath(os.path.join(folder, filename)), 'w') as outfile:
        json.dump(model.table_of_sizing_results, outfile, ensure_ascii=False, indent=4)


def save_operational_results_to_json(model, starting_day=pd.to_datetime('2019-01-01'),
                                     folder=os.path.join('optimization_results',
                                                         'sizing_optimization'),
                                     filename='Table_of_operational_results'):
    os.makedirs(folder, exist_ok=True)
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_day.date()) + '_length_' + str(
        model.timesteps_number) + '.json'
    with open(os.path.abspath(os.path.join(folder, filename)), 'w') as outfile:
        json.dump(model.table_of_operational_results, outfile, ensure_ascii=False)
