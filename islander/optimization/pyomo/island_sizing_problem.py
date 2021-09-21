from islander.model.pv import get_power_pv_kw, get_intesity_short_circuit, \
    get_cell_temperature, get_voltage_open_circuit
from islander.model.wind import get_wind_generation_parameter
from islander.optimization.data_loading import load_consumption, load_wind, load_irradiance, load_temperature, \
    cluster_hours_array
from islander.plot.sizing_optimization import plot_input_data
import os
import numpy as np
import pandas as pd
import pyomo.environ as pyo
import datetime as dt


def lithium_auxiliary_1_rule(model, t):
    """Constraint in power"""
    return model.lithium_auxiliary[t] / model.hours_per_timestep - \
           model.lithium_max_power * model.lithium_boolean[t] <= 0.0


def lithium_auxiliary_2_rule(model, t):
    """Constraint in power"""
    return - model.lithium_auxiliary[t] / model.hours_per_timestep \
           + model.lithium_min_power * model.lithium_boolean[t] <= 0.0


def lithium_auxiliary_3_rule(model, t):
    """Constraint in power"""
    return - model.lithium_net[t] / model.hours_per_timestep + \
           model.lithium_auxiliary[t] / model.hours_per_timestep - \
           model.lithium_min_power * model.lithium_boolean[t] <= - model.lithium_min_power


def lithium_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.lithium_net[t] / model.hours_per_timestep - \
           model.lithium_auxiliary[t] / model.hours_per_timestep + \
           model.lithium_max_power * model.lithium_boolean[t] <= model.lithium_max_power


def lithium_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.lithium_net[t] / model.hours_per_timestep - \
           model.lithium_min_power * model.lithium_boolean[t] <= - model.lithium_min_power


def lithium_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.lithium_net[t] / model.hours_per_timestep - model.lithium_max_power * model.lithium_boolean[t] <= 0.0


def positive_lithium_storage_rule(model, t):
    """Constraint in energy"""
    return (- model.lithium_charging_efficiency * sum(model.lithium_net[:t + 1]) +
            (model.lithium_charging_efficiency - model.lithium_discharging_efficiency) *
            sum(model.lithium_auxiliary[:t + 1])) >= 0.0


def max_lithium_storage_rule(model, t):
    """Constraint in energy"""
    return model.battery_size >= (
            - model.lithium_charging_efficiency * sum(model.lithium_net[:t]) +
            (model.lithium_charging_efficiency - model.lithium_discharging_efficiency) *
            sum(model.lithium_auxiliary[:t]))


def positive_hydrogen_storage_rule(model, t):
    """Constraint in energy"""
    return 0.0 <= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t + 1]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t + 1]))


def max_hydrogen_storage_rule(model, t):
    """Constraint in energy"""
    return model.hydrogen_size * model.pci_h2 >= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t]))


def lithium_energy_flow_rule(model, t):
    """Constraint in energy"""
    return model.lithium_net[t] * model.lithium_discharging_efficiency <= (
            - model.lithium_charging_efficiency * sum(model.lithium_net[:t]) +
            (model.lithium_charging_efficiency - model.lithium_discharging_efficiency) *
            sum(model.lithium_auxiliary[:t]))


def hydrogen_energy_flow_rule(model, t):
    """Constraint in energy"""
    return model.hydrogen_discharging[t] * model.hydrogen_discharging_efficiency <= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t]))


# Discharge cycle rule
def lithium_discharge_cycle_rule(model, t):
    """Constraint in energy"""
    timesteps_day = int(24 / model.hours_per_timestep)
    return sum(model.lithium_auxiliary[t:t + timesteps_day]) <= model.battery_size


def lithium_max_power_rule(model, t):
    """Constraint in power"""
    return pyo.inequality(model.lithium_min_power,
                          model.lithium_net[t] / model.hours_per_timestep,
                          model.lithium_max_power)


# -size of the h2 components
def electrolizer_size_rule(model, t):
    """Constraint in power"""
    return model.hydrogen_charging_efficiency * \
           model.hydrogen_charging[t] / model.hours_per_timestep <= model.electrolizer_size


def fuel_cell_size_rule(model, t):
    """Constraint in power"""
    return model.hydrogen_discharging_efficiency * \
           model.hydrogen_discharging[t] / model.hours_per_timestep <= model.fuel_cell_size


def consumption_rule(model, t):
    """Constraint of the consumption demand (energy)"""
    return pyo.inequality(- 0.001,
                          model.consumption[t] + model.hydrogen_charging[t] -
                          model.pv_park_generation[t] * model.number_of_park_panels -
                          model.pv_prosumers_generation[t] * model.number_of_prosumers_panels -
                          model.windmill_onshore_power[t] * model.max_installed_onshore -
                          model.windmill_offshore_floating_power[t] * model.max_installed_offshore_floating -
                          model.windmill_offshore_foundation_power[t] * model.max_installed_offshore_foundation -
                          model.lithium_net[t] -
                          model.hydrogen_discharging[t] - model.net[t],
                          0.001)


def interconnection_rule(model, t):
    """Constraint in power"""
    return pyo.inequality(- model.cable_size,
                          model.net[t] / model.hours_per_timestep,
                          model.cable_size)


def load_data(starting_day,
              hours: int,
              data_folder='data',
              consumption_file='consumption_hour.csv',
              wind_file='wind_50_hour.csv',
              temperature_irradiance_file='temperature_irradiance_hour.csv'):
    """Load data and filter by starting day and number of hours"""
    consumption = load_consumption(folder=data_folder,
                                   file=consumption_file).loc[starting_day:].values[
                  :hours]
    wind_speed = load_wind(folder=data_folder,
                           file=wind_file).loc[starting_day:].values[:hours]
    irradiance = load_irradiance(folder=data_folder,
                                 file=temperature_irradiance_file).loc[starting_day:].values[
                 :hours]
    temperature = load_temperature(folder=data_folder,
                                   file=temperature_irradiance_file).loc[starting_day:].values[
                  :hours]
    return {'consumption': consumption,
            'wind_speed': wind_speed,
            'irradiance': irradiance,
            'temperature': temperature}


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

    # PARAMETERS
    model.timesteps_number = timesteps_number
    model.timesteps = range(model.timesteps_number)
    model.timesteps_range = pyo.RangeSet(0, model.timesteps_number - 1)  # Behaviour similar to range
    model.hours_per_timestep = hours_per_timestep

    # FLAGS
    model.onshore_flag = onshore_flag
    model.offshore_floating_flag = offshore_floating_flag
    model.offshore_foundation_flag = offshore_foundation_flag
    model.solar_park_flag = solar_park_flag
    model.solar_prosumers_flag = solar_prosumers_flag
    model.battery_flag = battery_flag
    model.hydrogen_flag = hydrogen_flag
    model.interconnection_flag = interconnection_flag

    data_dict = load_data(starting_day=starting_day,
                          hours=timesteps_number * hours_per_timestep,
                          data_folder=data_folder,
                          consumption_file=consumption_file,
                          wind_file=wind_file,
                          temperature_irradiance_file=temperature_irradiance_file)

    if model.onshore_flag is False:
        onshore_parameters = dict(minimum_wind=0.0,
                                  optimal_wind=0.0,
                                  maximum_wind=0.0,
                                  initial_installed_onshore_power=0.0,
                                  onshore_installation_cost=0.0,
                                  onshore_maintenance_cost=0.0,
                                  onshore_installation_space=0.1,
                                  total_onshore_space=100.0
                                  )

    if model.offshore_floating_flag is False:
        offshore_floating_parameters = dict(minimum_wind=0.0,
                                   optimal_wind=0.0,
                                   maximum_wind=0.0,
                                   initial_installed_offshore_floating_power=0.0,
                                   offshore_floating_installation_cost=0.0,
                                   offshore_floating_maintenance_cost=0.0,
                                   offshore_floating_installation_space=0.1,
                                   total_offshore_floating_space=100.0
                                   )

    if model.offshore_foundation_flag is False:
        offshore_foundation_parameters = dict(minimum_wind=0.0,
                                   optimal_wind=0.0,
                                   maximum_wind=0.0,
                                   initial_installed_offshore_foundation_power=0.0,
                                   offshore_foundation_installation_cost=0.0,
                                   offshore_foundation_maintenance_cost=0.0,
                                   offshore_foundation_installation_space=0.1,
                                   total_offshore_foundation_space=100.0
                                   )

    if model.solar_park_flag is False:
        solar_park_parameters = dict(I_sc_std=10,  # Per 1000 W/m2 irradiance
                                     V_oc_std=100,  # Per 25ºC
                                     T_onc=20,  # Nominal Temperature
                                     FF=0.0,  # Form Factor
                                     A=1.0,
                                     initial_installed_panels=0,
                                     solar_park_installation_cost=0.0,
                                     solar_park_maintenance_cost=0.0,
                                     solar_park_installation_space=0.1,
                                     total_solar_park_space=100.0
                                     )

    if model.solar_prosumers_flag is False:
        solar_prosumers_parameters = dict(I_sc_std=10,  # Per 1000 W/m2 irradiance
                                          V_oc_std=100,  # Per 25ºC
                                          T_onc=20,  # Nominal Temperature
                                          FF=0.8,  # Form Factor
                                          A=1.0,
                                          initial_installed_panels=0,
                                          solar_prosumers_installation_cost=0.0,
                                          solar_prosumers_maintenance_cost=0.0,
                                          solar_prosumers_installation_space=0.1,
                                          total_solar_prosumers_space=100.0)

    if model.battery_flag is False:
        battery_parameters = dict(lithium_charging_efficiency=0.0,
                                  lithium_discharging_efficiency=0.0,
                                  initial_stored_energy=0.0,
                                  lithium_self_consumption_coeff=0.99,
                                  lithium_min_power=0.0,
                                  lithium_max_power=0.0,
                                  battery_installation_cost=0.0,
                                  battery_maintenance_cost=0.0,
                                  battery_installation_space=0.1,
                                  total_battery_space=100.0
                                  )

    if model.hydrogen_flag is False:
        hydrogen_parameters = dict(hydrogen_charging_efficiency=0.0,
                                   hydrogen_discharging_efficiency=0.0,
                                   initial_stored_hydrogen=0.0,
                                   pci_h2=33.33,
                                   electrolizer_installation_cost=0.0,
                                   fuel_cell_installation_cost=0.0,
                                   hydrogen_tank_installation_cost=0.0,
                                   electrolizer_maintenance_cost=0.0,
                                   fuel_cell_maintenance_cost=0.0,
                                   hydrogen_tank_maintenance_cost=0.0,
                                   hydrogen_installation_space=0.1,
                                   electrolizer_installation_space=0.0,
                                   fuel_cell_installation_space=0.0,
                                   total_hydrogen_space=100.0
                                   )

    if model.interconnection_flag is False:
        interconnection_parameters = dict(cable_size=0.0,
                                          net_cost=0.0)

    model.wind_speed = data_dict['wind_speed']
    model.irradiance = data_dict['irradiance']
    model.temperature = data_dict['temperature']
    model.consumption = cluster_hours_array(data_dict['consumption'],
                                            model.hours_per_timestep)
    assert len(model.consumption) == model.timesteps_number
    if plot_input is True:
        plot_input_data(consumption=model.consumption, wind_speed=model.wind_speed,
                        irradiance=model.irradiance, temperature=model.temperature)

    # wind onshore
    model.onshore_coefficient = np.array([get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                                                        minimum_wind=onshore_parameters['minimum_wind'],
                                                                        optimal_wind=onshore_parameters['optimal_wind'],
                                                                        maximum_wind=onshore_parameters['maximum_wind'])
                                          for i in range(model.timesteps_number * model.hours_per_timestep)])
    windmill_onshore_power = model.onshore_coefficient * model.wind_speed
    model.windmill_onshore_power = cluster_hours_array(windmill_onshore_power, model.hours_per_timestep)
    assert len(model.windmill_onshore_power) == model.timesteps_number
    model.onshore_installation_space = onshore_parameters['onshore_installation_space']
    model.total_onshore_space = onshore_parameters['total_onshore_space']

    # wind offshore floating
    model.offshore_floating_coefficient = np.array([get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                                                         minimum_wind=offshore_floating_parameters[
                                                                             'minimum_wind'],
                                                                         optimal_wind=offshore_floating_parameters[
                                                                             'optimal_wind'],
                                                                         maximum_wind=offshore_floating_parameters[
                                                                             'maximum_wind'])
                                           for i in range(model.timesteps_number * model.hours_per_timestep)])

    windmill_offshore_floating_power = model.offshore_floating_coefficient * model.wind_speed
    model.windmill_offshore_floating_power = cluster_hours_array(windmill_offshore_floating_power, model.hours_per_timestep)
    assert len(model.windmill_offshore_floating_power) == model.timesteps_number
    model.offshore_floating_installation_space = offshore_floating_parameters['offshore_floating_installation_space']
    model.total_offshore_floating_space = offshore_floating_parameters['total_offshore_floating_space']

    # wind offshore foundation
    model.offshore_foundation_coefficient = np.array([get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                                                                  minimum_wind=
                                                                                  offshore_foundation_parameters[
                                                                                      'minimum_wind'],
                                                                                  optimal_wind=
                                                                                  offshore_foundation_parameters[
                                                                                      'optimal_wind'],
                                                                                  maximum_wind=
                                                                                  offshore_foundation_parameters[
                                                                                      'maximum_wind'])
                                                    for i in range(model.timesteps_number * model.hours_per_timestep)])

    windmill_offshore_foundation_power = model.offshore_foundation_coefficient * model.wind_speed
    model.windmill_offshore_foundation_power = cluster_hours_array(windmill_offshore_foundation_power,
                                                                 model.hours_per_timestep)
    assert len(model.windmill_offshore_foundation_power) == model.timesteps_number
    model.offshore_foundation_installation_space = offshore_foundation_parameters['offshore_foundation_installation_space']
    model.total_offshore_foundation_space = offshore_foundation_parameters['total_offshore_foundation_space']

    # solar_park:
    model.solar_park_I_sc_std = solar_park_parameters['I_sc_std']
    model.solar_park_V_oc_std = solar_park_parameters['V_oc_std']
    model.solar_park_T_onc = solar_park_parameters['T_onc']
    model.solar_park_FF = solar_park_parameters['FF']
    model.solar_park_A = solar_park_parameters['A']

    solar_park_I_sc_g = [get_intesity_short_circuit(G=G,
                                                    I_sc_std=model.solar_park_I_sc_std)
                         for G in model.irradiance]

    solar_park_T_c = [get_cell_temperature(T_amb=T,
                                           G=G,
                                           T_onc=model.solar_park_T_onc)
                      for T, G in zip(model.temperature, model.irradiance)]
    solar_park_V_oc = [get_voltage_open_circuit(T_onc=model.solar_park_T_onc,
                                                V_oc_std=model.solar_park_V_oc_std,
                                                T_c=T_cell)
                       for T_cell in solar_park_T_c]

    pv_park_generation_hour = np.array([get_power_pv_kw(short_circuit_current=i,
                                                        open_circuit_voltage=v,
                                                        form_factor=model.solar_park_FF)
                                        for i, v in zip(solar_park_I_sc_g, solar_park_V_oc)])
    model.pv_park_generation = cluster_hours_array(array=pv_park_generation_hour,
                                                   hours_per_timestep=hours_per_timestep)
    assert len(model.pv_park_generation) == model.timesteps_number

    model.solar_park_installation_space = solar_park_parameters['solar_park_installation_space']
    model.total_solar_park_space = solar_park_parameters['total_solar_park_space']
    # solar_prosumers:
    model.solar_prosumers_I_sc_std = solar_prosumers_parameters['I_sc_std']
    model.solar_prosumers_V_oc_std = solar_prosumers_parameters['V_oc_std']
    model.solar_prosumers_T_onc = solar_prosumers_parameters['T_onc']
    model.solar_prosumers_FF = solar_prosumers_parameters['FF']
    model.solar_prosumers_A = solar_prosumers_parameters['A']

    solar_prosumers_I_sc_g = [get_intesity_short_circuit(G=G,
                                                         I_sc_std=model.solar_prosumers_I_sc_std)
                              for G in model.irradiance]

    solar_prosumers_T_c = [get_cell_temperature(T_amb=T,
                                                G=G,
                                                T_onc=model.solar_prosumers_T_onc)
                           for T, G in zip(model.temperature, model.irradiance)]
    solar_prosumers_V_oc = [get_voltage_open_circuit(T_onc=model.solar_prosumers_T_onc,
                                                     V_oc_std=model.solar_prosumers_V_oc_std,
                                                     T_c=T_cell)
                            for T_cell in solar_prosumers_T_c]

    pv_prosumers_generation = np.array([get_power_pv_kw(short_circuit_current=i,
                                                        open_circuit_voltage=v,
                                                        form_factor=model.solar_prosumers_FF)
                                        for i, v in zip(solar_prosumers_I_sc_g, solar_prosumers_V_oc)])
    model.pv_prosumers_generation = cluster_hours_array(pv_prosumers_generation, hours_per_timestep)
    assert len(model.pv_prosumers_generation) == model.timesteps_number

    model.solar_prosumers_installation_space = solar_prosumers_parameters['solar_prosumers_installation_space']
    model.total_solar_prosumers_space = solar_prosumers_parameters['total_solar_prosumers_space']

    # batteries:
    model.lithium_charging_efficiency = battery_parameters['lithium_charging_efficiency']
    model.lithium_discharging_efficiency = battery_parameters['lithium_discharging_efficiency']
    model.initial_stored_energy = battery_parameters['initial_stored_energy']
    model.lithium_self_consumption_coeff = battery_parameters['lithium_self_consumption_coeff']

    model.lithium_max_power = battery_parameters['lithium_max_power']
    model.lithium_min_power = battery_parameters['lithium_min_power']

    model.battery_installation_space = battery_parameters['battery_installation_space']
    model.total_battery_space = battery_parameters['total_battery_space']

    # hydrogen:
    model.hydrogen_charging_efficiency = hydrogen_parameters['hydrogen_charging_efficiency']
    model.hydrogen_discharging_efficiency = hydrogen_parameters['hydrogen_discharging_efficiency']
    model.initial_stored_hydrogen = hydrogen_parameters['initial_stored_hydrogen']
    model.pci_h2 = hydrogen_parameters['pci_h2']
    model.hydrogen_installation_space = hydrogen_parameters['hydrogen_installation_space']
    model.electrolizer_installation_space = hydrogen_parameters['electrolizer_installation_space']
    model.fuel_cell_installation_space = hydrogen_parameters['fuel_cell_installation_space']
    model.total_hydrogen_space = hydrogen_parameters['total_hydrogen_space']

    # interconnection:
    model.cable_size = interconnection_parameters['cable_size']

    # costs:
    model.onshore_installation_cost = onshore_parameters['onshore_installation_cost']
    model.onshore_maintenance_cost = onshore_parameters['onshore_maintenance_cost']

    model.offshore_floating_installation_cost = offshore_floating_parameters['offshore_floating_installation_cost']
    model.offshore_floating_maintenance_cost = offshore_floating_parameters['offshore_floating_maintenance_cost']

    model.offshore_foundation_installation_cost = offshore_foundation_parameters['offshore_foundation_installation_cost']
    model.offshore_foundation_maintenance_cost = offshore_foundation_parameters['offshore_foundation_maintenance_cost']

    model.solar_park_installation_cost = solar_park_parameters['solar_park_installation_cost']
    model.solar_park_maintenance_cost = solar_park_parameters['solar_park_maintenance_cost']

    model.solar_prosumers_installation_cost = solar_prosumers_parameters['solar_prosumers_installation_cost']
    model.solar_prosumers_maintenance_cost = solar_prosumers_parameters['solar_prosumers_maintenance_cost']

    model.battery_installation_cost = battery_parameters['battery_installation_cost']
    model.battery_maintenance_cost = battery_parameters['battery_maintenance_cost']

    model.electrolizer_installation_cost = hydrogen_parameters['electrolizer_installation_cost']
    model.electrolizer_maintenance_cost = hydrogen_parameters['electrolizer_maintenance_cost']

    model.fuel_cell_installation_cost = hydrogen_parameters['fuel_cell_installation_cost']
    model.fuel_cell_maintenance_cost = hydrogen_parameters['fuel_cell_maintenance_cost']

    model.hydrogen_tank_installation_cost = hydrogen_parameters['hydrogen_tank_installation_cost']
    model.hydrogen_tank_maintenance_cost = hydrogen_parameters['hydrogen_tank_maintenance_cost']

    model.net_cost = interconnection_parameters['net_cost']

    # VARIABLES
    # wind:
    if model.onshore_flag is True:
        model.max_installed_onshore = pyo.Var(within=pyo.NonNegativeReals)
    else:
        model.max_installed_onshore = pyo.Param(initialize=0.0)

    if model.offshore_floating_flag is True:
        model.max_installed_offshore_floating = pyo.Var(within=pyo.NonNegativeReals)
    else:
        model.max_installed_offshore_floating = pyo.Param(initialize=0.0)

    if model.offshore_foundation_flag is True:
        model.max_installed_offshore_foundation = pyo.Var(within=pyo.NonNegativeReals)
    else:
        model.max_installed_offshore_foundation = pyo.Param(initialize=0.0)

    # solar_park:
    if model.solar_park_flag is True:
        model.number_of_park_panels = pyo.Var(within=pyo.NonNegativeIntegers)
    else:
        model.number_of_park_panels = pyo.Param(initialize=0)
    # solar_prosumers:
    if model.solar_prosumers_flag is True:
        model.number_of_prosumers_panels = pyo.Var(within=pyo.NonNegativeIntegers)
    else:
        model.number_of_prosumers_panels = pyo.Param(initialize=0)
    # batteries:
    if model.battery_flag is True:
        model.battery_size = pyo.Var(within=pyo.NonNegativeReals)
        model.temp_lithium_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
        model.temp_lithium_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
        model.lithium_boolean = pyo.Var(model.timesteps_range, within=pyo.Boolean)
    else:
        model.battery_size = pyo.Param(initialize=0.0)
        model.temp_lithium_net = pyo.Param(model.timesteps_range, initialize=0)
        model.temp_lithium_auxiliary = pyo.Param(model.timesteps_range, initialize=0)
        model.lithium_boolean = pyo.Param(model.timesteps_range, initialize=0)
    model.lithium_net = [model.temp_lithium_net[t] for t in model.timesteps_range]
    model.lithium_auxiliary = [model.temp_lithium_auxiliary[t] for t in model.timesteps_range]

    if model.hydrogen_flag is True:
        model.temp_hydrogen_charging = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
        model.temp_hydrogen_discharging = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
        model.hydrogen_size = pyo.Var(within=pyo.NonNegativeReals)
        model.electrolizer_size = pyo.Var(within=pyo.NonNegativeReals)
        model.fuel_cell_size = pyo.Var(within=pyo.NonNegativeReals)
    else:
        model.temp_hydrogen_charging = pyo.Param(model.timesteps_range, initialize=0.0)
        model.temp_hydrogen_discharging = pyo.Param(model.timesteps_range, initialize=0.0)
        model.hydrogen_size = pyo.Param(initialize=0.0)
        model.electrolizer_size = pyo.Param(initialize=0.0)
        model.fuel_cell_size = pyo.Param(initialize=0.0)
    model.hydrogen_charging = [model.temp_hydrogen_charging[t] for t in model.timesteps_range]
    model.hydrogen_discharging = [model.temp_hydrogen_discharging[t] for t in model.timesteps_range]

    if model.interconnection_flag is True:
        model.temp_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    else:
        model.temp_net = pyo.Param(model.timesteps_range, initialize=0.0)
    model.net = [model.temp_net[t] for t in model.timesteps_range]

    # CONSTRAINTS
    # Hardcoded, since there are maximum values that are expected not to fulfill

    # wind:
    if model.onshore_flag is True:
        # Constraint in power
        model.onshore_constraint = pyo.Constraint(
            expr=pyo.inequality(onshore_parameters['initial_installed_onshore_power'],
                                model.max_installed_onshore,
                                50000000.0))
        # Constraint in space
        # TODO: These two constraint are redundary. The same variable has two upper bounds
        model.onshore_space_constraint = pyo.Constraint(
            expr=model.onshore_installation_space * model.max_installed_onshore <= model.total_onshore_space)

    if model.offshore_floating_flag is True:
        # Constraint in power
        model.offshore_floating_constraint = pyo.Constraint(
            expr=pyo.inequality(offshore_floating_parameters['initial_installed_offshore_floating_power'],
                                model.max_installed_offshore_floating,
                                50000000.0))
        # Constraint in power
        # TODO: These two constraint are redundary. The same variable has two upper bounds
        model.offshore_floating_space_constraint = pyo.Constraint(
            expr=model.offshore_floating_installation_space * model.max_installed_offshore_floating <= model.total_offshore_floating_space)

    if model.offshore_foundation_flag is True:
        # Constraint in power
        model.offshore_foundation_constraint = pyo.Constraint(
            expr=pyo.inequality(offshore_foundation_parameters['initial_installed_offshore_foundation_power'],
                                model.max_installed_offshore_foundation,
                                50000000.0))
        # Constraint in power
        # TODO: These two constraint are redundary. The same variable has two upper bounds
        model.offshore_foundation_space_constraint = pyo.Constraint(
            expr=model.offshore_foundation_installation_space * model.max_installed_offshore_foundation <= model.total_offshore_foundation_space)

    # solar_park:
    if model.solar_park_flag is True:
        upper_bound_park = min(500000,
                               int(model.total_solar_park_space / model.solar_park_installation_space))
        model.solar_park_constraint = pyo.Constraint(
            expr=pyo.inequality(solar_park_parameters['initial_installed_panels'],
                                model.number_of_park_panels,
                                upper_bound_park))

    # solar_prosumers:
    if model.solar_prosumers_flag is True:
        upper_bound_prossumers = min(500000,
                                     int(model.total_solar_prosumers_space / model.solar_prosumers_installation_space))
        model.solar_prosumers_constraint = pyo.Constraint(
            expr=pyo.inequality(solar_prosumers_parameters['initial_installed_panels'],
                                model.number_of_prosumers_panels,
                                upper_bound_prossumers))

    # battery boolean linearization
    if model.battery_flag is True:
        upper_bound_battery = min(500000000.0,
                                  model.total_battery_space / model.battery_installation_space)
        model.battery_upperbound_constraint = pyo.Constraint(expr=model.battery_size <= upper_bound_battery)
        model.lithium_auxiliary_1_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_1_rule)
        model.lithium_auxiliary_2_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_2_rule)
        model.lithium_auxiliary_3_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_3_rule)
        model.lithium_auxiliary_4_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_4_rule)
        model.lithium_auxiliary_5_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_5_rule)
        model.lithium_auxiliary_6_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_6_rule)
        model.positive_lithium_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                   rule=positive_lithium_storage_rule)
        model.max_lithium_storage_constraint = pyo.Constraint(model.timesteps_range, rule=max_lithium_storage_rule)
        model.lithium_power_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_max_power_rule)
        model.lithium_energy_flow_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_energy_flow_rule)

        if model.timesteps_number > 24:
            model.lithium_discharge_cycle_constraint = \
                pyo.Constraint(range(int(model.timesteps_number - 24 / model.hours_per_timestep)),
                               rule=lithium_discharge_cycle_rule)

    if model.hydrogen_flag is True:
        model.hydrogen_upperbound_constraint = pyo.Constraint(expr=model.hydrogen_size <= 500000000.0)
        model.positive_hydrogen_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                    rule=positive_hydrogen_storage_rule)
        model.max_hydrogen_storage_constraint = pyo.Constraint(model.timesteps_range, rule=max_hydrogen_storage_rule)
        model.hydrogen_energy_flow_constraint = pyo.Constraint(model.timesteps_range, rule=hydrogen_energy_flow_rule)
        model.electrolizer_size_constraint = pyo.Constraint(model.timesteps_range, rule=electrolizer_size_rule)
        model.fuel_cell_size_constraint = pyo.Constraint(model.timesteps_range, rule=fuel_cell_size_rule)
        model.hydrogen_space_constraint = pyo.Constraint(
            expr=model.hydrogen_installation_space * model.hydrogen_size * model.pci_h2 +
                 model.electrolizer_installation_space * model.electrolizer_size +
                 model.fuel_cell_installation_space * model.fuel_cell_size <= model.total_hydrogen_space)

    if model.interconnection_flag is True:
        model.interconnection_constraint = pyo.Constraint(model.timesteps_range, rule=interconnection_rule)
        model.buy_more_than_you_sell = pyo.Constraint(expr=sum(model.net) >= 0.0)

    model.consumption_constraint = pyo.Constraint(model.timesteps_range, rule=consumption_rule)

    # OBJECTIVE
    power_park_panel_FF = model.solar_park_FF * model.solar_park_V_oc_std * model.solar_park_I_sc_std
    power_prosumer_panel_FF = model.solar_prosumers_FF * model.solar_prosumers_V_oc_std * model.solar_prosumers_I_sc_std
    model.obj = pyo.Objective(  # Power
        expr=model.onshore_installation_cost * model.max_installed_onshore +
             model.offshore_floating_installation_cost * model.max_installed_offshore_floating +
             model.offshore_foundation_installation_cost * model.max_installed_offshore_foundation +
             model.solar_park_installation_cost * model.number_of_park_panels * power_park_panel_FF +
             model.solar_prosumers_installation_cost * model.number_of_prosumers_panels * power_prosumer_panel_FF +
             model.battery_installation_cost * model.battery_size +
             model.hydrogen_tank_installation_cost * model.hydrogen_size * model.pci_h2 +
             model.fuel_cell_installation_cost * model.fuel_cell_size +
             model.electrolizer_installation_cost * model.electrolizer_size +
             # Energy
             model.net_cost * sum(model.net) +
             model.onshore_maintenance_cost * model.max_installed_onshore *
             sum(model.windmill_onshore_power) +
             model.offshore_floating_maintenance_cost * model.max_installed_offshore_floating *
             sum(model.windmill_offshore_floating_power) +
             model.offshore_foundation_maintenance_cost * model.max_installed_offshore_foundation *
             sum(model.windmill_offshore_foundation_power) +
             model.solar_park_maintenance_cost * model.number_of_park_panels * sum(model.pv_park_generation) +
             model.solar_prosumers_maintenance_cost * model.number_of_prosumers_panels *
             sum(model.pv_prosumers_generation) +
             model.battery_maintenance_cost * 2 * sum(model.lithium_auxiliary) +
             # The 2 is because we suppose the total amount of charge and discharge will be the same
             model.hydrogen_tank_maintenance_cost * sum(model.hydrogen_charging) +
             # not sure about the hydrogen tank maintenance costs
             model.fuel_cell_maintenance_cost * sum(model.hydrogen_discharging) +
             model.electrolizer_maintenance_cost * sum(model.hydrogen_charging),
        sense=pyo.minimize)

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
