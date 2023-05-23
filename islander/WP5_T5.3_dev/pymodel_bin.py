import pyomo.environ as pe


def optimal_da_model_bin(C, nt, nn, Cop, new_dicts, forecasted_data, f_max, OF):
    # sets
    hours = range(nt)
    nodes = range(nn)

    # Initializing the model
    model = pe.ConcreteModel()

    # Decision variables

    # Create a decision variable to represent the net energy of each node for each hour
    model.net_energy = pe.Var(nodes, hours, within=pe.Reals)

    # Create a decision variable to represent the day-ahead awards for each hour
    model.day_ahead = pe.Var(hours, within=pe.Reals)

    # Create a decision variable to represent the battery energy charged (-) or discharged (+) of each node for each
    # hour
    model.battery_operation = pe.Var(nodes, hours, within=pe.Reals)

    # Create a decision variable to represent the battery discharging of each node for each hour
    model.battery_discharging = pe.Var(nodes, hours, within=pe.Reals)

    # Create a decision variable to represent the battery charging of each node for each hour
    model.battery_charging = pe.Var(nodes, hours, within=pe.Reals)

    # Create a binary decision variable to represent the mode of the battery discharging as 1
    model.battery_mode = pe.Var(nodes, hours, within=pe.Binary)

    # Create the objective function

    if OF == 1:
        model.objective = pe.Objective(expr=sum((-1) * model.day_ahead[h] *
                                                (forecasted_data['dam'][0, h] - forecasted_data['p2p'][0, h]) for h in
                                                hours) +
                                            sum((model.battery_discharging[n, h] * Cop -
                                                 model.net_energy[n, h] * forecasted_data['p2p'][0, h]
                                                 ) for n in nodes for h in hours),
                                       sense=pe.minimize)
    else:
        model.objective = pe.Objective(expr=sum((-1) * model.day_ahead[h] *
                                                (forecasted_data['dam'][0, h] - forecasted_data['p2p'][0, h]) for h in
                                                hours),
                                       sense=pe.minimize)

    # Ensuring that charging = bat_operation - discharging
    def charging_constraint_rule(model, n, h):
        return model.battery_charging[n, h] == model.battery_discharging[n, h] - model.battery_operation[n, h]

    model.charging_constraint = pe.Constraint(nodes, hours, rule=charging_constraint_rule)

    # Ensure that the day-ahead awards is always equal to the sum of the net energy in each node for all hours
    def net_energy_da_constraint_rule(model, h):
        # Sum the net_energy values for all nodes in the given hour
        net_energy_sum = sum(model.net_energy[n, h] for n in nodes)

        # Ensure the day_ahead value is equal to the net_energy sum
        return model.day_ahead[h] == net_energy_sum

    # Add the constraint to the model
    model.net_energy_da_constraint = pe.Constraint(hours, rule=net_energy_da_constraint_rule)

    # Ensure that the day-ahead awards is always equal to the sum of the net energy in each node for all hours in the
    # day
    pe.Constraint(hours, rule=lambda model, h: model.day_ahead[h] == sum(model.net_energy[n, h] for n in nodes))

    # Constraint ensuring net energy in each node is always photovoltaic generation + battery operation - load - ev
    # charged - thermostat charged
    def net_energy_constraint(model, n, h):
        return (model.net_energy[n, h] == new_dicts['pv_kw'][n][h] +
                new_dicts['bat_d_eff_p'][n] * model.battery_discharging[n, h] -
                (model.battery_charging[n, h] / new_dicts['bat_c_eff_p'][n]) -
                new_dicts['il_kw'][n][0][h])

    model.net_energy_constraint = pe.Constraint(nodes, hours, rule=net_energy_constraint)

    # SOC at the final period constraint
    def soc_constraint(model, n):
        return (sum(model.battery_operation[n, h] for h in hours) ==
                new_dicts['bat_soc_o'][n] - new_dicts['bat_soc_f'][n])

    model.soc_constraint = pe.Constraint(nodes, rule=soc_constraint)

    # max_flow out constraint
    def max_flow_out_constraint(model, n, h):
        return (new_dicts['bat_d_eff_p'][n] * model.battery_discharging[n, h] -
                (model.battery_charging[n, h] / new_dicts['bat_c_eff_p'][n]) <=
                f_max[n] - new_dicts['pv_kw'][n][h] + new_dicts['il_kw'][n][0][h])

    model.max_flow_out_constraint = pe.Constraint(nodes, hours, rule=max_flow_out_constraint)

    # max_flow in constraint
    def max_flow_in_constraint(model, n, h):
        return ((model.battery_charging[n, h] / new_dicts['bat_c_eff_p'][n]) -
                new_dicts['bat_d_eff_p'][n] * model.battery_discharging[n, h] <=
                f_max[n] + new_dicts['pv_kw'][n][h] - new_dicts['il_kw'][n][0][h])

    model.max_flow_in_constraint = pe.Constraint(nodes, hours, rule=max_flow_in_constraint)

    # Ensuring that soc is within the maximum limit
    def soc_max_constraint(model, n, h):
        if h == 0:
            return (-1) * model.battery_operation[n, h] <= new_dicts['bat_soc_max'][n] - new_dicts['bat_soc_o'][n]
        else:
            return (-1) * model.battery_operation[n, h] <= new_dicts['bat_soc_max'][n] - new_dicts['bat_soc_o'][n] + \
                sum(model.battery_operation[n, t] for t in range(0, h))

    model.soc_max_constraint = pe.Constraint(nodes, hours, rule=soc_max_constraint)

    # Ensuring that soc is within the minimum limit
    def soc_min_constraint(model, n, h):
        if h == 0:
            return model.battery_operation[n, h] <= new_dicts['bat_soc_o'][n] - new_dicts['bat_soc_min'][n]
        else:
            return model.battery_operation[n, h] <= new_dicts['bat_soc_o'][n] - new_dicts['bat_soc_min'][n] - \
                sum(model.battery_operation[n, t] for t in range(0, h))

    model.soc_min_constraint = pe.Constraint(nodes, hours, rule=soc_min_constraint)

    # Ensuring discharging limits regarding nominal power
    def nominal_power_discharge_constraint(model, n, h):
        return model.battery_operation[n, h] <= new_dicts['bat_kw_max'][n]

    model.nominal_power_discharge_constraint = pe.Constraint(nodes, hours, rule=nominal_power_discharge_constraint)

    # Ensuring charging limits regarding nominal power
    def nominal_power_charge_constraint(model, n, h):
        return (-1) * model.battery_operation[n, h] <= new_dicts['bat_kw_max'][n]

    model.nominal_power_charge_constraint = pe.Constraint(nodes, hours, rule=nominal_power_charge_constraint)

    def battery_binary_c1(model, n, h):
        return (model.battery_discharging[n, h] - new_dicts['bat_kw_max'][n] * model.battery_mode[n, h] <= 0)

    model.battery_binary_c1 = pe.Constraint(nodes, hours, rule=battery_binary_c1)

    def battery_binary_c2(model, n, h):
        return ((-1) * model.battery_discharging[n, h] - new_dicts['bat_kw_max'][n] * model.battery_mode[n, h] <= 0)

    model.battery_binary_c2 = pe.Constraint(nodes, hours, rule=battery_binary_c2)

    def battery_binary_c3(model, n, h):
        return ((-1) * model.battery_operation[n, h] + model.battery_discharging[n, h] +
                new_dicts['bat_kw_max'][n] * model.battery_mode[n, h] <= new_dicts['bat_kw_max'][n])

    model.battery_binary_c3 = pe.Constraint(nodes, hours, rule=battery_binary_c3)

    def battery_binary_c4(model, n, h):
        return (model.battery_operation[n, h] - model.battery_discharging[n, h] +
                new_dicts['bat_kw_max'][n] * model.battery_mode[n, h] <= new_dicts['bat_kw_max'][n])

    model.battery_binary_c4 = pe.Constraint(nodes, hours, rule=battery_binary_c4)

    def battery_binary_c5(model, n, h):
        return ((-1) * model.battery_operation[n, h] + new_dicts['bat_kw_max'][n] * model.battery_mode[n, h]
                <= new_dicts['bat_kw_max'][n])

    model.battery_binary_c5 = pe.Constraint(nodes, hours, rule=battery_binary_c5)

    def battery_binary_c6(model, n, h):
        return model.battery_operation[n, h] - new_dicts['bat_kw_max'][n] * model.battery_mode[n, h] <= 0

    model.battery_binary_c6 = pe.Constraint(nodes, hours, rule=battery_binary_c6)

    return model
