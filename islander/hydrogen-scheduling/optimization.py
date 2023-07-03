import pyomo.environ
from pyomo.environ import *
import pyomo.environ as pyo
from pyomo.opt import SolverFactory, SolverStatus
import pandas as pd
import os
import json
from load_json import *
import matplotlib.pyplot as plt
import datetime
from modules import *

# Read JSON file
opts = open(os.path.join('./config', 'config_scheduling_model.json'))
opts = json.load(opts)


def optimizer(opts, data_dict):
    """Create the model and call all the modules"""
    # Create the model
    model = ConcreteModel()

    # Flags
    model.flags = {
        "hydrogen": opts["hydrogen_flag"]
    }

    # Call different modules activated
    for flag, flag_bool in model.flags.items():
        if flag_bool is True:
            model = module_dict[flag](model, opts, data_dict)

    # Solver
    model.Total_Cost = Objective(rule=model.obj_fun, sense=maximize)
    opt = pyo.SolverFactory(opts["solver"])
    result = opt.solve(model, timelimit=10000000, tee=opts["verbose"])
    model.solutions.load_from(result)

    # Print results
    if opts["plot_results"]:
        hydrogen_results_graphic(result, model, opts)

    return model, result


# Save the solution
def save_solution(model, result, opts, ind=0):
    solution = {}

    if not result.solver.status == SolverStatus.ok:
        print("result.solver.status = ", result.solver.status)
    else:
        solution["Objetive"] = pyomo.environ.value(model.Total_Cost)
        solution["Charging"] = [[model.hydrogen_charging[i][t].value for i in model.electrolyzer_num_range] for t in
                                model.timesteps_range]
        solution["Discharging"] = [model.hydrogen_discharging[t].value for t in model.timesteps_range]

        # Save solution in each timestep
        df_solution = pd.DataFrame(list(zip(solution["Charging"], solution["Discharging"])),
                                   columns=["Charging", "Discharging"])
        df_solution.to_csv(os.path.join(opts["solution_folder"],
                                        "solution" + str(
                                            opts["timesteps_number"]) + "Ts_" + datetime.datetime.now().strftime(
                                            '%Y%m%d%H%M')) +str(ind)+ ".csv")
        # df_total = pd.DataFrame([pyomo.environ.value(model.Total_Cost)], columns=["Total saving"])
        # df_total.to_csv(os.path.join(opts["solution_folder"],
        #                              "solution_Total" + str(
        #                                  opts["timesteps_number"]) + "Ts_" + datetime.datetime.now().strftime(
        #                                  '%Y%m%d%H%M')) + ".csv")


def save_solution_forecast(model, result, data_dict):
    solution = {}

    if not result.solver.status == SolverStatus.ok:
        print("result.solver.status = ", result.solver.status)
    else:
        for i in model.electrolyzer_num_range:
            solution["Electrolyzer_" + str(i)] = [model.hydrogen_charging[i][t].value for t in
                                                  range(data_dict["len_forecast"])]
        solution["Discharging"] = [model.hydrogen_discharging[t].value for t in range(data_dict["len_forecast"])]

        # Save solution in each timestep
        df_solution = pd.DataFrame(solution)
        df_solution.to_csv(os.path.join(opts["solution_folder"],
                                        "forecast_solution" + str(
                                            opts["timesteps_number"]) + "Ts_" + datetime.datetime.now().strftime(
                                            '%Y%m%d%H%M')) + ".csv")



def break_time_test(model):
    c = model.hydrogen_charging
    d = model.hydrogen_discharging
    sumac = [0,0]
    sumad = [0,0]
    cont = 0

    for t in range(2, len(d)-1):
        sumac.append(sum(sum(model.hydrogen_charging[i][ti].value for ti in range(t-2, t)) for i in model.electrolyzer_num_range))
        sumad.append(sum(model.hydrogen_discharging[ti].value for ti in range(t-2, t)))

    for t in range(2, len(d)-1):
        if sumac[t]>0 and model.hydrogen_discharging[t].value > 0:
            print("--------------Error------Descarga",str(t))
            cont = cont +1

        if sumad[t] > 0 and sum(model.hydrogen_charging[i][t].value for i in model.electrolyzer_num_range) > 0:
            print("--------------Error------Carga", str(t))
            cont = cont + 1

    if cont == 0:
        print("---------------No hay error----------!!!!!!!!!!!!!!!!!!!!")