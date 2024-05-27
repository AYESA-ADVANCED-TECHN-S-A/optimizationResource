import pyomo.environ as pe
from pyomo.opt import SolverFactory
from plot import *
from pyomo.environ import value

from da_constraints import *
from data_simulator import *


def da_model(days, num_prosumers, num_scenarios=2, num_offers_hour=1, real_data=True):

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
    model.affr_down_4_hours = pe.Var(range(int(num_period / 4)), within=pe.NonNegativeReals)  # One element every 4 hours
    model.affr_up_4_hours = pe.Var(range(int(num_period / 4)), within=pe.NonPositiveReals)  # One element every 4 hours
    model.fcr_4_hours = pe.Var(range(int(num_period / 4)), within=pe.NonNegativeReals)  # One element every 4 hours

    model.p_da = pe.Var(period_range, within=pe.NonNegativeReals)
    model.n_da = pe.Var(period_range, within=pe.NonNegativeReals)

    # Parameters

    model.period_range = period_range
    model.prosumers_range = prosumers_range
    model.scenarios_range = scenarios_range

    model.bat_max_charging = [20] * num_prosumers
    model.bat_max_discharging = [20] * num_prosumers
    model.bat_soc_0 = [0.2] * num_prosumers
    model.bat_charge_eff = [0.9] * num_prosumers
    model.bat_discharge_eff = [0.8] * num_prosumers
    model.bat_max_soc = [0.80] * num_prosumers
    model.bat_min_soc = [0.20] * num_prosumers
    model.bat_capacity = [40] * num_prosumers
    model.num_offers_hour = num_offers_hour  # Num offers in one hour
    model.building_power_limit = [10] * num_prosumers

    if real_data:
        model.pv_gen_forecast = [[
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.1, 0.4, 0.75, 1.25, 1.6, 1.9,
            2.0, 1.9, 1.6, 1.25, 0.75, 0.4, 0.1, 0.0, 0.0, 0.0, 0.0, 0.0
        ]*days] * num_prosumers
    else:
        model.pv_gen_forecast = generate_solar_generation(days=days, mean_max_power=2, num_prosumers=num_prosumers)
    #model.pv_gen_forecast = [[0]*num_period] * num_prosumers


    if real_data:
        model.consumption = [[
                                 0.8, 0.8, 0.8, 0.8, 0.8, 0.8, 2.0, 2.0, 2.0, 0.5, 0.5, 0.5,
                                 0.5, 0.5, 0.5, 0.5, 0.5, 2.5, 2.5, 2.5, 2.5, 2.5, 0.8, 0.8
                             ] * days] * num_prosumers
    else:
        model.consumption = generate_consumption(days=days, mean_consumption=1.5, variability=1, num_prosumers=num_prosumers)

    #model.consumption = [[0]*num_period] * num_prosumers


    # model.da_market_price = [2, 3, 9, 1, 18, 9, 10, 12, 13, 200, 16, 18, 18, 16, 15, 13, 12, 10, 9, 7, 6, 4, 3, 2]
    # model.afrr_market_price = [7, 4, 4, 2, 18, 13, 8, 12, 13, 1, 18, 23, 14, 11, 19, 11, 11, 7, 9, 6, 2, 7, 0, 1]

    # Data from 7/4/23 https://transparency.entsoe.eu/
    # model.da_market_price_real = [
    # 97.745, 99.6625, 99.1375, 101.7175, 100.67, 99.57, 110.2575, 120.7825,
    # 119.08, 106.525, 101.19, 95.6375, 93.6425, 86.4525, 81.5075, 86.47,
    # 88.41, 95.4, 106.1275, 127.0625, 129.2175, 127.365, 125.075, 115.155]

    model.affr_up_price_real = create_prices_every_x_hours(prices=[0.6, 1.13, 2.15, 0.5, 2.22, 1.54]*days, hours=4)
    model.affr_down_price_real = create_prices_every_x_hours(prices=[0.86, 0.62, 0.72, 2.02, 0.54, 0.23]*days, hours=4)
    model.fcr_price_real = create_prices_every_x_hours(prices=[1.4, 1.5, 2.21, 1.86, 2.0, 1.21]*days, hours=4)

    # Data from 1/10/23 https://transparency.entsoe.eu/

    model.da_market_price_real = [370.66, 339.85, 288.97, 287.88, 282.86, 288.00, 342.56, 368.00, 368.86, 290.75, 238.46, 157.66,
                        92.80, 55.52, 67.78, 134.46, 219.80, 322.99, 530.12, 629.82, 596.72, 505.33, 491.90, 409.30]*days

    model.affr_up_activation_price_real = create_prices_every_x_hours(prices=[145, 150, 146, 0.5, 150, 150]*days, hours=4)
    model.affr_down_activation_price_real = create_prices_every_x_hours(prices=[-43, 0, -30, 60, 0, -22]*days, hours=4)
    model.fcr_activation_price_real = create_prices_every_x_hours(prices=[1.4, 1.5, 2.21, 1.86, 2.0, 1.21]*days, hours=4)

    model.market_probability_scenarios = [
        {
            "DA": 1,
            "aFRR-d": 1,
            "aFRR-u": 0,
            "FCR": 1
        },
        {
            "DA": 1,
            "aFRR-d": 0,
            "aFRR-u": 1,
            "FCR": -1
        }
    ]
    # model.market_probability_scenarios = [
    #     {
    #         "DA": 1,
    #         "aFRR-d": 0.70,
    #         "aFRR-u": 0.30
    #     },
    #     {
    #         "DA": 1,
    #         "aFRR-d": 0.30,
    #         "aFRR-u": 0.70
    #     }
    # ]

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

    # ========================== PV ===================================
    model.pv_gen_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=pv_gen_rule)
    model.pv_curt_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=pv_max_curt_rule)

    # ========================= Buildings ============================
    model.building_min_power_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
                                                        rule=building_min_power_flow_rule)
    model.building_max_power_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
                                                        rule=building_max_power_flow_rule)

    # =========================== Market ============================
    model.market_constraint = pe.Constraint(scenarios_range, period_range, rule=market_rule)
    model.positive_negative_da_constraint = pe.Constraint(period_range, rule=separate_positive_negative_da_rule)

    # =========================== DA Market ============================
    model.da_market_4_hours_constraint = pe.Constraint(period_range, rule=market_4_hours_same_offer_rule)
    model.affr_down_4_hours_constraint = pe.Constraint(period_range, rule=affr_down_4_hours_same_offer_rule)
    model.affr_up_4_hours_constraint = pe.Constraint(period_range, rule=affr_up_4_hours_same_offer_rule)
    model.fcr_4_hours_constraint = pe.Constraint(period_range, rule=fcr_4_hours_same_offer_rule)

    # =========================== Aux ============================



    #  Objective Function

    model.objective = pe.Objective(
        expr=sum(
            (model.da_market[t] * model.da_market_price_real[t])
            - (model.affr_down[t] * model.affr_down_price_real[t])
            - (model.affr_down[t] * model.affr_down_activation_price_real[t] * 0.3)  # Cost price is negative
            + (model.affr_up[t] * model.affr_up_price_real[t])
            + (model.affr_up[t] * model.affr_up_activation_price_real[t] * 0.3)
            - (model.fcr[t] * model.fcr_price_real[t])
            - (model.fcr[t] * model.affr_down_activation_price_real[t] * 0.5)
            - (model.fcr[t] * model.affr_up_activation_price_real[t] * 0.5)
            for t in period_range),
        sense=pe.minimize)

    # model.objective = pe.Objective(
    #     expr=sum(
    #         (model.p_da[t] * model.da_market_price_real[t])
    #         - (model.affr_down[t] * model.affr_down_price_real[t])
    #         + (model.affr_up[t] * model.affr_up_price_real[t])
    #         - (model.fcr[t] * model.fcr_price_real[t])
    #         for t in period_range),
    #     sense=pe.minimize)

    return model


def create_prices_every_x_hours(prices, hours):
    """ It takes each price and enters it as many times as there are hours in a list."""
    final_list = []
    for p in prices:
        final_list = final_list + ([p]*hours)

    return final_list
