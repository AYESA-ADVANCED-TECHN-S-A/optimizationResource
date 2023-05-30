# ======================================= Importing libraries ==========================================================
from pyomo.opt import SolverFactory
from stochastic_simulator_prosumers import ProsumersData
from stochastic_model import stochastic_da_model
from analysis import pv_load_forecasts, plot_model_variables, plot_price_forecast
import pyomo.opt as po
import time

# ============================================= Input for the model ====================================================
prosumers = ProsumersData()  # Obtaining the prosumers functions
nsc = 1  # Number of scenarios for pv generation, prices and load.
n_prosumers = 4  # Number of prosumers
ndays = 1  # Number of days in the optimization

# =========================================== Creating data for prosumers ==============================================
data_list = []
for _ in range(n_prosumers):
    data = prosumers.get_prosumers_data(nsc, ndays)
    data_list.append(data)
forecasted_data = prosumers.get_forecast(ndays)

# ================================== Accessing data for a specific prosumer and scenario ===============================
# data_to_get = data_list[prosumer_index][number_1_to_4][parameter]
# # [0] battery_data: 'bat_c_eff_p', 'bat_d_eff_p', 'bat_kw_max', 'bat_soc_o', 'bat_soc_f', 'bat_soc_max', 'bat_soc_min'
# # [1] pv_data: 'pv_data_1', ..., 'pv_data_nsc'
# # [2] load_data: 'load_data_1', ..., 'load_data_nsc'
# # [3] ev_data: 'ev_eff', 'ev_t_de', 'ev_t_ar', 'ev_kw_max', 'ev_soc_usage', 'ev_soc_de', 'ev_soc_o',
# # 'ev_soc_min', 'ev_soc_max', 'ev_T'
# # [4] thermos_data: 'TH_kw_max', 'TH_t_res', 'TH_t_const', 'TH_t_perf', 'TH_tout', 'TH_conf_min', 'TH_conf_max'

# Testing some calls
# prosumer_index = 1
# scenario = 1
# period = 24
# data_to_get = data_list[prosumer_index][2]['load_data_1'][0]
# print(data_to_get)

# ====================================== Analysis of data before optimization ==========================================
showing_forecasts = 0
if showing_forecasts == 1:
    prosumer_index = 2
    pv_load_forecasts(data_list, nsc, prosumer_index)

showing_prices = 0
if showing_prices == 1:
    plot_price_forecast(forecasted_data, ndays)

# ========================================= Two-Stage Stochastic Programming model  ====================================
model = stochastic_da_model(ndays, n_prosumers, nsc, forecasted_data, data_list)

# ========================================== Solving the problem with different solvers ================================

testing_pull = 0

if testing_pull == 0:
    # Testing results with only one solver
    solver = SolverFactory('glpk')

    # Set solver options to find a feasible solution

    start_time = time.time()
    results = solver.solve(model, tee=True)
    end_time = time.time()
    solution_status = results.solver.termination_condition

    if solution_status == po.TerminationCondition.optimal or \
            solution_status == po.TerminationCondition.feasible:
        # Solution is optimal or feasible
        # Access the solution using model variables
        model.day_ahead.pprint()

    else:
        # Solution is not optimal or feasible
        # Handle the case where no solution is found
        # Print the solver log for diagnostic information
        print(results.solver.message)

elif testing_pull == 1:
    # Create a list of solvers to test
    solvers = ['glpk', 'cbc', 'gurobi', 'ipopt']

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
                print(f"Solver {solver_name} did not converge to an optimal solution in run {run+1}.")
                objective_values[solver_name].append(None)  # Store a placeholder value
            else:
                # Store the solve time and objective value for the current run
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


# ========================================= Decomposition and analysis of results ======================================
if results.solver.termination_condition == po.TerminationCondition.optimal:
    # Day-ahead bids and AS
    # model.day_ahead.pprint()
    # model.regdown_da.pprint()
    # model.regup_da.pprint()
    # model.delta_regdown.pprint()
    model.ev.pprint()

# if results.solver.termination_condition == po.TerminationCondition.optimal:
    # plot_model_variables(model, ndays, forecasted_data)

# model.real_time.pprint()
# model.thermos_temp_rd.pprint()


# data_to_get = data_list[p][1]['pv_data_' + str(s)][t]
# print(data_to_get)
# aux1 = int(data_list[p][3]['ev_t_de'].split(':')[0])
# aux1 = int(data_list[p][3]['ev_t_de'].split(':')[0])
# print(aux1)


# # data_to_get = data_list[prosumer_index][1]['pv_data_' + str(s)][h]
# data_to_get = data_list[p][1]['pv_data_' + str(s)][t]
# print(data_to_get)
# print(forecasted_data)
# print(forecasted_data['band'][0, 2])

# print(data_list)



# data_to_get = data_list[prosumer_index][4]['TH_tout']
# print(data_to_get)

# load_forecasts(data_list, nsc, prosumer_index)
