import numpy as np

from utils import utils


def read_da_data(days, num_prosumers, num_offers_hour):
    # todo add api
    real_data = False

    data_dict = {}

    data_dict["pv_gen_forecast"] = utils.get_solar_forecast(days=days, num_prosumers=num_prosumers,
                                                            num_offers_hour=num_offers_hour, real_data=real_data,
                                                            all_zero=False)

    data_dict["consumption_forecast"] = utils.get_consumption_forecast(days=days, num_prosumers=num_prosumers,
                                                                       num_offers_hour=num_offers_hour,
                                                                       real_data=real_data, all_zero=False)

    data_dict["prices"] = utils.get_market_prices(days=days, num_data_hour=num_offers_hour, real=real_data)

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
    data_dict["ancillary_services_frequency"] = {
        "affr_down": {"maximum_percentage_activated": 0.70, "expected_percentage_activated": 1},
        "affr_up": {"maximum_percentage_activated": 0.70, "expected_percentage_activated": 1},
        "fcr_down": {"maximum_percentage_activated": 0.70, "expected_percentage_activated": 1},
        "fcr_up": {"maximum_percentage_activated": 0.70, "expected_percentage_activated": 1}, }
    data_dict["diff_soc_percent"] = 0.25
    data_dict["max_affr_up_percent"] = 0.20
    data_dict["max_affr_down_percent"] = 0.20
    data_dict["max_fcr_percent"] = 0.20

    return data_dict


def read_rt_data(days, num_prosumers, init_hour, num_offers_hour):
    data_dict = {}

    ##### todo add read api
    import json
    with open("da_data.json", 'r') as archivo_json:
        data_json = json.load(archivo_json)
    ####

    data_dict["init_hour"] = init_hour
    data_dict["pv_gen_forecast"] = utils.get_n_values_double_list(data_json["pv_gen_forecast"], init_hour,
                                                                  int(init_hour + 24 * days * num_offers_hour))
    data_dict["consumption_forecast"] = utils.get_n_values_double_list(data_json["consumption_forecast"], init_hour,
                                                                       int(init_hour + 24 * days * num_offers_hour))

    data_dict["prices"] = data_json["prices"]
    data_dict["prices"]["intraday"] = data_json["prices"]["da"][init_hour:int(init_hour + 24 * days * num_offers_hour)]
    data_dict["prices"]["p2p"] = data_json["prices"]["da"][init_hour:int(init_hour + 24 * days * num_offers_hour)]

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
    data_dict["ancillary_services_frequency"] = data_json["ancillary_services_frequency"]
    data_dict["intraday_sell_cost"] = 300

    data_dict["da"] = list(
        np.array(data_json["da"][
                 init_hour:int(init_hour + 24 * days * num_offers_hour)]) / num_offers_hour)  # Power to Energy
    data_dict["affr_down"] = list(
        np.array(data_json["affr_down"][init_hour:int(init_hour + 24 * days * num_offers_hour)]) / num_offers_hour)
    data_dict["affr_up"] = list(
        np.array(data_json["affr_up"][init_hour:int(init_hour + 24 * days * num_offers_hour)]) / num_offers_hour)
    data_dict["fcr"] = list(
        np.array(data_json["fcr"][init_hour:int(init_hour + 24 * days * num_offers_hour)]) / num_offers_hour)

    return data_dict
