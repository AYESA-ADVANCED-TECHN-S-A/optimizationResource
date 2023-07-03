import json
import os
from optimization import optimizer, save_solution, save_solution_forecast, break_time_test
import pandas as pd
from load import *
import datetime
from statistics import mean


def calculate_SOC(model, subperiod_timesteps):
    """Calculate the storage charge at the end of a period """
    initial_storage = model.initial_charge * model.pci_h2
    charging = sum([sum([model.hydrogen_charging[e][t].value * model.hydrogen_charging_efficiency[e] for e in
                         model.electrolyzer_num_range]) for t in range(round(subperiod_timesteps))])
    discharging = sum([model.hydrogen_discharging[t].value * model.hydrogen_discharging_efficiency
                       for t in range(round(subperiod_timesteps))])
    print("carga---", str(charging))
    return (initial_storage + charging - discharging) / 33.33


def merge_dataFiles_forecast(opts):
    """Get all the files (historical and forecast) and merge them one by one"""
    # Read needed data of config file
    forecast_skip_hours = opts["forecast_skip_hours"]
    data_folder = opts["data_folder"]
    energy_cost_file = opts["EnergyCost_file"]
    consumption_file = opts["consumption_file"]
    energy_forecast = opts["energy_cost_forecast"]
    consumption_forecast = opts["consumption_forecast"]
    # Read different electrolyzers
    electrolizadores = []
    for l in opts["electrolyzers"]:
        electrolizadores.append(l)
    ################################################### TODO: Comprobar que las fechas de los forecast coinciden
    # TODO: Comprobar que todo los ficheros tienen el mismo tamaño

    # Read the files and save it in a dictionary
    data_dict = load_scheduling_data_forecast(
                                              consumption_file=consumption_file,
                                              data_folder=data_folder,
                                              energy_cost_file=energy_cost_file,
                                              consumption_forecast=consumption_forecast,
                                              energy_cost_forecast=energy_forecast,
                                              forecast_skip_hours=forecast_skip_hours
                                              )
    electrolyzer_dicts = []
    for e in electrolizadores:
        data_dict_e = load_scheduling_data_electrolyzer(data_folder=data_folder,
                                                        renewable_energy_file=e["Generation_file"],
                                                        energy_cost_file=e["EnergyCost_file"],
                                                        renewable_energy_forecast=e["Generation_forecast"],
                                                        energy_cost_forecast=e["EnergyCost_forecast"],
                                                        forecast_date=data_dict["forecast_date"]
                                                        )
        electrolyzer_dicts.append(data_dict_e)


    # Read each file and forecast to fuse them
    new_dict = dict()
    new_dict["consumption"] = fusion_file_forecast(data_dict['consumption'], data_dict['consumption_forecast'],
                                                   data_dict['forecast_date'])
    new_dict["energy_cost"] = fusion_file_forecast(data_dict['energy_cost'], data_dict['energy_cost_forecast'],
                                                   data_dict['forecast_date'])
    new_dict["len_forecast"] = data_dict["len_forecast"]

    new_dict["starting_forecast_date"] = data_dict["forecast_date"]

    new_dict["energy_cost_electrolyzers"] = []
    for e in range(len(electrolizadores)):
        aux = fusion_file_forecast(electrolyzer_dicts[e]['energy_cost'], electrolyzer_dicts[e]['energy_cost_forecast'],
                                   data_dict['forecast_date'])
        new_dict["energy_cost_electrolyzers"].append(aux)

    new_dict["renewable_energy_electrolyzer"] = []
    for e in range(len(electrolizadores)):
        aux = fusion_file_forecast(electrolyzer_dicts[e]['renewable_energy'], electrolyzer_dicts[e]['renewable_energy_forecast'],
                                   data_dict['forecast_date'])
        new_dict["renewable_energy_electrolyzer"].append(aux)

    new_dict["renewable_energy"] = np.array([sum(new_dict["renewable_energy_electrolyzer"][e][i] for e in range(len(electrolizadores)))
                                    for i in range(len(new_dict["renewable_energy_electrolyzer"][0]))])

    return new_dict


def fusion_file_forecast(file_data, forecast, forecast_date):
    """Get the historical file and the forecast file and mege it in order to generate an annual forecast file"""

    # The list position have been archived by the date
    dt = pd.to_datetime(forecast_date)
    beginning_of_year = datetime.datetime(dt.year, 1, 1, tzinfo=dt.tzinfo)
    forecast_position_annual_list = int((dt - beginning_of_year).total_seconds() // 3600)
    file_data = list(file_data)

    if forecast_position_annual_list + len(list(forecast)) < len(file_data):
        """If the forecast  don´t take the end of the year and the first of the year"""
        final_data = list(forecast) + file_data[(forecast_position_annual_list + len(list(forecast))):] + \
                     file_data[0:forecast_position_annual_list]
    else:
        """If the forecast take the end of the year and the first of the year"""
        days_next_year = (forecast_position_annual_list + len(list(forecast))) - len(file_data)
        final_data = list(forecast) + file_data[days_next_year:forecast_position_annual_list]

    return np.array(final_data)

################################################ MAIN ##################################################################

# Read JSON file
opts = open(os.path.join('./config', 'config_scheduling_model.json'))
opts = json.load(opts)

# Read the files of data and forecast and generate the new files
data_dict = merge_dataFiles_forecast(opts)

# Run the model
model, result = optimizer(opts, data_dict)
save_solution(model, result, opts, 11)
#save_solution_forecast(model, result, data_dict)
#break_time_test(model)






















