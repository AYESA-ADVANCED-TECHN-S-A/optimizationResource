from islander.model.h2_storage.h2_storage import get_storage_timeseries
from islander.plot.h2_storage import save_plot_energy_flow, \
    save_plot_fuel_cell_mass, save_plot_electrolizer_mass, save_plot_exchanged_energy, save_plot_storage_level, \
    save_plot_h2_storage_system_behaviour, save_plot_energy_to_and_from_the_grid
import math
import random


def get_sinusoidal_energy(timesteps=100):
    """
    Create a sinusoidal function with a random perturbation
    """
    energy = [400 * math.sin(i / 5) + 100 * random.uniform(-1, 1) for i in range(timesteps)]
    return energy


if __name__ == '__main__':
    # Set initial values of stored energy and energy from/to the grid
    initial_stored_energy = 0.0
    charging_efficiency = 0.47
    discharging_efficiency = 0.65
    sinusoidal_energy_to_and_from_the_grid = get_sinusoidal_energy()

    # Plot the energy to/from the grid
    save_plot_energy_to_and_from_the_grid(energy_to_and_from_the_grid_timeseries=sinusoidal_energy_to_and_from_the_grid)

    # Calculate the behaviour of the h2 storage system
    timeseries_dict = get_storage_timeseries(
        energy_to_and_from_the_grid_timeseries=sinusoidal_energy_to_and_from_the_grid,
        initial_stored_energy=initial_stored_energy,
        charging_efficiency=charging_efficiency,
        discharging_efficiency=discharging_efficiency)

    # Save the separate plots
    save_plot_exchanged_energy(exchanged_energy_timeseries=timeseries_dict['exchanged_energy_timeseries'],
                               folder='images')
    save_plot_energy_flow(energy_flow_timeseries=timeseries_dict['energy_flow_timeseries'],
                          folder='images')
    save_plot_storage_level(storage_level_timeseries=timeseries_dict['storage_level_timeseries'],
                            folder='images')

    # Save the global behaviour plot
    save_plot_h2_storage_system_behaviour(energy_to_and_from_the_grid_timeseries=sinusoidal_energy_to_and_from_the_grid,
                                          exchanged_energy_timeseries=timeseries_dict['exchanged_energy_timeseries'],
                                          energy_flow_timeseries=timeseries_dict['energy_flow_timeseries'],
                                          storage_level_timeseries=timeseries_dict['storage_level_timeseries'],
                                          folder='images')

    # Plot the h2 mass going into the electrolizer and out of the fuel cell
    save_plot_electrolizer_mass(energy_flow_timeseries=timeseries_dict['energy_flow_timeseries'],
                                pci_h2=33.33)
    save_plot_fuel_cell_mass(energy_flow_timeseries=timeseries_dict['energy_flow_timeseries'],
                             pci_h2=33.33)
