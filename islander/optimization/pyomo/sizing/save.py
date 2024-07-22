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
    model = get_sizing_results(model)
    model = get_operational_results(model)
    return model


def get_operational_results(model):
    """
    Add a dictionary with the operational results.
    """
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
            'Battery_level': np.repeat([model.lithium_initial_stored_energy
                                        - model.lithium_efficiency * sum(
                [pyo.value(model.lithium_net[i]) for i in range(t)]) for t in
                                        model.timesteps_range],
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
                model.prosumer_generation_coefficient[i] * pyo.value(
                    model.prosumer_installed_power) for i in
                model.timesteps_range], model.hours_per_timestep),
            'prosumer_battery_net': disaggregate_hours([
                pyo.value(model.prosumer_net[i]) / model.hours_per_timestep for i in
                model.timesteps_range], model.hours_per_timestep),
            'prosumer_battery_level': np.repeat([(
                    - model.battery_prosumer_efficiency * sum(
                [pyo.value(model.prosumer_net[i]) for i in range(t)])) for t in model.timesteps_range],
                model.hours_per_timestep).tolist()
        })
    if model.flags['onshore'] is True:
        model.table_of_operational_results.update({'Onshore_generation':
                                                       disaggregate_hours(np.array(model.windmill_onshore_power)
                                                                          * pyo.value(model.onshore_installed_power),
                                                                          model.hours_per_timestep)})
    if model.flags['offshore_floating'] is True:
        model.table_of_operational_results.update({'Offshore_floating_generation':
            disaggregate_hours(
                np.array(model.windmill_offshore_floating_power) *
                pyo.value(model.offshore_floating_installed_power),
                model.hours_per_timestep)})
    if model.flags['offshore_foundation'] is True:
        model.table_of_operational_results.update({'Offshore_foundation_generation':
            disaggregate_hours(
                np.array(model.windmill_offshore_foundation_power) *
                pyo.value(model.offshore_foundation_installed_power),
                model.hours_per_timestep)})
    if model.flags['existing_interconnection'] is True:
        model.table_of_operational_results.update(
            {'Existing_net': disaggregate_hours([pyo.value(model.existing_interconnection_net[t]) for t in
                                                 model.timesteps_range],
                                                model.hours_per_timestep),
             'Existing_auxiliary': disaggregate_hours([pyo.value(model.existing_interconnection_auxiliary[t]) for t in
                                                       model.timesteps_range],
                                                      model.hours_per_timestep)
             })
        for t in range(model.timesteps_number):
            if (pyo.value(model.existing_interconnection_net[t] - pyo.value(
                    model.existing_interconnection_auxiliary[t])) >= 0.01):
                raise Warning(
                    "Unexpected existing_interconnection behaviour: the auxiliary variable is higher than the net."
                    "Auxiliary is supposed to be = max(0, net)")
    if model.flags['new_interconnection'] is True:
        model.table_of_operational_results.update(
            {'New_net': disaggregate_hours([pyo.value(model.new_interconnection_net[t]) for t in
                                            model.timesteps_range],
                                           model.hours_per_timestep),
             'New_auxiliary': disaggregate_hours([pyo.value(model.new_interconnection_auxiliary[t]) for t in
                                                  model.timesteps_range],
                                                 model.hours_per_timestep)
             })
        for t in range(model.timesteps_number):
            if (pyo.value(model.new_interconnection_net[t] - pyo.value(
                    model.new_interconnection_auxiliary[t])) >= 0.01):
                raise Warning(
                    "Unexpected new_interconnection behaviour: the auxiliary variable is higher than the net."
                    "Auxiliary is supposed to be = max(0, net)")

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
    if model.flags['hydrogen'] is True:
        model.table_of_sizing_results.update({'m_max_hydrogen': pyo.value(model.hydrogen_size),
                                              'P_max_fuel_cell': pyo.value(model.fuel_cell_size),
                                              'P_max_electrolizer': pyo.value(model.electrolizer_size),
                                              'm_E_max': pyo.value(model.electrolizer_size) / model.pci_h2,
                                              'm_FC_max': pyo.value(model.fuel_cell_size) / model.pci_h2}
                                             )
    if model.flags['solar_park'] is True:
        model.table_of_sizing_results.update({
            'P_max_solar_park': pyo.value(model.solar_park_installed_power),
            'number_of_solar_panels':
                math.ceil(pyo.value(model.solar_park_installed_power) / model.solar_panel_peak_power)})
    if model.flags['prosumer'] is True:
        model.table_of_sizing_results.update({
            'prosumer_installed_solar_power': pyo.value(model.prosumer_installed_power),
            'prosumer_number_of_panels':
                math.ceil(
                    pyo.value(model.prosumer_installed_power) / model.prosumer_panel_peak_power),
            'prosumer_battery_size': pyo.value(model.prosumer_battery_size)
        })
    if model.flags['onshore'] is True:
        model.table_of_sizing_results.update(
            {'Number_of_onshore_turbines':
                math.ceil(pyo.value(model.onshore_installed_power) / model.single_onshore_turbine_power)})
    if model.flags['offshore_floating'] is True:
        model.table_of_sizing_results.update(
            {'Number_of_offshore_floating_turbines': math.ceil(
                pyo.value(model.offshore_floating_installed_power) / model.single_offshore_floating_turbine_power)})
    if model.flags['offshore_foundation'] is True:
        model.table_of_sizing_results.update(
            {'Number_of_offshore_foundation_turbines': math.ceil(
                pyo.value(
                    model.offshore_foundation_installed_power) / model.single_offshore_foundation_turbine_power)})
    if model.flags['new_interconnection'] is True:
        model.table_of_sizing_results.update(
            ({'New_interconnection': bool(pyo.value(model.new_interconnection_installed))}))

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
                                filename='Table_of_sizing_results', exec_id=None):
    os.makedirs(folder, exist_ok=True)

    if exec_id:
        iteration_save_name = str(exec_id)
    else:
        now = dt.datetime.today()
        iteration_save_name = now.strftime('%Y%m%d%H%M')
    filename = iteration_save_name + filename + '_start_' + str(starting_day.date()) + '_length_' + str(
        model.timesteps_number) + '.json'
    with open(os.path.abspath(os.path.join(folder, filename)), 'w') as outfile:
        json.dump(model.table_of_sizing_results, outfile, ensure_ascii=False, indent=4)

    return model.table_of_sizing_results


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

