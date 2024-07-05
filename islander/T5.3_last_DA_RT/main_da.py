
from da_algorithm.optimiser_da import *
from utils.plot import *
from pyomo.opt import SolverFactory
import utils.utils as utils
import json
import numpy as np


real_data = False
days = 1
num_prosumers = 3
num_offers_hour = 1  # 1 means one value every hour, 4 means one value every 15 minutes

data_dict = {}

data_dict["pv_gen_forecast"] = utils.get_solar_forecast(days=days, num_prosumers=num_prosumers,
                                                        num_offers_hour=num_offers_hour, real_data=real_data,
                                                        all_zero=False)

data_dict["consumption_forecast"] = utils.get_consumption_forecast(days=days, num_prosumers=num_prosumers,
                                                                   num_offers_hour=num_offers_hour, real_data=real_data,
                                                                   all_zero=False)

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
data_dict["available_devices"] = ([{"consumption": 1, "pv": 1, "battery": 1}] * (num_prosumers-1)) + [{"consumption": 1, "pv": 0, "battery": 0}]
data_dict["ancillary_services_frequency"] = {
    "affr_down": {"maximum_percentage_activated": 0.70,
                  "expected_percentage_activated": 1},
    "affr_up": {"maximum_percentage_activated": 0.70,
                "expected_percentage_activated": 1},
    "fcr_down": {"maximum_percentage_activated": 0.70,
                 "expected_percentage_activated": 1},
    "fcr_up": {"maximum_percentage_activated": 0.70,
               "expected_percentage_activated": 1},
}
data_dict["diff_soc_percent"] = 0.25
data_dict["max_affr_up_percent"] = 0.20
data_dict["max_affr_down_percent"] = 0.20
data_dict["max_fcr_percent"] = 0.20
model = da_model(days=days, num_prosumers=num_prosumers, data_dict=data_dict, num_offers_hour=num_offers_hour)

solver = SolverFactory('scip')
results = solver.solve(model, tee=True)

print(f"fo: {pe.value(model.objective)}")

t_range = getattr(model, "period_range")
p_range = getattr(model, "prosumers_range")
s_range = getattr(model, "scenarios_range")

bat_operation = [[[getattr(model, "battery_operation")[s, p, t].value for t in t_range] for p in p_range] for s in
                 s_range]
# bat_char = [[[getattr(model, "battery_charging")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]
# bat_disch = [[[getattr(model, "battery_discharging")[s, p, t].value for t in t_range] for p in p_range] for s in
#              s_range]
bat_soc = [[[getattr(model, "battery_soc")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]

pv_gen = [[[getattr(model, "pv")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]

# ===============================Results evaluation======================
# prevent_simultaneous_charging_discharging(model)

# =============================== Plot Results===========================
# plot_battery_charge_discharge(model)

plot_battery_SoC(model)
plot_buildings_energy(model)

plot_pyomo_market(model)
plot_battery_SoC_aggregated(model)
plot_generation_consumption_aggregated(model)


# ================================= Save Power Bids ============================

data_dict["da"] = list(np.array([getattr(model, "da_market")[t].value for t in t_range]) * num_offers_hour)
data_dict["affr_down"] = list(np.array([getattr(model, "affr_down")[t].value for t in t_range]) * num_offers_hour)
data_dict["affr_up"] = list(np.array([getattr(model, "affr_up")[t].value for t in t_range]) * num_offers_hour)
data_dict["fcr"] = list(np.array([getattr(model, "fcr")[t].value for t in t_range]) * num_offers_hour)

# =============================== Save input data ============================
data_dict["days"] = days
data_dict["num_prosumers"] = num_prosumers
data_dict["num_offers_hour"] = num_offers_hour

with open("da_data.json", 'w') as archivo_json:
    json.dump(data_dict, archivo_json)

print()