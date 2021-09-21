from .load import load_data, cluster_hours_array
from .modules import *
from islander.plot.sizing_optimization import plot_input_data
import os
import numpy as np
import pandas as pd
import pyomo.environ as pyo
import datetime as dt


def get_model(starting_day=pd.to_datetime('2019-01-01'),
              timesteps_number: int = 8760,
              hours_per_timestep=1,
              plot_input=True,
              onshore_flag=True,
              onshore_parameters=dict(minimum_wind=5.0,
                                      optimal_wind=18.91,
                                      maximum_wind=34.0,
                                      initial_installed_onshore_power=0.0,
                                      onshore_installation_cost=0.02,
                                      onshore_maintenance_cost=0.001,
                                      onshore_installation_space=0.1,
                                      total_onshore_space=1000.0),
              offshore_floating_flag=True,
              offshore_floating_parameters=dict(minimum_wind=5.0,
                                                optimal_wind=18.91,
                                                maximum_wind=34.0,
                                                initial_installed_offshore_floating_power=0.0,
                                                offshore_floating_installation_cost=0.03,
                                                offshore_floating_maintenance_cost=0.004,
                                                offshore_floating_installation_space=0.1,
                                                total_offshore_floating_space=1000.0),
              offshore_foundation_flag=True,
              offshore_foundation_parameters=dict(minimum_wind=5.0,
                                                  optimal_wind=18.91,
                                                  maximum_wind=34.0,
                                                  initial_installed_offshore_foundation_power=0.0,
                                                  offshore_foundation_installation_cost=0.04,
                                                  offshore_foundation_maintenance_cost=0.003,
                                                  offshore_foundation_installation_space=0.1,
                                                  total_offshore_foundation_space=1000.0),
              solar_park_flag=True,
              solar_park_parameters=dict(I_sc_std=10,  # Per 1000 W/m2 irradiance
                                         V_oc_std=100,  # Per 25ºC
                                         T_onc=20,  # Nominal Temperature
                                         FF=0.8,  # Form Factor
                                         A=1.0,
                                         initial_installed_panels=0,
                                         solar_park_installation_cost=0.01,
                                         solar_park_maintenance_cost=0.1,
                                         solar_park_installation_space=0.1,
                                         total_solar_park_space=1000.0),
              solar_prosumers_flag=True,
              solar_prosumers_parameters=dict(I_sc_std=10,  # Per 1000 W/m2 irradiance
                                              V_oc_std=100,  # Per 25ºC
                                              T_onc=20,  # Nominal Temperature
                                              FF=0.8,  # Form Factor
                                              A=1.0,
                                              initial_installed_panels=0,
                                              solar_prosumers_installation_cost=0.01,
                                              solar_prosumers_maintenance_cost=0.3,
                                              solar_prosumers_installation_space=0.1,
                                              total_solar_prosumers_space=2000.0),
              battery_flag=True,
              battery_parameters=dict(lithium_charging_efficiency=0.7,
                                      lithium_discharging_efficiency=1.0 / 0.9,
                                      initial_stored_energy=0.0,
                                      lithium_self_consumption_coeff=0.99,
                                      lithium_min_power=-50000000.0,
                                      lithium_max_power=50000000.0,
                                      battery_installation_cost=0.002,
                                      battery_maintenance_cost=0.0,
                                      battery_installation_space=0.1,
                                      total_battery_space=1000.0),
              hydrogen_flag=True,
              hydrogen_parameters=dict(hydrogen_charging_efficiency=0.47,
                                       hydrogen_discharging_efficiency=1.0 / 0.65,
                                       initial_stored_hydrogen=0.0,
                                       pci_h2=33.33,
                                       electrolizer_installation_cost=0.019,
                                       electrolizer_maintenance_cost=0.0,
                                       fuel_cell_installation_cost=0.025,
                                       fuel_cell_maintenance_cost=0.0,
                                       hydrogen_tank_installation_cost=0.0003,
                                       hydrogen_tank_maintenance_cost=0.0,
                                       hydrogen_installation_space=0.1,
                                       electrolizer_installation_space=0.0,
                                       fuel_cell_installation_space=0.0,
                                       total_hydrogen_space=1000.0),
              interconnection_flag=True,
              interconnection_parameters=dict(cable_size=10000.0,
                                              net_cost=0.4),
              data_folder='data',
              consumption_file='consumption_hour.csv',
              wind_file='wind_50_hour.csv',
              temperature_irradiance_file='temperature_irradiance_hour.csv'
              ):
    """Return the model"""
    model = pyo.ConcreteModel()

    # DATA
    model.timesteps_number = timesteps_number
    model.timesteps_range = pyo.RangeSet(0, model.timesteps_number - 1)  # Behaviour similar to range
    model.hours_per_timestep = hours_per_timestep
    data_dict = load_data(starting_day=starting_day,
                          hours=timesteps_number * hours_per_timestep,
                          data_folder=data_folder,
                          consumption_file=consumption_file,
                          wind_file=wind_file,
                          temperature_irradiance_file=temperature_irradiance_file)
    model.wind_speed = data_dict['wind_speed']
    model.irradiance = data_dict['irradiance']
    model.temperature = data_dict['temperature']
    model.consumption = cluster_hours_array(data_dict['consumption'],
                                            model.hours_per_timestep)
    assert len(model.consumption) == model.timesteps_number
    if plot_input is True:
        plot_input_data(consumption=model.consumption, wind_speed=model.wind_speed,
                        irradiance=model.irradiance, temperature=model.temperature)

    # FLAGS
    model.flags = {
        'onshore': onshore_flag,
        'offshore_floating': offshore_floating_flag,
        'offshore_foundation': offshore_foundation_flag,
        'solar_park': solar_park_flag,
        'solar_prosumers': solar_prosumers_flag,
        'battery': battery_flag,
        'hydrogen': hydrogen_flag,
        'interconnection': interconnection_flag,
    }

    model.parameters = {
        'onshore': onshore_parameters,
        'offshore_floating': offshore_floating_parameters,
        'offshore_foundation': offshore_foundation_parameters,
        'solar_park': solar_park_parameters,
        'solar_prosumers': solar_prosumers_parameters,
        'battery': battery_parameters,
        'hydrogen': hydrogen_parameters,
        'interconnection': interconnection_parameters,
    }

    # MODULES
    model.consumption_expr = model.consumption
    for flag, flag_bool in model.flags.items():
        if flag_bool is True:
            model = module_dict[flag](model,
                                      model.parameters[flag])

    # CONSUMPTION
    model.consumption_constraint = pyo.Constraint(model.timesteps_range, rule=consumption_rule)

    # OBJECTIVE
    model.obj = pyo.Objective(expr=model.obj_fun, sense=pyo.minimize)

    model.eta = []
    for t in model.timesteps_range:
        if model.irradiance[t] > 1.0:
            model.eta.append((model.pv_park_generation[t] / model.hours_per_timestep)
                             / (model.irradiance[t] * model.solar_park_A))
    return model


def solve_model(model, verbose=True):
    # SOLVER
    # opt = pyo.SolverFactory('mindtpy')
    # results = opt.solve(model, mip_solver='glpk', nlp_solver='ipopt', tee=True)
    opt = pyo.SolverFactory('cbc')
    results = opt.solve(model, tee=verbose)
    # results.write()
    if verbose is True:
        model.display()

    model.table_of_sizing_results = {
        'P_max_solar_park': [
            model.solar_park_I_sc_std * model.solar_park_V_oc_std * model.solar_park_FF * pyo.value(
                model.number_of_park_panels)],
        'P_max_solar_prosumers': [
            model.solar_prosumers_I_sc_std * model.solar_prosumers_V_oc_std * model.solar_prosumers_FF * pyo.value(
                model.number_of_prosumers_panels)],
        'P_max_onshore': [pyo.value(model.max_installed_onshore)],
        'P_max_offshore_floating': [pyo.value(model.max_installed_offshore_floating)],
        'P_max_offshore_foundation': [pyo.value(model.max_installed_offshore_foundation)],
        'E_max_battery': [pyo.value(model.battery_size)],
        'm_max_hydrogen': [pyo.value(model.hydrogen_size)],
        'P_max_fuel_cell': [pyo.value(model.fuel_cell_size)],
        'P_max_electrolizer': [pyo.value(model.electrolizer_size)],
        'ղ_PV': [sum(model.eta) / float(len(model.eta))],
        'm_E_max': [pyo.value(model.electrolizer_size) / model.pci_h2],
        'm_FC_max': [pyo.value(model.fuel_cell_size) / model.pci_h2],
        'Objective': pyo.value(model.obj)
    }
    model.table_of_operational_results = {
        'Consumption': model.consumption,
        # 'Irradiance': model.irradiance,
        # 'Temperature': model.temperature,
        # 'Wind_speed': model.wind_speed,
        'Solar_park_generation': [
            model.pv_park_generation[i] * pyo.value(model.number_of_park_panels) for i in
            model.timesteps_range],
        'Solar_prosumers_generation': [
            model.pv_prosumers_generation[i] * pyo.value(model.number_of_prosumers_panels)
            for i in
            model.timesteps_range],
        'Onshore_generation': np.array(model.windmill_onshore_power) * pyo.value(model.max_installed_onshore),
        'Offshore_floating_generation': np.array(model.windmill_offshore_floating_power) * pyo.value(model.max_installed_offshore_floating),
        'Offshore_foundation_generation': np.array(model.windmill_offshore_foundation_power) * pyo.value(
            model.max_installed_offshore_foundation),
        'Battery_operation': [
            (- pyo.value(model.lithium_net[i]))
            for i in
            model.timesteps_range],
        'E_k': [(
                - pyo.value(model.lithium_net[i]) * model.lithium_charging_efficiency + pyo.value(
            model.lithium_auxiliary[i]) * (model.lithium_charging_efficiency - model.lithium_discharging_efficiency))
            for i in model.timesteps_range],
        'Battery_level': [(
                - model.lithium_charging_efficiency * sum([pyo.value(model.lithium_net[i]) for i in range(t)]) + (
                model.lithium_charging_efficiency - model.lithium_discharging_efficiency) * sum(
            [pyo.value(model.lithium_auxiliary[i]) for i in range(t)])) for t in model.timesteps_range],
        'Hydrogen_operation': [(
                pyo.value(model.hydrogen_charging[i]) - pyo.value(model.hydrogen_discharging[i])) for i in
            model.timesteps_range],
        'E_H2': [(
                pyo.value(model.hydrogen_charging[i]) * model.hydrogen_charging_efficiency - pyo.value(
            model.hydrogen_discharging[i]) * model.hydrogen_discharging_efficiency) for i in model.timesteps_range],
        'm_E': [pyo.value(
            model.hydrogen_charging[i]) * model.hydrogen_charging_efficiency / model.pci_h2 for i in
                model.timesteps_range],
        'm_FC': [pyo.value(
            model.hydrogen_discharging[i]) * model.hydrogen_discharging_efficiency / model.pci_h2 for
                 i in model.timesteps_range],
        'Hydrogen_level': [(model.hydrogen_charging_efficiency * sum(
            [pyo.value(model.hydrogen_charging[i]) for i in
             range(t)]) - model.hydrogen_discharging_efficiency * sum(
            [pyo.value(model.hydrogen_discharging[i]) for i in range(t)])) for t in model.timesteps_range],
        'Net': [pyo.value(model.net[t]) for t in
                model.timesteps_range]
    }
    return model, results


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
