from islander.models_used_72.code_folder.constraint import *
from islander.models_used_72.code_folder.load import cluster_hours_array
import numpy as np
import pyomo.environ as pyo



def add_solar_park(model, solar_park_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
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

    #  assert len(model.pv_park_generation_coefficient) == model.timesteps_number
    model.solar_park_installation_cost = solar_park_parameters['solar_park_installation_cost']
    model.solar_park_maintenance_cost = solar_park_parameters['solar_park_maintenance_cost']
    model.solar_park_installation_space = solar_park_parameters['solar_park_installation_space']
    model.total_solar_park_space = solar_park_parameters['total_solar_park_space']
    model.solar_park_initial_installed_power = solar_park_parameters['initial_installed_power']

    # Variables
    model.solar_park_installed_power = pyo.Var(within=pyo.NonNegativeReals)
    # Constraints
    upper_bound_park = int(model.total_solar_park_space / model.solar_park_installation_space)
    model.solar_park_constraint = pyo.Constraint(
        expr=pyo.inequality(model.solar_park_initial_installed_power,
                            model.solar_park_installed_power,
                            upper_bound_park))
    # Addition to objective and consumption rules
    model.consumption_expr = [
        model.consumption_expr[t] - model.pv_park_generation_coefficient[t] * model.solar_park_installed_power
        for t in model.timesteps_range]
    # installation + O&M
    obj_expr = model.solar_park_installation_cost * (
            model.solar_park_installed_power - model.solar_park_initial_installed_power) + \
               model.solar_park_maintenance_cost * model.solar_park_installed_power * sum(
        model.pv_park_generation_coefficient)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model




def add_battery(model, battery_parameters):
    """
    Add variables, constraints and parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.battery_installation_cost = battery_parameters['battery_installation_cost']
    model.battery_maintenance_cost = battery_parameters['battery_maintenance_cost']
    model.lithium_efficiency = battery_parameters['lithium_efficiency']
    model.lithium_initial_stored_energy = battery_parameters['initial_stored_energy']
    model.lithium_self_consumption_coeff = battery_parameters['lithium_self_consumption_coeff']

    model.lithium_max_power = battery_parameters['lithium_max_power']
    model.lithium_min_power = battery_parameters['lithium_min_power']

    model.battery_installation_space = battery_parameters['battery_installation_space']
    model.total_battery_space = battery_parameters['total_battery_space']
    # Variables
    model.battery_size = pyo.Var(within=pyo.NonNegativeReals)
    model.temp_lithium_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.lithium_net = [model.temp_lithium_net[t] for t in model.timesteps_range]
    model.temp_lithium_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.lithium_auxiliary = [model.temp_lithium_auxiliary[t] for t in model.timesteps_range]

    # Constraints
    upper_bound_battery = model.total_battery_space / model.battery_installation_space
    model.battery_upperbound_constraint = pyo.Constraint(
        expr=pyo.inequality(model.lithium_initial_stored_energy, model.battery_size, upper_bound_battery))
    model.positive_lithium_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                               rule=positive_lithium_storage_rule)
    model.max_lithium_storage_constraint = pyo.Constraint(model.timesteps_range, rule=max_lithium_storage_rule)
    model.lithium_power_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_max_power_rule)
    model.lithium_energy_flow_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_energy_flow_rule)
    model.lithium_energy_flow_auxiliary_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_energy_flow_auxiliary_rule)

    model.consumption_expr = [model.consumption_expr[t] - model.lithium_net[t]
                              for t in model.timesteps_range]
    # The 2 is because we suppose the total amount of charge and discharge will be the same
    obj_expr = model.battery_installation_cost * model.battery_size + \
               model.battery_maintenance_cost * 2 * sum(model.lithium_auxiliary)

    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model




def add_existing_interconnection(model, existing_interconnection_parameters):
    """
    Add parameters, variables and constraints to the model. Update consumption constraint and objective function.
    """
    # Parameter
    model.existing_interconnection_cable_size = existing_interconnection_parameters['cable_size']
    model.existing_interconnection_net_cost = existing_interconnection_parameters['net_cost']
    model.existing_interconnection_net_profit = existing_interconnection_parameters['net_profit']
    # Variable
    model.existing_interconnection_temp_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.existing_interconnection_net = [model.existing_interconnection_temp_net[t] for t in model.timesteps_range]

    model.temp_existing_interconnection_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.existing_interconnection_auxiliary = [model.temp_existing_interconnection_auxiliary[t] for t in
                                                model.timesteps_range]

    model.temp_existing_interconnection_auxiliary_sell = pyo.Var(model.timesteps_range, within=pyo.NonPositiveReals)
    model.existing_interconnection_auxiliary_sell = [model.temp_existing_interconnection_auxiliary_sell[t] for t in
                                                model.timesteps_range]

    # Constraint
    model.existing_interconnection_constraint = pyo.Constraint(model.timesteps_range,
                                                               rule=existing_interconnection_rule)
    # model.existing_interconnection_buy_more_than_you_sell = pyo.Constraint(
    #     expr=sum(model.existing_interconnection_net) >= 0.0)

    model.existing_interconnection_auxiliary_constraint = pyo.Constraint(model.timesteps_range,
                                                                         rule=existing_interconnection_auxiliary_rule)
    model.existing_interconnection_auxiliary_constraint_sell = pyo.Constraint(model.timesteps_range,
                                                                         rule=existing_interconnection_auxiliary_2_rule)

    # model.existing_interconnection_auxiliary_1_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                        rule=existing_interconnection_auxiliary_1_rule)
    # model.existing_interconnection_auxiliary_2_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                        rule=existing_interconnection_auxiliary_2_rule)
    # model.existing_interconnection_auxiliary_3_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                        rule=existing_interconnection_auxiliary_3_rule)
    # model.existing_interconnection_auxiliary_4_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                        rule=existing_interconnection_auxiliary_4_rule)
    # model.existing_interconnection_auxiliary_5_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                        rule=existing_interconnection_auxiliary_5_rule)
    # model.existing_interconnection_auxiliary_6_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                        rule=existing_interconnection_auxiliary_6_rule)
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] - model.existing_interconnection_net[t]
                              for t in model.timesteps_range]
    obj_expr = model.existing_interconnection_net_cost * \
               sum(model.existing_interconnection_auxiliary) - \
               model.existing_interconnection_net_profit \
               * sum(model.existing_interconnection_auxiliary_sell)

    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model







module_dict = {
    'existing_interconnection': add_existing_interconnection,
    'battery': add_battery,
    'solar_park': add_solar_park,

}
