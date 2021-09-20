import os
import numpy as np
import pandas as pd


def cluster_hours_array(array, hours_per_timestep):
    indexes = list(range(0, len(array), hours_per_timestep))
    for idx in indexes[:-1]:
        array[idx] = np.sum(array[idx:idx + hours_per_timestep])
    array[indexes[-1]] = np.sum(array[indexes[-1]:len(array)])
    return array[indexes].tolist()


def load_wind(folder='data', file='wind_50_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['wind']


def load_consumption(folder='data', file='consumption_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['cons']


def load_temperature(folder='data', file='temperature_irradiance_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['temperature']


def load_irradiance(folder='data', file='temperature_irradiance_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['irradiance']
