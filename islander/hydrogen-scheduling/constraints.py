import math
from pyomo.environ import *

# Hydrogen constraints
def positive_hydrogen_storage_rule(model, t):
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return 0.0 <= (model.initial_charge * model.pci_h2 +
                   sum(model.hydrogen_charging_efficiency[i] * sum(model.hydrogen_charging[i][:t + 1])
                       for i in model.electrolyzer_num_range) -
                   model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t + 1]))


def max_hydrogen_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.stored_hydrogen * model.pci_h2 >= (
            model.initial_charge * model.pci_h2 +
            sum(model.hydrogen_charging_efficiency[i] * sum(model.hydrogen_charging[i][:t + 1])
                for i in model.electrolyzer_num_range) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t + 1]))


def hydrogen_energy_flow_rule(model, t):
    """Constraint in energy. Energy exiting the battery cannot be higher than the stored energy amount"""
    return model.hydrogen_discharging[t] * model.hydrogen_discharging_efficiency <= (
            model.initial_charge * model.pci_h2 +
            sum(model.hydrogen_charging_efficiency[i] * sum(model.hydrogen_charging[i][:t])
                for i in model.electrolyzer_num_range) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t]))


def hydrogen_Pmax_electrolyzer_rule(model, t, i):
    """Contraint in energy. Energy save cannot be higher than the maximum power of the electrolyzer """
    return model.maxP_electrolizer[i] * model.hours_per_timestep >= model.hydrogen_charging[i][t]

def hydrogen_Pmax_fuel_cell_rule(model, t):
    """Contraint in energy. Energy save cannot be higher than the maximum power of the fuel cell """
    return model.maxP_fuel_cell * model.hours_per_timestep >= (
            model.hydrogen_discharging_efficiency * model.hydrogen_discharging[t])


def hydrogen_period_charge_rule(model, t, i):
    """Constrain to the charge period"""

    if not model.period_charge[t]:
        return model.hydrogen_charging[i][t] == 0
    else:
        return model.hydrogen_charging[i][t] >= 0


def hydrogen_period_discharge_rule(model, t):
    """Constrain to the discharge period"""
    if not model.period_discharge[t]:
        return model.hydrogen_discharging[t] == 0
    else:
        return model.hydrogen_discharging[t] >= 0


def surplus_energy_rule(model, t):
    """Constrain to set when transform energy into hydrogen"""
    surplus = model.generation[t] - model.consumption[t]
    if surplus >= 0:
        return sum(model.hydrogen_charging[i][t] for i in model.electrolyzer_num_range) <= surplus
    else:
        return sum(model.hydrogen_charging[i][t] for i in model.electrolyzer_num_range) == 0


def needed_energy_rule(model, t):
    """Constrain to set when transform hydrogen into energy"""
    needed = model.consumption[t] - model.generation[t]

    if needed >= 0:
        return (model.hydrogen_discharging[t]) <= needed
    else:
        return model.hydrogen_discharging[t] == 0


def minimum_end_charge_rule(model):
    """Constraints to set a min charge to be in the storage at the end"""
    return model.minimum_end_charge * model.pci_h2 <= (model.initial_charge * model.pci_h2 +
                   sum(model.hydrogen_charging_efficiency[i] * sum(model.hydrogen_charging[i][:])
                       for i in model.electrolyzer_num_range) -
                   model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:]))



# def available_energy_electrolyzer_rule(model,t,e):
#     """Constraints to limit the energy used in the electrolyzer"""
#     return model.hydrogen_charging[e][t] <= model.generation_electrolyzer[e][t]

def set_binary_Var_charge_rule(model, t):
    """Contraint to set the binary charge Var"""
    waiting_timesteps = math.ceil(
        model.waiting_time_step_change / model.hours_per_timestep)  # Getting the number of timesteps we have to wait
    # if we need to wait 1.1 timesteps, The system wait 2. Math.ceil always rounds up
    # We are going to add all the "waiting_timesteps" before. If the sum is 0, we can discharge, else, we wait.
    t_before = t - waiting_timesteps  # The first day to see the waiting time. If we want to dicharge, we have to see since t_before that the storage has not charge
    if t_before < 0:
        t_before = 0  # We have to control the t_before isn´t less than 0

    sum_charge = sum(sum(model.hydrogen_charging[i][t_before:t])
                 for i in model.electrolyzer_num_range)

    return sum_charge <= model.hydrogen_charging_break[t] * 999999999

def hydrogen_break_charge_rule(model, t):
    """Using break time var to know when we can use the fuel cell after charge"""
    return model.hydrogen_discharging[t] <= (1 - model.hydrogen_charging_break[t]) * 999999999


def set_binary_Var_discharge_rule(model, t):
    """Contraint to set the binary discharge Var"""
    waiting_timesteps = math.ceil(
        model.waiting_time_step_change / model.hours_per_timestep)  # Getting the number of timesteps we have to wait
    # if we need to wait 1.1 timesteps, The system wait 2. Math.ceil always rounds up
    # We are going to add all the "waiting_timesteps" before. If the sum is 0, we can discharge, else, we wait.
    t_before = t - waiting_timesteps  # The first day to see the waiting time. If we want to dicharge, we have to see since t_before that the storage has not charge
    if t_before < 0:
        t_before = 0  # We have to control the t_before isn´t less than 0

    sum_discharge = sum(model.hydrogen_discharging[t_before:t])

    return sum_discharge <= model.hydrogen_discharging_break[t] * 999999999

def hydrogen_break_discharge_rule(model, t):
    """Using break time var to know when we can use the electrolyzer after discharge"""

    sum_charge = sum(model.hydrogen_charging[i][t]
                     for i in model.electrolyzer_num_range)

    return sum_charge <= (1 - model.hydrogen_discharging_break[t]) * 999999999




