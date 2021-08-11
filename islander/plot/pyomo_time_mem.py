from matplotlib import pyplot as plt
import os


def plot_pyomo_time(run_dict, folder='images'):
    os.makedirs(folder, exist_ok=True)
    plt.figure()
    plt.plot(run_dict['timestep'], run_dict['avg_time'], '*k')
    plt.title('Average time per timestep')
    plt.show()
    plt.savefig(os.path.join(folder,
                             'pyomo_run_time'))
    plt.close()


def plot_pyomo_mem(run_dict, folder='images'):
    os.makedirs(folder, exist_ok=True)
    plt.figure()
    plt.plot(run_dict['timestep'], run_dict['mem'], '*k')
    plt.title('Memory (MB) per timestep')
    plt.show()
    plt.savefig(os.path.join(folder,
                             'pyomo_run_time'))
    plt.close()
