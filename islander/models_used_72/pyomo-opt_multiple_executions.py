from code_folder.optimization import get_model, solve_model
from code_folder.save import save_sizing_results_to_csv, \
    save_operational_results_to_csv, save_sizing_results_to_json, save_operational_results_to_json
from code_folder.optimization_plot import plot_operational_results, plot_generation_results, \
    plot_storage_results
import os
import pandas as pd
from time import time
import datetime
import json

if __name__ == '__main__':
    """
    Entry point for the island (energy-hub) sizing optimization model. .csv files with input data are required.
    A config file in .json format with all the specific is also required. 
    Saves the sizing optimization results and operational results graphics in the specified path.
    """
    for i in range(10):

        start = time()
        opts = open(os.path.join('config', str('config_pyomo'+str(i+1)+'.json')))
        opts = json.load(opts)
        starting_day = pd.to_datetime(opts["starting_day"])
        timesteps_number = opts["timesteps_number"]
        hours_per_timestep = opts["hours_per_timestep"]
        # Because now it is working up to one year
        timesteps_number = min(timesteps_number, 365 * 24 // hours_per_timestep)
        # Get the model
        model = get_model(starting_day=starting_day,
                          timesteps_number=timesteps_number,
                          hours_per_timestep=hours_per_timestep,
                          plot_input=opts["plot_input"],
                          solar_park_flag=opts["solar_park_flag"],
                          solar_park_parameters=opts["solar_park_parameters"],
                          battery_flag=opts["battery_flag"],
                          battery_parameters=opts["battery_parameters"],
                          existing_interconnection_flag=opts["existing_interconnection_flag"],
                          existing_interconnection_parameters=opts["existing_interconnection_parameters"],
                          data_folder=opts["data_folder"],
                          consumption_file=opts["consumption_file"],
                          irradiance_file=opts["temperature_irradiance_file"],
                          panel_temperature_file=opts["temperature_irradiance_file"]
                          )
        execution_name = "execution" + str(i+1)
        # Solve the model and obtain  the results
        model, results = solve_model(model=model, solver=opts["solver"], verbose=opts["verbose"])
        # Plot the results
        plot_operational_results(model=model, starting_hour=starting_day.date(),
                                 folder=os.path.join('optimization_results', execution_name, 'images'))
        plot_generation_results(model=model, starting_hour=starting_day.date(),
                                folder=os.path.join('optimization_results', execution_name, 'images'))
        plot_storage_results(model=model, starting_hour=starting_day.date(),
                             folder=os.path.join('optimization_results', execution_name, 'images'))

        # Save the sizing solution

        save_sizing_results_to_csv(model=model,
                                   starting_day=starting_day,
                                   folder=os.path.join('optimization_results', execution_name, 'sizing_optimization')
                                   )
        save_sizing_results_to_json(model=model,
                                    starting_day=starting_day,
                                    folder=os.path.join('optimization_results', execution_name, 'sizing_optimization'))
        # Save the operational solution
        save_operational_results_to_csv(model=model,
                                        starting_day=starting_day,
                                        folder=os.path.join('optimization_results', execution_name,
                                                            'sizing_optimization'))
        save_operational_results_to_json(model=model,
                                         starting_day=starting_day,
                                         folder=os.path.join('optimization_results', execution_name, 'sizing_optimization'))
        end = time()

        print("En execution:"+str(i)+"----------------------------------------------------------------------------------")

        # elapsed_time = int(end - start)  # Seconds
        # print('Elapsed time', str(datetime.timedelta(seconds=elapsed_time)))
        # print('Characteristics of the model')
        # model.compute_statistics()
        # print('Variables of the model =', model.statistics.number_of_variables)
        # print('Constraints of the model =', model.statistics.number_of_constraints)
        # print('Objectives of the model =', model.statistics.number_of_objectives)
