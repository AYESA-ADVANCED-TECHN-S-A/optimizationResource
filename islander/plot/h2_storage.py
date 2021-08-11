from matplotlib import pyplot as plt
import numpy as np
import os

from islander.model.h2_storage.h2_storage import get_storage_timeseries, get_energy_flow, get_electrolizer_mass_flow, \
    get_fuel_cell_mass_flow


def save_plot_energy_to_and_from_the_grid(energy_to_and_from_the_grid_timeseries,
                                          folder='images',
                                          filename='H2-Energy_to_and_from_the_grid'):
    """
    Plot the energy given or requested by the grid to the H2 storage system 'B'_H2[t]'

    Parameters
    ---------
    energy_to_and_from_the_grid_timeseries : [float]
        the series of energy given or requested by the grid to the H2 storage system 'B'_H2[t]' (kWh)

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


def save_plot_exchanged_energy(exchanged_energy_timeseries, folder='images', filename='H2-Exchanged_energy'):
    """
    Plot the exchanged energy 'B_H2[t]'

    Parameters
    ---------
    exchanged_energy_timeseries : [float]
        the series of energy in the electrolizer and out of the fuel cell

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
                          filename='H2-Energy_flow'):
    """
    Plot the energy flow

    Parameters
    ---------
    energy_flow_timeseries : [float]
        the series of energy flow in and out of the vessel 'E_H2[t]'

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
                            filename='H2-Energy_stored_in_the_tank'):
    """
    Plot the energy stored in the H2 tank

    Parameters
    ---------
    storage_level_timeseries : [float]
        the series of energy stored in the tank 'E_H2_max[t]'

    folder : str
        folder where to save the plot

    filename : str
        name of the plot
    """

    plt.figure('storage_level')
    hours = np.arange(len(storage_level_timeseries))

    plt.plot(hours, storage_level_timeseries, 'c')

    plt.title('Energy stored in the h2 tank')
    plt.xlabel('Time')
    plt.ylabel('kWh')

    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))


def save_plot_h2_storage_system_behaviour(energy_to_and_from_the_grid_timeseries,
                                          exchanged_energy_timeseries,
                                          energy_flow_timeseries,
                                          storage_level_timeseries,
                                          folder='images',
                                          filename='H2-General_behaviour_of_the_h2_storage_system'):
    """
    Plot the energy flow and the energy stored in the tank (calculated from energy flow) in the same figure

    Parameters
    ---------
    energy_to_and_from_the_grid_timeseries : [float]
        the series of energy given or requested by the grid to the H2 storage system 'B'_H2[t]' (kWh)

    exchanged_energy_timeseries : [float]
        the series of exchanged energy 'B_H2[t]'

    energy_flow_timeseries : [float]
        the sereis of energy flow 'E_H2[t]'

    storage_level_timeseries : [float]
        the series of energy stored in the tank 'E_H2_max[t]'

    folder : str
        folder where to save the plot

    filename : str
        name of the plot
    """

    energy_to_and_from_the_grid_timeseries.insert(0, 0)
    exchanged_energy_timeseries.insert(0, 0)
    energy_flow_timeseries.insert(0, 0)
    plt.figure('general_behaviour_of_the_h2_storage_system')
    hours = np.arange(len(storage_level_timeseries))

    plt.plot(hours, energy_to_and_from_the_grid_timeseries)
    plt.plot(hours, exchanged_energy_timeseries)
    plt.plot(hours, energy_flow_timeseries)
    plt.plot(hours, storage_level_timeseries)

    plt.title('General behaviour of the h2 storage system')
    plt.xlabel('Time')
    plt.ylabel('kWh')
    plt.legend(['To/from the grid', 'Exchanged energy', 'Energy flow', 'Storage level'])

    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))


def save_plot_electrolizer_mass(energy_flow_timeseries,
                                pci_h2=33.33,
                                folder='images', filename='H2_mass_entering_the_electrolizer'):
    """
    Plot the H2 mass going in the electrolizer

    Parameters
    ---------
    energy_flow_timeseries : [float]
        the sereis of energy flow 'E_H2[t]'

    pci_h2 : float, default=33.33
        'PCI_H2' usable energy in 1kg of H2 (kWh/kg)

    folder : str
        folder where to save the plot

    filename : str
        name of the plot
    """
    electrolizer_mass_flow = [get_electrolizer_mass_flow(energy_flow=energy_flow,
                                                         pci_h2=pci_h2)
                              for energy_flow in energy_flow_timeseries]
    plt.figure('electrolizer_mass_flow')
    hours = np.arange(len(electrolizer_mass_flow))

    plt.plot(hours, electrolizer_mass_flow, 'c')

    plt.title('H2 mass entering the electrolizer')
    plt.xlabel('Time')
    plt.ylabel('kg/h')

    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))


def save_plot_fuel_cell_mass(energy_flow_timeseries,
                             pci_h2=33.33,
                             folder='images', filename='H2_mass_exiting_the_fuel_cell'):
    """
    Plot the H2 mass going out of the fuel cell

    Parameters
    ---------
    energy_flow_timeseries : [float]
        the sereis of energy flow 'E_H2[t]'

    pci_h2 : float, default=33.33
        'PCI_H2' usable energy in 1kg of H2 (kWh/kg)

    folder : str
        folder where to save the plot

    filename : str
        name of the plot
    """
    fuel_cell_mass_flow = [get_fuel_cell_mass_flow(energy_flow=energy_flow,
                                                   pci_h2=pci_h2)
                           for energy_flow in energy_flow_timeseries]
    plt.figure('fuel_cell_mass_flow')
    hours = np.arange(len(fuel_cell_mass_flow))

    plt.plot(hours, fuel_cell_mass_flow, 'c')

    plt.title('H2 mass exiting the fuel cell')
    plt.xlabel('Time')
    plt.ylabel('kg/h')

    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
