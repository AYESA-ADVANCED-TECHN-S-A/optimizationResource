from islander.optimization.pyomo.sizing.ev import add_ev
from islander.optimization.pyomo.load import load_data, apply_oversizing
from islander.optimization.pyomo.sizing.modules import *
from islander.plot.optimization import plot_input_data
import pandas as pd
import pyomo.environ as pyo
from islander.optimization.pyomo.sizing.save import get_table_results


def solve_model(model, solver='cplex', verbose=True, show_all_variables=True):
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
    if show_all_variables is True:
        model.display()

    model = get_table_results(model)
    return model, results


def csv_to_dataframe(csv_content):
    df = pd.read_csv(csv_content,
                     sep=';', index_col='date', parse_dates=True)
    return df


def check_interconnection_hydrogen_pvs(flags, parameters):
    """
    Checks the existence of interconnection when having hydrogen and PVs. If there isn't, one is added.
        Args:
            flags: dictionary with the devices flags information
            parameters: dictionary with the devices parameters information

        Returns:
            updated flags and parameters with interconnection
    """

    if flags['existing_interconnection'] is False and flags['new_interconnection'] is False:
        flags['existing_interconnection'] = True
        parameters['existing_interconnection'] = {"cable_size": 8, "net_cost": 0.11}

    return flags, parameters


def get_model(timesteps_number: int = 8760,
              hours_per_timestep=1,
              population_density=160,
              oversizing_percentage=0.1,
              plot_input=True,
              onshore_flag=True,
              onshore_parameters=dict(minimum_wind=5.0,
                                      optimal_wind=18.91,
                                      maximum_wind=34.0,
                                      single_turbine_power=1800.0,
                                      initial_installed_power=0.0,
                                      onshore_installation_cost=360000.0,
                                      onshore_maintenance_cost=0.001,
                                      onshore_installation_space=0.1,
                                      total_onshore_space=10000.0),
              offshore_floating_flag=True,
              offshore_floating_parameters=dict(minimum_wind=5.0,
                                                optimal_wind=18.91,
                                                maximum_wind=34.0,
                                                single_turbine_power=1800.0,
                                                initial_installed_power=0.0,
                                                offshore_floating_installation_cost=540000.0,
                                                offshore_floating_maintenance_cost=0.004,
                                                offshore_floating_installation_space=0.1,
                                                total_offshore_floating_space=10000.0),
              offshore_foundation_flag=True,
              offshore_foundation_parameters=dict(minimum_wind=5.0,
                                                  optimal_wind=18.91,
                                                  maximum_wind=34.0,
                                                  single_turbine_power=1800.0,
                                                  initial_installed_power=0.0,
                                                  offshore_foundation_installation_cost=720000.0,
                                                  offshore_foundation_maintenance_cost=0.003,
                                                  offshore_foundation_installation_space=0.1,
                                                  total_offshore_foundation_space=10000.0),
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
              prosumer_flag=True,
              prosumer_parameters=dict(panel_peak_power=0.25,  # kW
                                       guaranteed_minimum_performance=0.8,
                                       lifespan_years=25,
                                       stc_irradiance=1000.0,
                                       stc_temperature=25.0,
                                       temperature_coefficient_gamma=0.0,
                                       initial_installed_power=0.0,
                                       initial_installed_batteries=0.0,
                                       initial_stored_energy=0.0,
                                       battery_prosumer_efficiency=1.0,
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
              battery_parameters=dict(lithium_charging_efficiency=1.0,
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
                                                       net_cost=0.05),
              new_interconnection_flag=True,
              new_interconnection_parameters=dict(cable_size=10000.0,  # from Q&A
                                                  installation_cost=10000.0,
                                                  net_cost=0.05),
              ev_flag=True,
              ev_parameters=dict(solver='cplex',
                                 verbose=True,
                                 activate_tourists=True,
                                 battery_capacity=60.0,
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
              data_df=None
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
    model.starting_day = data_df.index[0]
    model.timesteps_number = timesteps_number
    model.timesteps_range = pyo.RangeSet(0, model.timesteps_number - 1)  # Behaviour similar to range
    model.hours_per_timestep = hours_per_timestep
    model.population_density = population_density

    data_dict = load_data(data_df.index[0],
                          hours=timesteps_number * hours_per_timestep, dataframe=data_df)

    model.wind_speed = data_dict['wind_speed']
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
        'onshore': onshore_flag,
        'offshore_floating': offshore_floating_flag,
        'offshore_foundation': offshore_foundation_flag,
        'solar_park': solar_park_flag,
        'prosumer': prosumer_flag,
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
        'battery': battery_parameters,
        'hydrogen': hydrogen_parameters,
        'existing_interconnection': existing_interconnection_parameters,
        'new_interconnection': new_interconnection_parameters
    }

    # Introduces interconnection with default values if there is not one when having hydrogen and PVs
    if model.flags['hydrogen'] and model.flags['solar_park']:
        model.flags, model.parameters = check_interconnection_hydrogen_pvs(flags=model.flags,
                                                                           parameters=model.parameters)

    # MODULES
    model.consumption_expr = model.consumption
    model.consumption_expr_ev = model.consumption  # todo auxiliar para graficas
    if ev_flag is True:
        model = add_ev(model=model,
                       ev_parameters=ev_parameters,
                       dataframe=data_df)

        model.consumption_expr_ev = model.consumption_expr  # todo auxiliar para graficas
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
