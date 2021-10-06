from islander.optimization.pyomo.optimization import get_model, solve_model
from islander.optimization.pyomo.save import save_sizing_results, save_operational_results
from islander.plot.optimization import plot_operational_results
from islander.util.config import get_opts_config
import os
import pandas as pd
from time import time
import datetime


if __name__ == '__main__':
    start = time()
    opts = get_opts_config(os.path.join('config', 'config_pyomo.ini'))
    starting_day = pd.to_datetime(opts.starting_day)
    timesteps_number = opts.timesteps_number
    hours_per_timestep = opts.hours_per_timestep
    # Because now it is working up to one year
    timesteps_number = min(timesteps_number, 365 * 24 // hours_per_timestep)
    # Get the model
    model = get_model(starting_day=starting_day,
                      timesteps_number=timesteps_number,
                      hours_per_timestep=hours_per_timestep,
                      plot_input=False,
                      onshore_flag=opts.onshore_flag,
                      offshore_floating_flag=opts.offshore_floating_flag,
                      offshore_foundation_flag=opts.offshore_foundation_flag,
                      solar_park_flag=opts.solar_park_flag,
                      prosumer_flag=opts.prosumer_flag,
                      battery_flag=opts.battery_flag,
                      hydrogen_flag=opts.hydrogen_flag,
                      existing_interconnection_flag=opts.existing_interconnection_flag,
                      new_interconnection_flag=opts.new_interconnection_flag,
                      data_folder=opts.data_folder,
                      consumption_file=opts.consumption_file,
                      wind_file=opts.wind_file,
                      temperature_irradiance_file=opts.temperature_irradiance_file)
    # Solve the model and obtain  the results
    model, results = solve_model(model=model, verbose=opts.verbose)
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

