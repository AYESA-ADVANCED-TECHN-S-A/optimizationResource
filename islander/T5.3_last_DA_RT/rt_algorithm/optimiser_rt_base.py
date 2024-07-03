from da_constraints import *
import pyomo.environ as pe


# Base optimiser. DA without markets and epsilon for aggregator equilibrium.

def rt_model(days, num_prosumers, data_dict, num_scenarios=2, num_offers_hour=1):

    # Energy aggregation to market (up) -
    # Energy market to aggregation (down) +

    # Battery to house -
    # House to battery +

    # Building energy surplus +
    # Building energy demand -

    num_period = 24 * days * num_offers_hour
    period_range = range(num_period)
    prosumers_range = range(num_prosumers)
    scenarios_range = range(num_scenarios)

    # Initializing the model
    model = pe.ConcreteModel()

    # Variables

    # ====================== Battery =================================
    model.battery_operation = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.Reals)
    model.battery_soc = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)
    model.eps_max_soc = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)
    model.eps_min_soc = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)

    # ========================== PV ===================================
    model.pv = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)
    model.pv_curt = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)

    # =========================== IntraDay Market ============================
    model.intra_day_market = pe.Var(period_range, within=pe.Reals)
    model.eps_max = pe.Var(scenarios_range, period_range, within=pe.NonNegativeReals)
    model.eps_min = pe.Var(scenarios_range, period_range, within=pe.NonNegativeReals)

    # Parameters

    model.period_range = period_range
    model.prosumers_range = prosumers_range
    model.scenarios_range = scenarios_range
    model.num_offers_hour = num_offers_hour

    model.bat_max_charging = data_dict["bat_max_charging"]
    model.bat_max_discharging = data_dict["bat_max_discharging"]
    model.bat_soc_0 = data_dict["bat_soc_0"]
    model.bat_charge_eff = data_dict["bat_charge_eff"]
    model.bat_discharge_eff = data_dict["bat_discharge_eff"]
    model.bat_max_soc = data_dict["bat_max_soc"]
    model.bat_min_soc = data_dict["bat_min_soc"]
    model.bat_capacity = data_dict["bat_capacity"]
    model.building_power_limit = data_dict["building_power_limit"]
    model.available_devices = data_dict["available_devices"]
    model.ancillary_services_frequency = data_dict["ancillary_services_frequency"]

    # TimeSeries Data
    model.pv_gen_forecast = data_dict["pv_gen_forecast"]
    model.consumption = data_dict["consumption_forecast"]

    # Market bids
    model.da_market = data_dict["da"]
    model.affr_down = data_dict["affr_down"]
    model.affr_up = data_dict["affr_up"]
    model.fcr = data_dict["fcr"]

    # Intraday Prices
    model.intra_day_prices = data_dict["prices"]["intraday"]

    model.market_probability_scenarios = [
        {
            "DA": 1,
            "aFRR-d": model.ancillary_services_frequency["affr_down"]["maximum_percentage_activated"],
            "aFRR-u": 0,
            "FCR": model.ancillary_services_frequency["fcr_down"]["maximum_percentage_activated"]
        },
        {
            "DA": 1,
            "aFRR-d": 0,
            "aFRR-u": model.ancillary_services_frequency["affr_up"]["maximum_percentage_activated"],
            "FCR": -model.ancillary_services_frequency["fcr_up"]["maximum_percentage_activated"]
        }
    ]

    # Expressions

    model.building_energy = pe.Expression(scenarios_range, prosumers_range, period_range, rule=building_net_energy)

    # Constraints

    # =========================== Battery no Binary =============================
    model.battery_max_operation_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
                                                           rule=battery_max_operation_rule)
    model.battery_min_operation_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
                                                           rule=battery_min_operation_rule)
    model.battery_soc_operation_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
                                                           rule=battery_soc_operation_rule)
    model.battery_max_soc_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
                                                     rule=battery_max_soc_rule)
    model.battery_min_soc_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
                                                     rule=battery_min_soc_rule)

    # ========================== PV ===================================
    model.pv_gen_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=pv_gen_rule)
    model.pv_curt_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=pv_max_curt_rule)

    # ========================= Buildings ============================
    model.building_min_power_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
                                                        rule=building_min_power_flow_rule)
    model.building_max_power_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
                                                        rule=building_max_power_flow_rule)

    # =========================== Market ============================
    model.market_constraint = pe.Constraint(scenarios_range, period_range, rule=market_rule_rt)




    #  Objective Function

    model.objective = pe.Objective(
        expr= sum(sum(model.eps_max[s, t] + model.eps_min[s, t]
               for t in model.period_range) for s in model.scenarios_range) +
              sum(sum(sum(model.eps_max_soc[s, p, t] + model.eps_min_soc[s, p, t]
                          for t in model.period_range) for p in model.prosumers_range) for s in
                  model.scenarios_range) * 10000000,
        sense=pe.minimize)


    return model
