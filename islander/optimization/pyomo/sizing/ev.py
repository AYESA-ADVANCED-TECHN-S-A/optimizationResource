import math
import os

import numpy as np
import pyomo.environ as pyo

from islander.optimization.pyomo.sizing.constraint import ev_charging_stations_rule, ev_slow_charge_stations_rule, \
    ev_fast_charge_stations_rule
from islander.optimization.pyomo.load import load_ev_data, cluster_hours_array
from islander.plot.optimization import plot_ev_results


def solve_ev_model(model, solver='cplex', verbose=True):
    """
    Solve the model.
    """
    print('Running EV model...')
    if solver == 'cplex':
        pass

    opt = pyo.SolverFactory(solver)
    results = opt.solve(model, tee=verbose)
    print('EV optimisation finished!')

    if verbose is True:
        model.display()

    return model, results


def add_ev(model,
           ev_parameters,
           dataframe
           ):
    """
    Create new EV optimisation model. Update consumption of the main model and save results.
    """
    ev_model = pyo.ConcreteModel()

    # LOAD DATA

    ev_data_dict = load_ev_data(starting_day=model.starting_day,
                                hours=model.timesteps_number * model.hours_per_timestep,
                                dataframe=dataframe)

    ev_model.ev_driving_percentage = cluster_hours_array(ev_data_dict['driving_percentage'], model.hours_per_timestep)
    ev_model.ev_inhabitants_charging_percentage = cluster_hours_array(ev_data_dict['inhabitants_charging_percentage'],
                                                                      model.hours_per_timestep)
    ev_model.ev_inhabitants_parked_percentage = cluster_hours_array(ev_data_dict['inhabitants_parked_percentage'],
                                                                    model.hours_per_timestep)
    ev_model.ev_urban_services_charging_percentage = cluster_hours_array(
        ev_data_dict['urban_services_charging_percentage'],
        model.hours_per_timestep)
    ev_model.ev_urban_services_parked_percentage = cluster_hours_array(ev_data_dict['urban_services_parked_percentage'],
                                                                       model.hours_per_timestep)
    ev_model.ev_tourists_charging_percentage = cluster_hours_array(ev_data_dict['tourists_charging_percentage'],
                                                                   model.hours_per_timestep)
    ev_model.ev_tourists_parked_percentage = cluster_hours_array(ev_data_dict['tourists_parked_percentage'],
                                                                 model.hours_per_timestep)

    ev_model.ev_inhabitants_vehicles = cluster_hours_array(ev_data_dict['inhabitants_vehicles'],
                                                           model.hours_per_timestep)
    ev_model.ev_tourists_vehicles = cluster_hours_array(ev_data_dict['tourists_vehicles'], model.hours_per_timestep)
    ev_model.ev_urban_services_vehicles = cluster_hours_array(ev_data_dict['urban_services_vehicles'],
                                                              model.hours_per_timestep)

    # Parameter
    ev_model.solver = ev_parameters['solver']
    ev_model.verbose = ev_parameters['verbose']
    ev_model.ev_number_of_vehicles = [
        ev_model.ev_inhabitants_vehicles[t] + ev_model.ev_tourists_vehicles[t] + ev_model.ev_urban_services_vehicles[t]
        for t in
        model.timesteps_range]
    ev_model.ev_population_density_limit = ev_parameters['population_density_limit']
    ev_model.inhabitant_vehicle_charging_percentage = max(0.0, math.atan(
        (model.population_density - ev_model.ev_population_density_limit) / model.population_density))

    ev_model.activate_tourists = ev_parameters['activate_tourists']
    if ev_model.activate_tourists is False:
        ev_model.ev_tourists_charging_percentage = [0.0 for t in range(len(ev_model.ev_tourists_charging_percentage))]
        ev_model.ev_tourists_vehicles = [0 for t in range(len(ev_model.ev_tourists_vehicles))]

    ev_model.ev_battery_capacity = ev_parameters['battery_capacity']
    ev_model.ev_slow_charge_max_power = ev_parameters['slow_charge_max_power']
    ev_model.ev_fast_charge_max_power = ev_parameters['fast_charge_max_power']
    ev_model.ev_already_installed_slow_charge_power = ev_parameters['already_installed_slow_charge_power']
    ev_model.ev_already_installed_fast_charge_power = ev_parameters['already_installed_fast_charge_power']

    ev_model.ev_slow_charge_installation_cost = check_parameter_higher_than(
        ev_parameters['slow_charge_installation_cost'], 0, 0.00001)
    ev_model.ev_fast_charge_installation_cost = check_parameter_higher_than(
        ev_parameters['fast_charge_installation_cost'], 0, 0.00001)

    ev_model.ev_slow_charge_maintenance_cost = ev_parameters['slow_charge_maintenance_cost']

    ev_model.ev_fast_charge_maintenance_cost = ev_parameters['fast_charge_maintenance_cost']

    ev_model.ev_slow_charge_station_installation_space = ev_parameters['slow_charge_station_installation_space']
    ev_model.ev_fast_charge_station_installation_space = ev_parameters['fast_charge_station_installation_space']
    ev_model.ev_total_charging_station_space = ev_parameters['total_charging_station_space']

    if (ev_model.ev_already_installed_slow_charge_power * ev_model.ev_slow_charge_station_installation_space +
            ev_model.ev_already_installed_fast_charge_power * ev_model.ev_fast_charge_station_installation_space
            > ev_model.ev_total_charging_station_space):
        raise Exception("'Available space to install chargers' value is too low: fast and slow already installed "
                        "chargers space exceeds this value.")

    # Variable
    # ev_model.ev_max_charge_power = pyo.Var(within=pyo.NonNegativeReals)
    ev_model.ev_total_slow_charge_stations = pyo.Var(within=pyo.NonNegativeIntegers)
    ev_model.ev_active_slow_charge_stations_temp = pyo.Var(model.timesteps_range, within=pyo.NonNegativeIntegers)
    ev_model.ev_active_slow_charge_stations = [ev_model.ev_active_slow_charge_stations_temp[t] for t in
                                               model.timesteps_range]
    ev_model.ev_total_fast_charge_stations = pyo.Var(within=pyo.NonNegativeIntegers)
    ev_model.ev_active_fast_charge_stations_temp = pyo.Var(model.timesteps_range, within=pyo.NonNegativeIntegers)
    ev_model.ev_active_fast_charge_stations = [ev_model.ev_active_fast_charge_stations_temp[t] for t in
                                               model.timesteps_range]

    # Constraint
    # ev_model.ev_state_of_charge_upperbound_constraint = pyo.Constraint(model.timesteps_range, rule=ev_state_of_charge_upperbound_rule)
    # ev_model.ev_state_of_charge_lowerbound_constraint = pyo.Constraint(model.timesteps_range, rule=ev_state_of_charge_lowerbound_rule)
    ev_model.ev_charging_stations_constraint = pyo.Constraint(model.timesteps_range, rule=ev_charging_stations_rule)
    ev_model.ev_slow_charge_stations_constraint = pyo.Constraint(model.timesteps_range,
                                                                 rule=ev_slow_charge_stations_rule)
    ev_model.ev_fast_charge_stations_constraint = pyo.Constraint(model.timesteps_range,
                                                                 rule=ev_fast_charge_stations_rule)
    ev_model.ev_space_constraint = pyo.Constraint(
        expr=ev_model.ev_total_slow_charge_stations * ev_model.ev_slow_charge_station_installation_space +
             ev_model.ev_total_fast_charge_stations * ev_model.ev_fast_charge_station_installation_space <=
             ev_model.ev_total_charging_station_space)
    ev_model.ev_slow_charge_existing_installation_constraint = pyo.Constraint(
        expr=ev_model.ev_already_installed_slow_charge_power <= ev_model.ev_total_slow_charge_stations)
    ev_model.ev_fast_charge_existing_installation_constraint = pyo.Constraint(
        expr=ev_model.ev_already_installed_fast_charge_power <= ev_model.ev_total_fast_charge_stations)

    # Addition to main model's consumption rule
    # model.consumption_expr = [
    #     model.consumption_expr[t] + ev_model.ev_inhabitants_charging_percentage[t] * ev_model.ev_inhabitants_vehicles[t]
    #     + ev_model.ev_urban_services_charging_percentage[t] * ev_model.ev_urban_services_vehicles[t]
    #     + ev_model.ev_tourists_charging_percentage[t] * ev_model.ev_tourists_vehicles[t]
    #     for t in model.timesteps_range]

    # Objective function
    ev_model.obj = pyo.Objective(expr=ev_model.ev_slow_charge_installation_cost * (
            ev_model.ev_total_slow_charge_stations - ev_model.ev_already_installed_slow_charge_power) + \
                                      ev_model.ev_fast_charge_installation_cost * (
                                              ev_model.ev_total_fast_charge_stations - ev_model.ev_already_installed_fast_charge_power) + \
                                      ev_model.ev_slow_charge_maintenance_cost * ev_model.ev_slow_charge_max_power * sum(
        ev_model.ev_active_slow_charge_stations) + \
                                      ev_model.ev_fast_charge_maintenance_cost * ev_model.ev_fast_charge_max_power * sum(
        ev_model.ev_active_fast_charge_stations), sense=pyo.minimize)

    ev_model, ev_results = solve_ev_model(model=ev_model, solver=ev_model.solver, verbose=ev_model.verbose)

    model.consumption_expr = [
        model.consumption_expr[t] + ev_model.ev_slow_charge_max_power * pyo.value(
            ev_model.ev_active_slow_charge_stations[t])
        + ev_model.ev_fast_charge_max_power * pyo.value(ev_model.ev_active_fast_charge_stations[t])
        for t in model.timesteps_range]

    get_ev_results(model=model, ev_model=ev_model)
    return model


def update_ev_sizing_results(model, ev_model):
    model.table_of_sizing_results.update({
        'EV_Objective': pyo.value(ev_model.obj),
        'EV_slow_charge_stations': int(pyo.value(ev_model.ev_total_slow_charge_stations)),
        'EV_fast_charge_stations': int(pyo.value(ev_model.ev_total_fast_charge_stations))
    })
    return model


def update_ev_operational_results(model, ev_model):
    model.table_of_operational_results.update({
        'EV_slow_charge_stations': np.repeat([pyo.value(ev_model.ev_active_slow_charge_stations[t]) for t in
                                              model.timesteps_range],
                                             model.hours_per_timestep).tolist(),
        'EV_slow_charge_power': np.repeat(
            [pyo.value(ev_model.ev_active_slow_charge_stations[t]) * ev_model.ev_slow_charge_max_power for t in
             model.timesteps_range],
            model.hours_per_timestep).tolist(),
        'EV_fast_charge_stations': np.repeat([pyo.value(ev_model.ev_active_fast_charge_stations[t]) for t in
                                              model.timesteps_range],
                                             model.hours_per_timestep).tolist(),
        'EV_fast_charge_power': np.repeat(
            [pyo.value(ev_model.ev_active_fast_charge_stations[t]) * ev_model.ev_fast_charge_max_power for t in
             model.timesteps_range],
            model.hours_per_timestep).tolist()
    })
    # TODO: manage plot in local execution
    # if model.flags['ev'] is True:
    #     plot_ev_results(model=model, ev_model=ev_model, starting_hour=model.starting_day)
    return model


def check_parameter_higher_than(input_data, min_value, alternative_value):
    """
    Check if the input data is higher than a specified minimum value.

    Parameters:
    input_data (float): The value to be checked.
    min_value (float): The minimum value to compare against.
    alternative_value (float): The value to return if input_data is less than or equal to min_value.

    Returns:
    float: Returns input_data if it is greater than min_value, otherwise returns alternative_value.
    """

    if input_data <= min_value:
        return alternative_value
    return input_data


def get_ev_results(model, ev_model):
    update_ev_sizing_results(model, ev_model)
    update_ev_operational_results(model, ev_model)

    return model
