import numpy as np
from matplotlib import pyplot as plt
from cvxopt import solvers, matrix
import os
import pandas as pd
from islander.preprocess.load import get_avg_day_month
import sys
from islander.util.config import get_opts_config

solvers.options['show_progress'] = False


def solve_timestep_problem(t, K, net):
    """
    Quadratic Program example.
    minimize    (1/2)*x'*Q*x + p'*x
        subject to  G*x <= h
                    A*x = b.
    """
    # Objective function
    Q = 2 * matrix(1.)
    p = 2 * matrix(net[t])
    # Constraints
    G = - matrix(1.)
    h = matrix(K)
    sol = solvers.qp(Q, p, G, h)
    b_t = sol['x'][0]
    return b_t


def get_series(df, month):
    """

    Args:
        df: pandas.DataFrame.
        month: int, from 1 (January) to 12 (December).

    Returns:
    """
    sub_df = df.iloc[df.index.get_level_values('month') == month]
    net = sub_df['net'].values
    generation = sub_df['generation'].values
    consumption = sub_df['consumption'].values
    return net, generation, consumption


def solve_problem(net,
                  K: float = 0.0,
                  timesteps: int = 24):
    """
    Solve the problem iteratively for timesteps.
    """
    storage = list()
    for i in range(timesteps):
        b_t = solve_timestep_problem(t=i, K=K, net=net)
        # if np.abs(b_t) <= 10**-8:
        #     b_t = 0.0
        storage.append(b_t)
        K += b_t
    storage = np.array(storage)
    return storage


def save_plot_net(month,
                  timesteps,
                  storage,
                  consumption,
                  generation,
                  net,
                  final_net,
                  cumulative_storage,
                  folder='images'):
    plt.figure(month)
    plt.plot(storage, 'c', label='storage')
    plt.plot(consumption, 'b', label='consumption')
    plt.plot(generation, 'r', label='generation')
    plt.plot(net, 'y', label='net\'')
    plt.plot(final_net, 'm', label='final_net')
    plt.plot(cumulative_storage, 'g', label='cumulative storage')
    axis_x = np.arange(timesteps)
    plt.plot(axis_x, 'k')
    plt.title('Net importation and storage for month ' + str(month))
    plt.legend()
    plt.savefig(os.path.join(folder,
                             'cumulative_storage_' + str(month)))


def get_cumulative_storage(K, storage, timesteps):
    T = [storage[0] + K]
    for i in range(1, timesteps):
        T.append(T[i - 1] + storage[i])
    return np.array(T)


def calculate_storage(data_folder='data',
                      data_file='avg_day_month_2019.csv',
                      result_folder='results',
                      figure_folder='images',
                      excel=True):
    df = get_avg_day_month(folder=data_folder,
                           file=data_file)
    cumulative_storage_max = 0.0
    for month in range(1, 13):  # 1, 2, ..., 12
        print('Month', month)
        net, generation, consumption = get_series(df, month)
        timesteps = len(net)

        K = 0.0
        storage = solve_problem(net=net,
                                K=K,
                                timesteps=timesteps)
        cumulative_storage = get_cumulative_storage(K=K,
                                                    storage=storage,
                                                    timesteps=timesteps)
        storage[np.abs(storage) <= 10**-9] = 0.0
        cumulative_storage[np.abs(cumulative_storage) <= 10**-9] = 0.0

        final_net = net + storage
        os.makedirs(figure_folder, exist_ok=True)

        save_plot_net(month=month,
                      timesteps=timesteps,
                      storage=storage,
                      consumption=consumption,
                      generation=generation,
                      net=net,
                      final_net=final_net,
                      cumulative_storage=cumulative_storage,
                      folder=figure_folder)

        storage_dict = {'hour': np.arange(timesteps),
                        'storage': storage,
                        'cumulative_storage': cumulative_storage,
                        'net': net,
                        'final_net': final_net,
                        'consumption': consumption,
                        'generation': generation}
        storage_df = pd.DataFrame(storage_dict).set_index('hour')
        os.makedirs(result_folder, exist_ok=True)
        if excel is True:
            decimal = ','
        else:
            decimal = '.'
        storage_df.to_csv(os.path.join(result_folder,
                                       'storage_' + str(month) + '.csv'),
                          sep=';',
                          decimal=decimal)

        if cumulative_storage.max() > cumulative_storage_max:
            cumulative_storage_max = cumulative_storage.max()

    print('Maximum storage is =', cumulative_storage_max, 'KWh')


if __name__ == '__main__':
    opts = get_opts_config(sys.argv[1])
    calculate_storage(data_folder=opts.storage_folder,
                      data_file=opts.storage_file,
                      result_folder=opts.result_storage_folder,
                      figure_folder=opts.figure_storage_folder,
                      excel=opts.excel)
