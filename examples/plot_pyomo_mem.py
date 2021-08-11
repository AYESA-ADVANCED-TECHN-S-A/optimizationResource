from islander.optimization.island_sizing_problem_1 import get_model, solve_model
import pandas as pd
from islander.plot.pyomo_time_mem import plot_pyomo_mem
import numpy as np
import os
from islander.util.mem import get_busymem_mb
import multiprocessing as mp
import gc


def get_and_solve_model(timesteps_number=50):
    starting_day = pd.to_datetime('2019-01-01')
    model = get_model(starting_day=starting_day,
                      timesteps_number=timesteps_number,
                      plot_input=False)
    model, results = solve_model(model=model, verbose=False)
    return np.nan


def avg_std_run(run, start_timestep, end_timestep, step=5):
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


def multi_run_measure(option='run', timesteps_number=5):
    """
    option = run >= The code run.
           = measure >=
    Args:
        option:

    Returns:

    """
    if option == 'run':
        for i in range(5):
            get_and_solve_model(timesteps_number=timesteps_number)
        return np.nan
    elif option == 'measure':
        return get_busymem_mb()


def avg_std_run_mem(start_timestep, end_timestep, step=5):
    run_dict = dict(timestep=list(),
                    mem=list())

    for timesteps_number in range(start_timestep, end_timestep + step, step):
        run_dict['timestep'].append(timesteps_number)

        gc.collect()
        bias = get_busymem_mb()
        with mp.Pool(2) as p:
            results = p.starmap(multi_run_measure,
                                [('run', timesteps_number), ('measure', timesteps_number)])
        gc.collect()

        run_dict['mem'] = results[1] - bias
        print('Timesteps =', timesteps_number, results[1] - bias)
    return run_dict


if __name__ == '__main__':
    run_dict = avg_std_run_mem(start_timestep=25,
                               end_timestep=300, step=25)
    plot_pyomo_mem(run_dict)
    df_run = pd.DataFrame(run_dict)
    df_run.to_csv(os.path.join('results',
                               'pyomo_mem.csv'),
                  sep=';',
                  index=False)
