import pyomo.environ as pe
from pyomo.opt import SolverFactory
from plot import *
from pyomo.environ import value

from da_constraints import *
from output_analysis import *


def da_model(days, num_prosumers, num_scenarios=2, num_offers_hour=1):

    # Energy aggregation to market -
    # Energy market to aggregation +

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
    model.battery_discharging = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)
    model.battery_charging = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)
    model.battery_charging_bool = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.Binary)
    model.battery_soc = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)

    # ========================== PV ===================================
    model.pv = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)
    model.pv_curt = pe.Var(scenarios_range, prosumers_range, period_range, within=pe.NonNegativeReals)

    # =========================== DA Market ============================
    model.da_market = pe.Var(period_range, within=pe.Reals)
    model.da_market_4_hours = pe.Var(range(int(num_period / 4)), within=pe.Reals)  # One element every 4 hours

    # =========================== AS Market ============================
    model.afrr_down = pe.Var(period_range, within=pe.NonNegativeReals)
    model.afrr_up = pe.Var(period_range, within=pe.NonPositiveReals)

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

    #model.pv_gen_forecast = [[20, 20, 20, 20, 1, 0, 0, 0, 0, 20, 16, 18, 18, 0, 0, 0, 12, 10, 9, 7, 0, 0, 3, 2]] * num_prosumers
    model.pv_gen_forecast = [[0]*num_period] * num_prosumers

    # model.consumption = [[18, 18, 19, 10, 1, 0, 0, 0, 0, 15, 14, 18, 18, 0, 0, 0, 14, 10, 8, 7, 0, 0, 3, 8]] * num_prosumers
    model.consumption = [[0]*num_period] * num_prosumers


    model.da_market_price = [2, 3, 9, 1, 18, 9, 10, 12, 13, 200, 16, 18, 18, 16, 15, 13, 12, 10, 9, 7, 6, 4, 3, 2]
    model.afrr_market_price = [7, 4, 4, 2, 18, 13, 8, 12, 13, 1, 18, 23, 14, 11, 19, 11, 11, 7, 9, 6, 2, 7, 0, 1]

    # model.market_probability_scenarios = [
    #     {
    #         "DA": 1,
    #         "aFRR-d": 1,
    #         "aFRR-u": 0
    #     },
    #     {
    #         "DA": 1,
    #         "aFRR-d": 0,
    #         "aFRR-u": 1
    #     }
    # ]
    model.market_probability_scenarios = [
        {
            "DA": 1,
            "aFRR-d": 0.70,
            "aFRR-u": 0.30
        },
        {
            "DA": 1,
            "aFRR-d": 0.30,
            "aFRR-u": 0.70
        }
    ]

    # Expressions

    model.building_energy = pe.Expression(scenarios_range, prosumers_range, period_range, rule=building_net_energy)

    # Constraints

    # =========================== Battery Binary =============================
    model.bat_operation_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=bat_operation_rule)
    model.bat_max_charging_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=bat_max_charging_rule)
    model.bat_max_discharging_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=bat_max_discharging_rule)
    model.battery_soc_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=battery_soc_rule)
    model.battery_max_soc_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=battery_max_soc_rule)
    model.battery_min_soc_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range, rule=battery_min_soc_rule)

    # =========================== Battery no Binary =============================
    # model.battery_max_operation_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
    #                                                        rule=battery_max_operation_rule)
    # model.battery_min_operation_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
    #                                                        rule=battery_min_operation_rule)
    # model.battery_soc_operation_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
    #                                                        rule=battery_soc_operation_rule)
    # model.battery_max_soc_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
    #                                                  rule=battery_max_soc_rule)
    # model.battery_min_soc_constraint = pe.Constraint(scenarios_range, prosumers_range, period_range,
    #                                                  rule=battery_min_soc_rule)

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

    # =========================== DA Market ============================
    model.da_market_4_hours_constraint = pe.Constraint(period_range, rule=market_4_hours_same_offer_rule)

    # =========================== Aux ============================
    # model.aux1 = pe.Constraint(period_range, rule=aux_limit_rule)
    # model.aux2 = pe.Constraint(period_range, rule=aux_limit_rule2)
    # model.aux3 = pe.Constraint(period_range, rule=aux_limit_rule3)
    # model.aux4 = pe.Constraint(period_range, rule=aux_limit_rule4)

    #  Objective Function

    model.objective = pe.Objective(
        expr=sum(
            (model.da_market[t] * model.da_market_price[t]) + (model.afrr_down[t] * model.afrr_market_price[t]) +
            (model.afrr_up[t] * model.afrr_market_price[t])
            for t in period_range),
        sense=pe.minimize)

    return model


####### main #######


model = da_model(days=1, num_prosumers=5, num_offers_hour=1, )

solver = SolverFactory('scip')
results = solver.solve(model, tee=True)

print(f"fo: {pe.value(model.objective)}")

t_range = getattr(model, "period_range")
p_range = getattr(model, "prosumers_range")
s_range = getattr(model, "scenarios_range")

bat_operation = [[[getattr(model, "battery_operation")[s, p, t].value for t in t_range] for p in p_range] for s in
                 s_range]
bat_char = [[[getattr(model, "battery_charging")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]
bat_disch = [[[getattr(model, "battery_discharging")[s, p, t].value for t in t_range] for p in p_range] for s in
             s_range]
bat_soc = [[[getattr(model, "battery_soc")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]

pv_gen = [[[getattr(model, "pv")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]
pv_curt = [[[getattr(model, "pv_curt")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]

# ===============================Results evaluation======================
prevent_simultaneous_charging_discharging(model)

# =============================== Plot Results===========================
# plot_battery_charge_discharge(model)
#plot_battery_SoC(model)

# plot_buildings_energy(model)

plot_pyomo_market(model)
plot_battery_SoC_aggregated(model)
plot_generation_consumption_aggregated(model)

print()
