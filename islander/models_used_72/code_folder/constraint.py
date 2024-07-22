import pyomo.environ as pyo

EPS = 10 ** -3  # tolerance


def consumption_rule(model, t):
    """Constraint of the rest of the consumption demand (energy). Updated every time a module is added"""
    return pyo.inequality(- EPS,
                          model.consumption_expr[t],
                          EPS)


def existing_interconnection_rule(model, t):
    """Constraint in power. Lowerbound and upperbount cable size limit"""
    return pyo.inequality(- model.existing_interconnection_cable_size,
                          model.existing_interconnection_net[t] / model.hours_per_timestep,
                          model.existing_interconnection_cable_size)


def new_interconnection_max_rule(model, t):
    """Constraint in power. Upperbount cable size limit"""
    return model.new_interconnection_net[t] / model.hours_per_timestep <= \
           model.new_interconnection_cable_size * model.new_interconnection_installed


def new_interconnection_min_rule(model, t):
    """Constraint in power. Lowerbount cable size limit"""
    return model.new_interconnection_net[t] / model.hours_per_timestep >= \
           - model.new_interconnection_cable_size * model.new_interconnection_installed


def positive_lithium_storage_rule(model, t):
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return model.lithium_initial_stored_energy - model.lithium_efficiency * sum(model.lithium_net[:t + 1]) >= 0.0


def max_lithium_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.battery_size >= model.lithium_initial_stored_energy - model.lithium_efficiency * sum(
        model.lithium_net[:t + 1])


def positive_hydrogen_storage_rule(model, t):
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return 0.0 <= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t + 1]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t + 1]))


def max_hydrogen_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.hydrogen_size * model.pci_h2 >= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t + 1]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t + 1]))


def lithium_energy_flow_rule(model, t):
    """Constraint in energy. Energy exiting the battery cannot be higher than the stored energy amount"""
    return model.lithium_efficiency * model.lithium_net[
        t] <= model.lithium_initial_stored_energy - model.lithium_efficiency * sum(model.lithium_net[:t])


def lithium_energy_flow_auxiliary_rule(model, t):
    """Constraint to get positive values in battery energy flow"""
    return model.lithium_auxiliary[t] <= model.lithium_efficiency * model.lithium_net[t]######Probar a cambiar y coger los valore negativo


def hydrogen_energy_flow_rule(model, t):
    """Constraint in energy. Energy exiting the battery cannot be higher than the stored energy amount"""
    return model.hydrogen_discharging[t] * model.hydrogen_discharging_efficiency <= (
            model.hydrogen_charging_efficiency * sum(model.hydrogen_charging[:t]) -
            model.hydrogen_discharging_efficiency * sum(model.hydrogen_discharging[:t]))


def lithium_discharge_cycle_rule(model, t):
    """Constraint in energy.
    Total discharged amount in one day cannot be higher than full storage (constructor design rule)"""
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


def existing_interconnection_auxiliary_1_rule(model, t):
    """Constraint in power"""
    return model.existing_interconnection_auxiliary[t] / model.hours_per_timestep - \
           model.existing_interconnection_cable_size * model.existing_interconnection_boolean[t] <= 0.0


def existing_interconnection_auxiliary_2_rule(model, t):
    """Constraint in power"""
    return - model.existing_interconnection_auxiliary[t] / model.hours_per_timestep \
           - model.existing_interconnection_cable_size * model.existing_interconnection_boolean[t] <= 0.0


def existing_interconnection_auxiliary_3_rule(model, t):
    """Constraint in power"""
    return - model.existing_interconnection_net[t] / model.hours_per_timestep + \
           model.existing_interconnection_auxiliary[t] / model.hours_per_timestep + \
           model.existing_interconnection_cable_size * model.existing_interconnection_boolean[
               t] <= model.existing_interconnection_cable_size


def existing_interconnection_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.existing_interconnection_net[t] / model.hours_per_timestep - \
           model.existing_interconnection_auxiliary[t] / model.hours_per_timestep + \
           model.existing_interconnection_cable_size * model.existing_interconnection_boolean[
               t] <= model.existing_interconnection_cable_size


def existing_interconnection_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.existing_interconnection_net[t] / model.hours_per_timestep + \
           model.existing_interconnection_cable_size * model.existing_interconnection_boolean[
               t] <= model.existing_interconnection_cable_size


def existing_interconnection_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.existing_interconnection_net[
               t] / model.hours_per_timestep - model.existing_interconnection_cable_size * \
           model.existing_interconnection_boolean[t] <= 0.0


def existing_interconnection_auxiliary_rule(model, t):
    """Constraint in energy"""
    return model.existing_interconnection_net[t] <= model.existing_interconnection_auxiliary[t]


def existing_interconnection_auxiliary_2_rule(model, t):
    """Constraint in energy"""
    return model.existing_interconnection_net[t] == model.existing_interconnection_auxiliary[t] + \
           model.existing_interconnection_auxiliary_sell[t]

# def existing_interconnection_auxiliary_sell_rule(model, t):
#     """Constraint in energy"""
#     return model.existing_interconnection_net[t] >= -1 * model.existing_interconnection_auxiliary_sell[t]


def new_interconnection_auxiliary_rule(model, t):
    """Constraint in energy"""
    return model.new_interconnection_net[t] <= model.new_interconnection_auxiliary[t]


def new_interconnection_auxiliary_1_rule(model, t):
    """Constraint in power"""
    return model.new_interconnection_auxiliary[t] / model.hours_per_timestep - \
           model.new_interconnection_cable_size * model.new_interconnection_boolean[t] <= 0.0


def new_interconnection_auxiliary_2_rule(model, t):
    """Constraint in power"""
    return - model.new_interconnection_auxiliary[t] / model.hours_per_timestep \
           - model.new_interconnection_cable_size * model.new_interconnection_boolean[t] <= 0.0


def new_interconnection_auxiliary_3_rule(model, t):
    """Constraint in power"""
    return - model.new_interconnection_net[t] / model.hours_per_timestep + \
           model.new_interconnection_auxiliary[t] / model.hours_per_timestep + \
           model.new_interconnection_cable_size * model.new_interconnection_boolean[
               t] <= model.new_interconnection_cable_size


def new_interconnection_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.new_interconnection_net[t] / model.hours_per_timestep - \
           model.new_interconnection_auxiliary[t] / model.hours_per_timestep + \
           model.new_interconnection_cable_size * model.new_interconnection_boolean[
               t] <= model.new_interconnection_cable_size


def new_interconnection_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.new_interconnection_net[t] / model.hours_per_timestep + \
           model.new_interconnection_cable_size * model.new_interconnection_boolean[
               t] <= model.new_interconnection_cable_size


def new_interconnection_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.new_interconnection_net[t] / model.hours_per_timestep - model.new_interconnection_cable_size * \
           model.new_interconnection_boolean[t] <= 0.0


# def ev_state_of_charge_lowerbound_rule(model, t):
#     """Constraint in energy. UNUSED"""
#     return 0.0 <= model.ev_max_charge_power * model.ev_number_of_vehicles * sum(
#         model.ev_charging_percentage[:t]) - model.ev_driving_discharge_power * model.ev_number_of_vehicles * sum(
#         model.ev_driving_percentage[:t])
#
#
# def ev_state_of_charge_upperbound_rule(model, t):
#     """Constraint in energy. UNUSED"""
#     return model.ev_slow_charge_max_power * sum(
#         model.ev_active_slow_charge_stations[:t]) + model.ev_fast_charge_max_power * sum(
#         model.ev_active_fast_charge_stations[:t]) <= model.ev_driving_discharge_power * sum([
#         (model.ev_tourists_vehicles[i] + model.ev_urban_services_vehicles[i] + (
#                     model.inhabitant_vehicle_charging_percentage * model.ev_inhabitants_vehicles[t])) *
#         model.ev_driving_percentage[i] for i in
#         range(t)]) + (model.ev_tourists_vehicles[t] + model.ev_urban_services_vehicles[t]) * model.ev_battery_capacity


def ev_charging_stations_rule(model, t):
    return model.ev_tourists_charging_percentage[t] * model.ev_tourists_vehicles[t] + \
           model.ev_urban_services_charging_percentage[t] * model.ev_urban_services_vehicles[t] + \
           model.ev_inhabitants_charging_percentage[t] * model.inhabitant_vehicle_charging_percentage * \
           model.ev_inhabitants_vehicles[t] <= \
           model.ev_active_slow_charge_stations[t] + model.ev_active_fast_charge_stations[t]


def ev_slow_charge_stations_rule(model, t):
    return model.ev_active_slow_charge_stations[t] <= model.ev_total_slow_charge_stations


def ev_fast_charge_stations_rule(model, t):
    return model.ev_active_fast_charge_stations[t] <= model.ev_total_fast_charge_stations


def positive_prosumer_storage_rule(model, t):
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return model.prosumer_initial_stored_energy - model.battery_prosumer_efficiency * sum(
        model.prosumer_net[:t + 1]) >= 0.0


def max_prosumer_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.prosumer_battery_size >= model.prosumer_initial_stored_energy - model.battery_prosumer_efficiency * sum(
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



