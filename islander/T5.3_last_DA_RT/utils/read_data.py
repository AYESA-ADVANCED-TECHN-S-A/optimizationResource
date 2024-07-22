import numpy as np

from utils import util


def read_da_data(data_json, config_json):
    """
    Reads data and configuration and saves it in data_dict
    """

    data_dict = {}

    data_dict["days"] = config_json["days"]
    data_dict["num_prosumers"] = config_json["num_prosumers"]
    data_dict["num_offers_hour"] = config_json["num_offers_hour"]

    data_dict["pv_gen_forecast"] = data_json["pv_gen_forecast"]

    data_dict["consumption_forecast"] = data_json["consumption_forecast"]

    data_dict["prices"] = data_json["prices"]

    data_dict["bat_max_charging"] = data_json["bat_max_charging"]
    data_dict["bat_max_discharging"] = data_json["bat_max_discharging"]
    data_dict["bat_soc_0"] = data_json["bat_soc_0"]
    data_dict["bat_charge_eff"] = data_json["bat_charge_eff"]
    data_dict["bat_discharge_eff"] = data_json["bat_discharge_eff"]
    data_dict["bat_max_soc"] = data_json["bat_max_soc"]
    data_dict["bat_min_soc"] = data_json["bat_min_soc"]
    data_dict["bat_capacity"] = data_json["bat_capacity"]
    data_dict["building_power_limit"] = data_json["building_power_limit"]
    data_dict["available_devices"] = data_json["available_devices"]
    data_dict["ancillary_services_frequency"] = config_json["ancillary_services_frequency"]
    data_dict["diff_soc_percent"] = config_json["diff_soc_percent"]
    data_dict["max_affr_up_percent"] = config_json["max_affr_up_percent"]
    data_dict["max_affr_down_percent"] = config_json["max_affr_down_percent"]
    data_dict["max_fcr_percent"] = config_json["max_fcr_percent"]

    return data_dict


def read_rt_data(data_json, config_json):
    data_dict = {}

    data_dict["days"] = config_json["days"]
    days = config_json["days"]
    data_dict["num_prosumers"] = config_json["num_prosumers"]
    data_dict["num_offers_hour"] = config_json["num_offers_hour"]
    num_offers_hour = config_json["num_offers_hour"]
    data_dict["init_hour"] = config_json["init_timestep"]
    init_hour = config_json["init_timestep"]
    data_dict["buildings_id"] = data_json["buildings_id"]
    data_dict["pv_gen_forecast"] = util.get_n_values_double_list(data_json["pv_gen_forecast"], init_hour,
                                                                 int(init_hour + 24 * days * num_offers_hour))
    data_dict["consumption_forecast"] = util.get_n_values_double_list(data_json["consumption_forecast"], init_hour,
                                                                      int(init_hour + 24 * days * num_offers_hour))

    data_dict["prices"] = data_json["prices"]
    data_dict["prices"]["intraday"] = data_json["prices"]["intraday"][init_hour:int(init_hour + 24 * days * num_offers_hour)]
    data_dict["prices"]["p2p"] = data_json["prices"]["p2p"][init_hour:int(init_hour + 24 * days * num_offers_hour)]

    data_dict["bat_max_charging"] = data_json["bat_max_charging"]
    data_dict["bat_max_discharging"] = data_json["bat_max_discharging"]
    data_dict["bat_soc_0"] = data_json["bat_soc_0"]
    data_dict["bat_charge_eff"] = data_json["bat_charge_eff"]
    data_dict["bat_discharge_eff"] = data_json["bat_discharge_eff"]
    data_dict["bat_max_soc"] = data_json["bat_max_soc"]
    data_dict["bat_min_soc"] = data_json["bat_min_soc"]
    data_dict["bat_capacity"] = data_json["bat_capacity"]
    data_dict["building_power_limit"] = data_json["building_power_limit"]
    data_dict["available_devices"] = data_json["available_devices"]
    data_dict["ancillary_services_frequency"] = config_json["ancillary_services_frequency"]
    data_dict["intraday_sell_cost"] = config_json["intraday_sell_cost"]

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
