from islander.optimization.pyomo.optimization import get_model, solve_model
from matplotlib import pyplot as plt
from islander.util.config import get_opts_config
import os
import pandas as pd
from time import time
import datetime


if __name__ == '__main__':
    opts = get_opts_config(os.path.join('config', 'config_pyomo.ini'))
    starting_day = pd.to_datetime(opts.starting_day)
    elapsed_list = list()
    timesteps_list = list()
    start = 50
    end = 250
    step = 50
    print('inteconnection ' + str(opts.interconnection_flag))
    for timesteps_number in range(start, end + step, step):
        start = time()
        timesteps_list.append(timesteps_number)
        hours_per_timestep = 1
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
                          solar_prosumer_flag=opts.solar_prosumer_flag,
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
        elapsed_time = int(end - start)  # Seconds
        elapsed_list.append(elapsed_time)
        print('Timesteps', timesteps_number,
              ', elapsed time',
              str(datetime.timedelta(seconds=elapsed_time)))
        print()
    # Figure
    plt.figure(1)
    plt.plot(timesteps_list, elapsed_list, '*')
    plt.suptitle('Computation time vs hours in the optimization problem')
    plt.title('inteconnection ' + str(opts.interconnection_flag))
    plt.xlabel('Timesteps')
    plt.ylabel('Time (s)')
    os.makedirs('images', exist_ok=True)
    plt.savefig(os.path.join('images', 'pyomo_time'))
    # CSV
    df = pd.DataFrame({'Timesteps': timesteps_list,
                       'Computation': elapsed_list})
    df.to_csv('Computation_time_vs_Timesteps' + str(opts.interconnection_flag) + '.csv',
              sep=';',
              index=False)
