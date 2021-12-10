import math
import os
import numpy as np
import pandas as pd
import pyomo.environ as pyo
import datetime as dt
from .load import disaggregate_hours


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
    model.table_of_operational_results = {
        'Consumption': disaggregate_hours(model.consumption, model.hours_per_timestep)}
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
                                       model.hours_per_timestep)})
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
                                        model.hours_per_timestep)})
    if model.flags['solar_park'] is True:
        model.table_of_operational_results.update({'Solar_park_generation': disaggregate_hours([
            model.pv_park_generation_coefficient[i] * pyo.value(model.solar_park_installed_power) for i in
            model.timesteps_range], model.hours_per_timestep)})
        print("Solar gen length: " + str(len(model.table_of_operational_results['Solar_park_generation'])))
        print("Timesteps_number: " + str(model.timesteps_number))
    if model.flags['simplified_prosumer'] is True:
        model.table_of_operational_results.update({
            'Simplified_prosumer_solar_generation': disaggregate_hours([
                model.simplified_prosumer_generation_coefficient[i] * pyo.value(
                    model.simplified_prosumer_installed_power) for i in
                model.timesteps_range], model.hours_per_timestep),
            'Simplified_prosumer_battery_net': disaggregate_hours([
                pyo.value(model.simplified_prosumer_net[i]) for i in
                model.timesteps_range], model.hours_per_timestep),
            'Simplified_prosumer_battery_level': np.repeat([(
                    - model.battery_simplified_prosumer_charging_efficiency * sum(
                [pyo.value(model.simplified_prosumer_net[i]) for i in range(t)]) + (
                            model.battery_simplified_prosumer_charging_efficiency - model.battery_simplified_prosumer_discharging_efficiency) * sum(
                [pyo.value(model.simplified_prosumer_auxiliary[i]) for i in range(t)])) for t in model.timesteps_range],
                model.hours_per_timestep)
        })
    if model.flags['prosumer'] is True:
        model.table_of_operational_results.update({'Solar_domestic_prosumer_generation': disaggregate_hours([
            model.solar_prosumer_generation_coefficient[i] * pyo.value(model.domestic_prosumer_installed_power)
            for i in
            model.timesteps_range], model.hours_per_timestep),
            'Solar_industrial_prosumer_generation': disaggregate_hours([
                model.solar_prosumer_generation_coefficient[i] * pyo.value(model.industrial_prosumer_installed_power)
                for i in
                model.timesteps_range], model.hours_per_timestep),
            'Domestic_prosumer_battery_level': np.repeat([(
                    - model.battery_prosumer_charging_efficiency * sum(
                [pyo.value(model.battery_domestic_prosumer_net[i]) for i in range(t)]) + (
                            model.battery_prosumer_charging_efficiency - model.battery_prosumer_discharging_efficiency)
                    * sum(
                [pyo.value(model.battery_domestic_prosumer_auxiliary[i]) for i in range(t)])) for t in
                model.timesteps_range],
                model.hours_per_timestep),
            'Industrial_prosumer_battery_level': np.repeat([(
                    - model.battery_prosumer_charging_efficiency * sum(
                [pyo.value(model.battery_industrial_prosumer_net[i]) for i in range(t)]) + (
                            model.battery_prosumer_charging_efficiency - model.battery_prosumer_discharging_efficiency)
                    * sum(
                [pyo.value(model.battery_industrial_prosumer_auxiliary[i]) for i in range(t)])) for t in
                model.timesteps_range],
                model.hours_per_timestep),
            'Domestic_consumption': disaggregate_hours(model.domestic_consumption, model.hours_per_timestep),
            'Industrial_consumption': disaggregate_hours(model.industrial_consumption, model.hours_per_timestep),
            'Other_consumption': disaggregate_hours(model.other_consumption, model.hours_per_timestep),
            'Domestic_prosumer2grid': disaggregate_hours(
                [pyo.value(model.domestic_prosumer2grid_net[t]) for t in model.timesteps_range],
                model.hours_per_timestep),
            'Industrial_prosumer2grid': disaggregate_hours(
                [pyo.value(model.industrial_prosumer2grid_net[t]) for t in model.timesteps_range],
                model.hours_per_timestep)})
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
                                                model.hours_per_timestep)})
    if model.flags['new_interconnection'] is True:
        model.table_of_operational_results.update(
            {'New_net': disaggregate_hours([pyo.value(model.new_interconnection_net[t]) for t in
                                            model.timesteps_range],
                                           model.hours_per_timestep)})
    if model.flags['ev'] is True:
        model.table_of_operational_results.update(
            {'EV_slow_charge': disaggregate_hours([pyo.value(model.ev_active_slow_charge_stations[t]) for t in
                                                   model.timesteps_range],
                                                  model.hours_per_timestep),
             'EV_fast_charge': disaggregate_hours([pyo.value(model.ev_active_fast_charge_stations[t]) for t in
                                                   model.timesteps_range],
                                                  model.hours_per_timestep)
             })
    return model


def get_sizing_results(model):
    """
    Add dictionary with the sizing results.
    """
    model.table_of_sizing_results = {
        'Objective': pyo.value(model.obj)
    }
    if model.flags['battery'] is True:
        model.table_of_sizing_results.update({'E_max_battery': [pyo.value(model.battery_size)]})
    if model.flags['hydrogen'] is True:
        model.table_of_sizing_results.update({'m_max_hydrogen': [pyo.value(model.hydrogen_size)],
                                              'P_max_fuel_cell': [pyo.value(model.fuel_cell_size)],
                                              'P_max_electrolizer': [pyo.value(model.electrolizer_size)],
                                              'm_E_max': [pyo.value(model.electrolizer_size) / model.pci_h2],
                                              'm_FC_max': [pyo.value(model.fuel_cell_size) / model.pci_h2]}
                                             )
    if model.flags['solar_park'] is True:
        model.table_of_sizing_results.update({
            'P_max_solar_park': [pyo.value(model.solar_park_installed_power)],
            'number_of_solar_panels': [
                math.ceil(pyo.value(model.solar_park_installed_power) / model.solar_panel_peak_power)]})
    if model.flags['simplified_prosumer'] is True:
        model.table_of_sizing_results.update({
            'Simplified_prosumer_installed_solar_power': [pyo.value(model.simplified_prosumer_installed_power)],
            'Simplified_prosumer_number_of_panels': [
                math.ceil(pyo.value(model.simplified_prosumer_installed_power) / model.simplified_prosumer_panel_peak_power)],
            'Simplified_prosumer_battery_size': [pyo.value(model.simplified_prosumer_battery_size)]
            })
    if model.flags['prosumer'] is True:
        model.table_of_sizing_results.update({'P_max_solar_domestic_prosumer': [
            pyo.value(model.domestic_prosumer_installed_power)],
            'number_of_domestic_prosumer_panels': [
                math.ceil(pyo.value(model.domestic_prosumer_installed_power) / model.solar_prosumer_panel_peak_power)],
            'domestic_prosumer_battery_size': [pyo.value(model.battery_domestic_prosumer_size)],
            'P_max_solar_industrial_prosumer': [
                pyo.value(model.industrial_prosumer_installed_power)],
            'number_of_industrial_prosumer_panels': [
                math.ceil(
                    pyo.value(model.industrial_prosumer_installed_power) / model.solar_prosumer_panel_peak_power)],
            'industrial_prosumer_battery_size': [pyo.value(model.battery_industrial_prosumer_size)],
        })
    if model.flags['onshore'] is True:
        model.table_of_sizing_results.update(
            {'Number_of_onshore_turbines': [
                math.ceil(pyo.value(model.onshore_installed_power) / model.single_onshore_turbine_power)]})
    if model.flags['offshore_floating'] is True:
        model.table_of_sizing_results.update(
            {'Number_of_offshore_floating_turbines': [math.ceil(
                pyo.value(model.offshore_floating_installed_power) / model.single_offshore_floating_turbine_power)]})
    if model.flags['offshore_foundation'] is True:
        model.table_of_sizing_results.update(
            {'Number_of_offshore_foundation_turbines': [math.ceil(
                pyo.value(
                    model.offshore_foundation_installed_power) / model.single_offshore_foundation_turbine_power)]})
    if model.flags['new_interconnection'] is True:
        model.table_of_sizing_results.update(
            ({'New_interconnection': [bool(pyo.value(model.new_interconnection_installed))]}))
    if model.flags['ev'] is True:
        model.table_of_sizing_results.update(
            ({'EV_slow_charge_stations': [int(pyo.value(model.ev_total_slow_charge_stations))],
              'EV_fast_charge_stations': [int(pyo.value(model.ev_total_fast_charge_stations))]}))
    return model


def save_sizing_results(model, starting_day=pd.to_datetime('2019-01-01'),
                        folder=os.path.join('optimization_results',
                                            'sizing_optimization'),
                        filename='Table_of_sizing_results'):
    os.makedirs(folder, exist_ok=True)
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_day.date()) + '_length_' + str(
        model.timesteps_number) + '.csv'
    table_of_sizing_results_df = pd.DataFrame(model.table_of_sizing_results)
    table_of_sizing_results_df.to_csv(
        os.path.abspath(os.path.join(folder, filename)),
        index=False, sep=';', decimal=',')


def save_operational_results(model, starting_day=pd.to_datetime('2019-01-01'),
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
