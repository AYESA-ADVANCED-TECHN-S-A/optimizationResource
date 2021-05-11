from pyomo.environ import *
"""
Classic Knapsack problem, 

Given a Knapsack with a specific weight it can hold (maxWeight) 
and a set of tools with a specific value and weight assigned to each one, 
choose which tools to put in the knapsack,
maximizing the total value while not exceeding the maximum weight

"""
knapsack = AbstractModel()

knapsack.ITEMS = Set()
knapsack.VALUES = Param(knapsack.ITEMS,
                        initialize=[8, 3, 6, 11])
knapsack.weights = Param(knapsack.ITEMS,
                         initialize=[5, 7, 4, 3])
knapsack.maxWeight = Param(within=PositiveIntegers,
                           initialize=14)
knapsack.x = Var(knapsack.ITEMS, within=Binary)


def obj_rule(knapsack):
    return sum(knapsack.x[i] * knapsack.VALUES[i] for i in knapsack.ITEMS)


knapsack.obj = Objective(sense=maximize, rule=obj_rule)


def weight_rule(knapsack):
    return sum(knapsack.x[i] * knapsack.weights[i] for i in knapsack.ITEMS) <= knapsack.maxWeight


knapsack.weightConstraint = Constraint(rule=weight_rule)
