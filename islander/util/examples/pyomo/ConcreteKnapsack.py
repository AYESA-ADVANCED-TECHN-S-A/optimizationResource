from pyomo.environ import *

knapsack = ConcreteModel()
weights = {0: 5, 1: 7, 2: 4, 3: 3}
values = {0: 8, 1: 3, 2: 6, 3: 11}
knapsack.items = range(4)
maxWeight = 14

knapsack.x = Var(knapsack.items, within=Binary)

knapsack.obj = Objective(
    expr=sum(values[i]*knapsack.x[i] for i in knapsack.items), 
    sense=maximize)

knapsack.maxWeightConstraint = Constraint(
    expr=sum(weights[i]*knapsack.x[i] for i in knapsack.items) <= maxWeight)

opt = SolverFactory('glpk')
opt.solve(knapsack)
knapsack.display()