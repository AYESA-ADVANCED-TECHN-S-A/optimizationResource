import os
import statistics

import pandas as pd


def load_wind(folder='data', file='wind_50_hour.csv', data_clustering=1):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    if data_clustering <= 0:
        raise ValueError("data_clustering should be a positive integer")
    elif data_clustering != 1:
        for i in range(0, len(df) // data_clustering):
            df['wind'][i * data_clustering] = statistics.mean(
                [df['wind'][data_clustering * i + j] for j in range(data_clustering)])
            indexes = [i * data_clustering for i in range(len(df) // data_clustering)]
        return df.iloc[indexes]['wind']
    return df['wind']  # .to_list()


def load_consumption(folder='data', file='consumption_hour.csv', data_clustering=1):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    if data_clustering <= 0:
        raise ValueError("data_clustering should be a positive integer")
    elif data_clustering != 1:
        for i in range(0, len(df) // data_clustering):
            df['cons'][i * data_clustering] = statistics.mean(
                [df['cons'][data_clustering * i + j] for j in range(data_clustering)])
            indexes = [i * data_clustering for i in range(len(df) // data_clustering)]
        return df.iloc[indexes]['cons']
    return df['cons']  # .to_list()


def load_temperature(folder='data', file='temperature_irradiance_hour.csv', data_clustering=1):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    if data_clustering <= 0:
        raise ValueError("data_clustering should be a positive integer")
    elif data_clustering != 1:
        for i in range(0, len(df) // data_clustering):
            df['temperature'][i * data_clustering] = statistics.mean(
                [df['temperature'][data_clustering * i + j] for j in range(data_clustering)])
            indexes = [i * data_clustering for i in range(len(df) // data_clustering)]
        return df.iloc[indexes]['temperature']
    return df['temperature']  # .to_list()


def load_irradiance(folder='data', file='temperature_irradiance_hour.csv', data_clustering=1):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    if data_clustering <= 0:
        raise ValueError("data_clustering should be a positive integer")
    elif data_clustering != 1:
        for i in range(0, len(df) // data_clustering):
            df['irradiance'][i * data_clustering] = statistics.mean(
                [df['irradiance'][data_clustering * i + j] for j in range(data_clustering)])
            indexes = [i * data_clustering for i in range(len(df) // data_clustering)]
        return df.iloc[indexes]['irradiance']
    return df['irradiance']  # .to_list()
