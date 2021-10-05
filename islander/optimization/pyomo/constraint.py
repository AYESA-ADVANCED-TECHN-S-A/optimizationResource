import pyomo.environ as pyo

EPS = 10 ** -3


def domestic_consumption_rule(model, t):
    """Constraint of the domestic consumption demand (energy)"""
    return pyo.inequality(- EPS,
                          model.domestic_consumption_expr[t],
                          EPS)


def other_consumption_rule(model, t):
    """Constraint of the rest of the consumption demand (energy)"""
    return pyo.inequality(- EPS,
                          model.other_consumption_expr[t],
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
           model.lithium_auxiliary[t] / model.hours_per_timestep - \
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
            - model.lithium_charging_efficiency * sum(model.lithium_net[:t + 1]) +
            (model.lithium_charging_efficiency - model.lithium_discharging_efficiency) *
            sum(model.lithium_auxiliary[:t + 1]))


def positive_hydrogen_storage_rule(model, t):
    """Constraint in energy"""
    return 0.0 <= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t + 1]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t + 1]))


def max_hydrogen_storage_rule(model, t):
    """Constraint in energy"""
    return model.hydrogen_size * model.pci_h2 >= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t + 1]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t + 1]))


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


def battery_prosumer_auxiliary_1_rule(model, t):
    """Constraint in power"""
    return model.battery_prosumer_auxiliary[t] / model.hours_per_timestep - \
           model.battery_prosumer_max_power * model.battery_prosumer_boolean[t] <= 0.0


def battery_prosumer_auxiliary_2_rule(model, t):
    """Constraint in power"""
    return - model.battery_prosumer_auxiliary[t] / model.hours_per_timestep \
           + model.battery_prosumer_min_power * model.battery_prosumer_boolean[t] <= 0.0


def battery_prosumer_auxiliary_3_rule(model, t):
    """Constraint in power"""
    return - model.battery_prosumer_net[t] / model.hours_per_timestep + \
           model.battery_prosumer_auxiliary[t] / model.hours_per_timestep - \
           model.battery_prosumer_min_power * model.battery_prosumer_boolean[t] <= - model.battery_prosumer_min_power


def battery_prosumer_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.battery_prosumer_net[t] / model.hours_per_timestep - \
           model.battery_prosumer_auxiliary[t] / model.hours_per_timestep + \
           model.battery_prosumer_max_power * model.battery_prosumer_boolean[t] <= model.battery_prosumer_max_power


def battery_prosumer_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.battery_prosumer_net[t] / model.hours_per_timestep - \
           model.battery_prosumer_min_power * model.battery_prosumer_boolean[t] <= - model.battery_prosumer_min_power


def battery_prosumer_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.battery_prosumer_net[t] / model.hours_per_timestep - model.battery_prosumer_max_power * \
           model.battery_prosumer_boolean[t] <= 0.0


def positive_battery_prosumer_storage_rule(model, t):
    """Constraint in energy"""
    return (- model.battery_prosumer_charging_efficiency * sum(model.battery_prosumer_net[:t + 1]) +
            (model.battery_prosumer_charging_efficiency - model.battery_prosumer_discharging_efficiency) *
            sum(model.battery_prosumer_auxiliary[:t + 1])) >= 0.0


def max_battery_prosumer_storage_rule(model, t):
    """Constraint in energy"""
    return model.battery_prosumer_size >= (
            - model.battery_prosumer_charging_efficiency * sum(model.battery_prosumer_net[:t + 1]) +
            (model.battery_prosumer_charging_efficiency - model.battery_prosumer_discharging_efficiency) *
            sum(model.battery_prosumer_auxiliary[:t + 1]))


def battery_prosumer_energy_flow_rule(model, t):
    """Constraint in energy"""
    return model.battery_prosumer_net[t] * model.battery_prosumer_discharging_efficiency <= (
            - model.battery_prosumer_charging_efficiency * sum(model.battery_prosumer_net[:t]) +
            (model.battery_prosumer_charging_efficiency - model.battery_prosumer_discharging_efficiency) *
            sum(model.battery_prosumer_auxiliary[:t]))


def battery_prosumer_discharge_cycle_rule(model, t):
    """Constraint in energy"""
    timesteps_day = int(24 / model.hours_per_timestep)
    return sum(model.battery_prosumer_auxiliary[
               t:t + timesteps_day]) <= model.battery_prosumer_size


def battery_prosumer_max_power_rule_1(model, t):
    """Constraint in power"""
    return model.battery_prosumer_min_power * model.number_of_prosumer_panels <= model.battery_prosumer_net[
        t] / model.hours_per_timestep


def battery_prosumer_max_power_rule_2(model, t):
    """Constraint in power"""
    return model.battery_prosumer_net[
               t] / model.hours_per_timestep <= model.battery_prosumer_max_power * model.number_of_prosumer_panels


def prosumer2grid_upperbound_constraint_rule(model, t):
    """Constraint in power"""
    return model.prosumer2grid_net[t] / model.hours_per_timestep <= model.solar_prosumer_generation[
        t] * model.number_of_prosumer_panels + model.battery_prosumer_net[t]


def prosumer2grid_lowerbound_constraint_rule(model, t):
    """Constraint in power"""
    return model.prosumer2grid_net[t] / model.hours_per_timestep >= - model.other_generation[
        t] - model.battery_prosumer_net[t]


def prosumer2grid_auxiliary_1_rule(model, t):
    """Constraint in power"""
    return model.prosumer2grid_auxiliary[t] / model.hours_per_timestep - \
           model.prosumer2grid_max_power * model.prosumer2grid_boolean[t] <= 0.0


def prosumer2grid_auxiliary_2_rule(model, t):
    """Constraint in power"""
    return - model.prosumer2grid_auxiliary[t] / model.hours_per_timestep \
           + model.prosumer2grid_min_power * model.prosumer2grid_boolean[t] <= 0.0


def prosumer2grid_auxiliary_3_rule(model, t):
    """Constraint in power"""
    return - model.prosumer2grid_net[t] / model.hours_per_timestep + \
           model.prosumer2grid_auxiliary[t] / model.hours_per_timestep - \
           model.prosumer2grid_min_power * model.prosumer2grid_boolean[t] <= - model.prosumer2grid_min_power


def prosumer2grid_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.prosumer2grid_net[t] / model.hours_per_timestep - \
           model.prosumer2grid_auxiliary[t] / model.hours_per_timestep + \
           model.prosumer2grid_max_power * model.prosumer2grid_boolean[t] <= model.prosumer2grid_max_power


def prosumer2grid_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.prosumer2grid_net[t] / model.hours_per_timestep - \
           model.prosumer2grid_min_power * model.prosumer2grid_boolean[t] <= - model.prosumer2grid_min_power


def prosumer2grid_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.prosumer2grid_net[t] / model.hours_per_timestep - model.prosumer2grid_max_power * \
           model.prosumer2grid_boolean[t] <= 0.0


def prosumer2grid_max_power_rule_1(model, t):
    """Constraint in power"""
    return model.prosumer2grid_min_power * model.number_of_prosumer_panels <= model.prosumer2grid_net[
        t] / model.hours_per_timestep


def prosumer2grid_max_power_rule_2(model, t):
    """Constraint in power"""
    return model.prosumer2grid_net[
               t] / model.hours_per_timestep <= model.prosumer2grid_max_power * model.number_of_prosumer_panels
