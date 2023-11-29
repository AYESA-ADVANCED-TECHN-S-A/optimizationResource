# ======================================= Importing libraries ==========================================================
from pyomo.opt import SolverFactory

from stochastic_model import stochastic_da_model
from stochastic_model_rt import stochastic_rt_model

import pandas as pd
from analysis import pv_load_forecasts, plot_price_forecast, count_nonzero_charging_discharging, first_stage_to_excel, \
    second_stage_to_excel, appliances_to_excel, plot_bids_and_prices, create_data, plot_day_ahead_awards, \
    plot_battery_operation, plot_battery_soc, plot_ev_soc, plot_temperature, calculate_day_ahead_settlements, \
    plot_dayahead_and_realtime

import pyomo.opt as po
import time
import pickle
import pyomo.environ as pe

# ================================== Accessing data for a specific prosumer and scenario ===============================
# data_to_get = data_list[prosumer_index][number_0_to_4][parameter]
# # [0] battery_data: 'bat_c_eff_p', 'bat_d_eff_p', 'bat_kw_max', 'bat_soc_o', 'bat_soc_f', 'bat_soc_max', 'bat_soc_min'
# # [1] pv_data: 'pv_data_1', ..., 'pv_data_nsc'
# # [2] load_data: 'load_data_1', ..., 'load_data_nsc'
# # [3] ev_data: 'ev_eff', 'ev_t_de', 'ev_t_ar', 'ev_kw_max', 'ev_soc_usage', 'ev_soc_de', 'ev_soc_o',
# # 'ev_soc_min', 'ev_soc_max', 'ev_T'
# # [4] thermos_data: 'TH_kw_max', 'TH_t_res', 'TH_t_const', 'TH_t_perf', 'TH_tout', 'TH_conf_min', 'TH_conf_max'

# Testing some calls
# prosumer_index = 0
# scenario = 0
# period = 0
# data_type = 3 0 to 4
# data_to_get = data_list[prosumer_index][data_type]
# print(data_to_get)

# =============================================== Input and parameters =================================================
load_scen = 0  # 1 to load data and 0 to create new ones
data_to_read = 'data_small.pkl'  # name in which the variables are loaded

save_scen = 1  # 1 to save scenario if solution is found
data_to_save = 'data_res.pkl'  # name in which the variables are saved

ntrials = 50  # Number of maximum attempts to find solutions
testing_pull = 1  # 0 to skip or 1 to calculate
create_excel = 0  # To create excel files with the results

# Choosing solver
solver = SolverFactory('glpk')  # choosing solver

# Setting tolerance (gap) for terminating the search
solver.options['mipgap'] = 0.05

# Time limit in seconds
solver.options['tmlim'] = 3600  # 1 hour as an example.

# Branching method (this is a heuristic; different methods can have different outcomes)
solver.options['drtom'] = ''  # using heuristic by Driebeck and Tomlin which is the default.

# Applying feasibility pump heuristic. This heuristic can help find feasible solutions to difficult problems.
solver.options['fpump'] = ''

# Applying proximity search heuristic. This heuristic can help improve solutions to difficult problems.
solver.options['proxy'] = 60  # default is 60 seconds.

# Generate various types of cuts. This can help improve the quality of solutions.
# solver.options['cuts'] = ''

# Data for create scenarios (only used when load_scen=1)
nsc = 3      # Number of scenarios for day ahead market
nsc_rt = 1   # Number of scenarios for intra day market
n_prosumers = 5  # Number of prosumers
ndays = 1  # Number of days

showing_forecasts = 0
showing_prices = 0
# =============================================== Optimization block ===================================================

for trial in range(ntrials):
    print("============================ Attempt: ", trial + 1, " ============================")
    nsc, n_prosumers, ndays, forecasted_data, data_list = \
        create_data(load_scen=load_scen, data_to_read=data_to_read, nsc=nsc, n_prosumers=n_prosumers, ndays=ndays)

    # Visualization of scenarios (0-no show, 1-show)
    if showing_forecasts == 1:
        prosumer_index = 2
        pv_load_forecasts(data_list, nsc, prosumer_index, ndays)

    # Visualization of prices (0-no show, 1-show)
    if showing_prices == 1:
        plot_price_forecast(forecasted_data, ndays)

    if testing_pull == 1:
        model = stochastic_da_model(ndays, n_prosumers, nsc, forecasted_data, data_list)
        start_time = time.time()
        results = solver.solve(model, tee=False)
        end_time = time.time()

        if results.solver.termination_condition == po.TerminationCondition.optimal:
            # plot_day_ahead_awards(model, ndays)
            # plot_price_forecast(forecasted_data)
            # plot_battery_operation(model, 1, 0, ndays)
            # plot_battery_soc(0, model, data_list, 0, ndays)
            # plot_ev_soc(0, model, data_list, 0, ndays)
            # plot_temperature(0, model, data_list, 0, ndays)
            # calculate_day_ahead_settlements(model, forecasted_data)

            if save_scen == 1:
                with open(data_to_save, 'wb') as file:
                    pickle.dump(data_list, file)
                    pickle.dump(forecasted_data, file)
            if create_excel == 1:
                try:
                    first_stage_to_excel(model, ndays, forecasted_data)
                    second_stage_to_excel(model)
                    appliances_to_excel(model)
                except:
                    print("The Excel file is open and cannot be overwritten.")

            # Real Time

            # New scenario for the real time (close to the real time)
            nsc_rt, n_prosumers, ndays, forecasted_data_rt, data_list_rt = \
                create_data(load_scen=load_scen, data_to_read=data_to_read, nsc=nsc_rt, n_prosumers=n_prosumers,
                            ndays=ndays)

            day_ahead = list(model.day_ahead.get_values().values())
            regdown_da = list(model.regdown_da.get_values().values())
            regup_da = list(model.regup_da.get_values().values())

            model_rt = stochastic_rt_model(ndays, n_prosumers, nsc_rt, forecasted_data_rt, data_list_rt, day_ahead,
                                           regup_da, regdown_da)
            results_rt = solver.solve(model_rt, tee=False)


            rt_res1 = model_rt.regup_rt.get_values().values()
            da_res1 = model.regup_da.get_values().values()
            ylabel1 = 'Secondary Reserve Up (kWh)'
            plot_dayahead_and_realtime(rt_res1, da_res1, ylabel1)

            rt_res2 = model_rt.regdown_rt.get_values().values()
            da_res2 = model.regdown_da.get_values().values()
            ylabel2 = 'Secondary Reserve Down (kWh)'
            plot_dayahead_and_realtime(rt_res2, da_res2, ylabel2)

            rt_res3 = model_rt.real_time.get_values().values()
            da_res3 = model.day_ahead.get_values().values()
            ylabel3 = 'Energy (kWh)'
            plot_dayahead_and_realtime(rt_res3, da_res3, ylabel3)

            break







