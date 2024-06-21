
# ============================== Battery constraints with Binary ====================================

# def bat_operation_rule(model, s, p, t):
#     """
#     Battery Operation = Charge - Discharge
#     """
#     return model.battery_operation[s, p, t] == model.battery_charging[s, p, t] - model.battery_discharging[s, p, t]
#
#
# def bat_max_charging_rule(model, s, p, t):
#     """
#     Set max charging power
#     """
#     return model.battery_charging[s, p, t] <= model.bat_max_charging[p] * model.battery_charging_bool[p, t]
#
#
# def bat_max_discharging_rule(model, s, p, t):
#     """
#     Set max discharging power
#     """
#     return model.battery_discharging[s, p, t] <= model.bat_max_discharging[p] * (1-model.battery_charging_bool[p, t])
#
#
# def battery_soc_rule(model, s, p, t):
#     """
#     SoC_n = SoC_n-1 + (charge - discharge)/ capacity
#     """
#     if t == 0:
#         return model.battery_soc[s, p, t] == model.bat_soc_0[p] + (
#                     model.bat_charge_eff[p] * model.battery_charging[s, p, t] - (
#                         model.battery_discharging[s, p, t] / model.bat_discharge_eff[p])) / model.bat_capacity[p]
#     else:
#         return model.battery_soc[s, p, t] == model.battery_soc[s, p, t - 1] + (
#                     model.bat_charge_eff[p] * model.battery_charging[s, p, t] - (
#                         model.battery_discharging[s, p, t] / model.bat_discharge_eff[p])) / model.bat_capacity[p]


def battery_max_soc_rule(model, s, p, t):
    """
    Set Max SoC capacity
    """
    return model.battery_soc[s, p, t] <= model.bat_max_soc[p] + model.eps_max_soc[s, p, t]


def battery_min_soc_rule(model, s, p, t):
    """
    Set Min SoC capacity
    """
    return model.battery_soc[s, p, t] >= model.bat_min_soc[p] - model.eps_min_soc[s, p, t]

# # ============================== Battery constraints no Binary ====================================

def battery_max_operation_rule(model, s, p, t):
    """
    Set max charging power
    """
    return model.battery_operation[s, p, t] <= model.bat_max_charging[p]


def battery_min_operation_rule(model, s, p, t):
    """
    Set max discharging power
    """
    return model.battery_operation[s, p, t] >= -1 * model.bat_max_discharging[p]


def battery_soc_operation_rule(model, s, p, t):
    """
    SoC_n = SoC_n-1 + (charge - discharge)/ capacity
    """
    if t == 0:
        return model.battery_soc[s, p, t] == model.bat_soc_0[p] + \
               (model.battery_operation[s, p, t]/model.num_offers_hour) / model.bat_capacity[p]
    else:
        return model.battery_soc[s, p, t] == model.battery_soc[s, p, t - 1] + \
               (model.battery_operation[s, p, t]/model.num_offers_hour) / model.bat_capacity[p]


# ========================== PV Constraints ===================================


# Maximum generation
def pv_gen_rule(model, s, p, t):
    """
    energy pv = pv expected - curtailment energy
    """
    return model.pv[s, p, t] == model.pv_gen_forecast[p][t] - model.pv_curt[s, p, t]


# Maximum curtailment
def pv_max_curt_rule(model, s, p, t):
    """
    curtailment <= PV generation expected
    """
    return model.pv_curt[s, p, t] <= model.pv_gen_forecast[p][t]


# ========================== Building Constraints Expression ===================================

def building_net_energy(model, s, p, t):
    """
    ===Expressions===
    Energy use in buildings = Generation facility - Consumption facility - Consumption
    Only available devices are used (available_devices)
    """
    return (model.pv[s, p, t] * model.available_devices[p]["pv"] -
            model.battery_operation[s, p, t] * model.available_devices[p]["battery"] -
            model.consumption[p][t] * model.available_devices[p]["consumption"]) / model.num_offers_hour

# ========================== Building Constraints ===================================

def building_min_power_flow_rule(model, s, p, t):
    """
    Building power >= min power allowed
    - building power = energy * hour granularity
    - min power allowed = limit power * -1
    """
    return model.building_energy[s, p, t] * model.num_offers_hour >= (-1) * model.building_power_limit[p]


def building_max_power_flow_rule(model, s, p, t):
    """
    Building power <= max power allowed
    - building power = energy * hour granularity
    """
    return model.building_energy[s, p, t] * model.num_offers_hour <= model.building_power_limit[p]


# =========================== Market ============================

def market_rule(model, s, t):
    """
    Total needed aggregator energy ==  Day-Ahead Market * probability DA + aFRR * probability aFRR
    """
    return sum(model.building_energy[s, p, t] for p in model.prosumers_range) + \
           model.da_market[t] * model.market_probability_scenarios[s]["DA"] + \
           model.affr_down[t] * model.market_probability_scenarios[s]["aFRR-d"] + \
           model.affr_up[t] * model.market_probability_scenarios[s]["aFRR-u"] +\
           model.fcr[t] * model.market_probability_scenarios[s]["FCR"] == 0
def market_4_hours_same_offer_rule(model, t):
    """
    t =[0, 4, 8, etc]
    Same offer every 4 hour [t] = da[t] = da[t+1] =da [t+2] = da [t+4]
    """

    group_4_hours = int(t / (model.num_offers_hour * 4))

    return model.da_market_4_hours[group_4_hours] == model.da_market[t]  # todo add epsilon

def affr_down_4_hours_same_offer_rule(model, t):
    """
    t =[0, 4, 8, etc]
    Same offer every 4 hour [t] = aFRR-down[t] = aFRR-down[t+1] = aFRR-down[t+2] = aFRR-down[t+4]
    """

    group_4_hours = int(t / (model.num_offers_hour * 4))

    return model.affr_down_4_hours[group_4_hours] == model.affr_down[t]  # todo add epsilon

def affr_up_4_hours_same_offer_rule(model, t):
    """
    t =[0, 4, 8, etc]
    Same offer every 4 hour [t] = aFRR-up[t] = aFRR-up[t+1] = aFRR-up[t+2] = aFRR-up[t+4]
    """
    group_4_hours = int(t / (model.num_offers_hour * 4))

    return model.affr_up_4_hours[group_4_hours] == model.affr_up[t]  # todo add epsilon

def fcr_4_hours_same_offer_rule(model, t):
    """
    t =[0, 4, 8, etc]
    Same offer every 4 hour [t] = aFRR-up[t] = aFRR-up[t+1] = aFRR-up[t+2] = aFRR-up[t+4]
    """

    group_4_hours = int(t / (model.num_offers_hour * 4))

    return model.fcr_4_hours[group_4_hours] == model.fcr[t]  # todo add epsilon


# ========================== Aux =================================



def separate_positive_negative_da_rule(model, t):

    return model.p_da[t] - model.n_da[t] >= model.da_market[t]