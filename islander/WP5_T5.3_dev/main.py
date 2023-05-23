# Importing libraries
import pyomo.opt as po
from dashboard import plot_bids_and_prices, plot_soc_hourly, plot_node_resources, plot_battery_operation, \
    plot_average_soc_hourly, settlements, open_settlements, settlements_vol, count_nonzero_charging_discharging, \
    open_net_energy, print_net_energy, plot_bids_and_prices_rt
from islander.util.examples.pyomo.ConcreteKnapsack import opt
from pymodel import optimal_da_model
from pymodel_stochastic import stochastic_da_model
from pymodel_RT import optimal_rt_model
from pymodel_bin import optimal_da_model_bin
from simulator_prosumers import create_prosumers_list

# Imput for the model
C = 5   # max power flow (kW) between the nodes
nt = 24 # Number of hours
nn = 5  # Number of nodes/prosumers
Cop = 2 # ($/kWh) Operation cost of the battery
OF = 0

# Choosing solver
solver = po.SolverFactory('glpk')

# Reading data
new_dicts, forecasted_data = create_prosumers_list(nn)
f_max = {i: C for i in range(nn)}


# creating model
model1 = optimal_da_model(C, nt, nn, Cop, new_dicts, forecasted_data, f_max)
# model1 = stochastic_da_model(C, nt, nn, Cop, new_dicts, forecasted_data, f_max)
# model2 = optimal_da_model_bin(C, nt, nn, Cop, new_dicts, forecasted_data, f_max, OF)

# Solving the problem
results1 = opt.solve(model1, tee=True)
# results2 = opt.solve(model2, tee=True)
day_ahead = list(model1.day_ahead.get_values().values())

model1_rt = optimal_rt_model(C, nt, nn, Cop, new_dicts, forecasted_data, f_max, day_ahead)
results2 = opt.solve(model1_rt, tee=True)

# Analysis of results

# Value of objective function
#print("LP Final value of the objective function:", round(model1_rt.objective(), 2))
# print("MILP Final value of the objective function:", round(model2.objective(),2))

# checking if there are charging and discharging at the same time
count_nonzero_charging_discharging(model1_rt, nt, nn)

# Print the DA awards
#model1.day_ahead.pprint()
# model2.day_ahead.pprint()
# model2.battery_operation.pprint()
# model2.battery_discharging.pprint()
# model2.battery_charging.pprint()

#  Opening/printing net energy in a excel file
#open_net_energy(model1, nn)
#print_net_energy(model1, nn)

# Plotting DA awards and prices
#plot_bids_and_prices(model1, forecasted_data)
# plot_bids_and_prices(model2, forecasted_data)

# Plotting RT awards and prices
plot_bids_and_prices_rt(model1_rt, forecasted_data,day_ahead)

# Plotting average SOC over the prosumers
# plot_average_soc_hourly(model1, new_dicts, nn)

# Plotting hourly SOC and limits for a specific prosumer
# plot_soc_hourly(model1, new_dicts, nn, 2)

# Plotting the battery operation for a specific prosumer
# plot_battery_operation(model1, 2, nn)

# Plotting node resources per hour for a specific prosumer
# plot_node_resources(2, new_dicts, model1, nn)

# Decoupling market settlements over the prosumers and returning a specific prosumer settlement
# df = settlements(model1, forecasted_data, nn, 1)
# open_settlements(model1, forecasted_data, nn, 1)

# Volume of energy in the markets
# settlements_vol(model1, forecasted_data, nn)
#
# Average gain with the market structure and DR

