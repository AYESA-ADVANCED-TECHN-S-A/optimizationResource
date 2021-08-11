from islander.model.pv import get_power_pv, get_intesity_short_circuit, \
    get_cell_temperature, get_voltage_open_circuit, get_A
from islander.plot.pv import save_plot_irradiance, save_plot_generated_pv_power
import numpy as np
import pandas as pd
import os


def generate_irradiance(high=100, steps=12):
    """
    This function generates random irradiance.
    """
    irradiance = np.clip(high * np.sin(np.arange(24) * np.pi / 23) + \
                         np.random.uniform(low=0, high=10, size=(steps,)), 0, 100)
    return irradiance


def generate_temperature(high=25, steps=12):
    """
    This function generates random temperature.
    """
    temperature = np.clip(high * np.sin(np.arange(steps) * np.pi / (steps - 1)) + \
                          np.random.uniform(low=0, high=2, size=(steps,)), 0, 100)
    return temperature


def load_irradiance(folder, file):
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';')
    return df['Irradiance'].values


if __name__ == '__main__':
    form_factor = 0.8  # peak_v * peak_i / (I_sc * V_oc)
    I_sc_std = 10  # Per 1000 W/m2 irradiance
    V_oc_std = 100  # Per 25ºC
    T_onc = 20  # Nominal Temperature
    A_N = 1.5  # m2 per panel
    N = 100  # Number of panels
    # Random vectors
    irradiance = load_irradiance(folder='data',
                                 file='irradiance_per_month_2019.csv')
    T_amb = generate_temperature()
    # Calculate vectors
    A = get_A(N=N, A_N=A_N)
    I_sc_g = np.array([get_intesity_short_circuit(G=G,
                                                  I_sc_std=I_sc_std)
                       for G in irradiance])
    T_c = np.array([get_cell_temperature(T_amb=T,
                                         G=G,
                                         T_onc=T_onc)
                    for T, G in zip(T_amb, irradiance)])
    V_oc = np.array([get_voltage_open_circuit(T_onc=T_onc,
                                              V_oc_std=V_oc_std,
                                              T_c=T_cell)
                     for T_cell in T_c])

    P_pv = 10**-3 * N * np.array([get_power_pv(short_circuit_current=i,
                                               open_circuit_voltage=v,
                                               form_factor=form_factor)
                                  for i, v in zip(I_sc_g, V_oc)])

    save_plot_irradiance(irradiance=irradiance)
    save_plot_generated_pv_power(generated_power=P_pv)
