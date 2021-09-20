import os

import pandas as pd
import pyomo.environ as pyo

from pyomo.core import inequality

from islander.optimization.pyomo.deprecated.island_sizing import save_sizing_results, save_operational_results
from islander.optimization.pyomo.deprecated.problem2.problem_2 import get_model_2


def consumption_rule(model, t):
    """Constraint of the consumption demand"""
    return inequality(- 0.001,
                      model.hours_per_timestep * (
                              model.consumption[t] + model.lithium_charging[t] + model.hydrogen_charging[t] +
                              model.exportation[t] - model.pv_generation[t] * model.number_of_panels -
                              model.wind_coefficient[t] * model.wind_speed[t] * model.max_installed_wind -
                              model.lithium_discharging[t] -
                              model.hydrogen_discharging[t] - model.importation[t]), 0.001)


def interconnection_rule(model, t):
    return (model.importation[t] + model.exportation[t]) / model.hours_per_timestep <= model.cable_size


def get_model_2_3(starting_day=pd.to_datetime('2018-01-01'),
                  timesteps_number: int = 8760,
                  hours_per_timestep=1,
                  plot_input=True,
                  wind_parameters=dict(minimum_wind=5.0,
                                       optimal_wind=18.91,
                                       maximum_wind=34.0),
                  solar_parameters=dict(I_sc_std=10,  # Per 1000 W/m2 irradiance
                                        V_oc_std=100,  # Per 25ºC
                                        T_onc=20,  # Nominal Temperature
                                        FF=0.8,  # Form Factor
                                        A=1.0),
                  battery_parameters=dict(lithium_charging_efficiency=0.7,
                                          lithium_discharging_efficiency=1.0 / 0.9,
                                          hydrogen_charging_efficiency=0.47,
                                          hydrogen_discharging_efficiency=1.0 / 0.65,
                                          initial_stored_energy=0.0,
                                          initial_stored_hydrogen=0.0,
                                          lithium_self_consumption_coeff=0.99,
                                          pci_h2=33.33),
                  interconnection_parameters=dict(cable_size=10000),
                  cost_parameters=dict(wind_cost=0.02,
                                       solar_cost=0.01,
                                       battery_cost=0.002,
                                       electrolizer_cost=0.019,
                                       fuel_cell_cost=0.025,
                                       hydrogen_tank_cost=0.0003,
                                       importation_cost=0.4,
                                       exportation_cost=0),
                  data_folder='data',
                  consumption_file='consumption_hour.csv',
                  wind_file='wind_50_hour.csv',
                  temperature_irradiance_file='temperature_irradiance_hour.csv'):
    model = get_model_2(starting_day=starting_day,
                        timesteps_number=timesteps_number,
                        hours_per_timestep=hours_per_timestep,
                        plot_input=plot_input,
                        wind_parameters=wind_parameters,
                        solar_parameters=solar_parameters,
                        battery_parameters=battery_parameters,
                        interconnection_parameters=interconnection_parameters,
                        cost_parameters=cost_parameters,
                        data_folder=data_folder,
                        consumption_file=consumption_file,
                        wind_file=wind_file,
                        temperature_irradiance_file=temperature_irradiance_file
                        )
    # COSTS
    model.importation_cost = cost_parameters['importation_cost']
    model.exportation_cost = cost_parameters['exportation_cost']

    # VARIABLES
    model.importation = pyo.Var(model.timesteps, within=pyo.NonNegativeReals)
    model.exportation = pyo.Var(model.timesteps, within=pyo.NonNegativeReals)

    # CONSTRAINTS
    model.consumption_constraint = pyo.Constraint(model.timesteps, rule=consumption_rule)
    model.interconnection_constraint = pyo.Constraint(model.timesteps, rule=interconnection_rule)

    # OBJECTIVE
    model.obj = pyo.Objective(
        expr=model.wind_cost * model.max_installed_wind +
             model.solar_cost * model.number_of_panels * model.FF * model.V_oc_std * model.I_sc_std +
             model.battery_cost * model.battery_size +
             model.hydrogen_tank_cost * model.hydrogen_size +
             model.fuel_cell_cost * model.fuel_cell_size +
             model.electrolizer_cost * model.electrolizer_size + model.hours_per_timestep * (
                     model.importation_cost * sum(
                 model.importation[t] for t in model.timesteps) - model.exportation_cost * sum(
                 model.exportation[t] for t in model.timesteps)),
        sense=pyo.minimize)

    return model


def save_sizing_results_problem_2_proposal_3(model, hours_per_timestep=1, starting_day=pd.to_datetime('2019-01-01'),
                                             folder=os.path.join('optimization_results',
                                                                 'sizing_optimization'),
                                             filename='Table_of_sizing_results_problem_2_proposal_3'):
    model.table_of_sizing_results['Objective'] = pyo.value(model.obj)
    if hours_per_timestep <= 0:
        raise ValueError("hours_per_timestep should be a positive integer")
    if hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(hours_per_timestep)
    save_sizing_results(model=model, starting_day=starting_day, folder=folder, filename=filename)


def save_operational_results_problem_2_proposal_3(model, hours_per_timestep=1,
                                                  starting_day=pd.to_datetime('2019-01-01'),
                                                  folder=os.path.join('optimization_results',
                                                                      'sizing_optimization'),
                                                  filename='Table_of_operational_results_problem_2_proposal_3'):
    model.table_of_operational_results['Import'] = [model.hours_per_timestep * pyo.value(model.importation[t]) for t in
                                                    model.timesteps]
    model.table_of_operational_results['Export'] = [model.hours_per_timestep * pyo.value(model.exportation[t]) for t in
                                                    model.timesteps]
    if hours_per_timestep <= 0:
        raise ValueError("hours_per_timestep should be a positive integer")
    if hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(hours_per_timestep)
    save_operational_results(model=model, starting_day=starting_day, folder=folder, filename=filename)
