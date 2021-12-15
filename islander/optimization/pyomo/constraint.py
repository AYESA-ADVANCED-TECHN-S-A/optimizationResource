import pyomo.environ as pyo

EPS = 10 ** -3  # tolerance


def domestic_consumption_rule(model, t):
    """Constraint of the domestic prosumers consumption demand (energy). Updated every time a module is added"""
    return pyo.inequality(- EPS,
                          model.domestic_consumption_expr[t],
                          EPS)


def industrial_consumption_rule(model, t):
    """Constraint of the industrial prosumers consumption demand (energy). Updated every time a module is added"""
    return pyo.inequality(- EPS,
                          model.industrial_consumption_expr[t],
                          EPS)


def other_consumption_rule(model, t):
    """Constraint of the rest of the consumption demand (energy). Updated every time a module is added"""
    return pyo.inequality(- EPS,
                          model.other_consumption_expr[t],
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
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return model.lithium_initial_stored_energy + (- model.lithium_charging_efficiency * sum(model.lithium_net[:t + 1]) +
                                                  (
                                                          model.lithium_charging_efficiency - model.lithium_discharging_efficiency) *
                                                  sum(model.lithium_auxiliary[:t + 1])) >= 0.0


def max_lithium_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.battery_size >= model.lithium_initial_stored_energy + (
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
    return model.hydrogen_size * model.pci_h2 >= (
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


def battery_domestic_prosumer_auxiliary_1_rule(model, t):
    """Constraint in power"""
    return model.battery_domestic_prosumer_auxiliary[t] / model.hours_per_timestep - \
           model.battery_prosumer_max_power * model.battery_domestic_prosumer_boolean[t] <= 0.0


def battery_domestic_prosumer_auxiliary_2_rule(model, t):
    """Constraint in power"""
    return - model.battery_domestic_prosumer_auxiliary[t] / model.hours_per_timestep \
           + model.battery_prosumer_min_power * model.battery_domestic_prosumer_boolean[t] <= 0.0


def battery_domestic_prosumer_auxiliary_3_rule(model, t):
    """Constraint in power"""
    return - model.battery_domestic_prosumer_net[t] / model.hours_per_timestep + \
           model.battery_domestic_prosumer_auxiliary[t] / model.hours_per_timestep - \
           model.battery_prosumer_min_power * model.battery_domestic_prosumer_boolean[
               t] <= - model.battery_prosumer_min_power


def battery_domestic_prosumer_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.battery_domestic_prosumer_net[t] / model.hours_per_timestep - \
           model.battery_domestic_prosumer_auxiliary[t] / model.hours_per_timestep + \
           model.battery_prosumer_max_power * model.battery_domestic_prosumer_boolean[
               t] <= model.battery_prosumer_max_power


def battery_domestic_prosumer_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.battery_domestic_prosumer_net[t] / model.hours_per_timestep - \
           model.battery_prosumer_min_power * model.battery_domestic_prosumer_boolean[
               t] <= - model.battery_prosumer_min_power


def battery_domestic_prosumer_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.battery_domestic_prosumer_net[t] / model.hours_per_timestep - model.battery_prosumer_max_power * \
           model.battery_domestic_prosumer_boolean[t] <= 0.0


def positive_battery_domestic_prosumer_storage_rule(model, t):
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return (- model.battery_prosumer_charging_efficiency * sum(model.battery_domestic_prosumer_net[:t + 1]) +
            (model.battery_prosumer_charging_efficiency - model.battery_prosumer_discharging_efficiency) *
            sum(model.battery_domestic_prosumer_auxiliary[:t + 1])) >= 0.0


def max_battery_domestic_prosumer_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.battery_domestic_prosumer_size >= (
            - model.battery_prosumer_charging_efficiency * sum(model.battery_domestic_prosumer_net[:t + 1]) +
            (model.battery_prosumer_charging_efficiency - model.battery_prosumer_discharging_efficiency) *
            sum(model.battery_domestic_prosumer_auxiliary[:t + 1]))


def battery_domestic_prosumer_energy_flow_rule(model, t):
    """Constraint in energy. Energy exiting the battery cannot be higher than the stored energy amount"""
    return model.battery_domestic_prosumer_net[t] * model.battery_prosumer_discharging_efficiency <= (
            - model.battery_prosumer_charging_efficiency * sum(model.battery_domestic_prosumer_net[:t]) +
            (model.battery_prosumer_charging_efficiency - model.battery_prosumer_discharging_efficiency) *
            sum(model.battery_domestic_prosumer_auxiliary[:t]))


def battery_domestic_prosumer_discharge_cycle_rule(model, t):
    """Constraint in energy.
    Total discharged amount in one day cannot be higher than full storage (constructor design rule)"""
    timesteps_day = int(24 / model.hours_per_timestep)
    return sum(model.battery_domestic_prosumer_auxiliary[
               t:t + timesteps_day]) <= model.battery_domestic_prosumer_size


def battery_domestic_prosumer_max_power_rule_1(model, t):
    """Constraint in power"""
    return model.battery_prosumer_min_power * (
            model.domestic_prosumer_installed_power / model.solar_prosumer_panel_peak_power) <= \
           model.battery_domestic_prosumer_net[
               t] / model.hours_per_timestep


def battery_domestic_prosumer_max_power_rule_2(model, t):
    """Constraint in power"""
    return model.battery_domestic_prosumer_net[
               t] / model.hours_per_timestep <= model.battery_prosumer_max_power * (
                   model.domestic_prosumer_installed_power / model.solar_prosumer_panel_peak_power)


def domestic_prosumer2grid_upperbound_constraint_rule(model, t):
    """Constraint in power"""
    return model.domestic_prosumer2grid_net[t] / model.hours_per_timestep <= model.solar_prosumer_generation[
        t] * model.number_of_domestic_prosumer_panels + model.battery_domestic_prosumer_net[t]


def domestic_prosumer2grid_lowerbound_constraint_rule(model, t):
    """Constraint in power"""
    return model.domestic_prosumer2grid_net[t] / model.hours_per_timestep >= - model.other_generation[
        t] - model.battery_domestic_prosumer_net[t] - model.solar_prosumer_generation[
               t] * model.number_of_industrial_prosumer_panels


def domestic_prosumer2grid_auxiliary_1_rule(model, t):
    """Constraint in power"""
    return model.domestic_prosumer2grid_auxiliary[t] / model.hours_per_timestep - \
           model.prosumer2grid_max_power * model.domestic_prosumer2grid_boolean[t] <= 0.0


def domestic_prosumer2grid_auxiliary_2_rule(model, t):
    """Constraint in power"""
    return - model.domestic_prosumer2grid_auxiliary[t] / model.hours_per_timestep \
           + model.prosumer2grid_min_power * model.domestic_prosumer2grid_boolean[t] <= 0.0


def domestic_prosumer2grid_auxiliary_3_rule(model, t):
    """Constraint in power"""
    return - model.domestic_prosumer2grid_net[t] / model.hours_per_timestep + \
           model.domestic_prosumer2grid_auxiliary[t] / model.hours_per_timestep - \
           model.prosumer2grid_min_power * model.domestic_prosumer2grid_boolean[t] <= - model.prosumer2grid_min_power


def domestic_prosumer2grid_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.domestic_prosumer2grid_net[t] / model.hours_per_timestep - \
           model.domestic_prosumer2grid_auxiliary[t] / model.hours_per_timestep + \
           model.prosumer2grid_max_power * model.domestic_prosumer2grid_boolean[t] <= model.prosumer2grid_max_power


def domestic_prosumer2grid_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.domestic_prosumer2grid_net[t] / model.hours_per_timestep - \
           model.prosumer2grid_min_power * model.domestic_prosumer2grid_boolean[t] <= - model.prosumer2grid_min_power


def domestic_prosumer2grid_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.domestic_prosumer2grid_net[t] / model.hours_per_timestep - model.prosumer2grid_max_power * \
           model.domestic_prosumer2grid_boolean[t] <= 0.0


def domestic_prosumer2grid_max_power_rule_1(model, t):
    """Constraint in power"""
    return model.prosumer2grid_min_power * (
            model.domestic_prosumer_installed_power / model.solar_prosumer_panel_peak_power) <= \
           model.domestic_prosumer2grid_net[
               t] / model.hours_per_timestep


def domestic_prosumer2grid_max_power_rule_2(model, t):
    """Constraint in power"""
    return model.domestic_prosumer2grid_net[
               t] / model.hours_per_timestep <= model.prosumer2grid_max_power * (
                   model.domestic_prosumer_installed_power / model.solar_prosumer_panel_peak_power)


def battery_industrial_prosumer_auxiliary_1_rule(model, t):
    """Constraint in power"""
    return model.battery_industrial_prosumer_auxiliary[t] / model.hours_per_timestep - \
           model.battery_prosumer_max_power * model.battery_industrial_prosumer_boolean[t] <= 0.0


def battery_industrial_prosumer_auxiliary_2_rule(model, t):
    """Constraint in power"""
    return - model.battery_industrial_prosumer_auxiliary[t] / model.hours_per_timestep \
           + model.battery_prosumer_min_power * model.battery_industrial_prosumer_boolean[t] <= 0.0


def battery_industrial_prosumer_auxiliary_3_rule(model, t):
    """Constraint in power"""
    return - model.battery_industrial_prosumer_net[t] / model.hours_per_timestep + \
           model.battery_industrial_prosumer_auxiliary[t] / model.hours_per_timestep - \
           model.battery_prosumer_min_power * model.battery_industrial_prosumer_boolean[
               t] <= - model.battery_prosumer_min_power


def battery_industrial_prosumer_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.battery_industrial_prosumer_net[t] / model.hours_per_timestep - \
           model.battery_industrial_prosumer_auxiliary[t] / model.hours_per_timestep + \
           model.battery_prosumer_max_power * model.battery_industrial_prosumer_boolean[
               t] <= model.battery_prosumer_max_power


def battery_industrial_prosumer_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.battery_industrial_prosumer_net[t] / model.hours_per_timestep - \
           model.battery_prosumer_min_power * model.battery_industrial_prosumer_boolean[
               t] <= - model.battery_prosumer_min_power


def battery_industrial_prosumer_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.battery_industrial_prosumer_net[t] / model.hours_per_timestep - model.battery_prosumer_max_power * \
           model.battery_industrial_prosumer_boolean[t] <= 0.0


def positive_battery_industrial_prosumer_storage_rule(model, t):
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return (- model.battery_prosumer_charging_efficiency * sum(model.battery_industrial_prosumer_net[:t + 1]) +
            (model.battery_prosumer_charging_efficiency - model.battery_prosumer_discharging_efficiency) *
            sum(model.battery_industrial_prosumer_auxiliary[:t + 1])) >= 0.0


def max_battery_industrial_prosumer_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.battery_industrial_prosumer_size >= (
            - model.battery_prosumer_charging_efficiency * sum(model.battery_industrial_prosumer_net[:t + 1]) +
            (model.battery_prosumer_charging_efficiency - model.battery_prosumer_discharging_efficiency) *
            sum(model.battery_industrial_prosumer_auxiliary[:t + 1]))


def battery_industrial_prosumer_energy_flow_rule(model, t):
    """Constraint in energy. Energy exiting the battery cannot be higher than the stored energy amount"""
    return model.battery_industrial_prosumer_net[t] * model.battery_prosumer_discharging_efficiency <= (
            - model.battery_prosumer_charging_efficiency * sum(model.battery_industrial_prosumer_net[:t]) +
            (model.battery_prosumer_charging_efficiency - model.battery_prosumer_discharging_efficiency) *
            sum(model.battery_industrial_prosumer_auxiliary[:t]))


def battery_industrial_prosumer_discharge_cycle_rule(model, t):
    """Constraint in energy.
    Total discharged amount in one day cannot be higher than full storage (constructor design rule)"""
    timesteps_day = int(24 / model.hours_per_timestep)
    return sum(model.battery_industrial_prosumer_auxiliary[
               t:t + timesteps_day]) <= model.battery_industrial_prosumer_size


def battery_industrial_prosumer_max_power_rule_1(model, t):
    """Constraint in power"""
    return model.battery_prosumer_min_power * (
            model.industrial_prosumer_installed_power / model.solar_prosumer_panel_peak_power) <= \
           model.battery_industrial_prosumer_net[
               t] / model.hours_per_timestep


def battery_industrial_prosumer_max_power_rule_2(model, t):
    """Constraint in power"""
    return model.battery_industrial_prosumer_net[
               t] / model.hours_per_timestep <= model.battery_prosumer_max_power * (
                   model.industrial_prosumer_installed_power / model.solar_prosumer_panel_peak_power)


def industrial_prosumer2grid_upperbound_constraint_rule(model, t):
    """Constraint in power"""
    return model.industrial_prosumer2grid_net[t] / model.hours_per_timestep <= model.solar_prosumer_generation[
        t] * model.number_of_industrial_prosumer_panels + model.battery_industrial_prosumer_net[t]


def industrial_prosumer2grid_lowerbound_constraint_rule(model, t):
    """Constraint in power"""
    return model.industrial_prosumer2grid_net[t] / model.hours_per_timestep >= - model.other_generation[
        t] - model.battery_industrial_prosumer_net[t] - model.solar_prosumer_generation[
               t] * model.number_of_domestic_prosumer_panels


def industrial_prosumer2grid_auxiliary_1_rule(model, t):
    """Constraint in power"""
    return model.industrial_prosumer2grid_auxiliary[t] / model.hours_per_timestep - \
           model.prosumer2grid_max_power * model.industrial_prosumer2grid_boolean[t] <= 0.0


def industrial_prosumer2grid_auxiliary_2_rule(model, t):
    """Constraint in power"""
    return - model.industrial_prosumer2grid_auxiliary[t] / model.hours_per_timestep \
           + model.prosumer2grid_min_power * model.industrial_prosumer2grid_boolean[t] <= 0.0


def industrial_prosumer2grid_auxiliary_3_rule(model, t):
    """Constraint in power"""
    return - model.industrial_prosumer2grid_net[t] / model.hours_per_timestep + \
           model.industrial_prosumer2grid_auxiliary[t] / model.hours_per_timestep - \
           model.prosumer2grid_min_power * model.industrial_prosumer2grid_boolean[t] <= - model.prosumer2grid_min_power


def industrial_prosumer2grid_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.industrial_prosumer2grid_net[t] / model.hours_per_timestep - \
           model.industrial_prosumer2grid_auxiliary[t] / model.hours_per_timestep + \
           model.prosumer2grid_max_power * model.industrial_prosumer2grid_boolean[t] <= model.prosumer2grid_max_power


def industrial_prosumer2grid_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.industrial_prosumer2grid_net[t] / model.hours_per_timestep - \
           model.prosumer2grid_min_power * model.industrial_prosumer2grid_boolean[t] <= - model.prosumer2grid_min_power


def industrial_prosumer2grid_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.industrial_prosumer2grid_net[t] / model.hours_per_timestep - model.prosumer2grid_max_power * \
           model.industrial_prosumer2grid_boolean[t] <= 0.0


def industrial_prosumer2grid_max_power_rule_1(model, t):
    """Constraint in power"""
    return model.prosumer2grid_min_power * (
                model.industrial_prosumer_installed_power / model.solar_prosumer_panel_peak_power) <= \
           model.industrial_prosumer2grid_net[
               t] / model.hours_per_timestep


def industrial_prosumer2grid_max_power_rule_2(model, t):
    """Constraint in power"""
    return model.industrial_prosumer2grid_net[
               t] / model.hours_per_timestep <= model.prosumer2grid_max_power * (
                       model.industrial_prosumer_installed_power / model.solar_prosumer_panel_peak_power)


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
           model.battery_simplified_prosumer_min_power * model.simplified_prosumer_boolean[t] <= - model.battery_simplified_prosumer_min_power


def simplified_prosumer_auxiliary_4_rule(model, t):
    """Constraint in power"""
    return model.simplified_prosumer_net[t] / model.hours_per_timestep - \
           model.simplified_prosumer_auxiliary[t] / model.hours_per_timestep + \
           model.battery_simplified_prosumer_max_power * model.simplified_prosumer_boolean[t] <= model.battery_simplified_prosumer_max_power


def simplified_prosumer_auxiliary_5_rule(model, t):
    """Constraint in power"""
    return - model.simplified_prosumer_net[t] / model.hours_per_timestep - \
           model.battery_simplified_prosumer_min_power * model.simplified_prosumer_boolean[t] <= - model.battery_simplified_prosumer_min_power


def simplified_prosumer_auxiliary_6_rule(model, t):
    """Constraint in power"""
    return model.simplified_prosumer_net[t] / model.hours_per_timestep - model.battery_simplified_prosumer_max_power * model.simplified_prosumer_boolean[t] <= 0.0


def positive_simplified_prosumer_storage_rule(model, t):
    """Constraint in energy. SoC must be nonnegative at every timestep"""
    return model.simplified_prosumer_initial_stored_energy + (- model.battery_simplified_prosumer_charging_efficiency * sum(model.simplified_prosumer_net[:t + 1]) +
                                                  (
                                                          model.battery_simplified_prosumer_charging_efficiency - model.battery_simplified_prosumer_discharging_efficiency) *
                                                  sum(model.simplified_prosumer_auxiliary[:t + 1])) >= 0.0


def max_simplified_prosumer_storage_rule(model, t):
    """Constraint in energy. Battery size must always be higher than stored energy"""
    return model.simplified_prosumer_battery_size >= model.simplified_prosumer_initial_stored_energy + (
            - model.battery_simplified_prosumer_charging_efficiency * sum(model.simplified_prosumer_net[:t + 1]) +
            (model.battery_simplified_prosumer_charging_efficiency - model.battery_simplified_prosumer_discharging_efficiency) *
            sum(model.simplified_prosumer_auxiliary[:t + 1]))


def simplified_prosumer_max_power_rule(model, t):
    """Constraint in power"""
    return pyo.inequality(model.battery_simplified_prosumer_min_power,
                          model.simplified_prosumer_net[t] / model.hours_per_timestep,
                          model.battery_simplified_prosumer_max_power)


def simplified_prosumer_energy_flow_rule(model, t):
    """Constraint in energy. Energy exiting the battery cannot be higher than the stored energy amount"""
    return model.simplified_prosumer_net[t] * model.battery_simplified_prosumer_discharging_efficiency <= model.simplified_prosumer_initial_stored_energy + (
            - model.battery_simplified_prosumer_charging_efficiency * sum(model.simplified_prosumer_net[:t]) +
            (model.battery_simplified_prosumer_charging_efficiency - model.battery_simplified_prosumer_discharging_efficiency) *
            sum(model.simplified_prosumer_auxiliary[:t]))


def simplified_prosumer_discharge_cycle_rule(model, t):
    """Constraint in energy.
    Total discharged amount in one day cannot be higher than full storage (constructor design rule)"""
    timesteps_day = int(24 / model.hours_per_timestep)
    return sum(model.simplified_prosumer_auxiliary[t:t + timesteps_day]) <= model.simplified_prosumer_battery_size
