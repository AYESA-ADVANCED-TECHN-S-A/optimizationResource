# ============================== Battery constraints with Binary ====================================

def bat_operation_binary_rule(model, s, p, t):
    """
    Battery Operation = Charge - Discharge
    """
    return model.battery_operation[s, p, t] == model.battery_charging[s, p, t] - model.battery_discharging[s, p, t]


def bat_max_charging_binary_rule(model, s, p, t):
    """
    Set max charging power
    0 If we have no battery available
    """
    return model.battery_charging[s, p, t] <= model.bat_max_charging[p] * model.battery_charging_bool[p, t] * model.available_devices[p]["battery"]


def bat_max_discharging_binary_rule(model, s, p, t):
    """
    Set max discharging power
    0 If we have no battery available
    """
    return model.battery_discharging[s, p, t] <= model.bat_max_discharging[p] * (1 - model.battery_charging_bool[p, t]) * model.available_devices[p]["battery"]


def battery_soc_binary_rule(model, s, p, t):
    """
    SoC_n = SoC_n-1 + (charge - discharge)/ capacity
    """
    if t == 0:
        return model.battery_soc[s, p, t] == model.bat_soc_0[p] + (
                model.bat_charge_eff[p] * model.battery_charging[s, p, t] - (
                model.battery_discharging[s, p, t] / model.bat_discharge_eff[p])) / model.num_offers_hour / model.bat_capacity[p]
    else:
        return model.battery_soc[s, p, t] == model.battery_soc[s, p, t - 1] + (
                model.bat_charge_eff[p] * model.battery_charging[s, p, t] - (
                model.battery_discharging[s, p, t] / model.bat_discharge_eff[p])) / model.num_offers_hour / model.bat_capacity[p]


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
    0 If we have no battery available
    """
    return model.battery_operation[s, p, t] <= model.bat_max_charging[p] * model.available_devices[p]["battery"]


def battery_min_operation_rule(model, s, p, t):
    """
    Set max discharging power
    0 If we have no battery available
    """
    return model.battery_operation[s, p, t] >= -1 * model.bat_max_discharging[p] * model.available_devices[p]["battery"]


def battery_soc_operation_rule(model, s, p, t):
    """
    SoC_n = SoC_n-1 + (charge - discharge)/ capacity
    """
    if t == 0:
        return model.battery_soc[s, p, t] == model.bat_soc_0[p] + \
               (model.battery_operation[s, p, t] / model.num_offers_hour) / model.bat_capacity[p]
    else:
        return model.battery_soc[s, p, t] == model.battery_soc[s, p, t - 1] + \
               (model.battery_operation[s, p, t] / model.num_offers_hour) / model.bat_capacity[p]


def max_dif_soc_scenarios_rule(model, s, t):
    """
    Define rules so that the SoC in the different scenarios do not differ too much from the DA-only scenario.
    mean SoC da-scenario * max % >= mean SoC each scenarios
    """

    return (sum(model.battery_soc[2, p, t] for p in model.prosumers_range) / len(model.prosumers_range)) * (
                1 + model.diff_soc_percent) >= (
                   sum(model.battery_soc[s, p, t] for p in model.prosumers_range) / len(model.prosumers_range))


def min_dif_soc_scenarios_rule(model, s, t):
    """
    Define rules so that the SoC in the different scenarios do not differ too much from the DA-only scenario.
    mean SoC da-scenario * min % <= mean SoC each scenarios
    """
    return (sum(model.battery_soc[2, p, t] for p in model.prosumers_range) / len(model.prosumers_range)) * (
                1 - model.diff_soc_percent) <= (
                   sum(model.battery_soc[s, p, t] for p in model.prosumers_range) / len(model.prosumers_range))

# ========================== PV Constraints ===================================


# Maximum generation
def pv_gen_rule(model, s, p, t):
    """
    energy pv = pv expected - curtailment energy
    0 If we have no pv available
    """
    return model.pv[s, p, t] == model.pv_gen_forecast[p][t] * model.available_devices[p]["pv"]  # - model.pv_curt[s, p, t]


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

def market_rule_da(model, s, t):
    """
    Total needed aggregator energy ==  Day-Ahead Market * probability DA + aFRR * probability aFRR
    """
    return sum(model.building_energy[s, p, t] for p in model.prosumers_range) + \
           model.da_market[t] * model.market_probability_scenarios[s]["DA"] + \
           model.affr_down[t] * model.market_probability_scenarios[s]["aFRR-d"] + \
           model.affr_up[t] * model.market_probability_scenarios[s]["aFRR-u"] + \
           model.fcr[t] * model.market_probability_scenarios[s]["FCR"] == 0


def market_rule_rt(model, s, t):
    """
    Total needed aggregator energy ==  Day-Ahead Market * probability DA + aFRR * probability aFRR
    """
    return sum(model.building_energy[s, p, t] for p in model.prosumers_range) + \
           model.da_market[t] * model.market_probability_scenarios[s]["DA"] + \
           model.affr_down[t] * model.market_probability_scenarios[s]["aFRR-d"] + \
           model.affr_up[t] * model.market_probability_scenarios[s]["aFRR-u"] + \
           model.fcr[t] * model.market_probability_scenarios[s]["FCR"] - model.eps_max[s, t] + model.eps_min[s, t] == 0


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


def max_affr_up_rule(model):
    """
    Defines a limit to the amount of AS that can be offered in the entire implementation
    sum( total energy ) * % >= sum(affr_up)
    """
    return sum(model.da_market[t] + model.affr_down[t] - model.affr_up[t] + model.fcr[t] for t in
               model.period_range) * model.max_affr_up_percent >= sum(- model.affr_up[t] for t in model.period_range)


def max_affr_down_rule(model):
    """
    Defines a limit to the amount of AS that can be offered in the entire implementation
    sum( total energy ) * % >= sum(affr_down)
    """
    return sum(model.da_market[t] + model.affr_down[t] - model.affr_up[t] + model.fcr[t] for t in
               model.period_range) * model.max_affr_down_percent >= sum(model.affr_down[t] for t in model.period_range)


def max_fcr_rule(model):
    """
    Defines a limit to the amount of AS that can be offered in the entire implementation
    sum( total energy ) * % >= sum(affr_fcr)
    """
    return sum(model.da_market[t] + model.affr_down[t] - model.affr_up[t] + model.fcr[t] for t in
               model.period_range) * model.max_fcr_percent >= sum(model.fcr[t] for t in model.period_range)


# ========================== RT Desaggregation =================================

def desaggregation_markets_rule(model, s, p, t):
    """
    Rule that manages the energy balance of each building at all times and in every scenario.
    The amount that each building participates in each market is allocated.

    building energy = da building + as building + epsilons
    """
    return model.building_energy[s, p, t] + model.da_building[p, t] + \
           model.affr_down_building[s, p, t] + model.affr_up_building[s, p, t] + model.fcr_building[s, p, t] + \
           model.eps_positive_building[p, t] - model.eps_negative_building[p, t] + model.p2p_building[p, t] == 0


def desaggregation_markets_intraday_rule(model, s, p, t):
    """
    Rule that manages the energy balance of each building at all times and in every scenario.
    The amount that each building participates in each market is allocated.

    building energy = da building + as building + epsilons
    """
    return model.building_energy[s, p, t] + model.da_building[p, t] + \
           model.affr_down_building[s, p, t] + model.affr_up_building[s, p, t] + model.fcr_building[s, p, t] + \
           model.eps_positive_building[p, t] - model.eps_negative_building[p, t] + \
           model.intra_day_building_down[p, t] - model.intra_day_building_up[p, t] + model.p2p_building[p, t] == 0


def da_desaggregation_rule(model, t):
    """The DA bid will be the sum of all the individual bids."""
    return sum(model.da_building[p, t] for p in model.prosumers_range) == model.da_market[t]


def p2p_desaggregation_rule(model, t):
    """P2P is a closed channel, where the sum of the powers of a closed network is 0"""
    return sum(model.p2p_building[p, t] for p in model.prosumers_range) == 0


def affr_down_desaggregation_rule(model, s, t):
    """The aFRR-down bid will be the sum of all the individual bids."""
    return sum(model.affr_down_building[s, p, t] for p in model.prosumers_range) == \
           model.affr_down[t] * model.market_probability_scenarios[s]["aFRR-d"]


def affr_up_desaggregation_rule(model, s, t):
    """The aFRR-up bid will be the sum of all the individual bids."""
    return sum(model.affr_up_building[s, p, t] for p in model.prosumers_range) == \
           model.affr_up[t] * model.market_probability_scenarios[s]["aFRR-u"]


def fcr_desaggregation_rule(model, s, t):
    """The fcr bid will be the sum of all the individual bids."""
    return sum(model.fcr_building[s, p, t] for p in model.prosumers_range) == \
           model.fcr[t] * model.market_probability_scenarios[s]["FCR"] + model.eps_fcr_p[s, t] - model.eps_fcr_n[s, t]


def fcr_eps_p_rule(model, s, t):
    return model.eps_fcr_p[s, t] <= abs(model.fcr[t] * model.market_probability_scenarios[s]["FCR"])


def fcr_eps_n_rule(model, s, t):
    return model.eps_fcr_n[s, t] <= abs(model.fcr[t] * model.market_probability_scenarios[s]["FCR"])


def fcr_desaggregation_negative_positive_rule(model, s, p, t):
    """The sign of the FCR offer will depend on the dispatch assigned by the scenario"""

    if model.market_probability_scenarios[s]["FCR"] >= 0:
        return model.fcr_building[s, p, t] >= 0
    else:
        return model.fcr_building[s, p, t] <= 0


def da_desaggregation_negative_positive_rule(model, p, t):
    """
    The sign of all individual DA offers will be the same.
    To avoid P2P in the DA channel
    """

    if model.da_market[t] >= 0:
        return model.da_building[p, t] >= 0
    else:
        return model.da_building[p, t] <= 0

