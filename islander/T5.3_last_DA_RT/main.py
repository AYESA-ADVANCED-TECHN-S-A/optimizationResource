
from optimiser import *
from plot import *
from output_analysis import *


model = da_model(days=2, num_prosumers=33, num_offers_hour=1, real_data=False)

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
pv_curt = [[[getattr(model, "pv_curt")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]

# ===============================Results evaluation======================
# prevent_simultaneous_charging_discharging(model)

# =============================== Plot Results===========================
# plot_battery_charge_discharge(model)

# plot_battery_SoC(model)
# plot_buildings_energy(model)

plot_pyomo_market(model)
# plot_battery_SoC_aggregated(model)
# plot_generation_consumption_aggregated(model)

print()