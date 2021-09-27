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
    opts = get_opts_config(os.path.join('config', 'config_pyomo.ini'))
    starting_day = pd.to_datetime(opts.starting_day)
    start = opts.start_timesteps
    end = opts.end_timesteps
    step = opts.step_timesteps
    hours_per_timestep = 1
    print('Timesteps_number to start =', start)
    print('Timesteps_number to end =', end)
    print('Timesteps step =', step)
    print('inteconnection ' + str(opts.interconnection_flag))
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
                              plot_input=False,
                              onshore_flag=opts.onshore_flag,
                              offshore_floating_flag=opts.offshore_floating_flag,
                              offshore_foundation_flag=opts.offshore_foundation_flag,
                              solar_park_flag=opts.solar_park_flag,
                              prosumer_flag=opts.prosumer_flag,
                              battery_flag=opts.battery_flag,
                              hydrogen_flag=opts.hydrogen_flag,
                              interconnection_flag=opts.interconnection_flag,
                              data_folder=opts.data_folder,
                              consumption_file=opts.consumption_file,
                              wind_file=opts.wind_file,
                              temperature_irradiance_file=opts.temperature_irradiance_file)
            # Solve the model and obtain  the results
            model, results = solve_model(model=model, verbose=opts.verbose)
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
                                   interconnection_flag=opts.interconnection_flag)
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
    df.to_csv(os.path.join(folder, filename + str(opts.interconnection_flag) + '.csv'),
              sep=';',
              index=False)
