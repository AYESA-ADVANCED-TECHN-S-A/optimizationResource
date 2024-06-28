import pyomo.environ as pe
from da_constraints import *
from pyomo.opt import SolverFactory
from plot import *


def test_battery_module():
    days = 1
    num_prosumers = 1

    period_range = range(24 * days)
    prosumers_range = range(num_prosumers)

    # Initializing the model
    model = pe.ConcreteModel()

    # Variables

    ## Battery
    model.battery_operation = pe.Var(prosumers_range, period_range, within=pe.Reals)
    model.battery_discharging = pe.Var(prosumers_range, period_range, within=pe.NonNegativeReals)
    model.battery_charging = pe.Var(prosumers_range, period_range, within=pe.NonNegativeReals)
    model.battery_soc = pe.Var(prosumers_range, period_range, within=pe.NonNegativeReals)

    ## PV
    model.pv = pe.Var(prosumers_range, period_range, within=pe.NonNegativeReals)
    model.pv_curt = pe.Var(prosumers_range, period_range, within=pe.NonNegativeReals)

    # Parameters

    model.period_range = period_range
    model.prosumers_range = prosumers_range

    model.bat_max_charging = [5] * num_prosumers
    model.bat_max_discharging = [5] * num_prosumers
    model.bat_soc_0 = [0.50] * num_prosumers
    model.bat_charge_eff = [0.9] * num_prosumers
    model.bat_discharge_eff = [0.8] * num_prosumers
    model.bat_max_soc = [0.80] * num_prosumers
    model.bat_min_soc = [0.20] * num_prosumers
    model.bat_capacity = [40] * num_prosumers

    # Constraints

    ## ================= Battery ===================
    model.bat_operation_constraint = pe.Constraint(prosumers_range, period_range, rule=bat_operation_binary_rule)
    model.bat_max_charging_constraint = pe.Constraint(prosumers_range, period_range, rule=bat_max_charging_binary_rule)
    model.bat_max_discharging_constraint = pe.Constraint(prosumers_range, period_range, rule=bat_max_discharging_binary_rule)
    model.battery_soc_constraint = pe.Constraint(prosumers_range, period_range, rule=battery_soc_binary_rule)
    model.battery_max_soc_constraint = pe.Constraint(prosumers_range, period_range, rule=battery_max_soc_rule)
    model.battery_min_soc_constraint = pe.Constraint(prosumers_range, period_range, rule=battery_min_soc_rule)

    ########### Aux market###########################

    model.aux_market = [2, 3, 4, 6, 7, 9, 10, 12, 13, 20, 16, 18, 18, 16, 15, 13, 12, 10, 9, 7, 6, 4, 3, 2]

    model.real_time = pe.Var(period_range, within=pe.Reals)

    def net_energy_rt_rule(model, t):
        return model.real_time[t] == \
               sum(model.battery_charging[p, t] for p in model.prosumers_range) - \
               sum(model.battery_discharging[p, t] for p in model.prosumers_range)

    model.net_energy_rt_constraint = pe.Constraint(period_range, rule=net_energy_rt_rule)

    model.objective = pe.Objective(
        expr=sum(
            model.real_time[t] * model.aux_market[t]
            for t in period_range),
        sense=pe.minimize)

    solver = SolverFactory('scip')
    results = solver.solve(model, tee=True)

    t_range = getattr(model, "period_range")
    p_range = getattr(model, "prosumers_range")

    # Results Values

    bat_operation = [[getattr(model, "battery_operation")[p, t].value for t in t_range] for p in p_range]
    bat_char = [[getattr(model, "battery_charging")[p, t].value for t in t_range] for p in p_range]
    bat_disch = [[getattr(model, "battery_discharging")[p, t].value for t in t_range] for p in p_range]
    bat_soc = [[getattr(model, "battery_soc")[p, t].value for t in t_range] for p in p_range]

    assert (bat_disch == [[-3.996802888650565e-16, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 5.0, 0.0, 5.0, 5.0, 4.200000000000003, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]])
    assert (bat_char == [[5.0, 5.0, 3.333333333333331, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]])