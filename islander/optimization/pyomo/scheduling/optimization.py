from islander.optimization.pyomo.load import load_data, apply_oversizing, apply_dr_peak_reduction, load_scheduling_data
from islander.optimization.pyomo.scheduling.modules import *
from islander.plot.optimization import plot_input_data
import pandas as pd
import pyomo.environ as pyo
from islander.optimization.pyomo.scheduling.save import get_table_results


def solve_model(model, solver='cplex', verbose=True):
    """
    Solve the model.
    """
    print('Running model...')
    if solver == 'cplex':
        pass
    opt = pyo.SolverFactory(solver)
    results = opt.solve(model, tee=verbose)
    print('Finish!')
    # results.write()
    if verbose is True:
        model.display()

    model = get_table_results(model)
    return model, results


def get_model(starting_day=pd.to_datetime('2019-01-01'),
              timesteps_number: int = 168,
              hours_per_timestep=1,
              oversizing_percentage=0.0,
              plot_input=True,
              onshore_flag=True,
              interconnection_cable_size=10000.0,
              demand_response_peak_reduction_percentage=0.0,
              onshore_parameters=dict(minimum_wind=5.0,
                                      optimal_wind=18.91,
                                      maximum_wind=34.0,
                                      installed_power=3600.0),
              offshore_floating_flag=True,
              offshore_floating_parameters=dict(minimum_wind=5.0,
                                                optimal_wind=18.91,
                                                maximum_wind=34.0,
                                                installed_power=0.0),
              offshore_foundation_flag=True,
              offshore_foundation_parameters=dict(minimum_wind=5.0,
                                                  optimal_wind=18.91,
                                                  maximum_wind=34.0,
                                                  initial_installed_power=0.0),
              solar_park_flag=True,
              solar_park_parameters=dict(panel_peak_power=0.25,  # kW
                                         guaranteed_minimum_performance=0.8,
                                         lifespan_years=25,
                                         stc_irradiance=1000.0,
                                         stc_temperature=25.0,
                                         temperature_coefficient_gamma=0.0,
                                         installed_power=1400.0),
              prosumer_flag=True,
              prosumer_parameters=dict(panel_peak_power=0.25,  # kW
                                       guaranteed_minimum_performance=0.8,
                                       lifespan_years=25,
                                       stc_irradiance=1000.0,
                                       stc_temperature=25.0,
                                       temperature_coefficient_gamma=0.0,
                                       installed_power=800.0,
                                       installed_batteries=0.0,
                                       initial_stored_energy=0.0,
                                       battery_prosumer_efficiency=1.0,
                                       charging_efficiency=0.7,
                                       discharging_efficiency=1.0 / 0.9,
                                       battery_prosumer_min_power=-500.0,
                                       battery_prosumer_max_power=500.0,
                                       opertation_cost=0.2),
              battery_flag=True,
              battery_parameters=dict(charging_efficiency=0.7,
                                      discharging_efficiency=1.0 / 0.9,
                                      installed_capacity=1000.0,
                                      initial_stored_energy=0.0,
                                      lithium_min_power=-500.0,
                                      lithium_max_power=500.0,
                                      opertation_cost=0.2),
              hydrogen_flag=True,
              hydrogen_parameters=dict(hydrogen_charging_efficiency=0.47,
                                       hydrogen_discharging_efficiency=1.0 / 0.65,
                                       installed_capacity=0.0,
                                       installed_electrolyser_power=25.0,
                                       installed_fuel_cell_power=200.0,
                                       initial_stored_hydrogen=0.0,
                                       pci_h2=33.33,
                                       opertation_cost=0.2),
              data_folder='data',
              consumption_file='consumption_hour.csv',
              wind_file='wind_50_hour.csv',
              irradiance_file='irradiance_hour.csv',
              panel_temperature_file='panel_temperature_file.csv',
              energy_cost_file='energy_cost.csv'
              ):
    """
    Returns the model after adding all the modules specified as inputs.
    Input .csv data are required. They can be all in the same file or all separated, but the names of the columns
    MUST be: 'cons', 'wind', 'temperature', 'irradiance'.
    """
    if hours_per_timestep <= 0:
        raise ValueError("hours_per_timestep should be a positive integer")

    model = pyo.ConcreteModel()

    # Results initialization
    model.table_of_operational_results = {}

    # DATA
    model.starting_day = starting_day
    model.timesteps_number = timesteps_number
    model.timesteps_range = pyo.RangeSet(0, model.timesteps_number - 1)  # Behaviour similar to range
    model.hours_per_timestep = hours_per_timestep
    data_dict = load_scheduling_data(starting_day=starting_day,
                                     hours=timesteps_number * hours_per_timestep,
                                     data_folder=data_folder,
                                     consumption_file=consumption_file,
                                     wind_file=wind_file,
                                     irradiance_file=irradiance_file,
                                     panel_temperature_file=panel_temperature_file,
                                     energy_cost_file=energy_cost_file)
    model.wind_speed = data_dict['wind_speed']
    model.irradiance = data_dict['irradiance']
    model.temperature = data_dict['temperature']
    model.consumption = cluster_hours_array(
        apply_dr_peak_reduction(apply_oversizing(data_dict['consumption'], oversizing_percentage=oversizing_percentage),
                                peak_reduction_percentage=demand_response_peak_reduction_percentage),
        model.hours_per_timestep)
    model.interconnection_cost = data_dict['energy_cost']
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
        'prosumer': prosumer_flag,
        'battery': battery_flag,
        'hydrogen': hydrogen_flag
    }

    model.parameters = {
        'onshore': onshore_parameters,
        'offshore_floating': offshore_floating_parameters,
        'offshore_foundation': offshore_foundation_parameters,
        'solar_park': solar_park_parameters,
        'prosumer': prosumer_parameters,
        'battery': battery_parameters,
        'hydrogen': hydrogen_parameters
    }
    model.consumption_expr = model.consumption
    # Interconnection Parameter
    model.interconnection_cable_size = interconnection_cable_size
    # Interconnection Variables
    model.interconnection_temp_net = pyo.Var(model.timesteps_range, within=pyo.Reals)
    model.temp_interconnection_auxiliary = pyo.Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.interconnection_net = [model.interconnection_temp_net[t] for t in model.timesteps_range]
    model.interconnection_auxiliary = [model.temp_interconnection_auxiliary[t] for t in model.timesteps_range]
    # Constraint
    model.interconnection_constraint = pyo.Constraint(model.timesteps_range, rule=interconnection_rule)
    model.interconnection_auxiliary_constraint = pyo.Constraint(model.timesteps_range,
                                                                rule=interconnection_auxiliary_rule)
    model.consumption_expr = [model.consumption_expr[t] - model.interconnection_net[t]
                              for t in model.timesteps_range]
    model.obj_fun = sum(
        [model.interconnection_auxiliary[t] * model.interconnection_cost[t] for t in model.timesteps_range])
    # MODULES

    for flag, flag_bool in model.flags.items():
        if flag_bool is True:
            model = module_dict[flag](model, model.parameters[flag])

    # CONSUMPTION
    model.consumption_constraint = pyo.Constraint(model.timesteps_range, rule=consumption_rule)

    # OBJECTIVE
    model.obj = pyo.Objective(expr=model.obj_fun, sense=pyo.minimize)

    # LOG
    print('Characteristics of the model')
    model.compute_statistics()
    print('Variables of the model =', model.statistics.number_of_variables)
    print('Constraints of the model =', model.statistics.number_of_constraints)
    print('Objectives of the model =', model.statistics.number_of_objectives)
    return model
