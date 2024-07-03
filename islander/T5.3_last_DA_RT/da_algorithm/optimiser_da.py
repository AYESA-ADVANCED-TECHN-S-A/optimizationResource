from da_constraints import *
import pyomo.environ as pe


def da_model(days, num_prosumers, data_dict, num_scenarios=3, num_offers_hour=1):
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
    # model.battery_discharging = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)
    # model.battery_charging = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)
    # model.battery_charging_bool = pe.Var(prosumers_range, period_range, within=pe.Binary)
    model.battery_soc = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)
    model.eps_max_soc = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)
    model.eps_min_soc = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)

    # ========================== PV ===================================
    model.pv = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)
    model.pv_curt = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)

    # =========================== DA Market ============================
    model.da_market = pe.Var(period_range, within=pe.Reals)
    model.da_market_4_hours = pe.Var(range(int(num_period / 4)), within=pe.Reals)  # One element every 4 hours

    # =========================== AS Market ============================
    model.affr_down = pe.Var(period_range, within=pe.NonNegativeReals)
    model.affr_up = pe.Var(period_range, within=pe.NonPositiveReals)
    model.fcr = pe.Var(period_range, within=pe.NonNegativeReals)
    model.affr_down_4_hours = pe.Var(range(int(num_period / 4)),
                                     within=pe.NonNegativeReals)  # One element every 4 hours
    model.affr_up_4_hours = pe.Var(range(int(num_period / 4)), within=pe.NonPositiveReals)  # One element every 4 hours
    model.fcr_4_hours = pe.Var(range(int(num_period / 4)), within=pe.NonNegativeReals)  # One element every 4 hours

    model.p_da = pe.Var(period_range, within=pe.NonNegativeReals)
    model.n_da = pe.Var(period_range, within=pe.NonNegativeReals)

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

    model.affr_up_price_real = data_dict["prices"]["affr_up"]
    model.affr_down_price_real = data_dict["prices"]["affr_down"]
    model.fcr_price_real = data_dict["prices"]["fcr"]

    model.da_market_price_real = data_dict["prices"]["da"]

    model.affr_up_activation_price_real = data_dict["prices"]["affr_up_activation"]
    model.affr_down_activation_price_real = data_dict["prices"]["affr_down_activation"]
    model.fcr_activation_price_real = data_dict["prices"]["fcr_activation"]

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
        },
        {  # Only DA scenario
            "DA": 1,
            "aFRR-d": 0,
            "aFRR-u": 0,
            "FCR": 0
        }
    ]
    # Expressions

    model.building_energy = pe.Expression(scenarios_range, prosumers_range, period_range, rule=building_net_energy)

    # Constraints

    # =========================== Battery Binary =============================
    # model.bat_operation_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=bat_operation_rule)
    # model.bat_max_charging_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=bat_max_charging_rule)
    # model.bat_max_discharging_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=bat_max_discharging_rule)
    # model.battery_soc_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=battery_soc_rule)
    # model.battery_max_soc_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=battery_max_soc_rule)
    # model.battery_min_soc_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=battery_min_soc_rule)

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
    model.max_dif_soc_scenarios_constraint = pe.Constraint(scenarios_range, period_range,
                                                           rule=max_dif_soc_scenarios_rule)
    model.min_dif_soc_scenarios_constraint = pe.Constraint(scenarios_range, period_range,
                                                           rule=min_dif_soc_scenarios_rule)

    # ========================== PV ===================================
    model.pv_gen_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=pv_gen_rule)
    model.pv_curt_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=pv_max_curt_rule)

    # ========================= Buildings ============================
    model.building_min_power_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
                                                        rule=building_min_power_flow_rule)
    model.building_max_power_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
                                                        rule=building_max_power_flow_rule)

    # =========================== Market ============================
    model.market_constraint = pe.Constraint(scenarios_range, period_range, rule=market_rule_da)
    model.positive_negative_da_constraint = pe.Constraint(period_range, rule=separate_positive_negative_da_rule)

    # =========================== DA Market ============================
    model.da_market_4_hours_constraint = pe.Constraint(period_range, rule=market_4_hours_same_offer_rule)
    model.affr_down_4_hours_constraint = pe.Constraint(period_range, rule=affr_down_4_hours_same_offer_rule)
    model.affr_up_4_hours_constraint = pe.Constraint(period_range, rule=affr_up_4_hours_same_offer_rule)
    model.fcr_4_hours_constraint = pe.Constraint(period_range, rule=fcr_4_hours_same_offer_rule)

    model.max_affr_up_constraint = pe.Constraint(rule=max_affr_up_rule)
    model.max_affr_down_constraint = pe.Constraint(rule=max_affr_down_rule)
    model.max_fcr_constraint = pe.Constraint(rule=max_fcr_rule)

    #  Objective Function

    model.objective = pe.Objective(
        expr=
        sum(
            (model.da_market[t] * model.da_market_price_real[t])
            - (model.affr_down[t] * model.affr_down_price_real[t])
            - (model.affr_down[t] * model.affr_down_activation_price_real[
                t] *  # Cost price is negative (negative cost, positive profit)
               model.ancillary_services_frequency["affr_down"]["expected_percentage_activated"])
            + (model.affr_up[t] * model.affr_up_price_real[t]) * 10000
            + (model.affr_up[t] * model.affr_up_activation_price_real[t] *
               model.ancillary_services_frequency["affr_up"]["expected_percentage_activated"])
            - (model.fcr[t] * model.fcr_price_real[t])
            + (model.fcr[t] * model.fcr_activation_price_real[t] *
               model.ancillary_services_frequency["fcr_down"]["expected_percentage_activated"])
            - (model.fcr[t] * model.fcr_activation_price_real[t] *
               model.ancillary_services_frequency["fcr_up"]["expected_percentage_activated"])
            for t in period_range) +
        sum(sum(sum(model.eps_max_soc[s, p, t] + model.eps_min_soc[s, p, t]
                    for t in model.period_range) for p in model.prosumers_range) for s in
            model.scenarios_range) * 10000000,
        sense=pe.minimize)

    return model
