from .load import load_data, cluster_hours_array
from .modules import *
from islander.plot.optimization import plot_input_data
import pandas as pd
import pyomo.environ as pyo
from .save import get_table_results


def solve_model(model, solver='cplex', verbose=True, thread_number=1):
    """
    Solve the model.
    """
    print('Running model...')
    if solver == 'cplex':
        import cplex
    opt = pyo.SolverFactory(solver)
    if solver == 'cplex':
        opt.options['threads'] = thread_number
    results = opt.solve(model, tee=verbose)
    print('Finish!')
    # results.write()
    if verbose is True:
        model.display()

    model = get_table_results(model)
    return model, results


def get_model(starting_day=pd.to_datetime('2019-01-01'),
              timesteps_number: int = 8760,
              hours_per_timestep=1,
              population_density=160,
              plot_input=True,
              onshore_flag=True,
              onshore_parameters=dict(minimum_wind=5.0,
                                      optimal_wind=18.91,
                                      maximum_wind=34.0,
                                      single_turbine_power=1800.0,
                                      initial_installed_turbines=2,
                                      onshore_installation_cost=360000.0,
                                      onshore_maintenance_cost=0.001,
                                      onshore_installation_space=0.1,
                                      total_onshore_space=10000.0),
              offshore_floating_flag=True,
              offshore_floating_parameters=dict(minimum_wind=5.0,
                                                optimal_wind=18.91,
                                                maximum_wind=34.0,
                                                single_turbine_power=1800.0,
                                                initial_installed_turbines=0,
                                                offshore_floating_installation_cost=540000.0,
                                                offshore_floating_maintenance_cost=0.004,
                                                offshore_floating_installation_space=0.1,
                                                total_offshore_floating_space=10000.0),
              offshore_foundation_flag=True,
              offshore_foundation_parameters=dict(minimum_wind=5.0,
                                                  optimal_wind=18.91,
                                                  maximum_wind=34.0,
                                                  single_turbine_power=1800.0,
                                                  initial_installed_turbines=0,
                                                  offshore_foundation_installation_cost=720000.0,
                                                  offshore_foundation_maintenance_cost=0.003,
                                                  offshore_foundation_installation_space=0.1,
                                                  total_offshore_foundation_space=10000.0),
              solar_park_flag=True,
              solar_park_parameters=dict(panel_peak_power=0.25,  # kW
                                         guaranteed_minimum_performance=0.8,
                                         lifespan_years=25,
                                         stc_irradiance=1000.0,
                                         initial_installed_panels=0,
                                         solar_park_installation_cost=0.01,
                                         solar_park_maintenance_cost=0.1,
                                         solar_park_installation_space=0.1,
                                         total_solar_park_space=10000.0),
              prosumer_flag=True,
              prosumer_parameters=dict(panel_peak_power=0.25,  # kW
                                       guaranteed_minimum_performance=0.8,
                                       lifespan_years=25,
                                       stc_irradiance=1000.0,
                                       initial_installed_panels=0,
                                       battery_prosumer_charging_efficiency=0.7,
                                       battery_prosumer_discharging_efficiency=1.0 / 0.9,
                                       battery_prosumer_min_power=-50000000.0,
                                       battery_prosumer_max_power=50000000.0,
                                       battery_prosumer_max_battery_size=100.0,
                                       prosumer2grid_min_power=-50000000.0,
                                       prosumer2grid_max_power=50000000.0,
                                       prosumer_installation_cost=0.01,
                                       prosumer_maintenance_cost=0.3,
                                       prosumer2grid_operation_cost=0.0002,
                                       prosumer_installation_space=0.0001,
                                       total_domestic_prosumer_space=20000000.0,
                                       total_industrial_prosumer_space=20000000.0),
              simplified_prosumer_flag=True,
              simplified_prosumer_parameters=dict(panel_peak_power=0.25,  # kW
                                                  guaranteed_minimum_performance=0.8,
                                                  lifespan_years=25,
                                                  stc_irradiance=1000.0,
                                                  initial_installed_panels=0,
                                                  initial_installed_batteries=0.0,
                                                  initial_stored_energy=0.0,
                                                  battery_prosumer_charging_efficiency=0.7,
                                                  battery_prosumer_discharging_efficiency=1.0 / 0.9,
                                                  battery_prosumer_min_power=-50000000.0,
                                                  battery_prosumer_max_power=50000000.0,
                                                  battery_prosumer_max_battery_size=100.0,
                                                  panel_installation_cost=0.01,
                                                  battery_installation_cost=0.01,
                                                  panel_maintenance_cost=0.3,
                                                  battery_maintenance_cost=0.3,
                                                  prosumer_installation_space=0.0001,
                                                  total_prosumer_space=20000000.0),
              battery_flag=True,
              battery_parameters=dict(lithium_charging_efficiency=0.7,
                                      lithium_discharging_efficiency=1.0 / 0.9,
                                      initial_stored_energy=0.0,
                                      lithium_self_consumption_coeff=0.99,
                                      lithium_min_power=-50000000.0,
                                      lithium_max_power=50000000.0,
                                      battery_installation_cost=295.75,  # from Q&A
                                      battery_maintenance_cost=0.0,
                                      battery_installation_space=0.0228,  # from Q&A
                                      total_battery_space=10000.0),
              hydrogen_flag=True,
              hydrogen_parameters=dict(hydrogen_charging_efficiency=0.47,
                                       hydrogen_discharging_efficiency=1.0 / 0.65,
                                       initial_stored_hydrogen=0.0,
                                       pci_h2=33.33,
                                       electrolizer_installation_cost=9039,  # from Q&A
                                       electrolizer_maintenance_cost=0.0,
                                       fuel_cell_installation_cost=12276,  # from Q&A
                                       fuel_cell_maintenance_cost=0.0,
                                       hydrogen_tank_installation_cost=1756,  # from Q&A
                                       hydrogen_tank_maintenance_cost=0.0,
                                       hydrogen_installation_space=0.1,
                                       electrolizer_installation_space=0.0873,  # from Q&A
                                       fuel_cell_installation_space=0.006,  # from Q&A
                                       total_hydrogen_space=1000.0),
              existing_interconnection_flag=True,
              existing_interconnection_parameters=dict(cable_size=10000.0,  # from Q&A
                                                       net_cost=0.05,  # from Q&A
                                                       operational_penalization_cost=0.02),
              new_interconnection_flag=True,
              new_interconnection_parameters=dict(cable_size=10000.0,  # from Q&A
                                                  installation_cost=10000.0,
                                                  net_cost=0.05,  # from Q&A
                                                  operational_penalization_cost=0.02),
              ev_flag=True,
              ev_parameters=dict(battery_capacity=60.0,
                                 driving_discharge_power=12.0,
                                 slow_charge_max_power=22.0,
                                 fast_charge_max_power=80.0,
                                 already_installed_slow_charge_power=2,
                                 already_installed_fast_charge_power=1,
                                 slow_charge_installation_cost=2.0,
                                 slow_charge_maintenance_cost=0.1,
                                 fast_charge_installation_cost=4.0,
                                 fast_charge_maintenance_cost=0.1,
                                 slow_charge_station_installation_space=0.5,
                                 fast_charge_station_installation_space=0.5,
                                 total_charging_station_space=50000,
                                 population_density_limit=350),
              data_folder='data',
              consumption_file='consumption_hour.csv',
              domestic_consumption_percentage=0.2,
              industrial_consumption_percentage=0.3,
              wind_file='wind_50_hour.csv',
              temperature_irradiance_file='temperature_irradiance_hour.csv',
              transportation_percentages_file='transportation_percentages.csv',
              number_of_vehicles_file='number_of_vehicles.csv'
              ):
    """
    Returns the model after adding all the modules specified as inputs.
    Input .csv data are required. They can be all in the same file or all separated, but the names of the columns
    MUST be: 'cons' (or 'domestic_cons' and 'industrial_cons'), 'wind', 'temperature', 'irradiance'.
    """
    if hours_per_timestep <= 0:
        raise ValueError("hours_per_timestep should be a positive integer")

    model = pyo.ConcreteModel()

    # DATA
    model.timesteps_number = timesteps_number
    model.timesteps_range = pyo.RangeSet(0, model.timesteps_number - 1)  # Behaviour similar to range
    model.hours_per_timestep = hours_per_timestep
    model.population_density = population_density
    data_dict = load_data(starting_day=starting_day,
                          hours=timesteps_number * hours_per_timestep,
                          data_folder=data_folder,
                          consumption_file=consumption_file,
                          wind_file=wind_file,
                          temperature_irradiance_file=temperature_irradiance_file,
                          transportation_percentages_file=transportation_percentages_file,
                          number_of_vehicles_file=number_of_vehicles_file,
                          domestic_consumption_percentage=domestic_consumption_percentage,
                          industrial_consumption_percentage=industrial_consumption_percentage)
    model.wind_speed = data_dict['wind_speed']
    model.irradiance = data_dict['irradiance']
    model.temperature = data_dict['temperature']
    model.domestic_consumption = cluster_hours_array(data_dict['domestic_consumption'],
                                                     model.hours_per_timestep)
    model.industrial_consumption = cluster_hours_array(data_dict['industrial_consumption'],
                                                       model.hours_per_timestep)
    model.other_consumption = cluster_hours_array(data_dict['other_consumption'],
                                                  model.hours_per_timestep)
    model.consumption = [model.domestic_consumption[t] + model.industrial_consumption[t] + model.other_consumption[t]
                         for t in model.timesteps_range]
    model.prosumer_consumption = [model.domestic_consumption[t] + model.industrial_consumption[t]
                                  for t in model.timesteps_range]
    assert len(model.consumption) == model.timesteps_number

    model.ev_driving_percentage = cluster_hours_array(data_dict['driving_percentage'], model.hours_per_timestep)
    model.ev_inhabitants_charging_percentage = cluster_hours_array(data_dict['inhabitants_charging_percentage'],
                                                                   model.hours_per_timestep)
    model.ev_inhabitants_parked_percentage = cluster_hours_array(data_dict['inhabitants_parked_percentage'],
                                                                 model.hours_per_timestep)
    model.ev_urban_services_charging_percentage = cluster_hours_array(data_dict['urban_services_charging_percentage'],
                                                                      model.hours_per_timestep)
    model.ev_urban_services_parked_percentage = cluster_hours_array(data_dict['urban_services_parked_percentage'],
                                                                    model.hours_per_timestep)
    model.ev_tourists_charging_percentage = cluster_hours_array(data_dict['tourists_charging_percentage'],
                                                                model.hours_per_timestep)
    model.ev_tourists_parked_percentage = cluster_hours_array(data_dict['tourists_parked_percentage'],
                                                              model.hours_per_timestep)

    model.ev_inhabitants_vehicles = cluster_hours_array(data_dict['inhabitants_vehicles'], model.hours_per_timestep)
    model.ev_tourists_vehicles = cluster_hours_array(data_dict['tourists_vehicles'], model.hours_per_timestep)
    model.ev_urban_services_vehicles = cluster_hours_array(data_dict['urban_services_vehicles'],
                                                           model.hours_per_timestep)

    if plot_input is True:
        plot_input_data(consumption=model.consumption, wind_speed=model.wind_speed,
                        irradiance=model.irradiance, temperature=model.temperature)

    # FLAGS
    model.flags = {
        'onshore': onshore_flag,
        'offshore_floating': offshore_floating_flag,
        'offshore_foundation': offshore_foundation_flag,
        'solar_park': solar_park_flag,
        'prosumer': prosumer_flag,
        'simplified_prosumer': simplified_prosumer_flag,
        'battery': battery_flag,
        'hydrogen': hydrogen_flag,
        'existing_interconnection': existing_interconnection_flag,
        'new_interconnection': new_interconnection_flag,
        'ev': ev_flag
    }

    model.parameters = {
        'onshore': onshore_parameters,
        'offshore_floating': offshore_floating_parameters,
        'offshore_foundation': offshore_foundation_parameters,
        'solar_park': solar_park_parameters,
        'prosumer': prosumer_parameters,
        'simplified_prosumer': simplified_prosumer_parameters,
        'battery': battery_parameters,
        'hydrogen': hydrogen_parameters,
        'existing_interconnection': existing_interconnection_parameters,
        'new_interconnection': new_interconnection_parameters,
        'ev': ev_parameters
    }

    # MODULES
    model.domestic_consumption_expr = model.domestic_consumption
    model.industrial_consumption_expr = model.industrial_consumption
    model.other_consumption_expr = model.consumption
    for flag, flag_bool in model.flags.items():
        if flag_bool is True:
            model = module_dict[flag](model,
                                      model.parameters[flag])

    # CONSUMPTION
    if model.flags['prosumer'] is True:
        model.domestic_consumption_constraint = pyo.Constraint(model.timesteps_range, rule=domestic_consumption_rule)
        model.industrial_consumption_constraint = pyo.Constraint(model.timesteps_range,
                                                                 rule=industrial_consumption_rule)
        model.other_consumption_constraint = pyo.Constraint(model.timesteps_range, rule=other_consumption_rule)
    else:
        model.consumption_constraint = pyo.Constraint(model.timesteps_range, rule=other_consumption_rule)

    # OBJECTIVE
    model.obj = pyo.Objective(expr=model.obj_fun, sense=pyo.minimize)

    # LOG
    print('Characteristics of the model')
    model.compute_statistics()
    print('Variables of the model =', model.statistics.number_of_variables)
    print('Constraints of the model =', model.statistics.number_of_constraints)
    print('Objectives of the model =', model.statistics.number_of_objectives)
    return model
