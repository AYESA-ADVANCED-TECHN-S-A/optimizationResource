import os
import numpy as np
import pandas as pd


def load_scheduling_data(starting_day,
                         hours: int,
                         data_folder='data',
                         consumption_file='Consumption_constant_100.csv',
                         renewable_energy_file='RenewableEnergy_constant_200.csv',
                         energy_cost_file='energyCost.csv'
                         ):
    """Load data and filter by starting day and number of hours. Timestep time is expected to be hours multiples"""

    if not os.path.isfile(os.path.join(data_folder, renewable_energy_file)):
        raise ValueError("Renewable energy file missing")
    if not os.path.isfile(os.path.join(data_folder, consumption_file)):
        raise ValueError("Consumption file missing")
    if not os.path.isfile(os.path.join(data_folder, energy_cost_file)):
        raise ValueError("Energy cost file missing")

    consumption = load_consumption_scheduling(folder=data_folder,
                                              file=consumption_file).loc[starting_day:].values[:hours]
    renewable_energy = load_renewable_energy_scheduling(folder=data_folder,
                                                        file=renewable_energy_file).loc[starting_day:].values[:hours]

    energy_cost = load_energy_cost_scheduling(folder=data_folder,
                                              file=energy_cost_file).loc[starting_day:].values[:hours]

    return {'consumption': consumption,
            'renewable_energy': renewable_energy,
            'energy_cost': energy_cost
            }


def load_scheduling_data_forecast(data_folder,
                                  consumption_file,
                                  energy_cost_file,
                                  consumption_forecast,
                                  energy_cost_forecast,
                                  forecast_skip_hours=0
                                  ):
    """Using to read data files and forecast"""

    if not os.path.isfile(os.path.join(data_folder, consumption_file)):
        raise ValueError("Consumption file missing")
    if not os.path.isfile(os.path.join(data_folder, energy_cost_file)):
        raise ValueError("Energy cost file missing")
    if not os.path.isfile(os.path.join(data_folder, consumption_forecast)):
        raise ValueError("Consumption forecast missing")
    if not os.path.isfile(os.path.join(data_folder, energy_cost_forecast)):
        raise ValueError("Energy cost forecast missing")

    forecast_date = load_forecast_date(folder=data_folder, forecast=consumption_forecast,
                                       forecast_skip_hours=forecast_skip_hours)
    f_date = pd.to_datetime(forecast_date)

    consumption = load_file(folder=data_folder, file=consumption_file).loc[:].values[:]
    energy_cost = load_file(folder=data_folder, file=energy_cost_file).loc[:].values[:]

    forecast_consumption = load_file(folder=data_folder, file=consumption_forecast).loc[f_date:].values[:]
    forecast_energy_cost = load_file(folder=data_folder, file=energy_cost_forecast).loc[f_date:].values[:]

    return {'consumption': consumption,
            'energy_cost': energy_cost,
            'consumption_forecast': forecast_consumption,
            'energy_cost_forecast': forecast_energy_cost,
            'forecast_date': forecast_date,
            'len_forecast': len(forecast_energy_cost)
            }


def load_scheduling_data_electrolyzer(
        data_folder='data',
        renewable_energy_file='RenewableEnergy_constant_200.csv',
        energy_cost_file='energyCost.csv',
        renewable_energy_forecast='RenewableEnergy_constant_200.csv',
        energy_cost_forecast='energyCost.csv',
        forecast_date="2020-01-01 00:00:00.0"
):
    """Load files of one electrolyzer and the forecast and return them"""

    if not os.path.isfile(os.path.join(data_folder, renewable_energy_file)):
        raise ValueError("Renewable energy file missing")
    if not os.path.isfile(os.path.join(data_folder, energy_cost_file)):
        raise ValueError("Energy cost file missing")
    if not os.path.isfile(os.path.join(data_folder, renewable_energy_forecast)):
        raise ValueError("Renewable energy forecast missing")
    if not os.path.isfile(os.path.join(data_folder, energy_cost_forecast)):
        raise ValueError("Energy cost forecast missing")

    f_date = pd.to_datetime(forecast_date)

    renewable_energy = load_renewable_energy_scheduling(folder=data_folder,
                                                        file=renewable_energy_file).loc[:].values[:]

    energy_cost = load_energy_cost_scheduling(folder=data_folder,
                                              file=energy_cost_file).loc[:].values[:]

    renewable_energy_forecast = load_renewable_energy_scheduling(folder=data_folder,
                                                                 file=renewable_energy_forecast).loc[f_date:].values[:]

    energy_cost_forecast = load_energy_cost_scheduling(folder=data_folder,
                                                       file=energy_cost_forecast).loc[f_date:].values[:]

    return {
        'renewable_energy': renewable_energy,
        'energy_cost': energy_cost,
        'renewable_energy_forecast': renewable_energy_forecast,
        'energy_cost_forecast': energy_cost_forecast
    }


def load_renewable_energy_scheduling(folder='./data', file='wind_50_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='Date', parse_dates=True, decimal=",")
    return df['Value']


def load_consumption_scheduling(folder='./data', file='consumption_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='Date', parse_dates=True, decimal=",")
    return df['Value']


def load_energy_cost_scheduling(folder='./data', file='energy_cost.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='Date', parse_dates=True, decimal=",")
    return df['Value']


def load_file(folder, file):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='Date', parse_dates=True, decimal=",")
    return df['Value']


def load_forecast_date(folder, forecast, forecast_skip_hours):
    df = pd.read_csv(os.path.join(folder, forecast),
                     sep=';', parse_dates=True, decimal=",")
    return df['Date'][forecast_skip_hours]


def cluster_hours_array_mean(array, hours_per_timestep):
    indexes = list(range(0, len(array), hours_per_timestep))
    for idx in indexes[:-1]:
        array[idx] = np.sum(array[idx:idx + hours_per_timestep] / hours_per_timestep)
    array[indexes[-1]] = np.sum(array[indexes[-1]:len(array)]) / hours_per_timestep
    return array[indexes].tolist()


def cluster_hours_array(array, hours_per_timestep):
    indexes = list(range(0, len(array), hours_per_timestep))
    for idx in indexes[:-1]:
        array[idx] = np.sum(array[idx:idx + hours_per_timestep])
    array[indexes[-1]] = np.sum(array[indexes[-1]:len(array)])
    return array[indexes].tolist()
