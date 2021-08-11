from matplotlib import pyplot as plt
import numpy as np
import os


def save_plot_energy_to_and_from_the_grid(energy_to_and_from_the_grid_timeseries,
                                          folder='images',
                                          filename='Battery-Energy_to_and_from_the_grid'):
    """
    Plot the energy given or requested by the grid to the H2 storage system 'B'_H2[t]'

    Parameters
    ---------
    energy_to_and_from_the_grid_timeseries : [float]
        the series of energy given or requested by the grid to the battery 'B'_k[t]' (kWh)

    folder : str
        folder where to save the plot

    filename : str
        name of the plot
    """
    plt.figure('energy_to_and_from_the_grid')
    hours = np.arange(len(energy_to_and_from_the_grid_timeseries))

    plt.plot(hours, energy_to_and_from_the_grid_timeseries, 'c')

    plt.title('Energy to and from the grid')
    plt.xlabel('Time')
    plt.ylabel('kWh')

    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder,
                             filename))


def save_plot_exchanged_energy(exchanged_energy_timeseries, folder='images', filename='Battery-Exchanged_energy'):
    """
    Plot the exchanged energy 'B_k[t]'

    Parameters
    ---------
    exchanged_energy_timeseries : [float]
        the series of energy in and out of the battery

    folder : str
        folder where to save the plot

    filename : str
        name of the plot
    """
    plt.figure('exchanged_energy')
    hours = np.arange(len(exchanged_energy_timeseries))

    plt.plot(hours, exchanged_energy_timeseries, 'c')

    plt.title('Exchanged energy')
    plt.xlabel('Time')
    plt.ylabel('kWh')

    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder,
                             filename))


def save_plot_energy_flow(energy_flow_timeseries,
                          folder='images',
                          filename='Battery-Energy_flow'):
    """
    Plot the energy flow

    Parameters
    ---------
    energy_flow_timeseries : [float]
        the series of energy flow in and out of the battery 'E_k[t]'

    folder : str
        folder where to save the plot

    filename : str
        name of the plot
    """

    plt.figure('energy_flow')
    hours = np.arange(len(energy_flow_timeseries))

    plt.plot(hours, energy_flow_timeseries, 'c')

    plt.title('Energy flow')
    plt.xlabel('Time')
    plt.ylabel('kWh')

    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder,
                             filename))


def save_plot_storage_level(storage_level_timeseries,
                            folder='images',
                            filename='Battery-Energy_stored_in_the_battery'):
    """
    Plot the energy stored in the battery

    Parameters
    ---------
    storage_level_timeseries : [float]
        the series of energy stored in the battery 'E_k_max[t]'

    folder : str
        folder where to save the plot

    filename : str
        name of the plot
    """

    plt.figure('storage_level')
    hours = np.arange(len(storage_level_timeseries))

    plt.plot(hours, storage_level_timeseries, 'c')

    plt.title('Energy stored in the battery')
    plt.xlabel('Time')
    plt.ylabel('kWh')

    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))


def save_plot_battery_behaviour(energy_to_and_from_the_grid_timeseries,
                                exchanged_energy_timeseries,
                                energy_flow_timeseries,
                                storage_level_timeseries,
                                folder='images',
                                filename='Battery-General_behaviour_of_the_battery'):
    """
    Plot the energy flow and the energy stored in the battery (calculated from energy flow) in the same figure

    Parameters
    ---------
    energy_to_and_from_the_grid_timeseries : [float]
        the series of energy given or requested by the grid to the battery 'B'_k[t]' (kWh)

    exchanged_energy_timeseries : [float]
        the series of exchanged energy 'B_k[t]'

    energy_flow_timeseries : [float]
        the sereis of energy flow 'E_k[t]'

    storage_level_timeseries : [float]
        the series of energy stored in the battery 'E_k_max[t]'

    folder : str
        folder where to save the plot

    filename : str
        name of the plot
    """

    energy_to_and_from_the_grid_timeseries.insert(0, 0)
    exchanged_energy_timeseries.insert(0, 0)
    energy_flow_timeseries.insert(0, 0)
    plt.figure('general_behaviour_of_the_battery')
    hours = np.arange(len(storage_level_timeseries))

    plt.plot(hours, energy_to_and_from_the_grid_timeseries)
    plt.plot(hours, exchanged_energy_timeseries)
    plt.plot(hours, energy_flow_timeseries)
    plt.plot(hours, storage_level_timeseries)

    plt.title('General behaviour of the battery')
    plt.xlabel('Time')
    plt.ylabel('kWh')
    plt.legend(['To/from the grid', 'Exchanged energy', 'Energy flow', 'Storage level'])

    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
