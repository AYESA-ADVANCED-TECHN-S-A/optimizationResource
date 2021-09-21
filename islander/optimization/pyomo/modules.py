from islander.model.wind import get_wind_generation_parameter
from islander.model.pv import get_power_pv_kw, get_intesity_short_circuit, \
    get_cell_temperature, get_voltage_open_circuit
from .constraint import *
from .load import cluster_hours_array
import numpy as np
import pyomo.environ as pyo


def add_offshore_floating(model, offshore_floating_parameters):
    """
    Add variables, constraints and parameters to the model.
    """
    # Paramete
    model.offshore_floating_installation_cost = offshore_floating_parameters['offshore_floating_installation_cost']
    model.offshore_floating_maintenance_cost = offshore_floating_parameters['offshore_floating_maintenance_cost']
    model.offshore_floating_installation_space = offshore_floating_parameters['offshore_floating_installation_space']
    model.total_offshore_floating_space = offshore_floating_parameters['total_offshore_floating_space']
    model.offshore_floating_coefficient = np.array([get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                                                         minimum_wind=offshore_floating_parameters['minimum_wind'],
                                                                         optimal_wind=offshore_floating_parameters['optimal_wind'],
                                                                         maximum_wind=offshore_floating_parameters['maximum_wind'])
                                           for i in range(model.timesteps_number * model.hours_per_timestep)])
    windmill_offshore_floating_power = model.offshore_floating_coefficient * model.wind_speed
    model.windmill_offshore_floating_power = cluster_hours_array(windmill_offshore_floating_power, model.hours_per_timestep)
    assert len(model.windmill_offshore_floating_power) == model.timesteps_number
    # Variable
    model.max_installed_offshore_floating = pyo.Var(within=pyo.NonNegativeReals)
    # TODO: These two constraint are redundary. The same variable has two upper bounds
    # Constraint in power
    model.offshore_floating_constraint = pyo.Constraint(
        expr=pyo.inequality(offshore_floating_parameters['initial_installed_offshore_floating_power'],
                            model.max_installed_offshore_floating,
                            50000000.0))
    # Constraint in power
    model.offshore_floating_space_constraint = pyo.Constraint(
        expr=model.offshore_floating_installation_space * model.max_installed_offshore_floating <= model.total_offshore_floating_space)
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] - model.windmill_offshore_floating_power[t] * model.max_installed_offshore_floating
                              for t in model.timesteps_range]
    obj_expr = model.offshore_floating_installation_cost * model.max_installed_offshore_floating + \
               model.offshore_floating_maintenance_cost * model.max_installed_offshore_floating * \
               sum(model.windmill_offshore_floating_power)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_offshore_foundation(model, offshore_foundation_parameters):
    """
    Add variables, constraints and parameters to the model.
    """
    # Paramete
    model.offshore_foundation_installation_cost = offshore_foundation_parameters['offshore_foundation_installation_cost']
    model.offshore_foundation_maintenance_cost = offshore_foundation_parameters['offshore_foundation_maintenance_cost']
    model.offshore_foundation_installation_space = offshore_foundation_parameters['offshore_foundation_installation_space']
    model.total_offshore_foundation_space = offshore_foundation_parameters['total_offshore_foundation_space']
    model.offshore_foundation_coefficient = np.array([get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                                                         minimum_wind=offshore_foundation_parameters['minimum_wind'],
                                                                         optimal_wind=offshore_foundation_parameters['optimal_wind'],
                                                                         maximum_wind=offshore_foundation_parameters['maximum_wind'])
                                           for i in range(model.timesteps_number * model.hours_per_timestep)])
    windmill_offshore_foundation_power = model.offshore_foundation_coefficient * model.wind_speed
    model.windmill_offshore_foundation_power = cluster_hours_array(windmill_offshore_foundation_power, model.hours_per_timestep)
    assert len(model.windmill_offshore_foundation_power) == model.timesteps_number
    # Variable
    model.max_installed_offshore_foundation = pyo.Var(within=pyo.NonNegativeReals)
    # TODO: These two constraint are redundary. The same variable has two upper bounds
    # Constraint in power
    model.offshore_foundation_constraint = pyo.Constraint(
        expr=pyo.inequality(offshore_foundation_parameters['initial_installed_offshore_foundation_power'],
                            model.max_installed_offshore_foundation,
                            50000000.0))
    # Constraint in power
    model.offshore_foundation_space_constraint = pyo.Constraint(
        expr=model.offshore_foundation_installation_space * model.max_installed_offshore_foundation <= model.total_offshore_foundation_space)
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] - model.windmill_offshore_foundation_power[t] * model.max_installed_offshore_foundation
                              for t in model.timesteps_range]
    obj_expr = model.offshore_foundation_installation_cost * model.max_installed_offshore_foundation + \
               model.offshore_foundation_maintenance_cost * model.max_installed_offshore_foundation * \
               sum(model.windmill_offshore_foundation_power)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_onshore(model, onshore_parameters):
    """
    Add variables, constraints and parameters to the model.
    """
    # Parameters
    model.onshore_installation_cost = onshore_parameters['onshore_installation_cost']
    model.onshore_maintenance_cost = onshore_parameters['onshore_maintenance_cost']
    model.onshore_installation_space = onshore_parameters['onshore_installation_space']
    model.total_onshore_space = onshore_parameters['total_onshore_space']
    model.onshore_coefficient = np.array([get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                                                        minimum_wind=onshore_parameters['minimum_wind'],
                                                                        optimal_wind=onshore_parameters['optimal_wind'],
                                                                        maximum_wind=onshore_parameters['maximum_wind'])
                                          for i in range(model.timesteps_number * model.hours_per_timestep)])
    windmill_onshore_power = model.onshore_coefficient * model.wind_speed
    model.windmill_onshore_power = cluster_hours_array(windmill_onshore_power, model.hours_per_timestep)
    assert len(model.windmill_onshore_power) == model.timesteps_number
    # Variable
    model.max_installed_onshore = pyo.Var(within=pyo.NonNegativeReals)
    # TODO: These two constraint are redundary. The same variable has two upper bounds
    # Constraint in power
    model.onshore_constraint = pyo.Constraint(
        expr=pyo.inequality(onshore_parameters['initial_installed_onshore_power'],
                            model.max_installed_onshore,
                            50000000.0))
    # Constraint in space
    model.onshore_space_constraint = pyo.Constraint(
        expr=model.onshore_installation_space * model.max_installed_onshore <= model.total_onshore_space)
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] - model.windmill_onshore_power[t] * model.max_installed_onshore
                              for t in model.timesteps_range]
    obj_expr = model.onshore_installation_cost * model.max_installed_onshore + \
               model.onshore_maintenance_cost * model.max_installed_onshore * \
               sum(model.windmill_onshore_power)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_solar_park(model, solar_park_parameters):
    """
    Add variables, constraints and parameters to the model.
    """
    # Parameter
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
                                                   hours_per_timestep=model.hours_per_timestep)
    assert len(model.pv_park_generation) == model.timesteps_number
    model.solar_park_installation_cost = solar_park_parameters['solar_park_installation_cost']
    model.solar_park_maintenance_cost = solar_park_parameters['solar_park_maintenance_cost']
    model.solar_park_installation_space = solar_park_parameters['solar_park_installation_space']
    model.total_solar_park_space = solar_park_parameters['total_solar_park_space']
    power_park_panel_FF = model.solar_park_FF * model.solar_park_V_oc_std * model.solar_park_I_sc_std
    # Variable
    model.number_of_park_panels = pyo.Var(within=pyo.NonNegativeIntegers)
    # Constraint
    upper_bound_park = min(500000,
                           int(model.total_solar_park_space / model.solar_park_installation_space))
    model.solar_park_constraint = pyo.Constraint(
        expr=pyo.inequality(solar_park_parameters['initial_installed_panels'],
                            model.number_of_park_panels,
                            upper_bound_park))
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] - model.pv_park_generation[t] * model.number_of_park_panels
                              for t in model.timesteps_range]
    obj_expr = model.solar_park_installation_cost * model.number_of_park_panels * power_park_panel_FF + \
               model.solar_park_maintenance_cost * model.number_of_park_panels * sum(model.pv_park_generation)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_solar_prosumers(model, solar_prosumers_parameters):
    """
    Add variables, constraints and parameters to the model.
    """
    # Parameters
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
    model.pv_prosumers_generation = cluster_hours_array(pv_prosumers_generation, model.hours_per_timestep)
    assert len(model.pv_prosumers_generation) == model.timesteps_number

    model.solar_prosumers_installation_space = solar_prosumers_parameters['solar_prosumers_installation_space']
    model.total_solar_prosumers_space = solar_prosumers_parameters['total_solar_prosumers_space']
    power_prosumers_panel_FF = model.solar_prosumers_FF * model.solar_prosumers_V_oc_std * model.solar_prosumers_I_sc_std

    model.solar_prosumers_installation_cost = solar_prosumers_parameters['solar_prosumers_installation_cost']
    model.solar_prosumers_maintenance_cost = solar_prosumers_parameters['solar_prosumers_maintenance_cost']
    # Variable
    model.number_of_prosumers_panels = pyo.Var(within=pyo.NonNegativeIntegers)
    # Constraints
    upper_bound_prosumers = min(500000,
                                 int(model.total_solar_prosumers_space / model.solar_prosumers_installation_space))
    model.solar_prosumers_constraint = pyo.Constraint(
        expr=pyo.inequality(solar_prosumers_parameters['initial_installed_panels'],
                            model.number_of_prosumers_panels,
                            upper_bound_prosumers))
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] - model.pv_prosumers_generation[t] -
                              model.number_of_prosumers_panels for t in model.timesteps_range]
    obj_expr = model.solar_prosumers_installation_cost * model.number_of_prosumers_panels * power_prosumers_panel_FF + \
               model.solar_prosumers_maintenance_cost * model.number_of_prosumers_panels * \
               sum(model.pv_prosumers_generation)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_battery(model, battery_parameters):
    """
    Add variables, constraints and parameters to the model.
    """
    # Parameters
    model.battery_installation_cost = battery_parameters['battery_installation_cost']
    model.battery_maintenance_cost = battery_parameters['battery_maintenance_cost']
    model.lithium_charging_efficiency = battery_parameters['lithium_charging_efficiency']
    model.lithium_discharging_efficiency = battery_parameters['lithium_discharging_efficiency']
    model.initial_stored_energy = battery_parameters['initial_stored_energy']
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
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] - model.lithium_net[t]
                              for t in model.timesteps_range]
    # The 2 is because we suppose the total amount of charge and discharge will be the same
    obj_expr = model.battery_installation_cost * model.battery_size + \
               model.battery_maintenance_cost * 2 * sum(model.lithium_auxiliary)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def add_hydrogen(model, hydrogen_parameters):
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
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] + model.hydrogen_charging[t] - model.hydrogen_discharging[t]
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


def add_interconnection(model, interconnection_parameters):
    # Parameter
    model.cable_size = interconnection_parameters['cable_size']
    model.net_cost = interconnection_parameters['net_cost']
    # Variable
    model.temp_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.net = [model.temp_net[t] for t in model.timesteps_range]
    # Constraint
    model.interconnection_constraint = pyo.Constraint(model.timesteps_range, rule=interconnection_rule)
    model.buy_more_than_you_sell = pyo.Constraint(expr=sum(model.net) >= 0.0)
    # Addition to objective and consumption rule
    model.consumption_expr = [model.consumption_expr[t] - model.net[t]
                              for t in model.timesteps_range]
    obj_expr = model.net_cost * sum(model.net)
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


module_dict = {
    'interconnection': add_interconnection,
    'hydrogen': add_hydrogen,
    'battery': add_battery,
    'solar_prosumers': add_solar_prosumers,
    'solar_park': add_solar_park,
    'onshore': add_onshore,
    'offshore_floating': add_offshore_floating,
    'offshore_foundation': add_offshore_foundation,
}
