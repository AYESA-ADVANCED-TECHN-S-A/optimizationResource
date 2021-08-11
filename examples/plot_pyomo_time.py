from islander.optimization.island_sizing_problem_1 import get_model, solve_model
from islander.plot.pyomo_time_mem import plot_pyomo_time
import pandas as pd
from time import perf_counter
import numpy as np
import os


def get_and_solve_model(starting_day=pd.to_datetime('2019-01-01'),
                        timesteps_number=50):
    start = perf_counter()
    model = get_model(starting_day=starting_day,
                      timesteps_number=timesteps_number,
                      plot_input=False)
    model, results = solve_model(model=model, verbose=False)
    return perf_counter() - start


def avg_std_run_time(run, start_timestep, end_timestep, step=5):
    run_dict = dict(timestep=list(),
                    avg_time=list(),
                    std_time=list())
    for timesteps_number in range(start_timestep, end_timestep + step, step):
        run_dict['timestep'].append(timesteps_number)
        time_array = np.empty(run)
        for r in range(run):
            time_array[r] = get_and_solve_model(timesteps_number=timesteps_number)
        avg_time = time_array.mean()
        std_time = time_array.std()
        run_dict['avg_time'].append(avg_time)
        run_dict['std_time'].append(std_time)
        print('Timesteps =', timesteps_number,
              ', elapsed time =', avg_time, '+-', std_time)
    return run_dict


if __name__ == '__main__':
    run_dict = avg_std_run_time(run=20,
                                start_timestep=5,
                                end_timestep=300)
    plot_pyomo_time(run_dict)
    df_run = pd.DataFrame(run_dict)
    df_run.to_csv(os.path.join('results',
                               'pyomo_time.csv'),
                  sep=';',
                  index=False)
