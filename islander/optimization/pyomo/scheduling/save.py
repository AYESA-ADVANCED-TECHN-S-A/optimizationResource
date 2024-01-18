import json
import math
import os
import numpy as np
import pandas as pd
import pyomo.environ as pyo
import datetime as dt
from islander.optimization.pyomo.load import disaggregate_hours


def get_table_results(model):
    """
    This functions process the results and save into tables.
    """
    model = get_results(model)
    return model


def get_results(model):
    """
    Add a dictionary with the results.
    """
    model.table_of_operational_results.update({
        'Consumption': disaggregate_hours(model.consumption, model.hours_per_timestep)})
    model.table_of_operational_results.update({
        'Interconnection': disaggregate_hours([pyo.value(model.interconnection_net[t]) for t in model.timesteps_range],
                                              model.hours_per_timestep)})
    if model.flags['battery'] is True:
        model.table_of_operational_results.update({'Battery_operation': disaggregate_hours([
            (- pyo.value(model.lithium_net[i]))
            for i in
            model.timesteps_range], model.hours_per_timestep),
            'E_k': disaggregate_hours([(
                    - pyo.value(model.lithium_net[i]) * model.lithium_charging_efficiency + pyo.value(
                model.lithium_auxiliary[i]) * (
                            model.lithium_charging_efficiency - model.lithium_discharging_efficiency))
                for i in model.timesteps_range], model.hours_per_timestep),
            'Battery_level': np.repeat([model.lithium_initial_stored_energy + (
                    - model.lithium_charging_efficiency * sum([pyo.value(model.lithium_net[i]) for i in range(t)]) + (
                    model.lithium_charging_efficiency - model.lithium_discharging_efficiency) * sum(
                [pyo.value(model.lithium_auxiliary[i]) for i in range(t)])) for t in model.timesteps_range],
                                       model.hours_per_timestep).tolist()})
    if model.flags['hydrogen'] is True:
        model.table_of_operational_results.update({'Hydrogen_operation': disaggregate_hours([(
                pyo.value(model.hydrogen_charging[i]) - pyo.value(model.hydrogen_discharging[i])) for i in
            model.timesteps_range], model.hours_per_timestep),
            'E_H2': disaggregate_hours([(
                    pyo.value(model.hydrogen_charging[i]) * model.hydrogen_charging_efficiency - pyo.value(
                model.hydrogen_discharging[i]) * model.hydrogen_discharging_efficiency) for i in model.timesteps_range],
                model.hours_per_timestep),
            'm_E': disaggregate_hours([pyo.value(
                model.hydrogen_charging[i]) * model.hydrogen_charging_efficiency / model.pci_h2 for i in
                                       model.timesteps_range], model.hours_per_timestep),
            'm_FC': disaggregate_hours([pyo.value(
                model.hydrogen_discharging[i]) * model.hydrogen_discharging_efficiency / model.pci_h2 for
                                        i in model.timesteps_range], model.hours_per_timestep),
            'Hydrogen_level': np.repeat([(model.hydrogen_charging_efficiency * sum(
                [pyo.value(model.hydrogen_charging[i]) for i in
                 range(t)]) - model.hydrogen_discharging_efficiency * sum(
                [pyo.value(model.hydrogen_discharging[i]) for i in range(t)])) for t in model.timesteps_range],
                                        model.hours_per_timestep).tolist()})
    if model.flags['solar_park'] is True:
        model.table_of_operational_results.update({'Solar_park_generation': disaggregate_hours([
            model.pv_park_generation_coefficient[i] * pyo.value(model.solar_park_installed_power) for i in
            model.timesteps_range], model.hours_per_timestep)})
    if model.flags['prosumer'] is True:
        model.table_of_operational_results.update({
            'prosumer_solar_generation': disaggregate_hours([
                model.simplified_prosumer_generation_coefficient[i] * pyo.value(
                    model.simplified_prosumer_installed_power) for i in
                model.timesteps_range], model.hours_per_timestep),
            'prosumer_battery_net': disaggregate_hours([
                pyo.value(model.simplified_prosumer_net[i]) / model.hours_per_timestep for i in
                model.timesteps_range], model.hours_per_timestep),
            'prosumer_battery_level': np.repeat([model.simplified_prosumer_initial_stored_energy + (
                    - model.battery_simplified_prosumer_charging_efficiency * sum([pyo.value(model.simplified_prosumer_net[i]) for i in range(t)]) + (
                    model.battery_simplified_prosumer_charging_efficiency - model.battery_simplified_prosumer_discharging_efficiency) * sum(
                [pyo.value(model.simplified_prosumer_auxiliary[i]) for i in range(t)])) for t in model.timesteps_range],
                                       model.hours_per_timestep).tolist()

        })
    if model.flags['onshore'] is True:
        model.table_of_operational_results.update({'Onshore_generation':
                                                       disaggregate_hours(np.array(model.windmill_onshore_power)
                                                                          * pyo.value(model.installed_onshore_power),
                                                                          model.hours_per_timestep)})
    if model.flags['offshore_floating'] is True:
        model.table_of_operational_results.update({'Offshore_floating_generation':
            disaggregate_hours(
                np.array(model.windmill_offshore_floating_power) *
                pyo.value(model.installed_offshore_floating_power),
                model.hours_per_timestep)})
    if model.flags['offshore_foundation'] is True:
        model.table_of_operational_results.update({'Offshore_foundation_generation':
            disaggregate_hours(
                np.array(model.windmill_offshore_foundation_power) *
                pyo.value(model.installed_offshore_foundation_power),
                model.hours_per_timestep)})
    return model


def save_results_to_csv(model, starting_day=pd.to_datetime('2019-01-01'),
                        folder=os.path.join('optimization_results',
                                            'scheduling', 'results'),
                        filename='Table_of_results'):
    os.makedirs(folder, exist_ok=True)
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_day.date()) + '_length_' + str(
        model.timesteps_number) + '.csv'
    table_of_operational_results_df = pd.DataFrame(model.table_of_operational_results)
    table_of_operational_results_df.to_csv(
        os.path.abspath(os.path.join(folder, filename)),
        index=False, sep=';', decimal=',')


def save_results_to_json(model, starting_day=pd.to_datetime('2019-01-01'),
                         folder=os.path.join('optimization_results',
                                             'scheduling', 'results'),
                         filename='Table_of_results'):
    os.makedirs(folder, exist_ok=True)
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_day.date()) + '_length_' + str(
        model.timesteps_number) + '.json'
    with open(os.path.abspath(os.path.join(folder, filename)), 'w') as outfile:
        json.dump(model.table_of_operational_results, outfile, ensure_ascii=False)
