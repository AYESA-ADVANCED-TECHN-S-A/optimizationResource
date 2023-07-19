# ======================================= Importing libraries ==========================================================
from pyomo.opt import SolverFactory
from stochastic_simulator_prosumers import ProsumersData
from stochastic_model import stochastic_da_model
from stochastic_model_rt import stochastic_rt_model
import pandas as pd
from analysis import pv_load_forecasts, plot_price_forecast, count_nonzero_charging_discharging, first_stage_to_excel, \
    second_stage_to_excel, appliances_to_excel, plot_bids_and_prices, plot_imbalances, plot_total_imbalances, \
    plot_real_time_bids, plot_real_time_regdown, plot_real_time_regup, structure_gain_da, \
    prosumer_comparison_settlements
import pyomo.opt as po
import time
import pickle


# ============================================= Input for the model ====================================================
prosumers = ProsumersData()  # Obtaining the prosumers functions
nsc = 5  # Number of scenarios for pv generation, prices and load.
n_prosumers = 3  # Number of prosumers
ndays = 2  # Number of days in the optimization

# =========================================== Creating data for prosumers ==============================================
saved_scen = 1
if saved_scen == 0:
    data_list = []
    for _ in range(n_prosumers):
        data = prosumers.get_prosumers_data(nsc, ndays)
        data_list.append(data)
    forecasted_data = prosumers.get_forecast(ndays)
elif saved_scen == 1:
    # Saving data_list and forecasted_data
    # with open('data.pkl', 'wb') as file:
    # pickle.dump(data_list, file)
    # pickle.dump(forecasted_data, file)
    # Loading data_list and forecasted_data
    with open('data.pkl', 'rb') as file:
        data_list = pickle.load(file)
        forecasted_data = pickle.load(file)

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
# data_to_get = data_list[prosumer_index][0]
# print(data_to_get)

# ====================================== Analysis of data before optimization ==========================================

# 1) Visualization of scenarios (0-no show, 1-show)
showing_forecasts = 0
if showing_forecasts == 1:
    prosumer_index = 2
    pv_load_forecasts(data_list, nsc, prosumer_index, ndays)

# 2) Visualization of prices (0-no show, 1-show)
showing_prices = 0
if showing_prices == 1:
    plot_price_forecast(forecasted_data, ndays)

# ========================================= Two-Stage Stochastic Programming model  ====================================
model = stochastic_da_model(ndays, n_prosumers, nsc, forecasted_data, data_list)

# ========================================== Solving the problem with different solvers ================================

# 1) Running the problem once (0), or running the problem with different solvers to find one solution(1),
# or testing a list of solvers (2), or not solving anything (3)
testing_pull = 0

if testing_pull == 0:
    # Testing results with only one solver
    solver = SolverFactory('scip')
    # Set solver options to find a feasible solution

    start_time = time.time()
    results = solver.solve(model, tee=True)
    end_time = time.time()
    solution_status = results.solver.termination_condition


if testing_pull == 1:
    # Testing results with only one solver
    solvers = ['glpk', 'cbc', 'scip']
    # Some solvers don´t find a solution in some situations. Different solvers are tested in this situation
    for s in solvers:

        solver = SolverFactory(s)

        # Set solver options to find a feasible solution
        start_time = time.time()
        results = solver.solve(model, tee=True)
        end_time = time.time()
        solution_status = results.solver.termination_condition

        # exit condition
        if not results.solver.termination_condition == po.TerminationCondition.optimal:
            break

elif testing_pull == 2:
    # Create a list of solvers to test
    solvers = ['glpk', 'cbc', 'gurobi', 'ipopt'] # add solver based on quantum computing

    # Define the number of times to solve the problem with each solver
    num_runs = 5

    # Initialize dictionaries to store solve times and objective values
    solve_times = {}
    objective_values = {}

    # Iterate over the solvers
    for solver_name in solvers:
        solve_times[solver_name] = []
        objective_values[solver_name] = []

        # Create an instance of the solver
        solver = SolverFactory(solver_name)

        # Perform multiple runs with the same solver
        for run in range(num_runs):
            # Rebuild the model to start with a fresh instance for each run
            model = stochastic_da_model(ndays, n_prosumers, nsc, forecasted_data, data_list)

            # Solve the model with the current solver
            start_time = time.time()
            results = solver.solve(model, tee=True)
            end_time = time.time()

            # Check solver termination status
            if results.solver.termination_condition != po.TerminationCondition.optimal:
                print(f"Solver {solver_name} did not converge to an optimal solution in run {run + 1}.")
                objective_values[solver_name].append(None)  # Store a placeholder value
            else:
                # Store the solveR time and objective value for the current run
                solve_time = end_time - start_time
                solve_times[solver_name].append(solve_time)
                objective_values[solver_name].append(model.objective())

    # Print the solver times and objective values for each solver
    for solver_name in solvers:
        avg_solve_time = sum(solve_times[solver_name]) / num_runs
        avg_objective_value = sum(obj for obj in objective_values[solver_name] if obj is not None) / num_runs

        print(f"Solver {solver_name}:")
        print(f"  Average solve time: {avg_solve_time:.2f} seconds")
        print(f"  Average objective value: {avg_objective_value:.2f}")

# ================================================== Phillipe Analysis =================================================
if testing_pull == 0 or testing_pull == 1:
    if results.solver.termination_condition == po.TerminationCondition.optimal:
        save_scenario = 0
        if save_scenario == 1:
            with open('data.pkl', 'wb') as file:
                pickle.dump(data_list, file)
                pickle.dump(forecasted_data, file)

    create_excel_files = 0
    if create_excel_files == 1:
        if results.solver.termination_condition == po.TerminationCondition.optimal:
            first_stage_to_excel(model, ndays)
            second_stage_to_excel(model)
            appliances_to_excel(model)

# ================================================== Analysis of results ===============================================
all_chart = 1
if testing_pull == 0 or testing_pull == 1 or testing_pull == 2:
    if results.solver.termination_condition == po.TerminationCondition.optimal:
        # 1) Checking for charging and discharging at the same time (1)
        check_battery = 1
        if check_battery == 1:
            count_nonzero_charging_discharging(model, ndays, n_prosumers, nsc)

        # 2) Checking for day-ahead decisions over the periods
        check_day_ahead = 0
        if check_day_ahead == 1 or all_chart == 1:
            plot_bids_and_prices(model, forecasted_data, ndays)

        # 3) Checking for energy imbalances over the periods
        check_imbalances = 0

        if check_imbalances == 1 or all_chart == 1:
            plot_imbalances(model, forecasted_data, ndays, 3)

        # 4) Checking for AS imbalances over the periods
        check_as_imbalances = 0

        if check_as_imbalances == 1 or all_chart == 1:
            plot_total_imbalances(model, forecasted_data, ndays, 3)

        # 5) Checking for real-time realizations over the periods
        check_real_time = 0

        if check_real_time == 1 or all_chart == 1:
            plot_real_time_bids(model, forecasted_data, ndays)

        # 6) Decomposition of RegDown realizations over the periods for each appliance
        check_real_time_regdown = 0

        if check_real_time_regdown == 1 or all_chart == 1:
            plot_real_time_regdown(model, forecasted_data, ndays, 0)

        # 7)  Decomposition of RegUp realizations over the periods for each appliance
        check_real_time_regup = 0

        if check_real_time_regup == 1 or all_chart == 1:
            plot_real_time_regup(model, forecasted_data, ndays, 0)

# ======================================== Decomposition of prosumers settlements ======================================
        check_comparison = 0

        if check_comparison == 1:
            structure_gain_da(forecasted_data, ndays, n_prosumers, data_list, model)

            prosumer_comparison_settlements(model, forecasted_data, data_list, n_prosumers, 1, ndays*24)

# ====================================== Real time =====================================================================
if results.solver.termination_condition == po.TerminationCondition.optimal:

    day_ahead = list(model.day_ahead.get_values().values())
    regdown_da = list(model.regdown_da.get_values().values())
    regup_da = list(model.regup_da.get_values().values())

    model2 = stochastic_rt_model(ndays, n_prosumers, forecasted_data, data_list, day_ahead, regdown_da, regup_da)
    results2 = solver.solve(model2, tee=True)

    # ================================== Analysis of Real Time results ============================================
    all_chart = 1

    # Checking for energy imbalances over the periods
    check_imbalances = 0

    if check_imbalances == 1 or all_chart == 1:
        plot_imbalances(model2, forecasted_data, ndays, 0)

    # Checking for AS imbalances over the periods
    check_as_imbalances = 0

    if check_as_imbalances == 1 or all_chart == 1:
        plot_total_imbalances(model2, forecasted_data, ndays, 0)

    # Checking for real-time realizations over the periods
    check_real_time = 0

    if check_real_time == 1 or all_chart == 1:
        plot_real_time_bids(model2, forecasted_data, ndays)

    # Decomposition of RegDown realizations over the periods for each appliance
    check_real_time_regdown = 0

    if check_real_time_regdown == 1 or all_chart == 1:
        plot_real_time_regdown(model2, forecasted_data, ndays, 0)

    # Decomposition of RegUp realizations over the periods for each appliance
    check_real_time_regup = 0

    if check_real_time_regup == 1 or all_chart == 1:
        plot_real_time_regup(model2, forecasted_data, ndays, 0)





