import pandas as pd
import os
import json


def load_cvs_file_to_json(folder='./data', file=""):

    df = pd.read_csv(os.path.join(folder, file), sep=';',
         parse_dates=True, decimal=",")

    intervals = []

    # A dictionary is created to create the date-value
    for index, row in df.iterrows():

        date_value = row['Date']
        value = row['Value']

        interval = {
            "date": date_value,
            "value": value
        }
        # The dictionary is added to a list
        intervals.append(interval)

    return intervals


############################################ MAIN JSON ############################################


config_json = {
  "id": "111111",
  "date": "23-09-2023",
  "forecast_skip_hours": 0,
  "charge/discharge_period": False,
  "starting_day_charging": "2020-01-01 00:00:00.0",
  "ending_day_charging": "2020-09-30 23:00:00.0",
  "starting_day_discharging": "2020-06-30 00:00:00.0",
  "ending_day_discharging": "2020-8-30 00:00:00.0",
  "verbose": True,
  "solver": "scip",
  "plot_results": True,
  "timesteps_number": 500,
  "hours_per_timestep": 3,
  "solution_folder": "./solution",
  "initial_charge": 50,
  "use_end_charge": False,
  "minimum_end_charge": 0.0,
  "hydrogen_parameters": {
                          "hydrogen_discharging_efficiency": 1.53,
                          "stored_hydrogen": 144.0,
                          "pci_h2": 33.33,
                          "max_power_fuel_cell":  15,
                          "waiting_time_step_change": 0
  },
  "electrolyzers": [

      {
        "max_power_electrolyzer": 25,
        "hydrogen_charging_efficiency": 0.47,
        "energy_cost": load_cvs_file_to_json(folder="./data", file="energy_price_all_0_2020.csv"),
        "energy_cost_forecast":  load_cvs_file_to_json(folder="./data", file="energy_price_all_0_2020.csv"),
        "generation":  load_cvs_file_to_json(folder="./data", file="renewable_energy_2019(18).csv"),
        "generation_forecast":  load_cvs_file_to_json(folder="./data", file="./forecast/renewable_forecast_2019.csv")
      }

  ],
  "general_data": {
                    "consumption": load_cvs_file_to_json(folder="./data", file="consumption_2019(18).csv"),
                    "energy_price": load_cvs_file_to_json(folder="./data", file="energy_price_2018_completeYear.csv"),
                    "energy_cost_forecast": load_cvs_file_to_json(folder="./data",
                                                                  file="./forecast/energy_cost_forecast_2019.csv"),
                    "consumption_forecast": load_cvs_file_to_json(folder="./data",
                                                                  file="./forecast/consumption_forecast_2019.csv")
  }
}




with open("json_data/input_data.json", "w") as json_file:
    json.dump(config_json, json_file, indent=4)


