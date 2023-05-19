# Importing libraries
import pyomo.opt as po
from dashboard import plot_bids_and_prices, plot_soc_hourly, plot_node_resources, plot_battery_operation, \
    plot_average_soc_hourly, settlements, open_settlements, settlements_vol
from islander.util.examples.pyomo.ConcreteKnapsack import opt
from pymodel import optimal_da_model


# Imput for the model
C = 5   # max power flow (kW) between the nodes
nt = 24 # Number of hours
nn = 33  # Number of nodes/prosumers
Cop = 2 # ($/kWh) Operation cost of the battery

# Choosing solver
solver = po.SolverFactory('cplex') # 'glpk'

# Choosing optimization mode
mode = 'sim'

# creating model
model, forecasted_data, new_dicts = optimal_da_model(C, nt, nn, Cop, mode, solver)

# Solving the problem
results = opt.solve(model, tee=True)

# Analysis of results

# Print the DA awards
model.day_ahead.pprint()

# Plotting DA awards and prices
# plot_bids_and_prices(model, forecasted_data)

# Plotting average SOC over the prosumers
# plot_average_soc_hourly(model, new_dicts, nn)

# Plotting hourly SOC and limits for a specific prosumer
# plot_soc_hourly(model, new_dicts, nn, 2)

# Plotting the battery operation for a specific prosumer
# plot_battery_operation(model, 2, nn)

# Plotting node resources per hour for a specific prosumer
# plot_node_resources(2, new_dicts, model, nn)

# Decoupling market settlements over the prosumers and returning a specific prosumer settlement
# df = settlements(model, forecasted_data, nn, 1)
# open_settlements(model, forecasted_data, nn, 1)

# Volume of energy in the markets
# settlements_vol(model, forecasted_data, nn)

# Average gain with the market structure and DR

