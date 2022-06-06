import pyomo.environ as pyo

EPS = 10 ** -3  # tolerance


def consumption_rule(model, t):
    """Constraint of the rest of the consumption demand (energy). Updated every time a module is added"""
    return pyo.inequality(- EPS,
                          model.consumption_expr[t],
                          EPS)


def interconnection_rule(model, t):
    """Constraint in power. Lowerbound and upperbount cable size limit"""
    return pyo.inequality(- model.interconnection_cable_size,
                          model.interconnection_net[t] / model.hours_per_timestep,
                          model.interconnection_cable_size)


def positive_lithium_storage_rule(model, t):
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return model.lithium_initial_stored_energy + (- model.lithium_charging_efficiency * sum(model.lithium_net[:t + 1]) +
                                                  (
                                                          model.lithium_charging_efficiency - model.lithium_discharging_efficiency) *
                                                  sum(model.lithium_auxiliary[:t + 1])) >= 0.0


def max_lithium_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.lithium_installed_capacity >= model.lithium_initial_stored_energy + (
            - model.lithium_charging_efficiency * sum(model.lithium_net[:t + 1]) +
            (model.lithium_charging_efficiency - model.lithium_discharging_efficiency) *
            sum(model.lithium_auxiliary[:t + 1]))


def positive_hydrogen_storage_rule(model, t):
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return 0.0 <= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t + 1]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t + 1]))


def max_hydrogen_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.hydrogen_installed_capacity * model.pci_h2 >= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t + 1]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t + 1]))


def lithium_energy_flow_rule(model, t):
    """Constraint in energy. Energy exiting the battery cannot be higher than the stored energy amount"""
    return model.lithium_net[t] * model.lithium_discharging_efficiency <= model.lithium_initial_stored_energy + (
            - model.lithium_charging_efficiency * sum(model.lithium_net[:t]) +
            (model.lithium_charging_efficiency - model.lithium_discharging_efficiency) *
            sum(model.lithium_auxiliary[:t]))


def hydrogen_energy_flow_rule(model, t):
    """Constraint in energy. Energy exiting the battery cannot be higher than the stored energy amount"""
    return model.hydrogen_discharging[t] * model.hydrogen_discharging_efficiency <= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t]))


def lithium_discharge_cycle_rule(model, t):
    """Constraint in energy.
    Total discharged amount in one day cannot be higher than full storage (constructor design rule)"""
    timesteps_day = int(24 // model.hours_per_timestep)
    return sum(model.lithium_auxiliary[t:t + timesteps_day]) <= model.lithium_installed_capacity


def lithium_max_power_rule(model, t):
    """Constraint in power"""
    return pyo.inequality(model.lithium_min_power,
                          model.lithium_net[t] / model.hours_per_timestep,
                          model.lithium_max_power)


def electrolizer_size_rule(model, t):
    """Constraint in power"""
    return model.hydrogen_charging_efficiency * \
           model.hydrogen_charging[t] / model.hours_per_timestep <= model.installed_electrolyser_power


def fuel_cell_size_rule(model, t):
    """Constraint in power"""
    return model.hydrogen_discharging_efficiency * \
           model.hydrogen_discharging[t] / model.hours_per_timestep <= model.installed_fuel_cell_power


def interconnection_auxiliary_rule(model, t):
    """Constraint in energy"""
    return model.interconnection_net[t] <= model.interconnection_auxiliary[t]


def positive_prosumer_storage_rule(model, t):
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return model.prosumer_initial_stored_energy - model.battery_prosumer_efficiency * sum(
        model.prosumer_net[:t + 1]) >= 0.0


def max_prosumer_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.prosumer_installed_batteries >= model.prosumer_initial_stored_energy - model.battery_prosumer_efficiency * sum(
        model.prosumer_net[:t + 1])


def prosumer_max_power_rule(model, t):
    """Constraint in power"""
    return pyo.inequality(model.battery_prosumer_min_power,
                          model.prosumer_net[t] / model.hours_per_timestep,
                          model.battery_prosumer_max_power)


def prosumer_energy_flow_rule(model, t):
    """Constraint in energy. Energy exiting the battery cannot be higher than the stored energy amount"""
    return model.battery_prosumer_efficiency * model.prosumer_net[
        t] <= model.prosumer_initial_stored_energy - model.battery_prosumer_efficiency * sum(
        model.prosumer_net[:t])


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


def simplified_prosumer_auxiliary_1_rule(model, t):
    """Constraint in power"""
    return model.simplified_prosumer_auxiliary[t] / model.hours_per_timestep - \
           model.battery_simplified_prosumer_max_power * model.simplified_prosumer_boolean[t] <= 0.0


def simplified_prosumer_auxiliary_2_rule(model, t):
    """Constraint in power"""
    return - model.simplified_prosumer_auxiliary[t] / model.hours_per_timestep \
           + model.battery_simplified_prosumer_min_power * model.simplified_prosumer_boolean[t] <= 0.0


def simplified_prosumer_auxiliary_3_rule(model, t):
    """Constraint in power"""
    return - model.simplified_prosumer_net[t] / model.hours_per_timestep + \
           model.simplified_prosumer_auxiliary[t] / model.hours_per_timestep - \
           model.battery_simplified_prosumer_min_power * model.simplified_prosumer_boolean[
               t] <= - model.battery_simplified_prosumer_min_power


def simplified_prosumer_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.simplified_prosumer_net[t] / model.hours_per_timestep - \
           model.simplified_prosumer_auxiliary[t] / model.hours_per_timestep + \
           model.battery_simplified_prosumer_max_power * model.simplified_prosumer_boolean[
               t] <= model.battery_simplified_prosumer_max_power


def simplified_prosumer_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.simplified_prosumer_net[t] / model.hours_per_timestep - \
           model.battery_simplified_prosumer_min_power * model.simplified_prosumer_boolean[
               t] <= - model.battery_simplified_prosumer_min_power


def simplified_prosumer_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.simplified_prosumer_net[t] / model.hours_per_timestep - model.battery_simplified_prosumer_max_power * \
           model.simplified_prosumer_boolean[t] <= 0.0


def positive_simplified_prosumer_storage_rule(model, t):
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return model.simplified_prosumer_initial_stored_energy + (
            - model.battery_simplified_prosumer_charging_efficiency * sum(model.simplified_prosumer_net[:t + 1]) + (
            model.battery_simplified_prosumer_charging_efficiency - model.battery_simplified_prosumer_discharging_efficiency) * sum(
        model.simplified_prosumer_auxiliary[:t + 1])) >= 0.0


def max_simplified_prosumer_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.simplified_prosumer_installed_batteries >= model.simplified_prosumer_initial_stored_energy + (
            - model.battery_simplified_prosumer_charging_efficiency * sum(model.simplified_prosumer_net[:t + 1]) +
            (
                    model.battery_simplified_prosumer_charging_efficiency - model.battery_simplified_prosumer_discharging_efficiency) *
            sum(model.simplified_prosumer_auxiliary[:t + 1]))


def simplified_prosumer_max_power_rule(model, t):
    """Constraint in power"""
    return pyo.inequality(model.battery_simplified_prosumer_min_power,
                          model.simplified_prosumer_net[t] / model.hours_per_timestep,
                          model.battery_simplified_prosumer_max_power)


def simplified_prosumer_energy_flow_rule(model, t):
    """Constraint in energy. Energy exiting the battery cannot be higher than the stored energy amount"""
    return model.simplified_prosumer_net[
               t] * model.battery_simplified_prosumer_discharging_efficiency <= model.simplified_prosumer_initial_stored_energy + (
                   - model.battery_simplified_prosumer_charging_efficiency * sum(model.simplified_prosumer_net[:t]) +
                   (
                           model.battery_simplified_prosumer_charging_efficiency - model.battery_simplified_prosumer_discharging_efficiency) *
                   sum(model.simplified_prosumer_auxiliary[:t]))


def simplified_prosumer_discharge_cycle_rule(model, t):
    """Constraint in energy.
    Total discharged amount in one day cannot be higher than full storage (constructor design rule)"""
    timesteps_day = int(24 / model.hours_per_timestep)
    return sum(
        model.simplified_prosumer_auxiliary[t:t + timesteps_day]) <= model.simplified_prosumer_installed_batteries
