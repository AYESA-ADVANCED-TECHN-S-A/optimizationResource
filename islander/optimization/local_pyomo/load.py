import os
import numpy as np
import pandas as pd


def load_data(starting_day,
              hours: int,
              data_folder='data',
              consumption_file='consumption_hour.csv',
              wind_file='wind_50_hour.csv',
              irradiance_file='irradiance_hour.csv',
              panel_temperature_file='panel_temperature_hour.csv',
              ):
    """Load data and filter by starting day and number of hours. Timestep time is expected to be hours multiples"""

    if not os.path.isfile(os.path.join(data_folder, irradiance_file)):
        raise ValueError("Irradiance file missing")
    if not os.path.isfile(os.path.join(data_folder, panel_temperature_file)):
        raise ValueError("Panel temperature file missing")
    if not os.path.isfile(os.path.join(data_folder, wind_file)):
        raise ValueError("Wind speed file missing")
    if not os.path.isfile(os.path.join(data_folder, consumption_file)):
        raise ValueError("Consumption file missing")
    consumption = load_consumption(folder=data_folder,
                                   file=consumption_file).loc[starting_day:].values[:hours]
    wind_speed = load_wind(folder=data_folder,
                           file=wind_file).loc[starting_day:].values[:hours]
    irradiance = load_irradiance(folder=data_folder,
                                 file=irradiance_file).loc[starting_day:].values[:hours]
    temperature = load_temperature(folder=data_folder,
                                   file=panel_temperature_file).loc[starting_day:].values[:hours]

    return {'consumption': consumption,
            'wind_speed': wind_speed,
            'irradiance': irradiance,
            'temperature': temperature
            }


def load_scheduling_data(starting_day,
                         hours: int,
                         data_folder='data',
                         consumption_file='consumption_hour.csv',
                         wind_file='wind_50_hour.csv',
                         irradiance_file='irradiance_hour.csv',
                         panel_temperature_file='panel_temperature_hour.csv',
                         energy_cost_file='energy_cost.csv'
                         ):
    """Load data and filter by starting day and number of hours. Timestep time is expected to be hours multiples"""

    if not os.path.isfile(os.path.join(data_folder, irradiance_file)):
        raise ValueError("Irradiance file missing")
    if not os.path.isfile(os.path.join(data_folder, panel_temperature_file)):
        raise ValueError("Panel temperature file missing")
    if not os.path.isfile(os.path.join(data_folder, wind_file)):
        raise ValueError("Wind speed file missing")
    if not os.path.isfile(os.path.join(data_folder, consumption_file)):
        raise ValueError("Consumption file missing")
    if not os.path.isfile(os.path.join(data_folder, energy_cost_file)):
        raise ValueError("Energy cost file missing")
    consumption = load_consumption(folder=data_folder,
                                   file=consumption_file).loc[starting_day:].values[:hours]
    wind_speed = load_wind(folder=data_folder,
                           file=wind_file).loc[starting_day:].values[:hours]
    irradiance = load_irradiance(folder=data_folder,
                                 file=irradiance_file).loc[starting_day:].values[:hours]
    temperature = load_temperature(folder=data_folder,
                                   file=panel_temperature_file).loc[starting_day:].values[:hours]
    energy_cost = load_energy_cost(folder=data_folder,
                                   file=energy_cost_file).loc[starting_day:].values[:hours]

    return {'consumption': consumption,
            'wind_speed': wind_speed,
            'irradiance': irradiance,
            'temperature': temperature,
            'energy_cost': energy_cost
            }


def load_ev_data(starting_day,
                 hours: int,
                 data_folder='data',
                 transportation_percentages_file='transportation_percentages.csv',
                 number_of_vehicles_file='number_of_vehicles.csv'):
    """Load EV data and filter by starting day and number of hours. Timestep time is expected to be hours multiples"""

    if not os.path.isfile(os.path.join(data_folder, transportation_percentages_file)):
        raise ValueError("Transportation percentages file missing")
    if not os.path.isfile(os.path.join(data_folder, number_of_vehicles_file)):
        raise ValueError("Number of vehicles file missing")
    transportation_percentages = load_transportation_demand(folder=data_folder,
                                                            file=transportation_percentages_file)
    driving_percentage = transportation_percentages['driving_percentage'].loc[starting_day:].values[:hours]
    inhabitants_charging_percentage = transportation_percentages['inhabitants_charging_percentage'].loc[
                                      starting_day:].values[:hours]
    inhabitants_parked_percentage = 1 - (driving_percentage + inhabitants_charging_percentage)
    urban_services_charging_percentage = transportation_percentages['urban_services_charging_percentage'].loc[
                                         starting_day:].values[:hours]
    urban_services_parked_percentage = 1 - (driving_percentage + urban_services_charging_percentage)
    tourists_charging_percentage = transportation_percentages['tourists_charging_percentage'].loc[starting_day:].values[
                                   :hours]
    tourists_parked_percentage = 1 - (driving_percentage + tourists_charging_percentage)

    number_of_vehicles = load_number_of_vehicles(folder=data_folder, file=number_of_vehicles_file)
    inhabitants_vehicles = number_of_vehicles[0].loc[starting_day:].values[:hours]
    tourists_vehicles = number_of_vehicles[1].loc[starting_day:].values[:hours]
    urban_services_vehicles = number_of_vehicles[2].loc[starting_day:].values[:hours]

    return {'driving_percentage': driving_percentage,
            'inhabitants_charging_percentage': inhabitants_charging_percentage,
            'inhabitants_parked_percentage': inhabitants_parked_percentage,
            'urban_services_charging_percentage': urban_services_charging_percentage,
            'urban_services_parked_percentage': urban_services_parked_percentage,
            'tourists_charging_percentage': tourists_charging_percentage,
            'tourists_parked_percentage': tourists_parked_percentage,
            'inhabitants_vehicles': inhabitants_vehicles,
            'tourists_vehicles': tourists_vehicles,
            'urban_services_vehicles': urban_services_vehicles
            }


def apply_oversizing(array, oversizing_percentage=0.0):
    if oversizing_percentage > 1.0:
        raise ValueError("oversizing_percentage must be a float between 0 and 1.")
    return array * (1.0 + oversizing_percentage)


def apply_dr_peak_reduction(array, peak_reduction_percentage=0.0):
    """
    Simulates the effect of Demande Response. To be revised:
    - is it ok to apply it to ALL local max?
    - is it ok to also effect minimums?
    """
    if peak_reduction_percentage > 1.0:
        raise ValueError("peak_reduction_percentage must be a float between 0 and 1.")
    percentages_array = np.ones(len(array))
    for i in range(1, len(array) - 1):
        if array[i] >= array[i - 1] and array[i] >= array[i + 1]:
            percentages_array[i] = 1 - peak_reduction_percentage
        if array[i] <= array[i - 1] and array[i] <= array[i + 1]:
            percentages_array[i] = 1 + peak_reduction_percentage
    return array * percentages_array


def cluster_hours_array(array, hours_per_timestep):
    indexes = list(range(0, len(array), hours_per_timestep))
    for idx in indexes[:-1]:
        array[idx] = np.sum(array[idx:idx + hours_per_timestep] / hours_per_timestep)
    array[indexes[-1]] = np.sum(array[indexes[-1]:len(array)]) / hours_per_timestep
    return array[indexes].tolist()


def disaggregate_hours(array, hours_per_timestep):
    array = np.repeat(array, hours_per_timestep) / hours_per_timestep
    return array.tolist()


def load_wind(folder='data', file='wind_50_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['wind']


def load_consumption(folder='data', file='consumption_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['cons']


def load_energy_cost(folder='data', file='energy_cost.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['cost']


def load_temperature(folder='data', file='panel_temperature_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['temperature']


def load_irradiance(folder='data', file='irradiance_hour.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['irradiance']


def load_transportation_demand(folder='data', file='transportation_demand.csv', avg_charging_power=11.0,
                               consumption_file='consumption_hour.csv', ):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    if 'inhabitants_charging_percentage' in df.columns:
        return df
    else:
        charging_profiles = get_charging_profiles(avg_charging_power=avg_charging_power)
        # inhabitants_charging_percentage = pd.Series(charging_profiles[0], index=df.index)
        # urban_services_charging_percentage = pd.Series(charging_profiles[1], index=df.index)
        # tourists_charging_percentage = pd.Series(charging_profiles[2], index=df.index)
        # df['inhabitants_charging_percentage'] = inhabitants_charging_percentage.values
        # df['urban_services_charging_percentage'] = urban_services_charging_percentage.values
        # df['tourists_charging_percentage'] = tourists_charging_percentage.values
        df.insert(1, 'inhabitants_charging_percentage', np.array(charging_profiles[0][0]))
        df.insert(2, 'urban_services_charging_percentage', np.array(charging_profiles[1][0]))
        df.insert(3, 'tourists_charging_percentage', np.array(charging_profiles[2][0]))
    return df


def load_number_of_vehicles(folder='data', file='number_of_vehicles.csv'):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';', index_col='date', parse_dates=True)
    return df['inhabitants_vehicles'], df['tourists_vehicles'], df['urban_services_vehicles']


def get_charging_profiles(avg_charging_power=22.0):
    """
    Generate charging profiles from bibliography.
    This function has hardcoded values, and should be used only if the user cannot provide charging profiles
    """
    public_stations_inhabitants_percentage = [6.3, 5.3, 4.6, 2.0, 0.8, 0.0, 0.1, 0.5, 0.6, 1.0, 1.6, 3.0, 4.1, 4.1, 3.4,
                                              3.8, 4.3, 5.8, 7.1, 8.6, 8.5, 9.1, 9.0, 8.2]
    public_stations_inhabitants_weekday_percentage = 0.1 * pd.DataFrame(public_stations_inhabitants_percentage)
    public_stations_inhabitants_weekend_percentage = [max(0, public_stations_inhabitants_percentage[i] - 0.2) for i in
                                                      range(24)]
    public_stations_inhabitants_weekend_percentage = 0.1 * pd.DataFrame(public_stations_inhabitants_weekend_percentage)

    inhabitants_workweek = pd.concat([public_stations_inhabitants_weekday_percentage] * 5)
    inhabitants_weekend = pd.concat([public_stations_inhabitants_weekend_percentage] * 2)
    inhabitants_week = pd.concat([inhabitants_workweek, inhabitants_weekend])
    inhabitants_year = pd.concat([inhabitants_week] * 53)[:8760]

    public_stations_urban_services_percentage = [1.5, 2.0, 1.7, 1.1, 0.9, 0.6, 0.6, 0.9, 2.2, 4.3, 6.0, 6.3, 6.4, 6.6,
                                                 6.9, 7.4, 8.5, 7.8, 7.2, 6.2, 5.0, 4.0, 3.4, 2.3]
    public_stations_urban_services_weekday_percentage = 0.1 * pd.DataFrame(public_stations_urban_services_percentage)
    public_stations_urban_services_weekend_percentage = [max(0, public_stations_urban_services_percentage[i] - 0.2) for
                                                         i in range(24)]
    public_stations_urban_services_weekend_percentage = 0.1 * pd.DataFrame(
        public_stations_urban_services_weekend_percentage)

    urban_services_workweek = pd.concat([public_stations_urban_services_weekday_percentage] * 5)
    urban_services_weekend = pd.concat([public_stations_urban_services_weekend_percentage] * 2)
    urban_services_week = pd.concat([urban_services_workweek, urban_services_weekend])
    urban_services_year = pd.concat([urban_services_week] * 53)[:8760]

    tourists_cars_weekday = {'jan': 325, 'feb': 400, 'mar': 415, 'apr': 850, 'may': 915, 'jun': 900, 'jul': 1375,
                             'aug': 1700, 'sep': 1250, 'oct': 250, 'nov': 200, 'dec': 250}
    tourists_cars_weekend = {'jan': 325, 'feb': 400, 'mar': 415, 'apr': 900, 'may': 1000, 'jun': 1000, 'jul': 1550,
                             'aug': 1900, 'sep': 1350, 'oct': 250, 'nov': 200, 'dec': 250}

    tourist_august_weekday_kw = [200, 125, 70, 40, 10, 5, 0, 5, 10, 35, 50, 85, 100, 110, 110, 105, 100, 95, 105, 170,
                                 255, 310, 315, 270]
    tourist_august_weekday_kw = np.array(tourist_august_weekday_kw) * 100
    tourist_august_weekday_kw_percentage = tourist_august_weekday_kw / (
            avg_charging_power * tourists_cars_weekday['aug'])

    tourist_august_weekend_kw = [350, 210, 120, 50, 25, 10, 5, 10, 25, 50, 100, 150, 185, 200, 205, 190, 175, 160, 195,
                                 300, 440, 520, 530, 450]
    tourist_august_weekend_kw = np.array(tourist_august_weekend_kw) * 100
    tourist_august_weekend_kw_percentage = tourist_august_weekend_kw / (
            avg_charging_power * tourists_cars_weekend['aug'])
    tourist_august_kw_percentage = pd.DataFrame(
        tourist_august_weekend_kw_percentage + tourist_august_weekday_kw_percentage) / 2.0
    tourist_year = pd.concat([tourist_august_kw_percentage] * 565)[:8760]
    return inhabitants_year, urban_services_year, tourist_year
