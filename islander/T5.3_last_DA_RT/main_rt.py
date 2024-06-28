
import optimiser_rt_base
import optimiser_rt_battery_binary
from plot import *
from pyomo.opt import SolverFactory
import output_analysis
import utils
import json


def get_n_values_double_list(list, first, end):
    return [sublista[first:end] for sublista in list]

version = 1 # 0:base, 1:binary battery


days = 1
init_hour = 0


with open("da_data.json", 'r') as archivo_json:
    data_json = json.load(archivo_json)

num_prosumers = data_json["num_prosumers"]
num_offers_hour = data_json["num_offers_hour"]  # 1 means one value every hour, 4 means one value every 15 minutes

data_dict = {}

data_dict["pv_gen_forecast"] = get_n_values_double_list(data_json["pv_gen_forecast"], init_hour, int(init_hour+24*days))
data_dict["consumption_forecast"] = get_n_values_double_list(data_json["consumption_forecast"], init_hour, int(init_hour+24*days))
data_dict["prices"] = {}
data_dict["prices"]["intraday"] = data_json["prices"]["da"][5:int(init_hour+24*days)]



data_dict["bat_max_charging"] = data_json["bat_max_charging"]
data_dict["bat_max_discharging"] = data_json["bat_max_discharging"]
data_dict["bat_soc_0"] = [0.50] * num_prosumers
data_dict["bat_charge_eff"] = [1] * num_prosumers
data_dict["bat_discharge_eff"] = [1] * num_prosumers
data_dict["bat_max_soc"] = data_json["bat_max_soc"]
data_dict["bat_min_soc"] = data_json["bat_min_soc"]
data_dict["bat_capacity"] = data_json["bat_capacity"]
data_dict["building_power_limit"] = data_json["building_power_limit"]
data_dict["available_devices"] = data_json["available_devices"]
data_dict["ancillary_services_frequency"] = data_json["ancillary_services_frequency"]

data_dict["da"] = data_json["da"][init_hour:int(init_hour+24*days)]
data_dict["affr_down"] = data_json["affr_down"][init_hour:int(init_hour+24*days)]
data_dict["affr_up"] = data_json["affr_up"][init_hour:int(init_hour+24*days)]
data_dict["fcr"] = data_json["fcr"][init_hour:int(init_hour+24*days)]

if version == 0:
    model = optimiser_rt_base.rt_model(days=days, num_prosumers=num_prosumers, data_dict=data_dict, num_offers_hour=num_offers_hour)

    solver = SolverFactory('scip')
    results = solver.solve(model, tee=True)

    print(f"fo: {pe.value(model.objective)}")

    t_range = getattr(model, "period_range")
    p_range = getattr(model, "prosumers_range")
    s_range = getattr(model, "scenarios_range")

    bat_operation = [[[getattr(model, "battery_operation")[s, p, t].value for t in t_range] for p in p_range] for s in
                     s_range]
    bat_soc = [[[getattr(model, "battery_soc")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]

    pv_gen = [[[getattr(model, "pv")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]
    pv_curt = [[[getattr(model, "pv_curt")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]

    eps1 = [[getattr(model, "eps_max")[s, t].value for t in t_range] for s in s_range]
    eps2 = [[getattr(model, "eps_min")[s, t].value for t in t_range] for s in s_range]
    print("max eps s1: "+str(int(max(eps1[0]))))
    print("max eps s1: "+str(int(max(eps2[0]))))
    print("max eps s2: "+str(int(max(eps1[1]))))
    print("max eps s2: "+str(int(max(eps2[1]))))
    print("sum eps s1: "+str(int(sum(eps1[0]))))
    print("sum eps s1: "+str(int(sum(eps2[0]))))
    print("sum eps s2: "+str(int(sum(eps1[1]))))
    print("sum eps s2: "+str(int(sum(eps2[1]))))


    # =============================== Plot Results===========================
    # plot_battery_charge_discharge(model)

    plot_battery_SoC(model)
    plot_buildings_energy(model)

    #plot_pyomo_market(model)
    plot_battery_SoC_aggregated(model)
    plot_generation_consumption_aggregated(model)

elif version == 1:

    model = optimiser_rt_battery_binary.rt_model(days=days, num_prosumers=num_prosumers, data_dict=data_dict,
                                       num_offers_hour=num_offers_hour)

    solver = SolverFactory('scip')
    results = solver.solve(model, tee=True)

    print(f"fo: {pe.value(model.objective)}")

    # ===============================Results evaluation======================
    output_analysis.analysing_dessagregation(model, data_dict)
    output_analysis.prevent_simultaneous_charging_discharging(model)

    # =============================== Plot Results===========================
    plot_battery_charge_discharge(model)

    plot_battery_SoC(model)
    plot_buildings_energy(model)

    # plot_pyomo_market(model)
    plot_battery_SoC_aggregated(model)
    plot_generation_consumption_aggregated(model)

