import json

from utils import util


def create_da_json(days, num_prosumers, num_offers_hour):
    real_data = False

    data_dict = {}
    config_dict = {}

    config_dict["days"] = days
    config_dict["num_prosumers"] = num_prosumers
    config_dict["num_offers_hour"] = num_offers_hour

    data_dict["pv_gen_forecast"] = util.get_solar_forecast(days=days, num_prosumers=num_prosumers,
                                                           num_offers_hour=num_offers_hour, real_data=real_data,
                                                           all_zero=False)

    data_dict["consumption_forecast"] = util.get_consumption_forecast(days=days, num_prosumers=num_prosumers,
                                                                      num_offers_hour=num_offers_hour,
                                                                      real_data=real_data, all_zero=False)

    data_dict["prices"] = util.get_market_prices(days=days, num_data_hour=num_offers_hour, real=real_data)

    data_dict["bat_max_charging"] = [20] * num_prosumers
    data_dict["bat_max_discharging"] = [20] * num_prosumers
    data_dict["bat_soc_0"] = [0.5] * num_prosumers
    data_dict["bat_charge_eff"] = [0.9] * num_prosumers
    data_dict["bat_discharge_eff"] = [0.8] * num_prosumers
    data_dict["bat_max_soc"] = [0.70] * num_prosumers
    data_dict["bat_min_soc"] = [0.30] * num_prosumers
    data_dict["bat_capacity"] = [40] * num_prosumers
    data_dict["building_power_limit"] = [10] * num_prosumers
    data_dict["available_devices"] = ([{"consumption": 1, "pv": 1, "battery": 1}] * (num_prosumers - 1)) + [
        {"consumption": 1, "pv": 0, "battery": 0}]
    config_dict["ancillary_services_frequency"] = {
        "affr_down": {"maximum_percentage_activated": 0.70, "expected_percentage_activated": 1},
        "affr_up": {"maximum_percentage_activated": 0.70, "expected_percentage_activated": 1},
        "fcr_down": {"maximum_percentage_activated": 0.70, "expected_percentage_activated": 1},
        "fcr_up": {"maximum_percentage_activated": 0.70, "expected_percentage_activated": 1}, }
    config_dict["diff_soc_percent"] = 0.25
    config_dict["max_affr_up_percent"] = 0.20
    config_dict["max_affr_down_percent"] = 0.20
    config_dict["max_fcr_percent"] = 0.20

    json_input = {
        "algorithm": "DA",
        "date": "somedate",
        "id": "111111",
        "data": data_dict,
        "config": config_dict
    }

    with open("input_da.json", "w") as json_file:
        json.dump(json_input, json_file)


create_da_json(days=1, num_prosumers=5, num_offers_hour=2)
