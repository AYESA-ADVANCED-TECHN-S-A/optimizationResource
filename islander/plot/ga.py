import os
import matplotlib.pyplot as plt
import pandas as pd
from islander.model.wind import wind_restriction


def plot_fitness(fitness_array, folder='images'):
    """
    Plot fitness array.
    """
    os.makedirs(folder, exist_ok=True)
    plt.figure(1)
    plt.plot(fitness_array)
    plt.title('Fitness per iteration')
    plt.xlabel('Iteration')
    plt.ylabel('Fitness')
    plt.savefig(os.path.join(folder, 'fitness.png'))
    plt.close(1)


def save_plot_results(sample,
                      data_dict,
                      net,
                      storage_results,
                      image_folder='images',
                      result_folder='results'):
    """
    Save the data as CSV, and save the plot as PNG.
    """
    # Plot
    plt.figure(1)
    power_wind = wind_restriction(wind_speed=data_dict['wind_speed'],
                                  max_installed_power=sample['P_max_wind'],
                                  wind_generation_parameter=data_dict['wind_generation_parameter'])

    # Solar power
    power_solar = sample['N_solar'] * data_dict['power_solar_pv']

    # Save
    df = pd.DataFrame({'solar_power': power_solar,
                       'wind_power': power_wind,
                       'consumption': data_dict['consumption'],
                       'B_storage': storage_results['B'],
                       'E_storage': storage_results['E'],
                       'E_max_storage': storage_results['E_max']})
    df.to_csv(os.path.join(result_folder,
                           'ga_solution.csv'),
              header=True,
              index=False,
              sep=';')

    plt.plot(power_solar, label='solar')
    plt.plot(power_wind, label='wind')
    plt.plot(data_dict['consumption'], label='consumption')
    plt.plot(storage_results['B'], label='B_storage')
    plt.title('Generation and consumption')
    plt.legend()
    plt.savefig(os.path.join(image_folder, 'net_results'))
    plt.close(fig=1)

    # Storages
    plt.figure(2)
    plt.plot(data_dict['consumption'], label='consumption')
    plt.plot(power_solar + power_wind, label='generation')
    plt.plot(storage_results['E'], label='E_storage')
    plt.plot(storage_results['E_max'], label='E_max_storage')
    plt.title('Storage')
    plt.legend()
    plt.savefig(os.path.join(image_folder, 'storage_results'))
    plt.close(fig=2)
