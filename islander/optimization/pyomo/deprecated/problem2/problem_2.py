import pandas as pd
from islander.optimization.pyomo.deprecated.island_sizing import get_abstract_model


def get_model_2(starting_day=pd.to_datetime('2018-01-01'),
                timesteps_number: int = 8760,
                hours_per_timestep=1,
                plot_input=True,
                wind_parameters=dict(minimum_wind=5.0,
                                     optimal_wind=18.91,
                                     maximum_wind=34.0),
                solar_parameters=dict(I_sc_std=10,  # Per 1000 W/m2 irradiance
                                      V_oc_std=100,  # Per 25ºC
                                      T_onc=20,  # Nominal Temperature
                                      FF=0.8,  # Form Factor
                                      A=1.0),
                battery_parameters=dict(lithium_charging_efficiency=0.7,
                                        lithium_discharging_efficiency=1.0 / 0.9,
                                        hydrogen_charging_efficiency=0.47,
                                        hydrogen_discharging_efficiency=1.0 / 0.65,
                                        initial_stored_energy=0.0,
                                        initial_stored_hydrogen=0.0,
                                        lithium_self_consumption_coeff=0.99,
                                        pci_h2=33.33),
                interconnection_parameters=dict(cable_size=10000),
                cost_parameters=dict(wind_cost=0.02,
                                     solar_cost=0.01,
                                     battery_cost=0.002,
                                     electrolizer_cost=0.019,
                                     fuel_cell_cost=0.025,
                                     hydrogen_tank_cost=0.0003),
                data_folder='data',
                consumption_file='consumption_hour.csv',
                wind_file='wind_50_hour.csv',
                temperature_irradiance_file='temperature_irradiance_hour.csv'):
    model = get_abstract_model(starting_day=starting_day,
                               timesteps_number=timesteps_number,
                               hours_per_timestep=hours_per_timestep,
                               plot_input=plot_input,
                               wind_parameters=wind_parameters,
                               solar_parameters=solar_parameters,
                               battery_parameters=battery_parameters,
                               cost_parameters=cost_parameters,
                               data_folder=data_folder,
                               consumption_file=consumption_file,
                               wind_file=wind_file,
                               temperature_irradiance_file=temperature_irradiance_file
                               )

    model.cable_size = interconnection_parameters['cable_size']

    return model
