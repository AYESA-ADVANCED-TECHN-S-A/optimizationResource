import os
import json

import numpy as np
import pandas as pd


def read_input_json(config_json, data_json):

    """
    Both JSON files are read and transformed into Dictionary. If there are duplicate keys, we will only save the values
    of input JSON.

    Parameters
    ----------
    config_json: Configuration JSON file path
    data_json: Input JSON file path

    Returns
    -------
    Dictionary with data

    """

    opts = open(os.path.join('./config', 'config_scheduling_model.json'))
    opts = json.load(opts)

    data_json = open(os.path.join('./json_data', 'input_data.json'))
    data_json = json.load(data_json)

    # Both json are merged. Update will only save the data_json values if there are duplicate values,
    # deleting the config_json value.

    opts.update(data_json)
    return opts


def read_input_json_file(config_json_name, data_json):

    """
    Both JSON files are read and transformed into Dictionary. If there are duplicate keys, we will only save the values
    of input JSON.

    Parameters
    ----------
    config_json: Configuration JSON file path
    data_json: Input JSON file path

    Returns
    -------
    Dictionary with data

    """

    opts = open(os.path.join('./config', config_json_name))
    opts = json.load(opts)

    data_json = json.load(data_json)

    # Both json are merged. Update will only save the data_json values if there are duplicate values,
    # deleting the config_json value.

    opts.update(data_json)
    return opts


def load_forecast_date(opts):
    """
    We are going to read the general forecasts. We will compare the dates that we want to take and if the dates are the
    same, we will return that.
    Parameters
    ----------
    opts: Dictionary with JSON parameters

    Returns
    -------
    The date in position "forecast_skip_hours"
    """

    energy_cost_forecast = opts["general_data"]["energy_cost_forecast"]
    consumption_forecast = opts["general_data"]["consumption_forecast"]

    energy_cost_forecast_df = pd.DataFrame(energy_cost_forecast)
    consumption_forecast_df = pd.DataFrame(consumption_forecast)

    if not energy_cost_forecast_df["date"][opts["forecast_skip_hours"]] == consumption_forecast_df["date"][opts["forecast_skip_hours"]]:
        raise ValueError("Forecast dates do not match")

    return energy_cost_forecast_df["date"][opts["forecast_skip_hours"]]


def read_data(dict, data_key):
    """
    We are going to take que data with name in "data_key" and transform them in df
    Parameters
    ----------
    opts: Dictionary with JSON parameters
    data_key: Data name

    Returns
    -------
    Data values
    """

    data_list = dict[data_key]
    df = pd.DataFrame(data_list)
    df["date"] = pd.to_datetime(df["date"])
    df.set_index("date", inplace=True)

    return df["value"]


def load_scheduling_data(opts):
    """
    JSON data are read and transformed into DataFrame

    Parameters
    ----------
    opts: Dictionary with JSON parameters

    Returns
    -------
    Data, first forecast date and forecast size
    """

    forecast_date = load_forecast_date(opts=opts)
    f_date = pd.to_datetime(forecast_date)

    consumption = read_data(dict=opts["general_data"], data_key="consumption").loc[:].values[:]
    energy_cost = read_data(dict=opts["general_data"], data_key="energy_price").loc[:].values[:]
    forecast_consumption = read_data(dict=opts["general_data"], data_key="consumption_forecast").loc[f_date:].values[:]
    forecast_energy_cost = read_data(dict=opts["general_data"], data_key="energy_cost_forecast").loc[f_date:].values[:]

    if not len(consumption) == len(energy_cost):
        raise ValueError("Different data size: consumption and energy_price")

    # TODO: check that different forecast sizes do not imply failure

    return {'consumption': consumption,
            'energy_cost': energy_cost,
            'consumption_forecast': forecast_consumption,
            'energy_cost_forecast': forecast_energy_cost,
            'forecast_date': forecast_date,
            'len_forecast': len(forecast_energy_cost)
            }


def load_scheduling_data_electrolyzer(electrolyzer, f_date):
    """
    All JSON data are read and transformed into DataFrame
    Parameters
    ----------
    electrolyzer: Values of one electrolyzer
    f_date: Star date

    Returns
    -------
    Dictionary of electrolyzer data
    """

    renewable_energy = read_data(dict=electrolyzer, data_key="generation").loc[:].values[:]
    energy_cost = read_data(dict=electrolyzer, data_key="energy_cost").loc[:].values[:]
    renewable_energy_forecast = read_data(dict=electrolyzer, data_key="generation_forecast").loc[f_date:].values[:]
    energy_cost_forecast = read_data(dict=electrolyzer, data_key="energy_cost_forecast").loc[f_date:].values[:]

    # if not len(renewable_energy) == len(energy_cost):
    #     raise ValueError("Different electrolyzer data size: generation and energy_cost")

    # TODO: check that different forecast sizes do not imply failure

    return {
        'renewable_energy': renewable_energy,
        'energy_cost': energy_cost,
        'renewable_energy_forecast': renewable_energy_forecast,
        'energy_cost_forecast': energy_cost_forecast
    }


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

##################################

opts = read_input_json(config_json='config_scheduling_model.json', data_json='input_data.json')

data_dict = load_scheduling_data(opts)

electrolizadores = []
for l in opts["electrolyzers"]:
    electrolizadores.append(l)

f_date = pd.to_datetime(data_dict["forecast_date"])
electrolyzer_dicts = []
for e in electrolizadores:
    data_dict_e = load_scheduling_data_electrolyzer(electrolyzer=e, f_date=f_date)
    electrolyzer_dicts.append(data_dict_e)



print()

### TODO: marcar fallo si falta algún fichero es nulo


