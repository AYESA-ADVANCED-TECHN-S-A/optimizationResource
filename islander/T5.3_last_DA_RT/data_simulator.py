import numpy as np


def generate_solar_generation(days, mean_max_power, num_prosumers):
    """
        Simulates PV generation every hour
    """
    hours = np.arange(24 * days)
    prosumers_list = []

    for p in range(num_prosumers):
        # 0 Generation at night 0-6 and 18-24
        # Max Generation at 12
        max_power = mean_max_power * np.random.uniform(1.5, 0.5)
        solar_generation = max_power * np.maximum(0, np.sin((hours - 6) * np.pi / 12))

        # Add some noise
        noise = np.random.uniform(0.8, 1, 24 * days)
        final_generation = np.maximum(0, solar_generation * noise)

        prosumers_list.append(final_generation.tolist())

    return prosumers_list


def generate_consumption(days, mean_consumption, variability, num_prosumers):
    """
        Simulates Consumption every hour
    """
    hours = np.arange(24 * days)
    prosumers_list = []

    for p in range(num_prosumers):
        # Simulation of a typical consumption pattern: morning and evening peaks
        hour_desviation = np.random.randint(-4, 4)
        consumption = mean_consumption + variability * np.sin((hours - 7+hour_desviation) * np.pi / 12)
        consumption += variability * np.sin((hours - 17+hour_desviation) * np.pi / 12)

        # Adds some noise
        noise = np.random.uniform(-0.2, 0.2, 24*days)
        final_consumption = np.maximum(0, consumption + noise)

        prosumers_list.append(final_consumption.tolist())

    return prosumers_list
