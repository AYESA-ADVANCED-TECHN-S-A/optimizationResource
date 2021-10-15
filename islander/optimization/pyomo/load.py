import os
import numpy as np
import pandas as pd


def load_data(starting_day,
              hours: int,
              data_folder='data',
              consumption_file='consumption_hour.csv',
              wind_file='wind_50_hour.csv',
              temperature_irradiance_file='temperature_irradiance_hour.csv',
              domestic_consumption_percentage=0.2,
              industrial_consumption_percentage=0.3):
    """Load data and filter by starting day and number of hours. Timestep time is expected to be hours multiples"""
    if domestic_consumption_percentage + industrial_consumption_percentage > 1.0:
        raise ValueError("The sum of domestic_consumption_percentage and industrial_consumption_percentage should not"
                         " exceed the value 1.0, since they are percentages of the total consumption.")
    consumption = load_consumption(folder=data_folder,
                                   file=consumption_file,
                                   domestic_consumption_percentage=domestic_consumption_percentage,
                                   industrial_consumption_percentage=industrial_consumption_percentage)
    domestic_consumption = consumption[0].loc[starting_day:].values[:hours]
    industrial_consumption = consumption[1].loc[starting_day:].values[:hours]
    other_consumption = consumption[2].loc[starting_day:].values[:hours]
    wind_speed = load_wind(folder=data_folder,
                           file=wind_file).loc[starting_day:].values[:hours]
    irradiance = load_irradiance(folder=data_folder,
                                 file=temperature_irradiance_file).loc[starting_day:].values[
                 :hours]
    temperature = load_temperature(folder=data_folder,
                                   file=temperature_irradiance_file).loc[starting_day:].values[
                  :hours]
    return {'domestic_consumption': domestic_consumption,
            'industrial_consumption': industrial_consumption,
            'other_consumption': other_consumption,
            'wind_speed': wind_speed,
            'irradiance': irradiance,
            'temperature': temperature}


def cluster_hours_array(array, hours_per_timestep):
    indexes = list(range(0, len(array), hours_per_timestep))
    for idx in indexes[:-1]:
        array[idx] = np.sum(array[idx:idx + hours_per_timestep])
    array[indexes[-1]] = np.sum(array[indexes[-1]:len(array)])
    return array[indexes].tolist()


def disaggregate_hours(array, hours_per_timestep):
    array = np.repeat(array, hours_per_timestep) / hours_per_timestep
    return array


def load_wind(folder='data', file='wind_50_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['wind']


def load_consumption(folder='data', file='consumption_hour.csv', domestic_consumption_percentage=0.2,
                     industrial_consumption_percentage=0.3):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    if 'domestic_cons' and 'industrial_cons' in df.columns:
        return df['domenstic_cons'], df['industrial_cons'], df['other_cons']
    return df['cons'] * domestic_consumption_percentage, df['cons'] * industrial_consumption_percentage, \
           df['cons'] * (1.0 - domestic_consumption_percentage - industrial_consumption_percentage)


def load_temperature(folder='data', file='temperature_irradiance_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['temperature']


def load_irradiance(folder='data', file='temperature_irradiance_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['irradiance']
