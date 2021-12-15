import math

import pandas as pd

from islander.model.wind import get_wind_generation_parameter
from islander.model.pv import get_power_pv_kw, get_intesity_short_circuit, \
    get_cell_temperature, get_voltage_open_circuit
from .constraint import *
from .load import cluster_hours_array
import numpy as np
import pyomo.environ as pyo


def add_offshore_floating(model, offshore_floating_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.offshore_floating_installation_cost = offshore_floating_parameters['offshore_floating_installation_cost']
    model.offshore_floating_maintenance_cost = offshore_floating_parameters['offshore_floating_maintenance_cost']
    model.offshore_floating_installation_space = offshore_floating_parameters['offshore_floating_installation_space']
    model.total_offshore_floating_space = offshore_floating_parameters['total_offshore_floating_space']
    model.single_offshore_floating_turbine_power = offshore_floating_parameters['single_turbine_power']
    model.initial_installed_offshore_floating_turbines = offshore_floating_parameters['initial_installed_turbines']
    model.offshore_floating_coefficient = np.array([
        get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                      minimum_wind=offshore_floating_parameters['minimum_wind'],
                                      optimal_wind=offshore_floating_parameters['optimal_wind'],
                                      maximum_wind=offshore_floating_parameters['maximum_wind'])
        for i in range(model.timesteps_number * model.hours_per_timestep)])
    windmill_offshore_floating_power = model.offshore_floating_coefficient * model.wind_speed
    model.windmill_offshore_floating_power = cluster_hours_array(windmill_offshore_floating_power,
                                                                 model.hours_per_timestep)
    assert len(model.windmill_offshore_floating_power) == model.timesteps_number
    # Variables
    model.offshore_floating_installed_power = pyo.Var(within=pyo.NonNegativeReals)
    # Constraints
    # Constraint in power
    model.offshore_floating_constraint = pyo.Constraint(
        expr=model.initial_installed_offshore_floating_turbines * model.single_offshore_floating_turbine_power <=
             model.offshore_floating_installed_power)
    # Constraint in turbines
    model.offshore_floating_space_constraint = pyo.Constraint(
        expr=model.offshore_floating_installation_space * ((
                                                                   model.offshore_floating_installed_power / model.single_offshore_floating_turbine_power) - model.initial_installed_offshore_floating_turbines) <= model.total_offshore_floating_space)
    # Addition to objective and consumption rule
    model.other_consumption_expr = [
        model.other_consumption_expr[t] - model.windmill_offshore_floating_power[
            t] * model.offshore_floating_installed_power
        for t in model.timesteps_range]
    # installation + O&M
    obj_expr = model.offshore_floating_installation_cost * (
            model.offshore_floating_installed_power / model.single_offshore_floating_turbine_power - model.initial_installed_offshore_floating_turbines) + \
               model.offshore_floating_maintenance_cost * model.offshore_floating_installed_power * \
               sum(model.windmill_offshore_floating_power)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_offshore_foundation(model, offshore_foundation_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.offshore_foundation_installation_cost = offshore_foundation_parameters[
        'offshore_foundation_installation_cost']
    model.offshore_foundation_maintenance_cost = offshore_foundation_parameters['offshore_foundation_maintenance_cost']
    model.offshore_foundation_installation_space = offshore_foundation_parameters[
        'offshore_foundation_installation_space']
    model.total_offshore_foundation_space = offshore_foundation_parameters['total_offshore_foundation_space']
    model.single_offshore_foundation_turbine_power = offshore_foundation_parameters['single_turbine_power']
    model.initial_installed_offshore_foundation_turbines = offshore_foundation_parameters['initial_installed_turbines']
    model.offshore_foundation_coefficient = np.array([
        get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                      minimum_wind=offshore_foundation_parameters['minimum_wind'],
                                      optimal_wind=offshore_foundation_parameters['optimal_wind'],
                                      maximum_wind=offshore_foundation_parameters['maximum_wind'])
        for i in range(model.timesteps_number * model.hours_per_timestep)])
    windmill_offshore_foundation_power = model.offshore_foundation_coefficient * model.wind_speed
    model.windmill_offshore_foundation_power = cluster_hours_array(windmill_offshore_foundation_power,
                                                                   model.hours_per_timestep)
    assert len(model.windmill_offshore_foundation_power) == model.timesteps_number
    # Variables
    model.offshore_foundation_installed_power = pyo.Var(within=pyo.NonNegativeReals)
    # Constraints
    # Constraint in power
    model.offshore_foundation_constraint = pyo.Constraint(
        expr=model.initial_installed_offshore_foundation_turbines * model.single_offshore_foundation_turbine_power <=
             model.offshore_foundation_installed_power)
    # Constraint in turbines
    model.offshore_foundation_space_constraint = pyo.Constraint(
        expr=model.offshore_foundation_installation_space * ((
                                                                     model.offshore_foundation_installed_power / model.single_offshore_foundation_turbine_power) - model.initial_installed_offshore_foundation_turbines) <= model.total_offshore_foundation_space)
    # Addition to objective and consumption rule
    model.other_consumption_expr = [
        model.other_consumption_expr[t] - model.windmill_offshore_foundation_power[
            t] * model.offshore_foundation_installed_power
        for t in model.timesteps_range]
    # installation + O&M
    obj_expr = model.offshore_foundation_installation_cost * (
            model.offshore_foundation_installed_power / model.single_offshore_foundation_turbine_power - model.initial_installed_offshore_foundation_turbines) + \
               model.offshore_foundation_maintenance_cost * model.offshore_foundation_installed_power * \
               sum(model.windmill_offshore_foundation_power)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_onshore(model, onshore_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.onshore_installation_cost = onshore_parameters['onshore_installation_cost']
    model.onshore_maintenance_cost = onshore_parameters['onshore_maintenance_cost']
    model.onshore_installation_space = onshore_parameters['onshore_installation_space']
    model.total_onshore_space = onshore_parameters['total_onshore_space']
    model.single_onshore_turbine_power = onshore_parameters['single_turbine_power']
    model.initial_installed_onshore_turbines = onshore_parameters['initial_installed_turbines']
    model.onshore_coefficient = np.array([get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                                                        minimum_wind=onshore_parameters['minimum_wind'],
                                                                        optimal_wind=onshore_parameters['optimal_wind'],
                                                                        maximum_wind=onshore_parameters['maximum_wind'])
                                          for i in range(model.timesteps_number * model.hours_per_timestep)])
    windmill_onshore_power = model.onshore_coefficient * model.wind_speed
    model.windmill_onshore_power = cluster_hours_array(windmill_onshore_power, model.hours_per_timestep)
    assert len(model.windmill_onshore_power) == model.timesteps_number

    # Variables
    model.onshore_installed_power = pyo.Var(within=pyo.NonNegativeReals)
    # Constraints
    # Constraint in power
    model.onshore_constraint = pyo.Constraint(
        expr=model.initial_installed_onshore_turbines * model.single_onshore_turbine_power <=
             model.onshore_installed_power)
    # Constraint in turbines
    model.onshore_space_constraint = pyo.Constraint(
        expr=model.onshore_installation_space * ((
                                                         model.onshore_installed_power / model.single_onshore_turbine_power) - model.initial_installed_onshore_turbines) <= model.total_onshore_space)
    # # Constraint in space
    # model.onshore_space_constraint = pyo.Constraint(
    #     expr=model.onshore_installation_space * (
    #             model.onshore_installed_power / model.single_onshore_turbine_power) <= model.total_onshore_space)
    # Addition to objective and consumption rule
    model.other_consumption_expr = [
        model.other_consumption_expr[t] - model.windmill_onshore_power[
            t] * model.onshore_installed_power for t in model.timesteps_range]
    # installation + O&M
    obj_expr = model.onshore_installation_cost * (
            model.onshore_installed_power / model.single_onshore_turbine_power - model.initial_installed_onshore_turbines) + \
               model.onshore_maintenance_cost * model.onshore_installed_power * sum(model.windmill_onshore_power)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_solar_park(model, solar_park_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.solar_panel_peak_power = solar_park_parameters['panel_peak_power']
    model.solar_guaranteed_minimum_performance = solar_park_parameters['guaranteed_minimum_performance']
    model.solar_park_lifespan_years = solar_park_parameters['lifespan_years']
    model.solar_park_stc_irradiance = solar_park_parameters['stc_irradiance']

    pv_park_generation_coefficient = np.array([(model.irradiance[t] / model.solar_park_stc_irradiance) * ((
                                                                                                              model.solar_guaranteed_minimum_performance) ** (
                                                                                                                  (
                                                                                                                          t * model.hours_per_timestep) / (
                                                                                                                          24 * 365 * model.solar_park_lifespan_years)))
                                               for t in range(model.timesteps_number * model.hours_per_timestep)])

    model.pv_park_generation_coefficient = cluster_hours_array(array=pv_park_generation_coefficient,
                                                               hours_per_timestep=model.hours_per_timestep)

    #  assert len(model.pv_park_generation_coefficient) == model.timesteps_number
    model.solar_park_installation_cost = solar_park_parameters['solar_park_installation_cost']
    model.solar_park_maintenance_cost = solar_park_parameters['solar_park_maintenance_cost']
    model.solar_park_installation_space = solar_park_parameters['solar_park_installation_space']
    model.total_solar_park_space = solar_park_parameters['total_solar_park_space']
    model.solar_park_initial_installed_panels = solar_park_parameters['initial_installed_panels']

    # Variables
    # model.number_of_park_panels = pyo.Var(within=pyo.NonNegativeIntegers)
    model.solar_park_installed_power = pyo.Var(within=pyo.NonNegativeReals)
    # Constraints
    upper_bound_park = int(model.total_solar_park_space / model.solar_park_installation_space)
    model.solar_park_constraint = pyo.Constraint(
        expr=pyo.inequality(model.solar_park_initial_installed_panels,
                            model.solar_park_installed_power / model.solar_panel_peak_power + 1,
                            upper_bound_park))
    # Addition to objective and consumption rules
    model.other_consumption_expr = [
        model.other_consumption_expr[t] - model.pv_park_generation_coefficient[t] * model.solar_park_installed_power
        for t in model.timesteps_range]
    # installation + O&M
    obj_expr = model.solar_park_installation_cost * (
            model.solar_park_installed_power / model.solar_panel_peak_power - model.solar_park_initial_installed_panels) + \
               model.solar_park_maintenance_cost * model.solar_park_installed_power * sum(
        model.pv_park_generation_coefficient)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_simplified_prosumer(model, simplified_prosumer_parameters):
    """
    Add parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.simplified_prosumer_panel_peak_power = simplified_prosumer_parameters['panel_peak_power']
    model.simplified_prosumer_guaranteed_minimum_performance = simplified_prosumer_parameters[
        'guaranteed_minimum_performance']
    model.simplified_prosumer_lifespan_years = simplified_prosumer_parameters['lifespan_years']
    model.simplified_prosumer_stc_irradiance = simplified_prosumer_parameters['stc_irradiance']
    model.simplified_prosumer_initial_installed_panels = simplified_prosumer_parameters['initial_installed_panels']
    model.simplified_prosumer_initial_installed_batteries = simplified_prosumer_parameters[
        'initial_installed_batteries']
    model.simplified_prosumer_initial_stored_energy = simplified_prosumer_parameters['initial_stored_energy']
    model.battery_simplified_prosumer_charging_efficiency = simplified_prosumer_parameters[
        'battery_prosumer_charging_efficiency']
    model.battery_simplified_prosumer_discharging_efficiency = simplified_prosumer_parameters[
        'battery_prosumer_discharging_efficiency']
    model.battery_simplified_prosumer_min_power = simplified_prosumer_parameters['battery_prosumer_min_power']
    model.battery_simplified_prosumer_max_power = simplified_prosumer_parameters['battery_prosumer_max_power']
    model.battery_simplified_prosumer_max_battery_size = simplified_prosumer_parameters[
        'battery_prosumer_max_battery_size']
    model.simplified_prosumer_panel_installation_cost = simplified_prosumer_parameters['panel_installation_cost']
    model.simplified_prosumer_battery_installation_cost = simplified_prosumer_parameters['battery_installation_cost']
    model.simplified_prosumer_panel_maintenance_cost = simplified_prosumer_parameters['panel_maintenance_cost']
    model.simplified_prosumer_battery_maintenance_cost = simplified_prosumer_parameters['battery_maintenance_cost']
    model.simplified_prosumer_installation_space = simplified_prosumer_parameters['prosumer_installation_space']
    model.total_simplified_prosumer_space = simplified_prosumer_parameters['total_prosumer_space']

    model.simplified_prosumer_generation_coefficient = \
        np.array([(model.irradiance[t] / model.simplified_prosumer_stc_irradiance) * (
                model.simplified_prosumer_guaranteed_minimum_performance ** (
                (t * model.hours_per_timestep) / (24 * 365 * model.simplified_prosumer_lifespan_years))) for t
                  in range(model.timesteps_number * model.hours_per_timestep)])

    model.simplified_prosumer_generation_coefficient = cluster_hours_array(
        array=model.simplified_prosumer_generation_coefficient,
        hours_per_timestep=model.hours_per_timestep)

    # Variables
    model.simplified_prosumer_installed_power = pyo.Var(within=pyo.NonNegativeReals)
    model.simplified_prosumer_battery_size = pyo.Var(within=pyo.NonNegativeReals)
    model.temp_simplified_prosumer_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.temp_simplified_prosumer_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.simplified_prosumer_boolean = pyo.Var(model.timesteps_range, within=pyo.Boolean)
    model.simplified_prosumer_net = [model.temp_simplified_prosumer_net[t] for t in model.timesteps_range]
    model.simplified_prosumer_auxiliary = [model.temp_simplified_prosumer_auxiliary[t] for t in model.timesteps_range]

    # Constraints
    # Solar
    upper_bound_simplified_prosumer = int(
        model.total_simplified_prosumer_space / model.simplified_prosumer_installation_space)
    model.solar_park_constraint = pyo.Constraint(
        expr=pyo.inequality(model.simplified_prosumer_initial_installed_panels,
                            model.simplified_prosumer_installed_power / model.simplified_prosumer_panel_peak_power + 1,
                            upper_bound_simplified_prosumer))
    # Battery
    model.simplified_prosumer_auxiliary_1_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=simplified_prosumer_auxiliary_1_rule)
    model.simplified_prosumer_auxiliary_2_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=simplified_prosumer_auxiliary_2_rule)
    model.simplified_prosumer_auxiliary_3_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=simplified_prosumer_auxiliary_3_rule)
    model.simplified_prosumer_auxiliary_4_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=simplified_prosumer_auxiliary_4_rule)
    model.simplified_prosumer_auxiliary_5_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=simplified_prosumer_auxiliary_5_rule)
    model.simplified_prosumer_auxiliary_6_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=simplified_prosumer_auxiliary_6_rule)
    model.positive_simplified_prosumer_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=positive_simplified_prosumer_storage_rule)
    model.max_simplified_prosumer_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=max_simplified_prosumer_storage_rule)
    model.simplified_prosumer_power_constraint = pyo.Constraint(model.timesteps_range,
                                                                rule=simplified_prosumer_max_power_rule)
    model.simplified_prosumer_energy_flow_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=simplified_prosumer_energy_flow_rule)

    if model.timesteps_number * model.hours_per_timestep > 24:
        model.simplified_prosumer_discharge_cycle_constraint = \
            pyo.Constraint(range(int(model.timesteps_number - 24 / model.hours_per_timestep)),
                           rule=simplified_prosumer_discharge_cycle_rule)

    model.battery_simplified_prosumer_constraint = pyo.Constraint(
        expr=model.simplified_prosumer_battery_size <= model.battery_simplified_prosumer_max_battery_size * model.simplified_prosumer_installed_power / model.simplified_prosumer_panel_peak_power)
    # Addition to objective and consumption rules
    model.other_consumption_expr = [
        model.other_consumption_expr[t] - model.simplified_prosumer_generation_coefficient[
            t] * model.simplified_prosumer_installed_power - model.simplified_prosumer_net[t]
        for t in model.timesteps_range]

    # installation + O&M
    obj_expr = model.simplified_prosumer_panel_installation_cost * (
            model.simplified_prosumer_installed_power / model.simplified_prosumer_panel_peak_power - model.simplified_prosumer_initial_installed_panels) + \
               model.simplified_prosumer_panel_maintenance_cost * model.simplified_prosumer_installed_power * sum(
        model.simplified_prosumer_generation_coefficient) + model.simplified_prosumer_battery_installation_cost * model.simplified_prosumer_battery_size + \
               model.simplified_prosumer_battery_maintenance_cost * 2 * sum(model.simplified_prosumer_auxiliary)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr

    return model


def add_prosumer(model, prosumer_parameters):
    """
    Add parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.solar_prosumer_panel_peak_power = prosumer_parameters['panel_peak_power']
    model.solar_prosumer_guaranteed_minimum_performance = prosumer_parameters['guaranteed_minimum_performance']
    model.solar_prosumer_lifespan_years = prosumer_parameters['lifespan_years']
    model.solar_prosumer_stc_irradiance = prosumer_parameters['stc_irradiance']

    model.solar_prosumer_generation_coefficient = np.array(
        [(model.irradiance[t] / model.solar_prosumer_stc_irradiance) * ((
                                                                            model.solar_prosumer_guaranteed_minimum_performance) ** (
                                                                                (
                                                                                        t * model.hours_per_timestep) / (
                                                                                        24 * 365 * model.solar_prosumer_lifespan_years)))
         for t in model.timesteps_range])

    model.solar_prosumer_generation_coefficient = cluster_hours_array(array=model.solar_prosumer_generation_coefficient,
                                                                      hours_per_timestep=model.hours_per_timestep)
    assert len(model.solar_prosumer_generation_coefficient) == model.timesteps_number

    model.prosumer_installation_cost = prosumer_parameters['prosumer_installation_cost']
    model.prosumer_maintenance_cost = prosumer_parameters['prosumer_maintenance_cost']
    model.prosumer2grid_operation_cost = prosumer_parameters['prosumer2grid_operation_cost']

    model.prosumer_installation_space = prosumer_parameters['prosumer_installation_space']
    model.total_domestic_prosumer_space = prosumer_parameters['total_domestic_prosumer_space']
    model.total_industrial_prosumer_space = prosumer_parameters['total_industrial_prosumer_space']

    model.prosumer2grid_max_power = prosumer_parameters['prosumer2grid_max_power']
    model.prosumer2grid_min_power = prosumer_parameters['prosumer2grid_min_power']

    model.battery_prosumer_charging_efficiency = prosumer_parameters[
        'battery_prosumer_charging_efficiency']
    model.battery_prosumer_discharging_efficiency = prosumer_parameters[
        'battery_prosumer_discharging_efficiency']
    model.battery_prosumer_min_power = prosumer_parameters[
        'battery_prosumer_min_power']
    model.battery_prosumer_max_power = prosumer_parameters[
        'battery_prosumer_max_power']
    model.battery_prosumer_max_battery_size = prosumer_parameters['battery_prosumer_max_battery_size']
    add_domestic_prosumer(model=model)
    add_industrial_prosumer(model=model)
    return model


def add_domestic_prosumer(model):
    """
    Add variables and constraints to the model. Update consumption constraints and objective function.
    """
    # Variables
    model.domestic_prosumer_installed_power = pyo.Var(within=pyo.NonNegativeReals)
    model.battery_domestic_prosumer_size = pyo.Var(within=pyo.NonNegativeReals)
    model.temp_battery_domestic_prosumer_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.temp_battery_domestic_prosumer_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.battery_domestic_prosumer_boolean = pyo.Var(model.timesteps_range, within=pyo.Boolean)
    model.battery_domestic_prosumer_net = [model.temp_battery_domestic_prosumer_net[t] for t in model.timesteps_range]
    model.battery_domestic_prosumer_auxiliary = [model.temp_battery_domestic_prosumer_auxiliary[t] for t in
                                                 model.timesteps_range]

    model.temp_domestic_prosumer2grid_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.temp_domestic_prosumer2grid_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.domestic_prosumer2grid_boolean = pyo.Var(model.timesteps_range, within=pyo.Boolean)
    model.domestic_prosumer2grid_net = [model.temp_domestic_prosumer2grid_net[t] for t in model.timesteps_range]
    model.domestic_prosumer2grid_auxiliary = [model.temp_domestic_prosumer2grid_auxiliary[t] for t in
                                              model.timesteps_range]
    # Constraints
    upper_bound_domestic_prosumer_panels = model.total_domestic_prosumer_space / model.prosumer_installation_space
    model.solar_domestic_prosumer_panels_upperbound_constraint = pyo.Constraint(
        expr=model.domestic_prosumer_installed_power / model.solar_prosumer_panel_peak_power <= upper_bound_domestic_prosumer_panels)
    model.solar_domestic_prosumer_panels_lowerbound_constraint = pyo.Constraint(
        expr=(model.domestic_prosumer_installed_power / model.solar_prosumer_panel_peak_power) >= (
                model.battery_domestic_prosumer_size / model.battery_prosumer_max_battery_size))
    model.battery_domestic_prosumer_constraint = pyo.Constraint(
        expr=model.battery_domestic_prosumer_size <= model.battery_prosumer_max_battery_size * model.domestic_prosumer_installed_power / model.solar_prosumer_panel_peak_power)
    model.battery_domestic_prosumer_auxiliary_1_constraint = pyo.Constraint(model.timesteps_range,
                                                                            rule=battery_domestic_prosumer_auxiliary_1_rule)
    model.battery_domestic_prosumer_auxiliary_2_constraint = pyo.Constraint(model.timesteps_range,
                                                                            rule=battery_domestic_prosumer_auxiliary_2_rule)
    model.battery_domestic_prosumer_auxiliary_3_constraint = pyo.Constraint(model.timesteps_range,
                                                                            rule=battery_domestic_prosumer_auxiliary_3_rule)
    model.battery_domestic_prosumer_auxiliary_4_constraint = pyo.Constraint(model.timesteps_range,
                                                                            rule=battery_domestic_prosumer_auxiliary_4_rule)
    model.battery_domestic_prosumer_auxiliary_5_constraint = pyo.Constraint(model.timesteps_range,
                                                                            rule=battery_domestic_prosumer_auxiliary_5_rule)
    model.battery_domestic_prosumer_auxiliary_6_constraint = pyo.Constraint(model.timesteps_range,
                                                                            rule=battery_domestic_prosumer_auxiliary_6_rule)
    model.domestic_prosumer2grid_auxiliary_1_constraint = pyo.Constraint(model.timesteps_range,
                                                                         rule=domestic_prosumer2grid_auxiliary_1_rule)
    model.domestic_prosumer2grid_auxiliary_2_constraint = pyo.Constraint(model.timesteps_range,
                                                                         rule=domestic_prosumer2grid_auxiliary_2_rule)
    model.domestic_prosumer2grid_auxiliary_3_constraint = pyo.Constraint(model.timesteps_range,
                                                                         rule=domestic_prosumer2grid_auxiliary_3_rule)
    model.domestic_prosumer2grid_auxiliary_4_constraint = pyo.Constraint(model.timesteps_range,
                                                                         rule=domestic_prosumer2grid_auxiliary_4_rule)
    model.domestic_prosumer2grid_auxiliary_5_constraint = pyo.Constraint(model.timesteps_range,
                                                                         rule=domestic_prosumer2grid_auxiliary_5_rule)
    model.domestic_prosumer2grid_auxiliary_6_constraint = pyo.Constraint(model.timesteps_range,
                                                                         rule=domestic_prosumer2grid_auxiliary_6_rule)
    model.positive_battery_domestic_prosumer_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                                 rule=positive_battery_domestic_prosumer_storage_rule)
    model.max_battery_domestic_prosumer_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                            rule=max_battery_domestic_prosumer_storage_rule)
    model.battery_domestic_prosumer_energy_flow_constraint = pyo.Constraint(model.timesteps_range,
                                                                            rule=battery_domestic_prosumer_energy_flow_rule)
    model.battery_domestic_prosumer_power_constraint_1 = pyo.Constraint(model.timesteps_range,
                                                                        rule=battery_domestic_prosumer_max_power_rule_1)
    model.battery_domestic_prosumer_power_constraint_2 = pyo.Constraint(model.timesteps_range,
                                                                        rule=battery_domestic_prosumer_max_power_rule_2)
    model.domestic_prosumer2grid_power_constraint_1 = pyo.Constraint(model.timesteps_range,
                                                                     rule=domestic_prosumer2grid_max_power_rule_1)
    model.domestic_prosumer2grid_power_constraint_2 = pyo.Constraint(model.timesteps_range,
                                                                     rule=domestic_prosumer2grid_max_power_rule_2)

    if model.timesteps_number > 24:
        model.battery_domestic_prosumer_discharge_cycle_constraint = \
            pyo.Constraint(range(int(model.timesteps_number - 24 / model.hours_per_timestep)),
                           rule=battery_domestic_prosumer_discharge_cycle_rule)
    # Addition to objective and consumption rule
    model.other_consumption_expr = [
        model.other_consumption_expr[t] - model.consumption[t] + model.other_consumption[t] -
        model.domestic_prosumer2grid_net[t] for t in model.timesteps_range]
    model.domestic_consumption_expr = [
        model.domestic_consumption_expr[t] - model.solar_prosumer_generation_coefficient[
            t] * model.domestic_prosumer_installed_power -
        model.battery_domestic_prosumer_net[t] + model.domestic_prosumer2grid_net[t] for t in model.timesteps_range]
    # installation + O&M + domestic_prosumer 2 grid operation
    obj_expr = model.prosumer_installation_cost * (
            model.domestic_prosumer_installed_power / model.solar_prosumer_panel_peak_power) + \
               model.prosumer_maintenance_cost * model.domestic_prosumer_installed_power * \
               sum(model.solar_prosumer_generation_coefficient) + \
               model.prosumer2grid_operation_cost * sum(model.domestic_prosumer2grid_auxiliary)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr


def add_industrial_prosumer(model):
    """
    Add variables and constraints to the model. Update consumption constraints and objective function.
    """

    # Variables
    model.industrial_prosumer_installed_power = pyo.Var(within=pyo.NonNegativeReals)
    model.battery_industrial_prosumer_size = pyo.Var(within=pyo.NonNegativeReals)
    model.temp_battery_industrial_prosumer_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.temp_battery_industrial_prosumer_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.battery_industrial_prosumer_boolean = pyo.Var(model.timesteps_range, within=pyo.Boolean)
    model.battery_industrial_prosumer_net = [model.temp_battery_industrial_prosumer_net[t] for t in
                                             model.timesteps_range]
    model.battery_industrial_prosumer_auxiliary = [model.temp_battery_industrial_prosumer_auxiliary[t] for t in
                                                   model.timesteps_range]

    model.temp_industrial_prosumer2grid_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.temp_industrial_prosumer2grid_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.industrial_prosumer2grid_boolean = pyo.Var(model.timesteps_range, within=pyo.Boolean)
    model.industrial_prosumer2grid_net = [model.temp_industrial_prosumer2grid_net[t] for t in model.timesteps_range]
    model.industrial_prosumer2grid_auxiliary = [model.temp_industrial_prosumer2grid_auxiliary[t] for t in
                                                model.timesteps_range]
    # Constraints
    upper_bound_industrial_prosumer_panels = int(
        model.total_industrial_prosumer_space / model.prosumer_installation_space)
    model.solar_industrial_prosumer_panels_upperbound_constraint = pyo.Constraint(
        expr=model.industrial_prosumer_installed_power / model.solar_prosumer_panel_peak_power <= upper_bound_industrial_prosumer_panels)
    model.solar_industrial_prosumer_panels_lowerbound_constraint = pyo.Constraint(
        expr=(model.industrial_prosumer_installed_power / model.solar_prosumer_panel_peak_power) >= (
                model.battery_industrial_prosumer_size / model.battery_prosumer_max_battery_size))
    model.battery_industrial_prosumer_constraint = pyo.Constraint(
        expr=model.battery_industrial_prosumer_size <= model.battery_prosumer_max_battery_size * model.industrial_prosumer_installed_power / model.solar_prosumer_panel_peak_power)
    model.battery_industrial_prosumer_auxiliary_1_constraint = pyo.Constraint(model.timesteps_range,
                                                                              rule=battery_industrial_prosumer_auxiliary_1_rule)
    model.battery_industrial_prosumer_auxiliary_2_constraint = pyo.Constraint(model.timesteps_range,
                                                                              rule=battery_industrial_prosumer_auxiliary_2_rule)
    model.battery_industrial_prosumer_auxiliary_3_constraint = pyo.Constraint(model.timesteps_range,
                                                                              rule=battery_industrial_prosumer_auxiliary_3_rule)
    model.battery_industrial_prosumer_auxiliary_4_constraint = pyo.Constraint(model.timesteps_range,
                                                                              rule=battery_industrial_prosumer_auxiliary_4_rule)
    model.battery_industrial_prosumer_auxiliary_5_constraint = pyo.Constraint(model.timesteps_range,
                                                                              rule=battery_industrial_prosumer_auxiliary_5_rule)
    model.battery_industrial_prosumer_auxiliary_6_constraint = pyo.Constraint(model.timesteps_range,
                                                                              rule=battery_industrial_prosumer_auxiliary_6_rule)
    model.industrial_prosumer2grid_auxiliary_1_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=industrial_prosumer2grid_auxiliary_1_rule)
    model.industrial_prosumer2grid_auxiliary_2_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=industrial_prosumer2grid_auxiliary_2_rule)
    model.industrial_prosumer2grid_auxiliary_3_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=industrial_prosumer2grid_auxiliary_3_rule)
    model.industrial_prosumer2grid_auxiliary_4_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=industrial_prosumer2grid_auxiliary_4_rule)
    model.industrial_prosumer2grid_auxiliary_5_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=industrial_prosumer2grid_auxiliary_5_rule)
    model.industrial_prosumer2grid_auxiliary_6_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=industrial_prosumer2grid_auxiliary_6_rule)
    model.positive_battery_industrial_prosumer_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                                   rule=positive_battery_industrial_prosumer_storage_rule)
    model.max_battery_industrial_prosumer_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                              rule=max_battery_industrial_prosumer_storage_rule)
    model.battery_industrial_prosumer_energy_flow_constraint = pyo.Constraint(model.timesteps_range,
                                                                              rule=battery_industrial_prosumer_energy_flow_rule)
    model.battery_industrial_prosumer_power_constraint_1 = pyo.Constraint(model.timesteps_range,
                                                                          rule=battery_industrial_prosumer_max_power_rule_1)
    model.battery_industrial_prosumer_power_constraint_2 = pyo.Constraint(model.timesteps_range,
                                                                          rule=battery_industrial_prosumer_max_power_rule_2)
    model.industrial_prosumer2grid_power_constraint_1 = pyo.Constraint(model.timesteps_range,
                                                                       rule=industrial_prosumer2grid_max_power_rule_1)
    model.industrial_prosumer2grid_power_constraint_2 = pyo.Constraint(model.timesteps_range,
                                                                       rule=industrial_prosumer2grid_max_power_rule_2)

    if model.timesteps_number > 24:
        model.battery_industrial_prosumer_discharge_cycle_constraint = \
            pyo.Constraint(range(int(model.timesteps_number - 24 / model.hours_per_timestep)),
                           rule=battery_industrial_prosumer_discharge_cycle_rule)
    # Addition to objective and consumption rule
    model.other_consumption_expr = [
        model.other_consumption_expr[t] - model.consumption[t] + model.other_consumption[t] -
        model.industrial_prosumer2grid_net[t] for t in model.timesteps_range]
    model.industrial_consumption_expr = [
        model.industrial_consumption_expr[t] - model.solar_prosumer_generation_coefficient[
            t] * model.industrial_prosumer_installed_power -
        model.battery_industrial_prosumer_net[t] + model.industrial_prosumer2grid_net[t] for t in model.timesteps_range]
    # installation + O&M + industrial_prosumer 2 grid operation
    obj_expr = model.prosumer_installation_cost * (
            model.industrial_prosumer_installed_power / model.solar_prosumer_panel_peak_power) + \
               model.prosumer_maintenance_cost * model.industrial_prosumer_installed_power * \
               sum(model.solar_prosumer_generation_coefficient) + \
               model.prosumer2grid_operation_cost * sum(model.industrial_prosumer2grid_auxiliary)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr


def add_battery(model, battery_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.battery_installation_cost = battery_parameters['battery_installation_cost']
    model.battery_maintenance_cost = battery_parameters['battery_maintenance_cost']
    model.lithium_charging_efficiency = battery_parameters['lithium_charging_efficiency']
    model.lithium_discharging_efficiency = battery_parameters['lithium_discharging_efficiency']
    model.lithium_initial_stored_energy = battery_parameters['initial_stored_energy']
    model.lithium_self_consumption_coeff = battery_parameters['lithium_self_consumption_coeff']

    model.lithium_max_power = battery_parameters['lithium_max_power']
    model.lithium_min_power = battery_parameters['lithium_min_power']

    model.battery_installation_space = battery_parameters['battery_installation_space']
    model.total_battery_space = battery_parameters['total_battery_space']
    # Variables
    model.battery_size = pyo.Var(within=pyo.NonNegativeReals)
    model.temp_lithium_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.temp_lithium_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.lithium_boolean = pyo.Var(model.timesteps_range, within=pyo.Boolean)
    model.lithium_net = [model.temp_lithium_net[t] for t in model.timesteps_range]
    model.lithium_auxiliary = [model.temp_lithium_auxiliary[t] for t in model.timesteps_range]
    # Constraints
    upper_bound_battery = model.total_battery_space / model.battery_installation_space
    model.battery_upperbound_constraint = pyo.Constraint(
        expr=pyo.inequality(model.lithium_initial_stored_energy, model.battery_size, upper_bound_battery))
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

    if model.timesteps_number * model.hours_per_timestep > 24:
        model.lithium_discharge_cycle_constraint = \
            pyo.Constraint(range(int(model.timesteps_number - 24 / model.hours_per_timestep)),
                           rule=lithium_discharge_cycle_rule)
    # Addition to objective and consumption rule
    model.other_consumption_expr = [model.other_consumption_expr[t] - model.lithium_net[t]
                                    for t in model.timesteps_range]
    # The 2 is because we suppose the total amount of charge and discharge will be the same
    obj_expr = model.battery_installation_cost * model.battery_size + \
               model.battery_maintenance_cost * 2 * sum(model.lithium_auxiliary)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_hydrogen(model, hydrogen_parameters):
    """
    Add parameters, variables and constraints to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.electrolizer_installation_cost = hydrogen_parameters['electrolizer_installation_cost']
    model.electrolizer_maintenance_cost = hydrogen_parameters['electrolizer_maintenance_cost']
    model.fuel_cell_installation_cost = hydrogen_parameters['fuel_cell_installation_cost']
    model.fuel_cell_maintenance_cost = hydrogen_parameters['fuel_cell_maintenance_cost']
    model.hydrogen_tank_installation_cost = hydrogen_parameters['hydrogen_tank_installation_cost']
    model.hydrogen_tank_maintenance_cost = hydrogen_parameters['hydrogen_tank_maintenance_cost']
    model.hydrogen_charging_efficiency = hydrogen_parameters['hydrogen_charging_efficiency']
    model.hydrogen_discharging_efficiency = hydrogen_parameters['hydrogen_discharging_efficiency']
    model.initial_stored_hydrogen = hydrogen_parameters['initial_stored_hydrogen']
    model.pci_h2 = hydrogen_parameters['pci_h2']
    model.hydrogen_installation_space = hydrogen_parameters['hydrogen_installation_space']
    model.electrolizer_installation_space = hydrogen_parameters['electrolizer_installation_space']
    model.fuel_cell_installation_space = hydrogen_parameters['fuel_cell_installation_space']
    model.total_hydrogen_space = hydrogen_parameters['total_hydrogen_space']
    # Variables
    model.temp_hydrogen_charging = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.temp_hydrogen_discharging = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.hydrogen_size = pyo.Var(within=pyo.NonNegativeReals)
    model.electrolizer_size = pyo.Var(within=pyo.NonNegativeReals)
    model.fuel_cell_size = pyo.Var(within=pyo.NonNegativeReals)
    model.hydrogen_charging = [model.temp_hydrogen_charging[t] for t in model.timesteps_range]
    model.hydrogen_discharging = [model.temp_hydrogen_discharging[t] for t in model.timesteps_range]
    # Constraints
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
    # Addition to objective and consumption rule
    model.other_consumption_expr = [
        model.other_consumption_expr[t] + model.hydrogen_charging[t] - model.hydrogen_discharging[t]
        for t in model.timesteps_range]
    # not sure about the hydrogen tank maintenance costs
    obj_expr = model.hydrogen_tank_installation_cost * model.hydrogen_size * model.pci_h2 + \
               model.fuel_cell_installation_cost * model.fuel_cell_size + \
               model.electrolizer_installation_cost * model.electrolizer_size + \
               model.hydrogen_tank_maintenance_cost * sum(model.hydrogen_charging) + \
               model.fuel_cell_maintenance_cost * sum(model.hydrogen_discharging) + \
               model.electrolizer_maintenance_cost * sum(model.hydrogen_charging)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_existing_interconnection(model, existing_interconnection_parameters):
    """
    Add parameters, variables and constraints to the model. Update consumption constraints and objective function.
    """
    # Parameter
    model.existing_interconnection_cable_size = existing_interconnection_parameters['cable_size']
    model.existing_interconnection_net_cost = existing_interconnection_parameters['net_cost']
    model.existing_interconnection_operational_penalization_cost = existing_interconnection_parameters[
        'operational_penalization_cost']
    # Variable
    model.existing_interconnection_temp_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.existing_interconnection_net = [model.existing_interconnection_temp_net[t] for t in model.timesteps_range]
    model.temp_existing_interconnection_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.existing_interconnection_boolean = pyo.Var(model.timesteps_range, within=pyo.Boolean)
    model.existing_interconnection_auxiliary = [model.temp_existing_interconnection_auxiliary[t] for t in
                                                model.timesteps_range]
    # Constraint
    model.existing_interconnection_constraint = pyo.Constraint(model.timesteps_range,
                                                               rule=existing_interconnection_rule)
    model.existing_interconnection_buy_more_than_you_sell = pyo.Constraint(
        expr=sum(model.existing_interconnection_net) >= 0.0)

    model.existing_interconnection_auxiliary_1_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=existing_interconnection_auxiliary_1_rule)
    model.existing_interconnection_auxiliary_2_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=existing_interconnection_auxiliary_2_rule)
    model.existing_interconnection_auxiliary_3_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=existing_interconnection_auxiliary_3_rule)
    model.existing_interconnection_auxiliary_4_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=existing_interconnection_auxiliary_4_rule)
    model.existing_interconnection_auxiliary_5_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=existing_interconnection_auxiliary_5_rule)
    model.existing_interconnection_auxiliary_6_constraint = pyo.Constraint(model.timesteps_range,
                                                                           rule=existing_interconnection_auxiliary_6_rule)
    # Addition to objective and consumption rule
    model.other_consumption_expr = [model.other_consumption_expr[t] - model.existing_interconnection_net[t]
                                    for t in model.timesteps_range]
    obj_expr = model.existing_interconnection_net_cost * sum(
        model.existing_interconnection_net) + model.existing_interconnection_operational_penalization_cost * (
                       2 * sum(model.existing_interconnection_auxiliary) + sum(model.existing_interconnection_net))
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_new_interconnection(model, new_interconnection_parameters):
    """
    Add parameters, variables and constraints to the model. Update consumption constraints and objective function.
    """
    # Parameter
    model.new_interconnection_cable_size = new_interconnection_parameters['cable_size']
    model.new_interconnection_net_cost = new_interconnection_parameters['net_cost']
    model.new_interconnection_installation_cost = new_interconnection_parameters['installation_cost']
    model.new_interconnection_operational_penalization_cost = new_interconnection_parameters[
        'operational_penalization_cost']
    # Variable
    model.new_interconnection_installed = pyo.Var(within=pyo.Boolean)
    model.new_interconnection_temp_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.new_interconnection_net = [model.new_interconnection_temp_net[t] for t in model.timesteps_range]
    model.temp_new_interconnection_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.new_interconnection_boolean = pyo.Var(model.timesteps_range, within=pyo.Boolean)
    model.new_interconnection_auxiliary = [model.temp_new_interconnection_auxiliary[t] for t in model.timesteps_range]
    # Constraint
    model.new_interconnection_constraint_max = pyo.Constraint(model.timesteps_range, rule=new_interconnection_max_rule)
    model.new_interconnection_constraint_min = pyo.Constraint(model.timesteps_range, rule=new_interconnection_min_rule)
    model.new_interconnection_buy_more_than_you_sell = pyo.Constraint(expr=sum(model.new_interconnection_net) >= 0.0)

    model.new_interconnection_auxiliary_1_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=new_interconnection_auxiliary_1_rule)
    model.new_interconnection_auxiliary_2_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=new_interconnection_auxiliary_2_rule)
    model.new_interconnection_auxiliary_3_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=new_interconnection_auxiliary_3_rule)
    model.new_interconnection_auxiliary_4_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=new_interconnection_auxiliary_4_rule)
    model.new_interconnection_auxiliary_5_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=new_interconnection_auxiliary_5_rule)
    model.new_interconnection_auxiliary_6_constraint = pyo.Constraint(model.timesteps_range,
                                                                      rule=new_interconnection_auxiliary_6_rule)
    # Addition to objective and consumption rule
    model.other_consumption_expr = [model.other_consumption_expr[t] - model.new_interconnection_net[t]
                                    for t in model.timesteps_range]
    obj_expr = model.new_interconnection_net_cost * sum(model.new_interconnection_net) + \
               model.new_interconnection_installation_cost * model.new_interconnection_installed + \
               model.new_interconnection_operational_penalization_cost * (
                       2 * sum(model.new_interconnection_auxiliary) + sum(model.new_interconnection_net))
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_ev(model, ev_parameters):
    """
    Add parameters, variables and constraints to the model. Update consumption constraints and objective function.
    """
    # Parameter
    model.ev_number_of_vehicles = [
        model.ev_inhabitants_vehicles[t] + model.ev_tourists_vehicles[t] + model.ev_urban_services_vehicles[t] for t in
        model.timesteps_range]
    model.ev_population_density_limit = ev_parameters['population_density_limit']
    model.inhabitant_vehicle_charging_percentage = max(0.0, math.atan(
        (model.population_density - model.ev_population_density_limit) / model.population_density))
    model.ev_battery_capacity = ev_parameters['battery_capacity']
    model.ev_driving_discharge_power = ev_parameters['driving_discharge_power']
    model.ev_slow_charge_max_power = ev_parameters['slow_charge_max_power']
    model.ev_fast_charge_max_power = ev_parameters['fast_charge_max_power']
    model.ev_already_installed_slow_charge_power = ev_parameters['already_installed_slow_charge_power']
    model.ev_already_installed_fast_charge_power = ev_parameters['already_installed_fast_charge_power']

    model.ev_slow_charge_installation_cost = ev_parameters['slow_charge_installation_cost']
    model.ev_slow_charge_maintenance_cost = ev_parameters['slow_charge_maintenance_cost']
    model.ev_fast_charge_installation_cost = ev_parameters['fast_charge_installation_cost']
    model.ev_fast_charge_maintenance_cost = ev_parameters['fast_charge_maintenance_cost']

    model.ev_slow_charge_station_installation_space = ev_parameters['slow_charge_station_installation_space']
    model.ev_fast_charge_station_installation_space = ev_parameters['fast_charge_station_installation_space']
    model.ev_total_charging_station_space = ev_parameters['total_charging_station_space']

    # Variable
    # model.ev_max_charge_power = pyo.Var(within=pyo.NonNegativeReals)
    model.ev_total_slow_charge_stations = pyo.Var(within=pyo.NonNegativeIntegers)
    model.ev_active_slow_charge_stations_temp = pyo.Var(model.timesteps_range, within=pyo.NonNegativeIntegers)
    model.ev_active_slow_charge_stations = [model.ev_active_slow_charge_stations_temp[t] for t in model.timesteps_range]
    model.ev_total_fast_charge_stations = pyo.Var(within=pyo.NonNegativeIntegers)
    model.ev_active_fast_charge_stations_temp = pyo.Var(model.timesteps_range, within=pyo.NonNegativeIntegers)
    model.ev_active_fast_charge_stations = [model.ev_active_fast_charge_stations_temp[t] for t in model.timesteps_range]

    # Constraint
    # model.ev_state_of_charge_upperbound_constraint = pyo.Constraint(model.timesteps_range, rule=ev_state_of_charge_upperbound_rule)
    # model.ev_state_of_charge_lowerbound_constraint = pyo.Constraint(model.timesteps_range, rule=ev_state_of_charge_lowerbound_rule)
    model.ev_charging_stations_constraint = pyo.Constraint(model.timesteps_range, rule=ev_charging_stations_rule)
    model.ev_slow_charge_stations_constraint = pyo.Constraint(model.timesteps_range, rule=ev_slow_charge_stations_rule)
    model.ev_fast_charge_stations_constraint = pyo.Constraint(model.timesteps_range, rule=ev_fast_charge_stations_rule)
    model.ev_space_constraint = pyo.Constraint(
        expr=model.ev_total_slow_charge_stations * model.ev_slow_charge_station_installation_space +
             model.ev_total_fast_charge_stations * model.ev_fast_charge_station_installation_space <=
             model.ev_total_charging_station_space)
    model.ev_slow_charge_existing_installation_constraint = pyo.Constraint(
        expr=model.ev_already_installed_slow_charge_power <= model.ev_total_slow_charge_stations)
    model.ev_fast_charge_existing_installation_constraint = pyo.Constraint(
        expr=model.ev_already_installed_fast_charge_power <= model.ev_total_fast_charge_stations)
    # Addition to objective and consumption rule
    model.other_consumption_expr = [
        model.other_consumption_expr[t] + model.ev_slow_charge_max_power * model.ev_active_slow_charge_stations[
            t] + model.ev_fast_charge_max_power * model.ev_active_fast_charge_stations[t] + (
                1.0 - model.inhabitant_vehicle_charging_percentage) * model.inhabitant_vehicle_charging_percentage * \
        model.ev_inhabitants_vehicles[t] * model.ev_slow_charge_max_power
        for t in model.timesteps_range]
    obj_expr = model.ev_slow_charge_installation_cost * (
            model.ev_total_slow_charge_stations - model.ev_already_installed_slow_charge_power) + \
               model.ev_fast_charge_installation_cost * (
                       model.ev_total_fast_charge_stations - model.ev_already_installed_fast_charge_power) + \
               model.ev_slow_charge_maintenance_cost * model.ev_slow_charge_max_power * sum(
        model.ev_active_slow_charge_stations) + \
               model.ev_fast_charge_maintenance_cost * model.ev_fast_charge_max_power * sum(
        model.ev_active_fast_charge_stations)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


module_dict = {
    'existing_interconnection': add_existing_interconnection,
    'new_interconnection': add_new_interconnection,
    'hydrogen': add_hydrogen,
    'battery': add_battery,
    'simplified_prosumer': add_simplified_prosumer,
    'prosumer': add_prosumer,
    'solar_park': add_solar_park,
    'onshore': add_onshore,
    'offshore_floating': add_offshore_floating,
    'offshore_foundation': add_offshore_foundation,
    'ev': add_ev
}
