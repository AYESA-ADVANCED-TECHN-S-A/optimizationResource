from islander.model.pv import get_power_pv, get_power_pv_kw, get_intesity_short_circuit, \
    get_cell_temperature, get_voltage_open_circuit
from islander.model.wind import get_wind_generation_parameter
from islander.optimization.data_loading import load_consumption, load_wind, load_irradiance, load_temperature
from islander.plot.sizing_optimization import plot_input_data
import os
import pandas as pd
import pyomo.environ as pyo
import datetime as dt


def lithium_auxiliary_1_rule(model, t):
    return model.lithium_auxiliary[t] - model.lithium_max_power * model.lithium_boolean[t] <= 0.0


def lithium_auxiliary_2_rule(model, t):
    return - model.lithium_auxiliary[t] + model.lithium_min_power * model.lithium_boolean[t] <= 0.0


def lithium_auxiliary_3_rule(model, t):
    return - model.lithium_net[t] + model.lithium_auxiliary[t] - model.lithium_min_power * model.lithium_boolean[
        t] <= - model.lithium_min_power


def lithium_auxiliary_4_rule(model, t):
    return model.lithium_net[t] - model.lithium_auxiliary[t] + model.lithium_max_power * model.lithium_boolean[
        t] <= model.lithium_max_power


def lithium_auxiliary_5_rule(model, t):
    return - model.lithium_net[t] - model.lithium_min_power * model.lithium_boolean[t] <= - model.lithium_min_power


def lithium_auxiliary_6_rule(model, t):
    return model.lithium_net[t] - model.lithium_max_power * model.lithium_boolean[t] <= 0.0


# -stored energy:
# def positive_lithium_storage_rule(model, t):
#     return 0.0 <= model.lithium_charging_efficiency * sum(
#         [model.lithium_charging[i] for i in range(t)]) - model.lithium_discharging_efficiency * sum(
#         [model.lithium_discharging[i] for i in range(t)])

def positive_lithium_storage_rule(model, t):
    return (- model.lithium_charging_efficiency * sum([model.lithium_net[i] for i in range(t)]) + (
            model.lithium_charging_efficiency - model.lithium_discharging_efficiency) * sum(
        [model.lithium_auxiliary[i] for i in range(t)])) >= 0.0


# def max_lithium_storage_rule(model, t):
#     return model.battery_size >= model.hours_per_timestep * (model.lithium_charging_efficiency * sum(
#         [model.lithium_charging[i] for i in range(t)]) - model.lithium_discharging_efficiency * sum(
#         [model.lithium_discharging[i] for i in range(t)]))

def max_lithium_storage_rule(model, t):
    return model.battery_size >= (
            - model.lithium_charging_efficiency * sum([model.lithium_net[i] for i in range(t)]) + (
            model.lithium_charging_efficiency - model.lithium_discharging_efficiency) * sum(
        [model.lithium_auxiliary[i] for i in range(t)]))


def positive_hydrogen_storage_rule(model, t):
    return 0.0 <= model.hydrogen_charging_efficiency * sum(
        [model.hydrogen_charging[i] for i in range(t)]) - model.hydrogen_discharging_efficiency * sum(
        [model.hydrogen_discharging[i] for i in range(t)])


def max_hydrogen_storage_rule(model, t):
    return model.hydrogen_size * model.pci_h2 >= model.hours_per_timestep * (model.hydrogen_charging_efficiency * sum(
        [model.hydrogen_charging[i] for i in range(t)]) - model.hydrogen_discharging_efficiency * sum(
        [model.hydrogen_discharging[i] for i in range(t)]))


# -energy flow:
# def lithium_energy_flow_rule(model, t):
#     return model.lithium_net[t] * model.lithium_discharging_efficiency <= \
#            model.lithium_self_consumption_coeff * (model.lithium_charging_efficiency * sum(
#         [model.lithium_charging[i] for i in range(t)]) - model.lithium_discharging_efficiency * sum(
#         [model.lithium_discharging[i] for i in range(t)]))

def lithium_energy_flow_rule(model, t):
    return model.lithium_net[t] * model.lithium_discharging_efficiency <= (
            - model.lithium_charging_efficiency * sum([model.lithium_net[i] for i in range(t)]) + (
            model.lithium_charging_efficiency - model.lithium_discharging_efficiency) * sum(
        [model.lithium_auxiliary[i] for i in range(t)]))


def hydrogen_energy_flow_rule(model, t):
    return model.hydrogen_discharging[t] * model.hydrogen_discharging_efficiency <= \
           model.hydrogen_charging_efficiency * sum(
        [model.hydrogen_charging[i] for i in range(t)]) - model.hydrogen_discharging_efficiency * sum(
        [model.hydrogen_discharging[i] for i in range(t)])


# Discharge cycle rule
def lithium_discharge_cycle_rule(model, t):
    return sum([model.lithium_auxiliary[t + i] for i in range(24)]) <= model.battery_size


def lithium_max_power_rule(model, t):
    return pyo.inequality(model.lithium_min_power, model.lithium_net[t], model.lithium_max_power)


# -size of the h2 components
def electrolizer_size_rule(model, t):
    return model.hydrogen_charging_efficiency * model.hydrogen_charging[t] <= model.electrolizer_size


def fuel_cell_size_rule(model, t):
    return model.hydrogen_discharging_efficiency * model.hydrogen_discharging[t] <= model.fuel_cell_size


def load_data(starting_day,
              timesteps_number: int,
              hours_per_timestep=1,
              data_folder='data',
              consumption_file='consumption_hour.csv',
              wind_file='wind_50_hour.csv',
              temperature_irradiance_file='temperature_irradiance_hour.csv'):
    """Load data and filter by starting day and timesteps number"""
    consumption = load_consumption(folder=data_folder,
                                   file=consumption_file,
                                   data_clustering=hours_per_timestep).loc[starting_day:].values[
                  :timesteps_number].tolist()
    wind_speed = load_wind(folder=data_folder,
                           file=wind_file,
                           data_clustering=hours_per_timestep).loc[starting_day:].values[:timesteps_number].tolist()
    irradiance = load_irradiance(folder=data_folder,
                                 file=temperature_irradiance_file,
                                 data_clustering=hours_per_timestep).loc[starting_day:].values[
                 :timesteps_number].tolist()
    temperature = load_temperature(folder=data_folder,
                                   file=temperature_irradiance_file,
                                   data_clustering=hours_per_timestep).loc[starting_day:].values[
                  :timesteps_number].tolist()
    return {'consumption': consumption,
            'wind_speed': wind_speed,
            'irradiance': irradiance,
            'temperature': temperature}


def get_abstract_model(starting_day=pd.to_datetime('2018-01-01'),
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
                                            hydrogen_tank_cost=0.0003,
                                            importation_cost=0.4,
                                            exportation_cost=0),
                       data_folder='data',
                       consumption_file='consumption_hour.csv',
                       wind_file='wind_50_hour.csv',
                       temperature_irradiance_file='temperature_irradiance_hour.csv'
                       ):
    """Return the model"""
    model = pyo.ConcreteModel()

    # PARAMETERS
    model.timesteps_number = timesteps_number  # 336 -- TO MODIFY IN ORDER TO CHANGE THE LENGTH OF THE TIMESERIES
    model.timesteps = range(model.timesteps_number)
    model.timesteps_range = pyo.RangeSet(model.timesteps_number - 1)
    model.hours_per_timestep = hours_per_timestep

    data_dict = load_data(starting_day=starting_day,
                          timesteps_number=timesteps_number,
                          hours_per_timestep=model.hours_per_timestep,
                          data_folder=data_folder,
                          consumption_file=consumption_file,
                          wind_file=wind_file,
                          temperature_irradiance_file=temperature_irradiance_file)
    model.consumption = data_dict['consumption']
    model.wind_speed = data_dict['wind_speed']
    model.irradiance = data_dict['irradiance']
    model.temperature = data_dict['temperature']

    if plot_input is True:
        plot_input_data(consumption=model.consumption, wind_speed=model.wind_speed,
                        irradiance=model.irradiance, temperature=model.temperature)

    # wind:
    model.wind_coefficient = [get_wind_generation_parameter(wind_speed=model.wind_speed[i],
                                                            minimum_wind=wind_parameters['minimum_wind'],
                                                            optimal_wind=wind_parameters['optimal_wind'],
                                                            maximum_wind=wind_parameters['maximum_wind'])
                              for i in model.timesteps]

    # solar:
    model.I_sc_std = solar_parameters['I_sc_std']
    model.V_oc_std = solar_parameters['V_oc_std']
    model.T_onc = solar_parameters['T_onc']
    model.FF = solar_parameters['FF']
    model.A = solar_parameters['A']

    I_sc_g = [get_intesity_short_circuit(G=G,
                                         I_sc_std=model.I_sc_std)
              for G in model.irradiance]

    T_c = [get_cell_temperature(T_amb=T,
                                G=G,
                                T_onc=model.T_onc)
           for T, G in zip(model.temperature, model.irradiance)]
    V_oc = [get_voltage_open_circuit(T_onc=model.T_onc,
                                     V_oc_std=model.V_oc_std,
                                     T_c=T_cell)
            for T_cell in T_c]

    model.pv_generation = [get_power_pv_kw(short_circuit_current=i,
                                           open_circuit_voltage=v,
                                           form_factor=model.FF)
                           for i, v in zip(I_sc_g, V_oc)]

    # batteries:
    model.lithium_charging_efficiency = battery_parameters['lithium_charging_efficiency']
    model.lithium_discharging_efficiency = battery_parameters['lithium_discharging_efficiency']
    model.hydrogen_charging_efficiency = battery_parameters['hydrogen_charging_efficiency']
    model.hydrogen_discharging_efficiency = battery_parameters['hydrogen_discharging_efficiency']
    model.initial_stored_energy = battery_parameters['initial_stored_energy']
    model.initial_stored_hydrogen = battery_parameters['initial_stored_hydrogen']
    model.lithium_self_consumption_coeff = battery_parameters['lithium_self_consumption_coeff']
    model.pci_h2 = battery_parameters['pci_h2']

    model.lithium_max_power = battery_parameters['lithium_max_power']
    model.lithium_min_power = battery_parameters['lithium_min_power']

    # costs:
    model.wind_cost = cost_parameters['wind_cost']
    model.solar_cost = cost_parameters['solar_cost']
    model.battery_cost = cost_parameters['battery_cost']
    model.electrolizer_cost = cost_parameters['electrolizer_cost']
    model.fuel_cell_cost = cost_parameters['fuel_cell_cost']
    model.hydrogen_tank_cost = cost_parameters['hydrogen_tank_cost']

    # VARIABLES
    # wind:
    model.max_installed_wind = pyo.Var(within=pyo.NonNegativeReals)
    # solar:
    model.number_of_panels = pyo.Var(within=pyo.NonNegativeIntegers)
    # batteries:
    model.battery_size = pyo.Var(within=pyo.NonNegativeReals)
    model.hydrogen_size = pyo.Var(within=pyo.NonNegativeReals)
    model.electrolizer_size = pyo.Var(within=pyo.NonNegativeReals)
    model.fuel_cell_size = pyo.Var(within=pyo.NonNegativeReals)
    model.lithium_charging = pyo.Var(model.timesteps, within=pyo.NonNegativeReals)
    model.lithium_discharging = pyo.Var(model.timesteps, within=pyo.NonNegativeReals)
    model.hydrogen_charging = pyo.Var(model.timesteps, within=pyo.NonNegativeReals)
    model.hydrogen_discharging = pyo.Var(model.timesteps, within=pyo.NonNegativeReals)

    model.lithium_net = pyo.Var(model.timesteps)
    model.lithium_auxiliary = pyo.Var(model.timesteps, within=pyo.NonNegativeReals)
    model.lithium_boolean = pyo.Var(model.timesteps, within=pyo.Boolean)

    # CONSTRAINTS
    # Hardcoded, since there are maximum values that are expected not to fulfill
    # wind:
    model.wind_constraint = pyo.Constraint(
        expr=pyo.inequality(wind_parameters['initial_installed_wind_power'], model.max_installed_wind, 50000000.0))
    # solar:
    model.solar_constraint = pyo.Constraint(
        expr=pyo.inequality(solar_parameters['initial_installed_panels'], model.number_of_panels, 500000))
    model.battery_upperbound_constraint = pyo.Constraint(expr=model.battery_size <= 500000000.0)
    model.hydrogen_upperbound_constraint = pyo.Constraint(expr=model.hydrogen_size <= 500000000.0)

    # battery boolean linearization
    model.lithium_auxiliary_1_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_1_rule)
    model.lithium_auxiliary_2_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_2_rule)
    model.lithium_auxiliary_3_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_3_rule)
    model.lithium_auxiliary_4_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_4_rule)
    model.lithium_auxiliary_5_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_5_rule)
    model.lithium_auxiliary_6_constraint = pyo.Constraint(model.timesteps_range, rule=lithium_auxiliary_6_rule)

    model.positive_lithium_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                               rule=positive_lithium_storage_rule)

    model.max_lithium_storage_constraint = pyo.Constraint(model.timesteps_range, rule=max_lithium_storage_rule)

    model.positive_hydrogen_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                rule=positive_hydrogen_storage_rule)

    model.max_hydrogen_storage_constraint = pyo.Constraint(model.timesteps_range, rule=max_hydrogen_storage_rule)

    model.lithium_energy_flow_constraint = pyo.Constraint(model.timesteps, rule=lithium_energy_flow_rule)

    model.hydrogen_energy_flow_constraint = pyo.Constraint(model.timesteps, rule=hydrogen_energy_flow_rule)

    model.lithium_power_constraint = pyo.Constraint(model.timesteps, rule=lithium_max_power_rule)

    model.lithium_discharge_cycle_constraint = pyo.Constraint(pyo.RangeSet(model.timesteps_number - 24),
                                                              rule=lithium_discharge_cycle_rule)

    model.electrolizer_size_constraint = pyo.Constraint(model.timesteps, rule=electrolizer_size_rule)

    model.fuel_cell_size_constraint = pyo.Constraint(model.timesteps, rule=fuel_cell_size_rule)

    model.eta = []
    for t in model.timesteps:
        if model.irradiance[t] > 1.0:
            model.eta.append(model.pv_generation[t] / (model.irradiance[t] * model.A))

    return model


def solve_model(model, verbose=True):
    # SOLVER
    # opt = pyo.SolverFactory('mindtpy')
    # results = opt.solve(model, mip_solver='glpk', nlp_solver='ipopt', tee=True)
    opt = pyo.SolverFactory('cbc')
    results = opt.solve(model, tee=verbose)
    # results.write()
    if verbose is True:
        model.display()

    model.table_of_sizing_results = {
        'P_p_SOLAR': [
            model.I_sc_std * model.V_oc_std * model.FF * pyo.value(model.number_of_panels)],
        'P_max_WIND': [pyo.value(model.max_installed_wind)],
        'T_BATTERY': [pyo.value(model.battery_size)],
        'V_H2VESSEL': [pyo.value(model.hydrogen_size)],
        'B_FC_max': [pyo.value(model.fuel_cell_size)],
        'B_E_max': [pyo.value(model.electrolizer_size)],
        'ղ_PV': [sum(model.eta) / float(len(model.eta))],
        'm_E_max': [pyo.value(model.electrolizer_size) / model.pci_h2],
        'm_FC_max': [pyo.value(model.fuel_cell_size) / model.pci_h2]
    }
    model.table_of_operational_results = {
        'D': model.consumption,
        'G': model.irradiance,
        'T_amb': model.temperature,
        'W_s': model.wind_speed,
        'PM': [model.hours_per_timestep * model.pv_generation[i] * pyo.value(model.number_of_panels) for i in
               model.timesteps],
        'P_w': [model.hours_per_timestep * model.wind_coefficient[t] * model.wind_speed[t] * pyo.value(
            model.max_installed_wind) for t in
                model.timesteps],
        'B_k': [
            model.hours_per_timestep * (- pyo.value(model.lithium_net[i]))
            for i in
            model.timesteps],
        'E_k': [model.hours_per_timestep * (
                - pyo.value(model.lithium_net[i]) * model.lithium_charging_efficiency + pyo.value(
            model.lithium_auxiliary[i]) * (model.lithium_charging_efficiency - model.lithium_discharging_efficiency))
                for i in model.timesteps],
        'E_k_max': [model.hours_per_timestep * (
                - model.lithium_charging_efficiency * sum([pyo.value(model.lithium_net[i]) for i in range(t)]) + (
                model.lithium_charging_efficiency - model.lithium_discharging_efficiency) * sum(
            [pyo.value(model.lithium_auxiliary[i]) for i in range(t)])) for t in model.timesteps],
        'B_H2': [model.hours_per_timestep * (
                pyo.value(model.hydrogen_charging[i]) - pyo.value(model.hydrogen_discharging[i])) for i in
                 model.timesteps],
        'E_H2': [model.hours_per_timestep * (
                pyo.value(model.hydrogen_charging[i]) * model.hydrogen_charging_efficiency - pyo.value(
            model.hydrogen_discharging[i]) * model.hydrogen_discharging_efficiency) for i in model.timesteps],
        'm_E': [model.hours_per_timestep * pyo.value(
            model.hydrogen_charging[i]) * model.hydrogen_charging_efficiency / model.pci_h2 for i in
                model.timesteps],
        'm_FC': [model.hours_per_timestep * pyo.value(
            model.hydrogen_discharging[i]) * model.hydrogen_discharging_efficiency / model.pci_h2 for
                 i in model.timesteps],
        'E_H2_max': [model.hours_per_timestep * (model.hydrogen_charging_efficiency * sum(
            [pyo.value(model.hydrogen_charging[i]) for i in
             range(t)]) - model.hydrogen_discharging_efficiency * sum(
            [pyo.value(model.hydrogen_discharging[i]) for i in range(t)])) for t in model.timesteps]
    }
    return model, results


def save_sizing_results(model, starting_day=pd.to_datetime('2019-01-01'),
                        folder=os.path.join('optimization_results',
                                            'sizing_optimization'),
                        filename='Table_of_sizing_results'):
    os.makedirs(folder, exist_ok=True)
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_day.date()) + '_length_' + str(
        model.timesteps_number) + '.csv'
    table_of_sizing_results_df = pd.DataFrame(model.table_of_sizing_results)
    table_of_sizing_results_df.to_csv(
        os.path.abspath(os.path.join(folder, filename)),
        index=False, sep=';', decimal=',')


def save_operational_results(model, starting_day=pd.to_datetime('2019-01-01'),
                             folder=os.path.join('optimization_results',
                                                 'sizing_optimization'),
                             filename='Table_of_operational_results'):
    os.makedirs(folder, exist_ok=True)
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_day.date()) + '_length_' + str(
        model.timesteps_number) + '.csv'
    table_of_operational_results_df = pd.DataFrame(model.table_of_operational_results)
    table_of_operational_results_df.to_csv(
        os.path.abspath(os.path.join(folder, filename)),
        index=False, sep=';', decimal=',')
