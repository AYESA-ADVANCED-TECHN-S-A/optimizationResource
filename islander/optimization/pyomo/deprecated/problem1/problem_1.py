import pandas as pd
import pyomo.environ as pyo
import os
from pyomo.core import inequality

from islander.optimization.pyomo.deprecated.island_sizing import get_abstract_model, save_sizing_results, save_operational_results


def consumption_rule(model, t):
    """Constraint of the consumption demand"""
    return inequality(- 0.001, model.hours_per_timestep * (
                model.consumption[t] - model.lithium_net[t] + model.hydrogen_charging[t] - (
                model.pv_generation[t] * model.number_of_panels +
                model.wind_coefficient[t] * model.wind_speed[t] *
                model.max_installed_wind) - model.hydrogen_discharging[t]), 0.001)


def get_model_1(starting_day=pd.to_datetime('2018-01-01'),
                timesteps_number: int = 8760,
                hours_per_timestep=1,
                plot_input=True,
                wind_parameters=dict(minimum_wind=5.0,
                                     optimal_wind=18.91,
                                     maximum_wind=34.0,
                                     initial_installed_wind_power=0.0),
                solar_parameters=dict(I_sc_std=10,  # Per 1000 W/m2 irradiance
                                      V_oc_std=100,  # Per 25ºC
                                      T_onc=20,  # Nominal Temperature
                                      FF=0.8,  # Form Factor
                                      A=1.0,
                                      initial_installed_panels=0),
                battery_parameters=dict(lithium_charging_efficiency=0.7,
                                        lithium_discharging_efficiency=1.0 / 0.9,
                                        hydrogen_charging_efficiency=0.47,
                                        hydrogen_discharging_efficiency=1.0 / 0.65,
                                        initial_stored_energy=0.0,
                                        initial_stored_hydrogen=0.0,
                                        lithium_self_consumption_coeff=0.99,
                                        lithium_min_power=-5000.0,
                                        lithium_max_power=5000.0,
                                        pci_h2=33.33),
                cost_parameters=dict(wind_cost=0.02,
                                     solar_cost=0.01,
                                     battery_cost=0.002,
                                     electrolizer_cost=0.019,
                                     fuel_cell_cost=0.025,
                                     hydrogen_tank_cost=0.0003),
                data_folder='data',
                consumption_file='consumption_hour.csv',
                wind_file='wind_50_hour.csv',
                temperature_irradiance_file='temperature_irradiance_hour.csv'
                ):
    model = get_abstract_model(starting_day=starting_day,
                               timesteps_number=timesteps_number,
                               hours_per_timestep=hours_per_timestep,
                               plot_input=plot_input,
                               wind_parameters=wind_parameters,
                               solar_parameters=solar_parameters,
                               battery_parameters=battery_parameters,
                               cost_parameters=cost_parameters,
                               data_folder=data_folder,
                               consumption_file=consumption_file,
                               wind_file=wind_file,
                               temperature_irradiance_file=temperature_irradiance_file
                               )

    model.consumption_constraint = pyo.Constraint(model.timesteps, rule=consumption_rule)
    # OBJECTIVE
    model.obj = pyo.Objective(
        expr=model.wind_cost * model.max_installed_wind +
             model.solar_cost * model.number_of_panels * model.FF * model.V_oc_std * model.I_sc_std +
             model.battery_cost * model.battery_size +
             model.hydrogen_tank_cost * model.hydrogen_size * model.pci_h2 +
             model.fuel_cell_cost * model.fuel_cell_size +
             model.electrolizer_cost * model.electrolizer_size,
        sense=pyo.minimize)

    return model


def save_sizing_results_problem_1(model, hours_per_timestep=1, starting_day=pd.to_datetime('2019-01-01'),
                                  folder=os.path.join('optimization_results',
                                                      'sizing_optimization'),
                                  filename='Table_of_sizing_results_problem_1'):
    model.table_of_sizing_results['Objective'] = pyo.value(model.obj)
    if hours_per_timestep <= 0:
        raise ValueError("hours_per_timestep should be a positive integer")
    if hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(hours_per_timestep)
    save_sizing_results(model=model, starting_day=starting_day, folder=folder, filename=filename)


def save_operational_results_problem_1(model, hours_per_timestep=1, starting_day=pd.to_datetime('2019-01-01'),
                                       folder=os.path.join('optimization_results',
                                                           'sizing_optimization'),
                                       filename='Table_of_operational_results_problem_1'):
    if hours_per_timestep <= 0:
        raise ValueError("hours_per_timestep should be a positive integer")
    if hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(hours_per_timestep)
    save_operational_results(model=model, starting_day=starting_day, folder=folder, filename=filename)
