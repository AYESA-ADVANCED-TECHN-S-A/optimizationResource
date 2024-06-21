import numpy as np
import random


def generate_solar_generation(days, mean_max_power, num_prosumers, num_data_hour):
    """
        Simulates PV generation every hour
    """
    hours = np.arange(24 * days * num_data_hour) / num_data_hour
    prosumers_list = []

    for p in range(num_prosumers):
        # 0 Generation at night 0-6 and 18-24
        # Max Generation at 12
        max_power = mean_max_power * np.random.uniform(1.5, 0.5)
        solar_generation = max_power * np.maximum(0, np.sin((hours - 6) * np.pi / 12))

        # Add some noise
        noise = np.random.uniform(0.8, 1, 24 * days * num_data_hour)
        final_generation = np.maximum(0, solar_generation * noise)

        prosumers_list.append(final_generation.tolist())

    return prosumers_list


def generate_consumption(days, mean_consumption, variability, num_prosumers, num_data_hour):
    """
        Simulates Consumption every hour
    """
    hours = np.arange(24 * days * num_data_hour) / num_data_hour
    prosumers_list = []

    for p in range(num_prosumers):
        # Simulation of a typical consumption pattern: morning and evening peaks
        hour_desviation = np.random.randint(-4, 4)
        consumption = mean_consumption + variability * np.sin((hours - 7+hour_desviation) * np.pi / 12)
        consumption += variability * np.sin((hours - 17+hour_desviation) * np.pi / 12)

        # Adds some noise
        noise = np.random.uniform(-0.2, 0.2, 24*days*num_data_hour)
        final_consumption = np.maximum(0, consumption + noise)

        prosumers_list.append(final_consumption.tolist())

    return prosumers_list


def generate_random_prices(num_values, normal_limit, center_value=0.0, rare_limit=0.0, rare_probability=0.0):
    """
    Generates a list of elements between 0 and a limit. In x probability (rare_probability) the value will be calculated
    between 0 and rare_limit

    Args:
        num_values: List size
        normal_limit: Normal values are calculated between center value and normal_limit
        center_value: Normal values are calculated between center value and normal_limit
        rare_limit: Rare values are calculated between center value and rare_limit
        rare_probability: Probability of using rare_limit

    Returns:
    List of elements
    """

    price = []
    for _ in range(num_values):
        if random.random() < rare_probability:
            # Generates values between 0 and rare_limit
            num = random.randint(min(center_value, rare_limit), max(center_value, rare_limit))
        else:
            # Generates values between 0 and normal_limit
            num = random.randint(min(center_value, normal_limit), max(center_value, normal_limit))
        price.append(num)

    return price
