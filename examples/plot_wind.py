from islander.model.wind import wind_restriction
from islander.plot.wind import save_plot_wind_speed, save_plot_generated_wind_power
import numpy as np
import pandas as pd
import os


def generate_wind_speed(low=0, high=100, steps=24):
    """
    This function generates random wind speed.
    """
    speed = np.random.uniform(low=low, high=high, size=(steps,))
    return speed


def load_wind(folder='data', file='wind.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';')
    return df['Wind'].values


if __name__ == '__main__':
    filename = 'wind_2019_10m'
    speed = load_wind(folder='data',
                      file='.'.join([filename, 'csv']))
    save_plot_wind_speed(wind_speed=speed)

    generated_power = np.array([wind_restriction(wind_speed=s,
                                                 max_installed_power=3600.0,
                                                 minimum_wind=5.0,
                                                 optimal_wind=18.91,
                                                 maximum_wind=34.0)
                                for s in speed])
    save_plot_generated_wind_power(generated_power=generated_power, filename=filename)
