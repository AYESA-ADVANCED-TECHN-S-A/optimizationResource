from matplotlib import pyplot as plt
import numpy as np
import os


def save_plot_net(month,
                  storage,
                  consumption,
                  generation,
                  net,
                  final_net,
                  cumulative_storage,
                  folder='images'):
    """
    Function that plot the solutions from optimization problem in
    islander.optimization.energy_store

    Parameteres
    --------------
        month: month of the temporal series, int.
        storage: vector with information of storage.
        consumption: vector with information of consumption.
        generation: vector with information of generation.
        net: vector with information of net before the storage.
        final_net: vector with information of net after the storage.
        cumulative_storage: vector with information of cumulative storage.
        folder: folder to save the image, str.
    """
    plt.figure(month)

    plt.plot(storage, 'c', label='storage')
    plt.plot(consumption, 'b', label='consumption')
    plt.plot(generation, 'r', label='generation')
    plt.plot(net, 'y', label='net\'')
    plt.plot(final_net, 'm', label='final_net')
    plt.plot(cumulative_storage, 'g', label='cumulative storage')

    timesteps = len(storage)
    axis_x = np.arange(timesteps)
    plt.plot(axis_x, 'k')

    plt.title('Net importation and storage for month ' + str(month))
    plt.legend()

    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder,
                             'cumulative_storage_' + str(month)))
