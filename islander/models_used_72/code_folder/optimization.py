
from islander.models_used_72.code_folder.load import load_data, apply_oversizing
from islander.models_used_72.code_folder.modules import *
from islander.models_used_72.code_folder.optimization_plot import plot_input_data
import pandas as pd
import pyomo.environ as pyo
from islander.models_used_72.code_folder.save import get_table_results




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
              timesteps_number: int = 8760,
              hours_per_timestep=1,
              population_density=160,
              oversizing_percentage=0.0,
              plot_input=True,
              solar_park_flag=True,
              solar_park_parameters=dict(panel_peak_power=0.25,  # kW
                                         guaranteed_minimum_performance=0.8,
                                         lifespan_years=25,
                                         stc_irradiance=1000.0,
                                         stc_temperature=25.0,
                                         temperature_coefficient_gamma=0.0,
                                         initial_installed_power=0.0,
                                         solar_park_installation_cost=0.01,
                                         solar_park_maintenance_cost=0.1,
                                         solar_park_installation_space=0.1,
                                         total_solar_park_space=10000.0),
              battery_flag=True,
              battery_parameters=dict(lithium_charging_efficiency=1.0,
                                      initial_stored_energy=0.0,
                                      lithium_self_consumption_coeff=0.99,
                                      lithium_min_power=-50000000.0,
                                      lithium_max_power=50000000.0,
                                      battery_installation_cost=295.75,  # from Q&A
                                      battery_maintenance_cost=0.0,
                                      battery_installation_space=0.0228,  # from Q&A
                                      total_battery_space=10000.0),
              existing_interconnection_flag=True,
              existing_interconnection_parameters=dict(cable_size=10000.0,  # from Q&A
                                                       net_cost=0.05,
                                                       net_profit=0.05),
              data_folder='data',
              consumption_file='consumption_hour.csv',
              irradiance_file='irradiance_hour.csv',
              panel_temperature_file='panel_temperature_file.csv',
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
    model.table_of_sizing_results = {}
    model.table_of_operational_results = {}

    # DATA
    model.starting_day = starting_day
    model.timesteps_number = timesteps_number
    model.timesteps_range = pyo.RangeSet(0, model.timesteps_number - 1)  # Behaviour similar to range
    model.hours_per_timestep = hours_per_timestep
    model.population_density = population_density
    data_dict = load_data(starting_day=starting_day,
                          hours=timesteps_number * hours_per_timestep,
                          data_folder=data_folder,
                          consumption_file=consumption_file,
                          irradiance_file=irradiance_file,
                          panel_temperature_file=panel_temperature_file)
    #model.wind_speed = data_dict['wind_speed']
    model.irradiance = data_dict['irradiance']
    model.temperature = data_dict['temperature']
    model.consumption = cluster_hours_array(
        apply_oversizing(data_dict['consumption'], oversizing_percentage=oversizing_percentage),
        model.hours_per_timestep)
    assert len(model.consumption) == model.timesteps_number

    if plot_input is True:
        plot_input_data(consumption=model.consumption, wind_speed=model.wind_speed,
                        irradiance=model.irradiance, temperature=model.temperature)

    # FLAGS
    model.flags = {
        'solar_park': solar_park_flag,
        'battery': battery_flag,
        'existing_interconnection': existing_interconnection_flag
    }

    model.parameters = {
        'solar_park': solar_park_parameters,
        'battery': battery_parameters,
        'existing_interconnection': existing_interconnection_parameters
    }

    # MODULES
    model.consumption_expr = model.consumption
    for flag, flag_bool in model.flags.items():
        if flag_bool is True:
            if flag != 'ev':
                model = module_dict[flag](model,
                                          model.parameters[flag])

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
