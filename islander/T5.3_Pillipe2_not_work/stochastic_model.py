from math import exp
import pyomo.environ as pe
from analysis import cvar_objective


def stochastic_da_model(nd, np, nsc, forecasted_data, data_list):
    # sets
    period = range(24 * nd)
    prosumers = range(np)
    scenarios = range(nsc)

    # Initializing the model
    model = pe.ConcreteModel()

    # ============================================= Decision variables =================================================

    # First stage decision variables
    model.day_ahead = pe.Var(period, within=pe.Reals)
    model.regdown_da = pe.Var(period, within=pe.Reals)
    model.regup_da = pe.Var(period, within=pe.Reals)

    # Second stage decision variables
    model.real_time = pe.Var(scenarios, period, within=pe.Reals)
    model.regdown_rt = pe.Var(scenarios, period, within=pe.Reals)
    model.regup_rt = pe.Var(scenarios, period, within=pe.Reals)

    # Imbalances representing differences between DA commitments and RT realizations
    model.imb_pos = pe.Var(scenarios, period, within=pe.Reals)
    model.imb_neg = pe.Var(scenarios, period, within=pe.Reals)

    # Regup and Regdown not supplied
    model.delta_regup = pe.Var(scenarios, period, within=pe.Reals)
    model.delta_regdown = pe.Var(scenarios, period, within=pe.Reals)

    # EVs
    model.ev = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.ev_regup = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.ev_regdown = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.ev_soc = pe.Var(scenarios, prosumers, period, within=pe.Reals)

    # Battery
    model.battery_operation = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.battery_discharging = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.battery_charging = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.battery_regup = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.battery_regdown = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.battery_soc = pe.Var(scenarios, prosumers, period, within=pe.Reals)

    # PV
    model.pv = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.pv_curt = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.pv_regup = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.pv_regdown = pe.Var(scenarios, prosumers, period, within=pe.Reals)

    # Thermostats
    model.thermos = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.thermos_temp_ru = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.thermos_temp_rd = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.thermos_regup = pe.Var(scenarios, prosumers, period, within=pe.Reals)
    model.thermos_regdown = pe.Var(scenarios, prosumers, period, within=pe.Reals)

    # ========================================= Objective Function =====================================================
    model.objective = pe.Objective(
        expr=sum(
            model.day_ahead[t] * forecasted_data['dam'][0, t] -
            (model.regup_da[t] + model.regdown_da[t]) * forecasted_data['band'][0, t] +
            sum((1 / nsc) * (model.imb_neg[s, t] * forecasted_data['imb_neg'][0, t] -
                             model.imb_pos[s, t] * forecasted_data['imb_pos'][0, t] +
                             model.regdown_rt[s, t] * forecasted_data['regdown'][0, t] -
                             model.regup_rt[s, t] * forecasted_data['regup'][0, t] +
                             (model.delta_regup[s, t] + model.delta_regdown[s, t]) * forecasted_data['bns'][0, t])
                for s in scenarios)
            for t in period),
        sense=pe.minimize)

    # model.objective = cvar_objective(0.95, 5, model, nsc, forecasted_data, scenarios, period)

    # ================================= Market trading and energy balance constraints ==================================

    # C1 - Energy balance between RT and DA
    def market_balance_rule(model, s, t):
        return model.imb_neg[s, t] - model.imb_pos[s, t] + model.regdown_rt[s, t] - model.regup_rt[s, t] == \
            model.real_time[s, t] - model.day_ahead[t]

    model.market_balance_constraint = pe.Constraint(scenarios, period, rule=market_balance_rule)

    # C2 - Positive values for negative imbalance
    def positive_imb_neg_rule(model, s, t):
        return model.imb_neg[s, t] >= 0

    model.positive_imb_neg_constraint = pe.Constraint(scenarios, period, rule=positive_imb_neg_rule)

    # C3 - Positive values for positive imbalance
    def positive_imb_pos_rule(model, s, t):
        return model.imb_pos[s, t] >= 0

    model.positive_imb_pos_constraint = pe.Constraint(scenarios, period, rule=positive_imb_pos_rule)

    # C4 - Positive values for reg up rt
    def positive_regup_rt_rule(model, s, t):
        return model.regup_rt[s, t] >= 0

    model.positive_regup_rt_constraint = pe.Constraint(scenarios, period, rule=positive_regup_rt_rule)

    # C5 - Positive values for reg down rt
    def positive_regdown_rt_rule(model, s, t):
        return model.regdown_rt[s, t] >= 0

    model.positive_regdown_rt_constraint = pe.Constraint(scenarios, period, rule=positive_regdown_rt_rule)

    # C6 - Downward band not supplied
    def downward_not_supplied_rule(model, s, t):
        return model.delta_regdown[s, t] == model.regdown_da[t] - model.regdown_rt[s, t]

    model.downward_not_supplied_constraint = pe.Constraint(scenarios, period, rule=downward_not_supplied_rule)

    # C7 - Upward band not supplied
    def upward_not_supplied_rule(model, s, t):
        return model.delta_regup[s, t] == model.regup_da[t] - model.regup_rt[s, t]

    model.upward_not_supplied_constraint = pe.Constraint(scenarios, period, rule=upward_not_supplied_rule)

    # C8 - Positive values for delta reg up
    def positive_regup_rule(model, s, t):
        return model.delta_regup[s, t] >= 0

    model.positive_regup_constraint = pe.Constraint(scenarios, period, rule=positive_regup_rule)

    # C9 - Positive values for delta reg down
    def positive_regdown_rule(model, s, t):
        return model.delta_regdown[s, t] >= 0

    model.positive_regdown_constraint = pe.Constraint(scenarios, period, rule=positive_regdown_rule)

    # C10 - RT is the sum energy appliances (positive for load and negative for gen)
    def net_energy_rt_rule(model, s, t):
        return model.real_time[s, t] == \
            sum(model.ev[s, p, t] for p in prosumers) + \
            sum(model.thermos[s, p, t] for p in prosumers) - \
            sum(data_list[p][2]['load_data_' + str(s + 1)][t] for p in prosumers) + \
            sum(model.battery_charging[s, p, t] / data_list[p][0]['bat_c_eff_p'] for p in prosumers) - \
            sum(model.pv[s, p, t] for p in prosumers) - \
            sum(data_list[p][0]['bat_d_eff_p'] * model.battery_discharging[s, p, t] for p in prosumers)

    model.net_energy_rt_constraint = pe.Constraint(scenarios, period, rule=net_energy_rt_rule)

    # C11 - Upward band defining the flexibility of appliances to increase generation or decrease load
    def net_regup_rt_rule(model, s, t):
        return model.regup_rt[s, t] == \
            sum(model.ev_regup[s, p, t] for p in prosumers) + \
            sum(model.battery_regup[s, p, t] for p in prosumers) + \
            sum(model.pv_regup[s, p, t] for p in prosumers) + \
            sum(model.thermos_regup[s, p, t] for p in prosumers)

    model.net_regup_rt_constraint = pe.Constraint(scenarios, period, rule=net_regup_rt_rule)

    # C12 - Downward band defining the flexibility of appliances to increase load or decrease generation
    def net_regdown_rt_rule(model, s, t):
        return model.regdown_rt[s, t] == \
            sum(model.ev_regdown[s, p, t] for p in prosumers) + \
            sum(model.battery_regdown[s, p, t] for p in prosumers) + \
            sum(model.pv_regdown[s, p, t] for p in prosumers) + \
            sum(model.thermos_regdown[s, p, t] for p in prosumers)

    model.net_regdown_rt_constraint = pe.Constraint(scenarios, period, rule=net_regdown_rt_rule)

    # C extra - Reducing risk of reserve shortage
    def risk_reserve_rule(model, s):
        return sum(model.regdown_rt[s, t] for t in period) <= \
            1*sum(data_list[p][0]['bat_kw_max'] for p in prosumers)

    model.risk_reserve_constraint = pe.Constraint(scenarios, rule=risk_reserve_rule)

    # ================================ Electric vehicles constraints (V2G not allowed) =================================

    # C13 - ev charging max regarding Nominal Power
    def nominal_ev_rule(model, s, p, t):
        if t in data_list[p][3]['ev_T']:
            return model.ev[s, p, t] <= data_list[p][3]['ev_kw_max']
        else:
            return model.ev[s, p, t] == 0

    model.nominal_ev_constraint = pe.Constraint(scenarios, prosumers, period, rule=nominal_ev_rule)

    def nominal_ev_rule2(model, s, p, t):
        return model.ev[s, p, t] >= 0

    model.nominal_ev_constraint2 = pe.Constraint(scenarios, prosumers, period, rule=nominal_ev_rule2)

    # SOC over time
    def ev_soc_rule(model, s, p, t):
        if t == 0:
            return model.ev_soc[s, p, t] == data_list[p][3]['ev_soc_o'] + data_list[p][3]['ev_eff'] * model.ev[s, p, t]
        elif t in data_list[p][3]['ev_T']:
            return model.ev_soc[s, p, t] == model.ev_soc[s, p, t - 1] + data_list[p][3]['ev_eff'] * model.ev[s, p, t]
        else:
            return model.ev_soc[s, p, t] == model.ev_soc[s, p, t - 1] - \
                (data_list[p][3]['ev_soc_usage'] / data_list[p][3]['T_out'])

    model.ev_soco_constraint = pe.Constraint(scenarios, prosumers, period, rule=ev_soc_rule)

    # SOC limits
    def ev_soc_limit_max_rule(model, s, p, t):
        return model.ev_soc[s, p, t] <= data_list[p][3]['ev_soc_max']

    model.ev_soc_limit_max_constraint = pe.Constraint(scenarios, prosumers, period, rule=ev_soc_limit_max_rule)

    def ev_soc_limit_min_rule(model, s, p, t):
        return model.ev_soc[s, p, t] >= data_list[p][3]['ev_soc_min']

    model.ev_soc_limit_min_constraint = pe.Constraint(scenarios, prosumers, period, rule=ev_soc_limit_min_rule)

    # SOC at the departure time
    def ev_soc_departure_rule(model, s, p, t):
        if t in data_list[p][3]['ev_t_de']:
            return model.ev_soc[s, p, t] >= data_list[p][3]['ev_soc_de']
        else:
            return pe.Constraint.Skip

    model.ev_soc_departure_constraint = pe.Constraint(scenarios, prosumers, period, rule=ev_soc_departure_rule)

    # Regdown max (increase charging) regarding Nominal Power
    def nominal_regdown_ev_rule(model, s, p, t):
        if t in data_list[p][3]['ev_T']:
            return model.ev_regdown[s, p, t] <= data_list[p][3]['ev_kw_max'] - model.ev[s, p, t]
        else:
            return model.ev_regdown[s, p, t] == 0

    model.nominal_regdown_ev_constraint = pe.Constraint(scenarios, prosumers, period, rule=nominal_regdown_ev_rule)

    # Regdown <= 0>
    def nominal_regdown_ev_rule2(model, s, p, t):
        return model.ev_regdown[s, p, t] >= 0

    model.nominal_regdown_ev_constraint2 = pe.Constraint(scenarios, prosumers, period, rule=nominal_regdown_ev_rule2)

    # Regdown max (increase charging) regarding max soc
    def soc_max_regdown_ev_rule(model, s, p, t):
        return model.ev_regdown[s, p, t] <= (data_list[p][3]['ev_soc_max'] - model.ev_soc[s, p, t]) \
            / data_list[p][3]['ev_eff']

    model.soc_max_regdown_ev_constraint = pe.Constraint(scenarios, prosumers, period, rule=soc_max_regdown_ev_rule)

    # Regup (decrease charging) max regarding soc min
    def nominal_regup_ev_rule(model, s, p, t):
        if t in data_list[p][3]['ev_T']:
            return model.ev_regup[s, p, t] <= model.ev[s, p, t]
        else:
            return model.ev_regup[s, p, t] == 0

    model.nominal_regup_ev_constraint = pe.Constraint(scenarios, prosumers, period, rule=nominal_regup_ev_rule)

    # Regup >= 0
    def nominal_regup_ev_rule2(model, s, p, t):
        return model.ev_regup[s, p, t] >= 0

    model.nominal_regup_ev_constraint2 = pe.Constraint(scenarios, prosumers, period, rule=nominal_regup_ev_rule2)

    # ========================================== Battery constraints ===================================================

    # Splitting battery
    def bat_splitting_rule(model, s, p, t):
        return model.battery_operation[s, p, t] == model.battery_charging[s, p, t] - model.battery_discharging[s, p, t]

    model.bat_splitting_constraint = pe.Constraint(scenarios, prosumers, period, rule=bat_splitting_rule)

    # Range of charging power
    def nominal_bat_charging_rule(model, s, p, t):
        return model.battery_charging[s, p, t] <= data_list[p][0]['bat_kw_max']

    model.nominal_bat_charging_constraint = pe.Constraint(scenarios, prosumers, period, rule=nominal_bat_charging_rule)

    def nominal_bat_charging_rule2(model, s, p, t):
        return model.battery_charging[s, p, t] >= 0

    model.nominal_bat_charging_constraint2 = pe.Constraint(scenarios, prosumers, period,
                                                           rule=nominal_bat_charging_rule2)

    # Range of discharging power
    def nominal_bat_discharging_rule(model, s, p, t):
        return model.battery_discharging[s, p, t] <= data_list[p][0]['bat_kw_max']

    model.nominal_bat_discharging_constraint = \
        pe.Constraint(scenarios, prosumers, period, rule=nominal_bat_discharging_rule)

    def nominal_bat_discharging_rule2(model, s, p, t):
        return model.battery_discharging[s, p, t] >= 0

    model.nominal_bat_discharging_constraint2 = \
        pe.Constraint(scenarios, prosumers, period, rule=nominal_bat_discharging_rule2)

    # SOC over time
    def battery_soc_rule(model, s, p, t):
        if t == 0:
            return model.battery_soc[s, p, t] == data_list[p][0]['bat_soc_o'] + \
                data_list[p][0]['bat_c_eff_p'] * model.battery_charging[s, p, t] - \
                (model.battery_discharging[s, p, t] / data_list[p][0]['bat_d_eff_p'])
        else:
            return model.battery_soc[s, p, t] == model.battery_soc[s, p, t - 1] + \
                data_list[p][0]['bat_c_eff_p'] * model.battery_charging[s, p, t] - \
                (model.battery_discharging[s, p, t] / data_list[p][0]['bat_d_eff_p'])

    model.battery_soc_constraint = pe.Constraint(scenarios, prosumers, period, rule=battery_soc_rule)

    # SOC limits
    def battery_soc_limits_rule(model, s, p, t):
        return model.battery_soc[s, p, t] <= data_list[p][0]['bat_soc_max']

    model.battery_soc_limits_constraint = pe.Constraint(scenarios, prosumers, period, rule=battery_soc_limits_rule)

    def battery_soc_limits_rule2(model, s, p, t):
        return model.battery_soc[s, p, t] >= data_list[p][0]['bat_soc_min']

    model.battery_soc_limits_constraint2 = pe.Constraint(scenarios, prosumers, period, rule=battery_soc_limits_rule2)

    # Regdown max (increase charging limit) regarding nominal power
    def nominal_regdown_inc_charg_battery_rule(model, s, p, t):
        return model.battery_regdown[s, p, t] <= data_list[p][0]['bat_kw_max'] - model.battery_charging[s, p, t]

    model.regdown_inc_charging_battery_constraint = \
        pe.Constraint(scenarios, prosumers, period, rule=nominal_regdown_inc_charg_battery_rule)

    def nominal_regdown_inc_charg_battery_rule2(model, s, p, t):
        return model.battery_regdown[s, p, t] >= 0

    model.regdown_inc_charging_battery_constraint2 = \
        pe.Constraint(scenarios, prosumers, period, rule=nominal_regdown_inc_charg_battery_rule2)

    # Regup max (increase discharging) regarding nominal power
    def nominal_regup_inc_disc_rule(model, s, p, t):
        return model.battery_regup[s, p, t] <= data_list[p][0]['bat_kw_max'] - model.battery_discharging[s, p, t]

    model.nominal_regup_inc_disc_constraint = pe.Constraint \
        (scenarios, prosumers, period, rule=nominal_regup_inc_disc_rule)

    def nominal_regup_inc_disc_rule2(model, s, p, t):
        return model.battery_regup[s, p, t] >= 0

    model.nominal_regup_inc_disc_constraint2 = pe.Constraint \
        (scenarios, prosumers, period, rule=nominal_regup_inc_disc_rule2)

    # Regdown max (increase charging) regarding max soc
    def soc_max_regdown_battery_rule(model, s, p, t):
        return model.battery_regdown[s, p, t] <= (data_list[p][0]['bat_soc_max'] - model.battery_soc[s, p, t]) \
            / data_list[p][0]['bat_d_eff_p']

    model.soc_max_regdown_battery_constraint = pe.Constraint \
        (scenarios, prosumers, period, rule=soc_max_regdown_battery_rule)

    # Regup max
    def soc_max_regup_battery_rule(model, s, p, t):
        return model.battery_regup[s, p, t] <= (data_list[p][0]['bat_soc_max'] - model.battery_soc[s, p, t]) \
            / data_list[p][0]['bat_d_eff_p']

    model.soc_max_regup_battery_constraint = pe.Constraint \
        (scenarios, prosumers, period, rule=soc_max_regup_battery_rule)

    # RegDown decreasing discharging
    def regdown_battery_socmin_rule(model, s, p, t):
        return model.battery_regdown[s, p, t] <= (model.battery_soc[s, p, t] - data_list[p][0]['bat_soc_min']) * \
            data_list[p][0]['bat_d_eff_p']

    model.regdown_battery_socmin_constraint = pe.Constraint \
        (scenarios, prosumers, period, rule=regdown_battery_socmin_rule)

    # Regup
    def regup_battery_socmin_rule(model, s, p, t):
        return model.battery_regup[s, p, t] <= (model.battery_soc[s, p, t] - data_list[p][0]['bat_soc_min']) * \
            data_list[p][0]['bat_d_eff_p']

    model.regup_battery_socmin_constraint = pe.Constraint \
        (scenarios, prosumers, period, rule=regup_battery_socmin_rule)

    # ================================================== PV constraints ================================================

    # Maximum generation
    def pv_gen_rule(model, s, p, t):
        return model.pv[s, p, t] == data_list[p][1]['pv_data_' + str(s + 1)][t] - model.pv_curt[s, p, t]

    model.pv_gen_constraint = pe.Constraint(scenarios, prosumers, period, rule=pv_gen_rule)

    # maximum curtailment
    def pv_curt_rule(model, s, p, t):
        return model.pv_curt[s, p, t] <= data_list[p][1]['pv_data_' + str(s + 1)][t]

    model.pv_curt_constraint = pe.Constraint(scenarios, prosumers, period, rule=pv_curt_rule)

    def pv_curt_rule2(model, s, p, t):
        return model.pv_curt[s, p, t] >= 0

    model.pv_curt_constraint2 = pe.Constraint(scenarios, prosumers, period, rule=pv_curt_rule2)

    # Regdown (decrease generation)
    def pv_regdown_rule(model, s, p, t):
        return model.pv_regdown[s, p, t] <= data_list[p][1]['pv_data_' + str(s + 1)][t] - model.pv_curt[s, p, t]

    model.pv_regdown_constraint = pe.Constraint(scenarios, prosumers, period, rule=pv_regdown_rule)

    def pv_regdown_rule2(model, s, p, t):
        return model.pv_regdown[s, p, t] >= 0

    model.pv_regdown_constraint2 = pe.Constraint(scenarios, prosumers, period, rule=pv_regdown_rule2)

    # Regup (increase generation)
    def pv_regup_rule(model, s, p, t):
        return model.pv_regup[s, p, t] <= model.pv_curt[s, p, t]

    model.pv_regup_constraint = pe.Constraint(scenarios, prosumers, period, rule=pv_regup_rule)

    def pv_regup_rule2(model, s, p, t):
        return model.pv_regup[s, p, t] >= 0

    model.pv_regup_constraint2 = pe.Constraint(scenarios, prosumers, period, rule=pv_regup_rule2)

    # ========== Thermostats constraints ==========

    # Regdown
    def therm_regdown_rule(model, s, p, t):
        return model.thermos_regdown[s, p, t] <= data_list[p][4]['TH_kw_max'] - model.thermos[s, p, t]

    model.therm_regdown_constraint = pe.Constraint(scenarios, prosumers, period, rule=therm_regdown_rule)

    def therm_regdown_rule2(model, s, p, t):
        return model.thermos_regdown[s, p, t] >= 0

    model.therm_regdown_constraint2 = pe.Constraint(scenarios, prosumers, period, rule=therm_regdown_rule2)

    # Regup
    def therm_regup_rule(model, s, p, t):
        return model.thermos_regup[s, p, t] <= model.thermos[s, p, t]

    model.therm_regup_constraint = pe.Constraint(scenarios, prosumers, period, rule=therm_regup_rule)

    def therm_regup_rule2(model, s, p, t):
        return model.thermos_regup[s, p, t] >= 0

    model.therm_regup_constraint2 = pe.Constraint(scenarios, prosumers, period, rule=therm_regup_rule2)

    # temporal trajectories of house's temperatures considering regdown
    def therm_temperature_regdown_rule(model, s, p, t):
        therm_constant = exp(-1 / (data_list[p][4]['TH_t_const'] * data_list[p][4]['TH_t_res']))
        if t == 0:
            return model.thermos_temp_rd[s, p, t] == data_list[p][4]['TH_t_tempo']
        else:
            return model.thermos_temp_rd[s, p, t] == model.thermos_temp_rd[s, p, t - 1] * therm_constant + \
                (1 - therm_constant) * (data_list[p][4]['TH_tout'][t] + data_list[p][4]['TH_t_perf'] *
                                        data_list[p][4]['TH_t_res'] *
                                        (model.thermos[s, p, t] + model.thermos_regdown[s, p, t]))

    model.therm_temperature_regdown_constraint = \
        pe.Constraint(scenarios, prosumers, period, rule=therm_temperature_regdown_rule)

    # temporal trajectories of house's temperatures considering regup
    def therm_temperature_regup_rule(model, s, p, t):
        therm_constant = exp(-1 / (data_list[p][4]['TH_t_const'] * data_list[p][4]['TH_t_res']))
        if t == 0:
            return model.thermos_temp_ru[s, p, t] == data_list[p][4]['TH_t_tempo']
        else:
            return model.thermos_temp_ru[s, p, t] == model.thermos_temp_ru[s, p, t - 1] * therm_constant + \
                (1 - therm_constant) * (data_list[p][4]['TH_tout'][t] + data_list[p][4]['TH_t_perf'] *
                                        data_list[p][4]['TH_t_res'] *
                                        (model.thermos[s, p, t] - model.thermos_regup[s, p, t]))

    model.therm_temperature_regup_constraint = \
        pe.Constraint(scenarios, prosumers, period, rule=therm_temperature_regup_rule)

    # Limits of house's temperatures considering regdown
    def therm_temp_lim_rd_rule(model, s, p, t):
        return model.thermos_temp_rd[s, p, t] <= data_list[p][4]['TH_conf_max'][t]

    model.therm_temp_lim_rd_constraint = pe.Constraint(scenarios, prosumers, period, rule=therm_temp_lim_rd_rule)

    def therm_temp_lim_rd_rule2(model, s, p, t):
        return model.thermos_temp_rd[s, p, t] >= data_list[p][4]['TH_conf_min'][t]

    model.therm_temp_lim_rd_constraint2 = pe.Constraint(scenarios, prosumers, period, rule=therm_temp_lim_rd_rule2)

    # Limits of house's temperatures considering regup
    def therm_temp_lim_ru_rule(model, s, p, t):
        return model.thermos_temp_ru[s, p, t] <= data_list[p][4]['TH_conf_max'][t]

    model.therm_temp_lim_ru_constraint = pe.Constraint(scenarios, prosumers, period, rule=therm_temp_lim_ru_rule)

    def therm_temp_lim_ru_rule2(model, s, p, t):
        return model.thermos_temp_ru[s, p, t] >= data_list[p][4]['TH_conf_min'][t]

    model.therm_temp_lim_ru_constraint2 = pe.Constraint(scenarios, prosumers, period, rule=therm_temp_lim_ru_rule2)

    return model
