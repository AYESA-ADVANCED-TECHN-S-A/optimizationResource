import json

from islander.optimization.pyomo.optimization import get_model, solve_model
from islander.plot.time import plot_pyomo_time
from islander.util.config import get_opts_config
import os
import numpy as np
import pandas as pd
from time import time
import datetime
import datetime as dt


if __name__ == '__main__':
    opts = open(os.path.join('config', 'config_pyomo.json'))
    opts = json.load(opts)
    starting_day = pd.to_datetime(opts["starting_day"])
    timesteps_number = opts["timesteps_number"]
    hours_per_timestep = opts["hours_per_timestep"]
    start = opts["start_timesteps"]
    end = opts["end_timesteps"]
    step = opts["step_timesteps"]
    print('Timesteps_number to start = ', start)
    print('Timesteps_number to end = ', end)
    print('Timesteps step = ', step)
#    print('inteconnection ' + str(opts.interconnection_flag))
    elapsed_list = list()
    timesteps_list = list()
    try:
        for timesteps_number in range(start, end + step, step):
            start = time()
            # Because now it is working up to one year
            timesteps_number = min(timesteps_number, 365 * 24)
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
            model, results = solve_model(model=model, solver=opts["solver"], verbose=opts["verbose"])
            end = time()
            elapsed_time = end - start  # Seconds
            timesteps_list.append(timesteps_number)
            elapsed_list.append(elapsed_time)
            print('Timesteps', timesteps_number,
                  ', elapsed time',
                  str(datetime.timedelta(seconds=int(elapsed_time))))  # Seconds format
            print()
    except KeyboardInterrupt:
        pass
    folder = os.path.join('optimization_results', 'time')
    os.makedirs(folder, exist_ok=True)
    # Figure
    linear_model = plot_pyomo_time(timesteps_list=timesteps_list,
                                   elapsed_list=elapsed_list,
                                   folder=folder,
                                   interconnection_flag=False)
    timesteps_year = 365 * 24
    log_time = linear_model.predict(np.array(timesteps_year).reshape(-1, 1))[0][0]
    expected_time = np.exp(log_time)
    print('A year has', timesteps_year, 'timesteps')
    print('Expected computational time is', expected_time / 3600, 'hours')
    # CSV  TODO: This should be in a function, but where?
    df = pd.DataFrame({'Timesteps': timesteps_list,
                       'Computation': elapsed_list})
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + 'pyomo_time'
    df.to_csv(os.path.join(folder, filename + '.csv'),
              sep=';',
              index=False)
