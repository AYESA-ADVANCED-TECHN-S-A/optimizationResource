from islander.model.wind import get_wind_generation_parameter
from islander.optimization.pyomo.sizing.constraint import *
from islander.optimization.pyomo.load import cluster_hours_array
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
    model.initial_installed_offshore_floating_power = offshore_floating_parameters['initial_installed_power']
    model.offshore_floating_coefficient = np.array([get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                                                                  minimum_wind=
                                                                                  offshore_floating_parameters[
                                                                                      'minimum_wind'], optimal_wind=
                                                                                  offshore_floating_parameters[
                                                                                      'optimal_wind'], maximum_wind=
                                                                                  offshore_floating_parameters[
                                                                                      'maximum_wind']) for i in
        range(model.timesteps_number * model.hours_per_timestep)])
    windmill_offshore_floating_power = model.offshore_floating_coefficient * model.wind_speed
    model.windmill_offshore_floating_power = cluster_hours_array(windmill_offshore_floating_power,
                                                                 model.hours_per_timestep)
    assert len(model.windmill_offshore_floating_power) == model.timesteps_number
    # Variables
    model.offshore_floating_installed_power = pyo.Var(within=pyo.NonNegativeReals)
    # Constraints
    # Constraint in power
    model.offshore_floating_constraint = pyo.Constraint(
        expr=model.initial_installed_offshore_floating_power <= model.offshore_floating_installed_power)
    # Constraint in turbines
    model.offshore_floating_space_constraint = pyo.Constraint(expr=model.offshore_floating_installation_space * ((
                                                                                                                         model.offshore_floating_installed_power - model.initial_installed_offshore_floating_power) / model.single_offshore_floating_turbine_power) <= model.total_offshore_floating_space)
    # Addition to objective and consumption rule
    model.consumption_expr = [
        model.consumption_expr[t] - model.windmill_offshore_floating_power[t] * model.offshore_floating_installed_power
        for t in model.timesteps_range]
    # installation + O&M
    obj_expr = model.offshore_floating_installation_cost * (
            model.offshore_floating_installed_power - model.initial_installed_offshore_floating_power) + model.offshore_floating_maintenance_cost * model.offshore_floating_installed_power * sum(
        model.windmill_offshore_floating_power)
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
    model.initial_installed_offshore_foundation_power = offshore_foundation_parameters['initial_installed_power']
    model.offshore_foundation_coefficient = np.array([get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                                                                    minimum_wind=
                                                                                    offshore_foundation_parameters[
                                                                                        'minimum_wind'], optimal_wind=
                                                                                    offshore_foundation_parameters[
                                                                                        'optimal_wind'], maximum_wind=
                                                                                    offshore_foundation_parameters[
                                                                                        'maximum_wind']) for i in
        range(model.timesteps_number * model.hours_per_timestep)])
    windmill_offshore_foundation_power = model.offshore_foundation_coefficient * model.wind_speed
    model.windmill_offshore_foundation_power = cluster_hours_array(windmill_offshore_foundation_power,
                                                                   model.hours_per_timestep)
    assert len(model.windmill_offshore_foundation_power) == model.timesteps_number
    # Variables
    model.offshore_foundation_installed_power = pyo.Var(within=pyo.NonNegativeReals)
    # Constraints
    # Constraint in power
    model.offshore_foundation_constraint = pyo.Constraint(
        expr=model.initial_installed_offshore_foundation_power <= model.offshore_foundation_installed_power)
    # Constraint in turbines
    model.offshore_foundation_space_constraint = pyo.Constraint(expr=model.offshore_foundation_installation_space * ((
                                                                                                                             model.offshore_foundation_installed_power - model.initial_installed_offshore_foundation_power) / model.single_offshore_foundation_turbine_power) <= model.total_offshore_foundation_space)
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] - model.windmill_offshore_foundation_power[
        t] * model.offshore_foundation_installed_power for t in model.timesteps_range]
    # installation + O&M
    obj_expr = model.offshore_foundation_installation_cost * (
            model.offshore_foundation_installed_power - model.initial_installed_offshore_foundation_power) + model.offshore_foundation_maintenance_cost * model.offshore_foundation_installed_power * sum(
        model.windmill_offshore_foundation_power)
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
    model.initial_installed_onshore_power = onshore_parameters['initial_installed_power']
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
        expr=model.initial_installed_onshore_power <= model.onshore_installed_power)
    # Constraint in turbines
    model.onshore_space_constraint = pyo.Constraint(expr=model.onshore_installation_space * ((
                                                                                                     model.onshore_installed_power - model.initial_installed_onshore_power) / model.single_onshore_turbine_power) <= model.total_onshore_space)
    # # Constraint in space
    # Addition to objective and consumption rule
    model.consumption_expr = [
        model.consumption_expr[t] - model.windmill_onshore_power[t] * model.onshore_installed_power for t in
        model.timesteps_range]
    # installation + O&M
    obj_expr = model.onshore_installation_cost * (
            model.onshore_installed_power - model.initial_installed_onshore_power) + model.onshore_maintenance_cost * model.onshore_installed_power * sum(
        model.windmill_onshore_power)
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
    model.solar_park_stc_temperature = solar_park_parameters['stc_temperature']
    model.solar_park_temperature_coefficient_gamma = solar_park_parameters['temperature_coefficient_gamma']
    if model.solar_park_temperature_coefficient_gamma > 0.0:
        raise ValueError("Solar park's temperature coefficient gamma cannot be a positive number")

    pv_park_generation_coefficient = np.array(
        [(model.irradiance[t] / model.solar_park_stc_irradiance) * ((model.solar_guaranteed_minimum_performance)) for t
         in range(model.timesteps_number * model.hours_per_timestep)])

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
        expr=pyo.inequality(model.solar_park_initial_installed_power, model.solar_park_installed_power,
                            upper_bound_park))
    # Addition to objective and consumption rules
    model.consumption_expr = [
        model.consumption_expr[t] - model.pv_park_generation_coefficient[t] * model.solar_park_installed_power for t in
        model.timesteps_range]
    # installation + O&M
    obj_expr = model.solar_park_installation_cost * (
            model.solar_park_installed_power - model.solar_park_initial_installed_power) + model.solar_park_maintenance_cost * model.solar_park_installed_power * sum(
        model.pv_park_generation_coefficient)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_prosumer(model, prosumer_parameters):
    """
    Add parameters to the model. Update consumption constraints and objective function.
    """
    # Parameters
    model.prosumer_panel_peak_power = prosumer_parameters['panel_peak_power']
    model.prosumer_guaranteed_minimum_performance = prosumer_parameters['guaranteed_minimum_performance']
    model.prosumer_lifespan_years = prosumer_parameters['lifespan_years']
    model.prosumer_stc_irradiance = prosumer_parameters['stc_irradiance']
    model.prosumer_stc_temperature = prosumer_parameters['stc_temperature']
    model.prosumer_temperature_coefficient_gamma = prosumer_parameters['temperature_coefficient_gamma']
    if model.prosumer_temperature_coefficient_gamma > 0.0:
        raise ValueError("Prosumers' temperature coefficient gamma cannot be a positive number")
    model.prosumer_initial_installed_power = prosumer_parameters['initial_installed_power']
    model.prosumer_initial_installed_batteries = prosumer_parameters['initial_installed_batteries']
    model.prosumer_initial_stored_energy = prosumer_parameters['initial_stored_energy']
    model.battery_prosumer_efficiency = prosumer_parameters['battery_prosumer_efficiency']
    model.battery_prosumer_min_power = prosumer_parameters['battery_prosumer_min_power']
    model.battery_prosumer_max_power = prosumer_parameters['battery_prosumer_max_power']
    model.battery_prosumer_max_battery_size = prosumer_parameters['battery_prosumer_max_battery_size']
    model.prosumer_panel_installation_cost = prosumer_parameters['panel_installation_cost']
    model.prosumer_battery_installation_cost = prosumer_parameters['battery_installation_cost']
    model.prosumer_panel_maintenance_cost = prosumer_parameters['panel_maintenance_cost']
    model.prosumer_battery_maintenance_cost = prosumer_parameters['battery_maintenance_cost']
    model.prosumer_installation_space = prosumer_parameters['prosumer_installation_space']
    model.total_prosumer_space = prosumer_parameters['total_prosumer_space']

    # commented prosumer degradation and gamma applied to temperature  (20241003)
    model.prosumer_generation_coefficient = np.array([(model.irradiance[t] / model.prosumer_stc_irradiance) * (
        model.prosumer_guaranteed_minimum_performance

        # ** (
        # (t * model.hours_per_timestep) / (24 * 365 * model.prosumer_lifespan_years))

    ) * (1
         # + model.prosumer_temperature_coefficient_gamma * (
         #                                                     model.temperature[t] - model.prosumer_stc_temperature)
         )
                                                      for t in
                                                      range(model.timesteps_number * model.hours_per_timestep)])

    model.prosumer_generation_coefficient = cluster_hours_array(array=model.prosumer_generation_coefficient,
        hours_per_timestep=model.hours_per_timestep)

    # Variables
    model.prosumer_installed_power = pyo.Var(within=pyo.NonNegativeReals)
    model.prosumer_battery_size = pyo.Var(within=pyo.NonNegativeReals)
    model.temp_prosumer_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.prosumer_net = [model.temp_prosumer_net[t] for t in model.timesteps_range]

    # Constraints
    # Solar
    upper_bound_prosumer = int(model.total_prosumer_space / model.prosumer_installation_space)
    model.prosumer_solar_park_constraint = pyo.Constraint(
        expr=pyo.inequality(model.prosumer_initial_installed_power, model.prosumer_installed_power,
                            upper_bound_prosumer))
    # Battery
    model.positive_prosumer_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                rule=positive_prosumer_storage_rule)
    model.max_prosumer_storage_constraint = pyo.Constraint(model.timesteps_range, rule=max_prosumer_storage_rule)
    model.prosumer_power_constraint = pyo.Constraint(model.timesteps_range, rule=prosumer_max_power_rule)
    model.prosumer_energy_flow_constraint = pyo.Constraint(model.timesteps_range, rule=prosumer_energy_flow_rule)

    model.battery_prosumer_constraint = pyo.Constraint(
        expr=model.prosumer_battery_size <= model.battery_prosumer_max_battery_size * model.prosumer_installed_power / model.prosumer_panel_peak_power)
    # Addition to objective and consumption rules
    model.consumption_expr = [
        model.consumption_expr[t] - model.prosumer_generation_coefficient[t] * model.prosumer_installed_power -
        (model.prosumer_net[t] / model.hours_per_timestep) for t in model.timesteps_range]

    # installation + O&M
    obj_expr = model.prosumer_panel_installation_cost * (
            model.prosumer_installed_power - model.prosumer_initial_installed_power) + model.prosumer_panel_maintenance_cost * model.prosumer_installed_power * sum(
        model.prosumer_generation_coefficient) + model.prosumer_battery_installation_cost * model.prosumer_battery_size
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

    # Constraints
    upper_bound_battery = model.total_battery_space / model.battery_installation_space
    model.battery_upperbound_constraint = pyo.Constraint(
        expr=pyo.inequality(model.lithium_initial_stored_energy, model.battery_size, upper_bound_battery))
    model.positive_lithium_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                               rule=positive_lithium_storage_rule)
    model.max_lithium_storage_constraint = pyo.Constraint(model.timesteps_range, rule=max_lithium_storage_rule)
    model.lithium_power_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_max_power_rule)
    model.lithium_energy_flow_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_energy_flow_rule)

    model.consumption_expr = [model.consumption_expr[t] -
                              (model.lithium_net[t]/model.hours_per_timestep) for t in model.timesteps_range]
    # model.lithium_net is energy and the consumptión Power. (model.lithium_net[t]/model.hours_per_timestep) is power
    # The 2 is because we suppose the total amount of charge and discharge will be the same
    obj_expr = model.battery_installation_cost * model.battery_size  # + \
    # model.battery_maintenance_cost * 2 * sum(model.lithium_auxiliary)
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

    # initial_stored_hydrogen parameter is not being used in the optimization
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
        expr=model.hydrogen_installation_space * model.hydrogen_size * model.pci_h2 + model.electrolizer_installation_space * model.electrolizer_size + model.fuel_cell_installation_space * model.fuel_cell_size <= model.total_hydrogen_space)
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] + ((model.hydrogen_charging[t] - model.hydrogen_discharging[t])/model.hours_per_timestep) for
        t in model.timesteps_range]
    # not sure about the hydrogen tank maintenance costs
    obj_expr = model.hydrogen_tank_installation_cost * model.hydrogen_size * model.pci_h2 + model.fuel_cell_installation_cost * model.fuel_cell_size + model.electrolizer_installation_cost * model.electrolizer_size + model.hydrogen_tank_maintenance_cost * sum(
        model.hydrogen_charging) + model.fuel_cell_maintenance_cost * sum(
        model.hydrogen_discharging) + model.electrolizer_maintenance_cost * sum(model.hydrogen_charging)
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
    # Variable
    model.existing_interconnection_temp_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.existing_interconnection_net = [model.existing_interconnection_temp_net[t] for t in model.timesteps_range]
    model.temp_existing_interconnection_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.existing_interconnection_auxiliary = [model.temp_existing_interconnection_auxiliary[t] for t in
                                                model.timesteps_range]
    # Constraint
    model.existing_interconnection_constraint = pyo.Constraint(model.timesteps_range,
                                                               rule=existing_interconnection_rule)
    # model.existing_interconnection_buy_more_than_you_sell = pyo.Constraint(
    #     expr=sum(model.existing_interconnection_net) >= 0.0)

    model.existing_interconnection_auxiliary_constraint = pyo.Constraint(model.timesteps_range,
                                                                         rule=existing_interconnection_auxiliary_rule)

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
    model.consumption_expr = [model.consumption_expr[t] - model.existing_interconnection_net[t] for t in
                              model.timesteps_range]
    obj_expr = model.existing_interconnection_net_cost * sum(
        model.existing_interconnection_auxiliary) * model.hours_per_timestep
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
    # Variable
    model.new_interconnection_installed = pyo.Var(within=pyo.Boolean)
    model.new_interconnection_temp_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.new_interconnection_net = [model.new_interconnection_temp_net[t] for t in model.timesteps_range]
    model.temp_new_interconnection_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.new_interconnection_auxiliary = [model.temp_new_interconnection_auxiliary[t] for t in model.timesteps_range]
    # Constraint
    model.new_interconnection_constraint_max = pyo.Constraint(model.timesteps_range, rule=new_interconnection_max_rule)
    model.new_interconnection_constraint_min = pyo.Constraint(model.timesteps_range, rule=new_interconnection_min_rule)
    # model.new_interconnection_buy_more_than_you_sell = pyo.Constraint(expr=sum(model.new_interconnection_net) >= 0.0)

    model.new_interconnection_auxiliary_constraint = pyo.Constraint(model.timesteps_range,
                                                                    rule=new_interconnection_auxiliary_rule)

    # model.new_interconnection_auxiliary_1_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                   rule=new_interconnection_auxiliary_1_rule)
    # model.new_interconnection_auxiliary_2_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                   rule=new_interconnection_auxiliary_2_rule)
    # model.new_interconnection_auxiliary_3_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                   rule=new_interconnection_auxiliary_3_rule)
    # model.new_interconnection_auxiliary_4_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                   rule=new_interconnection_auxiliary_4_rule)
    # model.new_interconnection_auxiliary_5_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                   rule=new_interconnection_auxiliary_5_rule)
    # model.new_interconnection_auxiliary_6_constraint = pyo.Constraint(model.timesteps_range,
    #                                                                   rule=new_interconnection_auxiliary_6_rule)
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] - model.new_interconnection_net[t] for t in
                              model.timesteps_range]
    obj_expr = model.new_interconnection_net_cost * sum(
        model.new_interconnection_auxiliary) * model.hours_per_timestep + model.new_interconnection_installation_cost \
               * model.new_interconnection_installed
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


# def add_ev(model, ev_parameters):
#     """
#     Create new EV optimisation model. Update consumption of the main model and save results.
#     """
#     ev_model = pyo.ConcreteModel()
#     # Parameter
#     model.ev_number_of_vehicles = [
#         model.ev_inhabitants_vehicles[t] + model.ev_tourists_vehicles[t] + model.ev_urban_services_vehicles[t] for t in
#         model.timesteps_range]
#     model.ev_population_density_limit = ev_parameters['population_density_limit']
#     model.inhabitant_vehicle_charging_percentage = max(0.0, math.atan(
#         (model.population_density - model.ev_population_density_limit) / model.population_density))
#     model.ev_battery_capacity = ev_parameters['battery_capacity']
#     model.ev_slow_charge_max_power = ev_parameters['slow_charge_max_power']
#     model.ev_fast_charge_max_power = ev_parameters['fast_charge_max_power']
#     model.ev_already_installed_slow_charge_power = ev_parameters['already_installed_slow_charge_power']
#     model.ev_already_installed_fast_charge_power = ev_parameters['already_installed_fast_charge_power']
#
#     model.ev_slow_charge_installation_cost = ev_parameters['slow_charge_installation_cost']
#     model.ev_slow_charge_maintenance_cost = ev_parameters['slow_charge_maintenance_cost']
#     model.ev_fast_charge_installation_cost = ev_parameters['fast_charge_installation_cost']
#     model.ev_fast_charge_maintenance_cost = ev_parameters['fast_charge_maintenance_cost']
#
#     model.ev_slow_charge_station_installation_space = ev_parameters['slow_charge_station_installation_space']
#     model.ev_fast_charge_station_installation_space = ev_parameters['fast_charge_station_installation_space']
#     model.ev_total_charging_station_space = ev_parameters['total_charging_station_space']
#
#     # Variable
#     # model.ev_max_charge_power = pyo.Var(within=pyo.NonNegativeReals)
#     model.ev_total_slow_charge_stations = pyo.Var(within=pyo.NonNegativeIntegers)
#     model.ev_active_slow_charge_stations_temp = pyo.Var(model.timesteps_range, within=pyo.NonNegativeIntegers)
#     model.ev_active_slow_charge_stations = [model.ev_active_slow_charge_stations_temp[t] for t in model.timesteps_range]
#     model.ev_total_fast_charge_stations = pyo.Var(within=pyo.NonNegativeIntegers)
#     model.ev_active_fast_charge_stations_temp = pyo.Var(model.timesteps_range, within=pyo.NonNegativeIntegers)
#     model.ev_active_fast_charge_stations = [model.ev_active_fast_charge_stations_temp[t] for t in model.timesteps_range]
#
#     # Constraint
#     # model.ev_state_of_charge_upperbound_constraint = pyo.Constraint(model.timesteps_range, rule=ev_state_of_charge_upperbound_rule)
#     # model.ev_state_of_charge_lowerbound_constraint = pyo.Constraint(model.timesteps_range, rule=ev_state_of_charge_lowerbound_rule)
#     model.ev_charging_stations_constraint = pyo.Constraint(model.timesteps_range, rule=ev_charging_stations_rule)
#     model.ev_slow_charge_stations_constraint = pyo.Constraint(model.timesteps_range, rule=ev_slow_charge_stations_rule)
#     model.ev_fast_charge_stations_constraint = pyo.Constraint(model.timesteps_range, rule=ev_fast_charge_stations_rule)
#     model.ev_space_constraint = pyo.Constraint(
#         expr=model.ev_total_slow_charge_stations * model.ev_slow_charge_station_installation_space +
#              model.ev_total_fast_charge_stations * model.ev_fast_charge_station_installation_space <=
#              model.ev_total_charging_station_space)
#     model.ev_slow_charge_existing_installation_constraint = pyo.Constraint(
#         expr=model.ev_already_installed_slow_charge_power <= model.ev_total_slow_charge_stations)
#     model.ev_fast_charge_existing_installation_constraint = pyo.Constraint(
#         expr=model.ev_already_installed_fast_charge_power <= model.ev_total_fast_charge_stations)
#     # Addition to objective and consumption rule
#     model.consumption_expr = [
#         model.consumption_expr[t] + model.ev_slow_charge_max_power * model.ev_active_slow_charge_stations[
#             t] + model.ev_fast_charge_max_power * model.ev_active_fast_charge_stations[t] + (
#                 1.0 - model.inhabitant_vehicle_charging_percentage) * model.inhabitant_vehicle_charging_percentage * \
#         model.ev_inhabitants_vehicles[t] * model.ev_slow_charge_max_power
#         for t in model.timesteps_range]
#     obj_expr = model.ev_slow_charge_installation_cost * (
#             model.ev_total_slow_charge_stations - model.ev_already_installed_slow_charge_power) + \
#                model.ev_fast_charge_installation_cost * (
#                        model.ev_total_fast_charge_stations - model.ev_already_installed_fast_charge_power) + \
#                model.ev_slow_charge_maintenance_cost * model.ev_slow_charge_max_power * sum(
#         model.ev_active_slow_charge_stations) + \
#                model.ev_fast_charge_maintenance_cost * model.ev_fast_charge_max_power * sum(
#         model.ev_active_fast_charge_stations)
#     if hasattr(model, 'obj_fun'):
#         obj_expr += model.obj_fun
#     model.obj_fun = obj_expr
#     return model


module_dict = {'existing_interconnection': add_existing_interconnection, 'new_interconnection': add_new_interconnection,
    'hydrogen': add_hydrogen, 'battery': add_battery, 'prosumer': add_prosumer, 'solar_park': add_solar_park,
    'onshore': add_onshore, 'offshore_floating': add_offshore_floating, 'offshore_foundation': add_offshore_foundation}
