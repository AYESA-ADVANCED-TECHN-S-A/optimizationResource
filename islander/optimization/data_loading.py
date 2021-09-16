import os
import statistics

import pandas as pd


def cluster_hours(df, column, data_clustering):
    indexes = list(range(0, len(df), data_clustering))
    df_column = df[column]
    for idx in indexes[:-1]:
        df_column.iloc[idx] = \
            statistics.mean(df_column[idx:idx + data_clustering])
    df_column.iloc[indexes[-1]] = \
        statistics.mean(df_column[indexes[-1]:len(df)])
    return df.iloc[indexes][column]


def load_wind(folder='data', file='wind_50_hour.csv', data_clustering=1):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    if data_clustering <= 0:
        raise ValueError("data_clustering should be a positive integer")
    elif data_clustering != 1:
        return cluster_hours(df, 'wind', data_clustering)
    return df['wind']


def load_consumption(folder='data', file='consumption_hour.csv', data_clustering=1):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    if data_clustering <= 0:
        raise ValueError("data_clustering should be a positive integer")
    elif data_clustering != 1:
        return cluster_hours(df, 'cons', data_clustering)
    return df['cons']


def load_temperature(folder='data', file='temperature_irradiance_hour.csv', data_clustering=1):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    if data_clustering <= 0:
        raise ValueError("data_clustering should be a positive integer")
    elif data_clustering != 1:
        return cluster_hours(df, 'temperature', data_clustering)
    return df['temperature']


def load_irradiance(folder='data', file='temperature_irradiance_hour.csv', data_clustering=1):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    if data_clustering <= 0:
        raise ValueError("data_clustering should be a positive integer")
    elif data_clustering != 1:
        return cluster_hours(df, 'irradiance', data_clustering)
    return df['irradiance']
