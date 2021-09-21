import pyomo.environ as pyo


EPS = 10**-3


def consumption_rule(model, t):
    """Constraint of the consumption demand (energy)"""
    return pyo.inequality(- EPS,
                          model.consumption_expr[t],
                          EPS)


def interconnection_rule(model, t):
    """Constraint in power"""
    return pyo.inequality(- model.cable_size,
                          model.net[t] / model.hours_per_timestep,
                          model.cable_size)


def lithium_auxiliary_1_rule(model, t):
    """Constraint in power"""
    return model.lithium_auxiliary[t] / model.hours_per_timestep - \
           model.lithium_max_power * model.lithium_boolean[t] <= 0.0


def lithium_auxiliary_2_rule(model, t):
    """Constraint in power"""
    return - model.lithium_auxiliary[t] / model.hours_per_timestep \
           + model.lithium_min_power * model.lithium_boolean[t] <= 0.0


def lithium_auxiliary_3_rule(model, t):
    """Constraint in power"""
    return - model.lithium_net[t] / model.hours_per_timestep + \
           model.lithium_auxiliary[t]/ model.hours_per_timestep - \
           model.lithium_min_power * model.lithium_boolean[t] <= - model.lithium_min_power


def lithium_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.lithium_net[t] / model.hours_per_timestep - \
           model.lithium_auxiliary[t] / model.hours_per_timestep + \
           model.lithium_max_power * model.lithium_boolean[t] <= model.lithium_max_power


def lithium_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.lithium_net[t] / model.hours_per_timestep - \
           model.lithium_min_power * model.lithium_boolean[t] <= - model.lithium_min_power


def lithium_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.lithium_net[t] / model.hours_per_timestep - model.lithium_max_power * model.lithium_boolean[t] <= 0.0


def positive_lithium_storage_rule(model, t):
    """Constraint in energy"""
    return (- model.lithium_charging_efficiency * sum(model.lithium_net[:t + 1]) +
            (model.lithium_charging_efficiency - model.lithium_discharging_efficiency) *
            sum(model.lithium_auxiliary[:t + 1])) >= 0.0


def max_lithium_storage_rule(model, t):
    """Constraint in energy"""
    return model.battery_size >= (
            - model.lithium_charging_efficiency * sum(model.lithium_net[:t]) +
            (model.lithium_charging_efficiency - model.lithium_discharging_efficiency) *
            sum(model.lithium_auxiliary[:t]))


def positive_hydrogen_storage_rule(model, t):
    """Constraint in energy"""
    return 0.0 <= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t + 1]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t + 1]))


def max_hydrogen_storage_rule(model, t):
    """Constraint in energy"""
    return model.hydrogen_size * model.pci_h2 >= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t]))


def lithium_energy_flow_rule(model, t):
    """Constraint in energy"""
    return model.lithium_net[t] * model.lithium_discharging_efficiency <= (
            - model.lithium_charging_efficiency * sum(model.lithium_net[:t]) +
            (model.lithium_charging_efficiency - model.lithium_discharging_efficiency) *
            sum(model.lithium_auxiliary[:t]))


def hydrogen_energy_flow_rule(model, t):
    """Constraint in energy"""
    return model.hydrogen_discharging[t] * model.hydrogen_discharging_efficiency <= (
           model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t]) -
           model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t]))


def lithium_discharge_cycle_rule(model, t):
    """Constraint in energy"""
    timesteps_day = int(24 / model.hours_per_timestep)
    return sum(model.lithium_auxiliary[t:t + timesteps_day]) <= model.battery_size


def lithium_max_power_rule(model, t):
    """Constraint in power"""
    return pyo.inequality(model.lithium_min_power,
                          model.lithium_net[t] / model.hours_per_timestep,
                          model.lithium_max_power)


def electrolizer_size_rule(model, t):
    """Constraint in power"""
    return model.hydrogen_charging_efficiency * \
           model.hydrogen_charging[t] / model.hours_per_timestep <= model.electrolizer_size


def fuel_cell_size_rule(model, t):
    """Constraint in power"""
    return model.hydrogen_discharging_efficiency * \
           model.hydrogen_discharging[t] / model.hours_per_timestep <= model.fuel_cell_size
