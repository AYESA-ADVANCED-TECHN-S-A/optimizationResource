from pyomo.environ import *

"""
Given a specific number of batteries, each of which has a different cost to be activated and an output value,
minimize the total cost during a time period (e.g. a day made of 24h)
without going below the minimum energy output required at every time step (hour)

"""
model = AbstractModel()

# Batteries
model.batteries = Set()
# Time steps
model.time_steps = Set()
# Costs
model.cost = Param(model.batteries, within=pyomo.environ.PositiveReals)
# Energy output
model.output = Param(model.batteries, within=pyomo.environ.PositiveReals)
# Minimum output per hour
model.minimum_output = Param(model.time_steps, within=pyomo.environ.PositiveReals)
# Double index variables
model.x = Var(model.batteries, model.time_steps, within=pyomo.environ.Binary)


# Energy output at every time step
def output_rule(model, j):
    return sum(model.x[i, j] * model.output[i] for i in model.batteries) >= model.minimum_output[j]


model.output_constraint = Constraint(model.time_steps, rule=output_rule)

# Objective function
def total_cost(model):
    return sum(sum(model.x[i, j] * model.cost[i] for i in model.batteries) for j in model.time_steps)


model.objective = Objective(sense=minimize, rule=total_cost)


# instance = model.create_instance('easybatt.dat')
# opt =SolverFactory('glpk')
# opt.solve(instance)
# instance.display()
