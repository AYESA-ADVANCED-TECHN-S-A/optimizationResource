from matplotlib import pyplot as plt
import datetime as dt
from sklearn.linear_model import LinearRegression
import numpy as np
import os


def plot_pyomo_time(timesteps_list, elapsed_list,
                    folder=os.path.join('optimization_results',
                                        'time'), hours_per_timestep=1,
                    interconnection_flag=True):
    # Model prediction following a exponential equation
    # y = b exp(a * x)
    # log(y) = a * x + log(b)
    log_time_array = np.log(elapsed_list).reshape(-1, 1)
    timesteps_array = np.array(timesteps_list, dtype=np.float).reshape(-1, 1)
    model = LinearRegression()
    model.fit(timesteps_array, log_time_array)
    a = model.coef_[0][0]
    log_b = model.intercept_[0]
    b = np.exp(log_b)
    print('log_y = a x + log_b; coefficients:', a, log_b)
    xx = np.linspace(start=timesteps_array.min(),
                     stop=timesteps_array.max(),
                     num=1000).reshape(-1, 1)
    log_yy = model.predict(xx)
    yy = np.exp(log_yy)

    timesteps_year = 365 * 24 / hours_per_timestep
    log_time = model.predict(np.array(timesteps_year).reshape(-1, 1))[0][0]
    expected_time = np.exp(log_time)
    print('A year has', timesteps_year, 'timesteps')
    print('Expected computational time is', expected_time / 3600, 'hours')

    # Plot Timesteps vs Computation
    os.makedirs(folder, exist_ok=True)
    plt.figure(1)
    plt.plot(timesteps_list, elapsed_list, '*')
    plt.plot(xx, yy, 'b', label='interpolation')
    plt.legend()
    plt.suptitle('Computation time vs Timesteps')
    plt.title('Expected 1 year comp time = ' + str(expected_time / 3600))
    # plt.title('y = ' + str(b) + ' exp( ' + str(a) + ' x )')
    plt.xlabel('Timesteps')
    plt.ylabel('Time (s)')
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + '_pyomo_time'
    plt.savefig(os.path.join(folder, filename))
    plt.close(1)

    # Plot Timesteps vs Log Computation
    plt.figure(1)
    plt.plot(timesteps_array, log_time_array, 'k*')
    plt.plot(xx, log_yy, 'b', label='interpolation')
    plt.legend()
    plt.suptitle('Log Computation time vs Timesteps')
    plt.title('Expected 1 year comp time = ' + str(expected_time / 3600))
    # plt.title('y = ' + str(a) + ' x + ' + str(b))
    plt.xlabel('Timesteps')
    plt.ylabel('Log Time (log s)')
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + '_pyomo_logtime'
    plt.savefig(os.path.join(folder, filename))
    plt.close(1)

    return model
