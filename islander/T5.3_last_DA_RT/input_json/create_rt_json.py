import json

import numpy as np

from utils import util


def create_rt_json(days, num_prosumers, init_hour, num_offers_hour):
    """

    IMPORTANT!!! To run this code, you must first run main_da to generate a da_data.json file.
    """
    data_dict = {}
    config_dict = {}

    import json
    with open("../da_data.json", 'r') as archivo_json:
        data_json = json.load(archivo_json)
    ####

    config_dict["days"] = days
    config_dict["num_prosumers"] = num_prosumers
    config_dict["num_offers_hour"] = num_offers_hour
    config_dict["init_timestep"] = init_hour

    data_dict["buildings_id"] = [11111, 222222, 333333, 444444, 555555]

    data_dict["pv_gen_forecast"] = data_json["pv_gen_forecast"]
    data_dict["consumption_forecast"] = data_json["consumption_forecast"]

    data_dict["prices"] = data_json["prices"]
    data_dict["prices"]["intraday"] = data_json["prices"]["da"]
    data_dict["prices"]["p2p"] = data_json["prices"]["da"]

    data_dict["bat_max_charging"] = data_json["bat_max_charging"]
    data_dict["bat_max_discharging"] = data_json["bat_max_discharging"]
    data_dict["bat_soc_0"] = [0.57] * num_prosumers
    data_dict["bat_charge_eff"] = [0.8] * num_prosumers
    data_dict["bat_discharge_eff"] = [0.8] * num_prosumers
    data_dict["bat_max_soc"] = [0.80] * num_prosumers
    data_dict["bat_min_soc"] = [0.20] * num_prosumers
    data_dict["bat_capacity"] = data_json["bat_capacity"]
    data_dict["building_power_limit"] = data_json["building_power_limit"]
    data_dict["available_devices"] = data_json["available_devices"]
    config_dict["ancillary_services_frequency"] = data_json["ancillary_services_frequency"]
    config_dict["intraday_sell_cost"] = 300

    data_dict["da"] = data_json["da"]
    data_dict["affr_down"] = data_json["affr_down"]
    data_dict["affr_up"] = data_json["affr_up"]
    data_dict["fcr"] = data_json["fcr"]


    json_input = {
        "algorithm": "RT",
        "date": "somedate",
        "id": "111111",
        "data": data_dict,
        "config": config_dict
    }

    with open("input_rt.json", "w") as json_file:
        json.dump(json_input, json_file)


create_rt_json(days=0.21, num_prosumers=5, init_hour=5, num_offers_hour=2)
