import pyomo.environ as pe


def optimal_rt_model(C, nt, nn, Cop, new_dicts, forecasted_data, f_max, day_ahead):
    """

    Parameters
    ----------
    C: max power flow (kW) between the nodes
    nt: Number of timesteps
    nn: Number of nodes
    Cop: ($/kWh) Operation cost of the battery
    new_dicts: Prosumers data list
    forecasted_data: Prosumers forecast list
    f_max:
    day_ahead: Day ahead values

    Returns
    -------

    """

    # sets
    hours = range(nt)
    nodes = range(nn)

    # Initializing the model
    model = pe.ConcreteModel()

    """Decision variables"""

    # Create a decision variable to represent the realtime awards for each hour
    model.real_time = pe.Var(hours, within=pe.Reals)

    # Create a decision variable to represent the battery energy charged (-) or discharged (+) of each node for each
    # hour
    model.battery_operation = pe.Var(nodes, hours, within=pe.Reals)

    # Create a decision variable to represent the battery discharging of each node for each hour
    model.battery_discharging = pe.Var(nodes, hours, within=pe.Reals)

    # Create a decision variable to represent the battery charging of each node for each hour
    model.battery_charging = pe.Var(nodes, hours, within=pe.Reals)

    """Objective Function"""
    model.objective = pe.Objective(expr=sum((-1) * model.real_time[h] * forecasted_data['rtm'][0, h] for h in hours),
                                   sense=pe.minimize)

    """ Constraints of the model"""

    # Ensure that the day-ahead awards is always equal to the sum of the net energy in each node for all hours

    def real_time_energy_constraint(model, h):
        return model.real_time[h] - sum(new_dicts['bat_d_eff_p'][ni] * model.battery_discharging[ni, h] -
                                        (model.battery_charging[ni, h] / new_dicts['bat_c_eff_p'][ni])
                                        for ni in nodes) == (-1) * day_ahead[h] + \
               sum(new_dicts['pv_kw'][ni][h] - new_dicts['il_kw'][ni][0][h] for ni in nodes)

    model.real_time_energy_constraint = pe.Constraint(hours, rule=real_time_energy_constraint)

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

    # Ensuring that the battery operation is discharging - charging
    def battery_split(model, n, h):
        return model.battery_operation[n, h] == model.battery_discharging[n, h] - model.battery_charging[n, h]

    model.battery_split_constraint = pe.Constraint(nodes, hours, rule=battery_split)

    def battery_charging_pos(model, n, h):
        return (-1) * model.battery_charging[n, h] <= 0

    model.battery_charging_constraint = pe.Constraint(nodes, hours, rule=battery_charging_pos)

    # Discharging positive
    def battery_discharging_pos(model, n, h):
        return (-1) * model.battery_discharging[n, h] <= 0

    model.battery_discharging_constraint = pe.Constraint(nodes, hours, rule=battery_discharging_pos)

    return model
