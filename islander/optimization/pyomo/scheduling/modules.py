from islander.model.wind import get_wind_generation_parameter
from islander.optimization.pyomo.scheduling.constraint import *
from islander.optimization.pyomo.load import cluster_hours_array
import numpy as np
import pyomo.environ as pyo


def add_offshore_floating(model, offshore_floating_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters

    model.installed_offshore_floating_power = offshore_floating_parameters['installed_power']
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
    # Addition to objective and consumption rule
    model.consumption_expr = [
        model.consumption_expr[t] - model.windmill_offshore_floating_power[
            t] * model.installed_offshore_floating_power
        for t in model.timesteps_range]
    return model


def add_offshore_foundation(model, offshore_foundation_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.installed_offshore_foundation_power = offshore_foundation_parameters['installed_power']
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
    # Addition to objective and consumption rule
    model.consumption_expr = [
        model.consumption_expr[t] - model.windmill_offshore_foundation_power[
            t] * model.installed_offshore_foundation_power
        for t in model.timesteps_range]
    return model


def add_onshore(model, onshore_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.installed_onshore_power = onshore_parameters['installed_power']
    model.onshore_coefficient = np.array([get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                                                        minimum_wind=onshore_parameters['minimum_wind'],
                                                                        optimal_wind=onshore_parameters['optimal_wind'],
                                                                        maximum_wind=onshore_parameters['maximum_wind'])
                                          for i in range(model.timesteps_number * model.hours_per_timestep)])
    windmill_onshore_power = model.onshore_coefficient * model.wind_speed
    model.windmill_onshore_power = cluster_hours_array(windmill_onshore_power, model.hours_per_timestep)
    assert len(model.windmill_onshore_power) == model.timesteps_number

    # Addition to objective and consumption rule
    model.consumption_expr = [
        model.consumption_expr[t] - model.windmill_onshore_power[
            t] * model.installed_onshore_power for t in model.timesteps_range]
    return model


def add_solar_park(model, solar_park_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.solar_park_installed_power = solar_park_parameters['installed_power']
    model.solar_panel_peak_power = solar_park_parameters['panel_peak_power']
    model.solar_guaranteed_minimum_performance = solar_park_parameters['guaranteed_minimum_performance']
    model.solar_park_lifespan_years = solar_park_parameters['lifespan_years']
    model.solar_park_stc_irradiance = solar_park_parameters['stc_irradiance']
    model.solar_park_stc_temperature = solar_park_parameters['stc_temperature']
    model.solar_park_temperature_coefficient_gamma = solar_park_parameters['temperature_coefficient_gamma']
    if model.solar_park_temperature_coefficient_gamma > 0.0:
        raise ValueError("Solar park's temperature coefficient gamma cannot be a positive number")

    pv_park_generation_coefficient = np.array([(model.irradiance[t] / model.solar_park_stc_irradiance) * (
            (model.solar_guaranteed_minimum_performance) ** (
            (t * model.hours_per_timestep) / (24 * 365 * model.solar_park_lifespan_years))) * (
                                                       1 + model.solar_park_temperature_coefficient_gamma * (
                                                       model.temperature[t] - model.solar_park_stc_temperature))
                                               for t in range(model.timesteps_number * model.hours_per_timestep)])

    model.pv_park_generation_coefficient = cluster_hours_array(array=pv_park_generation_coefficient,
                                                               hours_per_timestep=model.hours_per_timestep)
    # Addition to consumption rules
    model.consumption_expr = [
        model.consumption_expr[t] - model.pv_park_generation_coefficient[t] * model.solar_park_installed_power
        for t in model.timesteps_range]
    return model


def add_non_boolean_prosumer(model, prosumer_parameters):
    """
    Add parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.prosumer_panel_peak_power = prosumer_parameters['panel_peak_power']
    model.prosumer_guaranteed_minimum_performance = prosumer_parameters[
        'guaranteed_minimum_performance']
    model.prosumer_lifespan_years = prosumer_parameters['lifespan_years']
    model.prosumer_stc_irradiance = prosumer_parameters['stc_irradiance']
    model.prosumer_stc_temperature = prosumer_parameters['stc_temperature']
    model.prosumer_temperature_coefficient_gamma = prosumer_parameters['temperature_coefficient_gamma']
    if model.prosumer_temperature_coefficient_gamma > 0.0:
        raise ValueError("Prosumers' temperature coefficient gamma cannot be a positive number")
    model.prosumer_installed_power = prosumer_parameters['installed_power']
    model.prosumer_installed_batteries = prosumer_parameters['installed_batteries']
    model.prosumer_initial_stored_energy = prosumer_parameters['initial_stored_energy']
    model.battery_prosumer_efficiency = prosumer_parameters['battery_prosumer_efficiency']
    model.battery_prosumer_min_power = prosumer_parameters['battery_prosumer_min_power']
    model.battery_prosumer_max_power = prosumer_parameters['battery_prosumer_max_power']
    model.battery_prosumer_max_battery_size = prosumer_parameters[
        'battery_prosumer_max_battery_size']

    model.prosumer_generation_coefficient = \
        np.array([(model.irradiance[t] / model.prosumer_stc_irradiance) * (
                model.prosumer_guaranteed_minimum_performance ** (
                (t * model.hours_per_timestep) / (24 * 365 * model.prosumer_lifespan_years))) * (
                          1 + model.prosumer_temperature_coefficient_gamma * (
                          model.temperature[t] - model.prosumer_stc_temperature)) for t in
                  range(model.timesteps_number * model.hours_per_timestep)])

    model.prosumer_generation_coefficient = cluster_hours_array(
        array=model.prosumer_generation_coefficient,
        hours_per_timestep=model.hours_per_timestep)

    # Variables
    model.temp_prosumer_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.prosumer_net = [model.temp_prosumer_net[t] for t in model.timesteps_range]

    # Constraints

    model.positive_prosumer_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                rule=positive_prosumer_storage_rule)
    model.max_prosumer_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                           rule=max_prosumer_storage_rule)
    model.prosumer_power_constraint = pyo.Constraint(model.timesteps_range,
                                                     rule=prosumer_max_power_rule)
    model.prosumer_energy_flow_constraint = pyo.Constraint(model.timesteps_range,
                                                           rule=prosumer_energy_flow_rule)

    # Addition to objective and consumption rules
    model.consumption_expr = [
        model.consumption_expr[t] - model.prosumer_generation_coefficient[
            t] * model.prosumer_installed_power - model.prosumer_net[t]
        for t in model.timesteps_range]
    return model


def add_prosumer(model, simplified_prosumer_parameters):
    """
    Add parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.simplified_prosumer_panel_peak_power = simplified_prosumer_parameters['panel_peak_power']
    model.simplified_prosumer_guaranteed_minimum_performance = simplified_prosumer_parameters[
        'guaranteed_minimum_performance']
    model.simplified_prosumer_lifespan_years = simplified_prosumer_parameters['lifespan_years']
    model.simplified_prosumer_stc_irradiance = simplified_prosumer_parameters['stc_irradiance']
    model.simplified_prosumer_stc_temperature = simplified_prosumer_parameters['stc_temperature']
    model.simplified_prosumer_temperature_coefficient_gamma = simplified_prosumer_parameters['temperature_coefficient_gamma']
    model.simplified_prosumer_installed_power = simplified_prosumer_parameters['installed_power']
    model.simplified_prosumer_installed_batteries = simplified_prosumer_parameters['installed_batteries']
    model.simplified_prosumer_initial_stored_energy = simplified_prosumer_parameters['initial_stored_energy']
    model.battery_simplified_prosumer_charging_efficiency = simplified_prosumer_parameters['charging_efficiency']
    model.battery_simplified_prosumer_discharging_efficiency = simplified_prosumer_parameters['discharging_efficiency']
    model.battery_simplified_prosumer_min_power = simplified_prosumer_parameters['battery_prosumer_min_power']
    model.battery_simplified_prosumer_max_power = simplified_prosumer_parameters['battery_prosumer_max_power']
    model.simplified_prosumer_operation_cost = simplified_prosumer_parameters['operation_cost']

    model.simplified_prosumer_generation_coefficient = \
        np.array([(model.irradiance[t] / model.simplified_prosumer_stc_irradiance) * (
                model.simplified_prosumer_guaranteed_minimum_performance ** (
                (t * model.hours_per_timestep) / (24 * 365 * model.simplified_prosumer_lifespan_years))) * (
                          1 + model.simplified_prosumer_temperature_coefficient_gamma * (
                          model.temperature[t] - model.simplified_prosumer_stc_temperature)) for t
                  in range(model.timesteps_number * model.hours_per_timestep)])

    model.simplified_prosumer_generation_coefficient = cluster_hours_array(
        array=model.simplified_prosumer_generation_coefficient,
        hours_per_timestep=model.hours_per_timestep)

    # Variables
    model.temp_simplified_prosumer_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.temp_simplified_prosumer_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.simplified_prosumer_boolean = pyo.Var(model.timesteps_range, within=pyo.Boolean)
    model.simplified_prosumer_net = [model.temp_simplified_prosumer_net[t] for t in model.timesteps_range]
    model.simplified_prosumer_auxiliary = [model.temp_simplified_prosumer_auxiliary[t] for t in model.timesteps_range]

    # Constraints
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

    # Addition to objective and consumption rules
    model.consumption_expr = [
        model.consumption_expr[t] - model.simplified_prosumer_generation_coefficient[
            t] * model.simplified_prosumer_installed_power - model.simplified_prosumer_net[t]
        for t in model.timesteps_range]

    model.obj_expr = sum(model.simplified_prosumer_auxiliary) * model.simplified_prosumer_operation_cost
    model.obj_fun += model.obj_expr

    return model


def add_hydrogen(model, hydrogen_parameters):
    """
    Add parameters, variables and constraints to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.hydrogen_installed_capacity = hydrogen_parameters['installed_capacity']
    model.installed_electrolyser_power = hydrogen_parameters['installed_electrolyser_power']
    model.installed_fuel_cell_power = hydrogen_parameters['installed_fuel_cell_power']
    model.hydrogen_charging_efficiency = hydrogen_parameters['hydrogen_charging_efficiency']
    model.hydrogen_discharging_efficiency = hydrogen_parameters['hydrogen_discharging_efficiency']
    model.initial_stored_hydrogen = hydrogen_parameters['initial_stored_hydrogen']
    model.pci_h2 = hydrogen_parameters['pci_h2']
    model.hydrogen_operation_cost = hydrogen_parameters['operation_cost']

    # Variables
    model.temp_hydrogen_charging = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.temp_hydrogen_discharging = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.hydrogen_charging = [model.temp_hydrogen_charging[t] for t in model.timesteps_range]
    model.hydrogen_discharging = [model.temp_hydrogen_discharging[t] for t in model.timesteps_range]

    # Constraints
    model.positive_hydrogen_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                rule=positive_hydrogen_storage_rule)
    model.max_hydrogen_storage_constraint = pyo.Constraint(model.timesteps_range, rule=max_hydrogen_storage_rule)
    model.hydrogen_energy_flow_constraint = pyo.Constraint(model.timesteps_range, rule=hydrogen_energy_flow_rule)
    model.electrolizer_size_constraint = pyo.Constraint(model.timesteps_range, rule=electrolizer_size_rule)
    model.fuel_cell_size_constraint = pyo.Constraint(model.timesteps_range, rule=fuel_cell_size_rule)

    # Addition to objective and consumption rule
    model.consumption_expr = [
        model.consumption_expr[t] + model.hydrogen_charging[t] - model.hydrogen_discharging[t]
        for t in model.timesteps_range]

    model.obj_expr = sum(model.hydrogen_charging) * model.hydrogen_operation_cost
    model.obj_fun += model.obj_expr

    return model


def add_battery(model, battery_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.lithium_charging_efficiency = battery_parameters['charging_efficiency']
    model.lithium_discharging_efficiency = battery_parameters['discharging_efficiency']
    model.lithium_initial_stored_energy = battery_parameters['initial_stored_energy']
    model.lithium_initial_stored_energy = battery_parameters['initial_stored_energy']
    model.lithium_installed_capacity = battery_parameters['installed_capacity']
    model.lithium_max_power = battery_parameters['lithium_max_power']
    model.lithium_min_power = battery_parameters['lithium_min_power']
    model.lithium_operation_cost = battery_parameters['operation_cost']

    # Variables
    model.temp_lithium_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.temp_lithium_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.lithium_boolean = pyo.Var(model.timesteps_range, within=pyo.Boolean)
    model.lithium_net = [model.temp_lithium_net[t] for t in model.timesteps_range]
    model.lithium_auxiliary = [model.temp_lithium_auxiliary[t] for t in model.timesteps_range]

    # Constraints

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

    # Addition to consumption rule
    model.consumption_expr = [model.consumption_expr[t] - model.lithium_net[t]
                              for t in model.timesteps_range]

    model.obj_expr = sum(model.lithium_auxiliary) * model.lithium_operation_cost
    model.obj_fun += model.obj_expr

    return model


module_dict = {
    'hydrogen': add_hydrogen,
    'battery': add_battery,
    'prosumer': add_prosumer,
    'solar_park': add_solar_park,
    'onshore': add_onshore,
    'offshore_floating': add_offshore_floating,
    'offshore_foundation': add_offshore_foundation
}
