from islander.optimization.genetic.ga import genetic_algorithm_pool, calculate_net
from islander.model.wind import get_wind_generation_parameter
from islander.plot.ga import plot_fitness, save_plot_results
import pandas as pd
import os
import numpy as np


def generate_consumption(hours, max_consumption=3000):
    """
    """
    y = (2 - np.cos(-hours * np.pi / 12)) / 3
    y += 0.05 * np.random.uniform(size=len(hours))
    consumption = max_consumption * y
    return consumption


def generate_irradiance(hours, max_irradiance=500):
    """
    Random irradiance per hour.
    """
    y = - np.cos(-hours * np.pi / 12)
    irradiance = max_irradiance * np.clip(y, a_min=0, a_max=1)
    return irradiance


def generate_temperature(hours, max_temp=25):
    """
    Random temperature per hour.
    """
    y = - np.cos(-hours * np.pi / 12)
    irradiance = max_temp * np.clip(y, a_min=-0.2, a_max=1)
    return irradiance


def generate_windspeed(hours, max_windspeed=19):
    """
    """
    y = np.ones_like(hours) + 0.5 * np.random.uniform(size=len(hours))
    wind_speed = max_windspeed * y
    return wind_speed


def load_wind(file='wind_50_hour.csv', folder='data'):
    wind_speed = pd.read_csv(os.path.join(folder, file),
                             sep=';',
                             header=0)['wind'].values
    return wind_speed


def load_temperature_irradiance(file='temperature_irradiance_hour.csv', folder='data'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';',
                     header=0)
    temperature = df['temperature'].values
    irradiance = df['irradiance'].values
    return temperature, irradiance


def load_consumption(file='consumption_hour.csv', folder='data'):
    consumption = pd.read_csv(os.path.join(folder, file),
                              sep=';',
                              header=0)['consumption'].values
    return consumption


if __name__ == '__main__':
    data_dict = dict()
    # Wind
    minimum_wind = 5.0
    optimal_wind = 18.91
    maximum_wind = 34.0
    data_dict['wind_speed'] = load_wind()
    data_dict['consumption'] = load_consumption()
    data_dict['temperature'], data_dict['irradiance'] = load_temperature_irradiance()
    data_dict['wind_generation_parameter'] = np.array([get_wind_generation_parameter(wind_speed=w_s,
                                                                                     minimum_wind=minimum_wind,
                                                                                     optimal_wind=optimal_wind,
                                                                                     maximum_wind=maximum_wind)
                                                       for w_s in data_dict['wind_speed']])
    # Solar
    FF = 0.8  # Form Factor, proportion
    I_sc_std = 10  # Per 1000 W/m2 irradiance
    V_oc_std = 100  # Per 25ºC
    T_onc = 20  # Nominal Temperature
    N = 100  # Number of panels
    P_max_pv = V_oc_std * I_sc_std * FF  # Just a panel
    data_dict['power_solar_pv'] = P_max_pv

    # Run genetic
    best_sample, best_fitness_array = genetic_algorithm_pool(data_dict=data_dict,
                                                             total_population=100,
                                                             iterations=10)
    # Print Net maximum and less value
    P_max_wind = best_sample['P_max_wind']
    N_solar = best_sample['N_solar']
    maximum_storage = best_sample['maximum_storage']
    net, storage_results = calculate_net(P_max_wind=P_max_wind,
                                         N_solar=N_solar,
                                         maximum_storage=maximum_storage,
                                         wind_speed=data_dict['wind_speed'],
                                         wind_generation_parameter=data_dict['wind_generation_parameter'],
                                         power_solar_pv=data_dict['power_solar_pv'],
                                         consumption=data_dict['consumption'])
    plot_fitness(best_fitness_array)
    save_plot_results(best_sample, data_dict, net, storage_results)
