from islander.optimization.pyomo.optimization import get_model, solve_model
from islander.optimization.pyomo.save import save_sizing_results, save_operational_results
from islander.plot.optimization import plot_operational_results
from islander.util.config import get_opts_config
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
    start = time()
    # opts = get_opts_config(os.path.join('config', 'config_pyomo.ini'))
    opts = open(os.path.join('config', 'config_pyomo.json'))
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
                      population_density=opts["population_density"],
                      plot_input=opts["plot_input"],
                      onshore_flag=opts["onshore_flag"],
                      onshore_parameters=opts["onshore_parameters"],
                      offshore_floating_flag=opts["offshore_floating_flag"],
                      offshore_floating_parameters=opts["offshore_floating_parameters"],
                      offshore_foundation_flag=opts["offshore_foundation_flag"],
                      offshore_foundation_parameters=opts["offshore_foundation_parameters"],
                      solar_park_flag=opts["solar_park_flag"],
                      solar_park_parameters=opts["solar_park_parameters"],
                      prosumer_flag=opts["prosumer_flag"],
                      prosumer_parameters=opts["prosumer_parameters"],
                      simplified_prosumer_flag=opts["simplified_prosumer_flag"],
                      simplified_prosumer_parameters=opts["simplified_prosumer_parameters"],
                      battery_flag=opts["battery_flag"],
                      battery_parameters=opts["battery_parameters"],
                      hydrogen_flag=opts["hydrogen_flag"],
                      hydrogen_parameters=opts["hydrogen_parameters"],
                      existing_interconnection_flag=opts["existing_interconnection_flag"],
                      existing_interconnection_parameters=opts["existing_interconnection_parameters"],
                      new_interconnection_flag=opts["new_interconnection_flag"],
                      new_interconnection_parameters=opts["new_interconnection_parameters"],
                      ev_flag=opts['ev_flag'],
                      ev_parameters=opts['ev_parameters'],
                      data_folder=opts["data_folder"],
                      consumption_file=opts["consumption_file"],
                      wind_file=opts["wind_file"],
                      temperature_irradiance_file=opts["temperature_irradiance_file"],
                      transportation_percentages_file=opts['transportation_percentages_file'],
                      domestic_consumption_percentage=opts["domestic_consumption_percentage"],
                      industrial_consumption_percentage=opts["industrial_consumption_percentage"]
                      )
    # Solve the model and obtain  the results
    model, results = solve_model(model=model, solver=opts["solver"], verbose=opts["verbose"],
                                 thread_number=opts["thread_number"])
    # Plot the results
    plot_operational_results(model=model, starting_hour=starting_day.date())
    # Save the sizing solution
    save_sizing_results(model=model,
                        starting_day=starting_day)
    # Save the operational solution
    save_operational_results(model=model,
                             starting_day=starting_day)
    end = time()

    elapsed_time = int(end - start)  # Seconds
    print('Elapsed time', str(datetime.timedelta(seconds=elapsed_time)))
    print('Characteristics of the model')
    model.compute_statistics()
    print('Variables of the model =', model.statistics.number_of_variables)
    print('Constraints of the model =', model.statistics.number_of_constraints)
    print('Objectives of the model =', model.statistics.number_of_objectives)
