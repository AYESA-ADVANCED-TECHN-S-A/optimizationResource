import numpy as np


def energy_flow(exchanged_energy, charging_efficiency=0.7, discharging_efficiency=0.9):
    """
    Obtain the actual energy flow 'E_k[t], given the energy going in or out of a battery and the efficiency of the battery

    Parameters
    ---------
        exchanged_energy : 'B_k[t]', energy going in or out of the battery, (kWh)

        charging_efficiency : 'e_(k,CH)', efficiency of the battery while charging

        discharging_efficiency : 'e_(k,DIS)', efficiency of the battery while discharging
    """
    # return min(exchanged_energy * charging_efficiency,
    #            exchanged_energy * (1 / discharging_efficiency))
    if exchanged_energy > 0:
        return exchanged_energy * charging_efficiency
    return exchanged_energy * (1 / discharging_efficiency)


# def delta_storage(previous_energy_flow, current_energy_flow):
#     """
#     Obtain the delta of stored energy 'E_k[t]' from  timestep [t-1] to timestep [t]
#
#     Parameters
#     ---------
#         previous_energy_flow : 'B_k[t-1]' * 'e_k[t-1]'  energy flow at timestep [t-1] (kWh)
#
#         current_energy_flow : 'B_k[t]' * 'e_k[t]'  energy flow at timestep [t] (kWh)
#     """
#     return current_energy_flow + previous_energy_flow


def calculate_storage(previous_storage_level,
                      exchanged_energy,
                      maximum_storage,
                      charging_efficiency=0.7,
                      discharging_efficiency=0.9,
                      degradation=0):
    """
    Obtain current storage level 'E_k_max[t]' (kWh),
    energy flow in the battery 'E [t]' (kWh),
    and energy flow in the electric grid B [t] (kWh).

    Parameters
    ---------
    previous_storage_level : 'E_k_max[t-1]' stored energy at previous timestep (kWh)

    maximum_storage : maximum energy that can be stored (kWh)

    exchanged_energy : 'E_k[t]' delta of stored energy at current timestep (kWh)

    charging_efficiency : 'e_(k,CH)', efficiency of the battery while charging

    discharging_efficiency : 'e_(k,DIS)', efficiency of the battery while discharging

    degradation: degradation parameter, depending on the timesteps.
        It is a counter, and each time the counter goes up, the degradation
        is worse.
    """
    if exchanged_energy > 0:  # generation - consumption > 0, charging
        # prop = 1.0 if degradation == 0 else (1.0 - degradation / 100)  # Nonlinear degradation
        prop = 0.99  # For Matteo
        E_max_t = min(prop * previous_storage_level + exchanged_energy * charging_efficiency,
                      maximum_storage)
        E_t = - (E_max_t - prop * previous_storage_level)  # < 0
        B_t = E_t / charging_efficiency  # < 0, storing energy
    else:  # generation - consumption < 0, discharging
        E_max_t = max(0.0,
                      previous_storage_level + exchanged_energy * (1 / discharging_efficiency))
        E_t = - (E_max_t - previous_storage_level)  # > 0
        B_t = E_t * discharging_efficiency  # > 0, generating energy
    N_t = exchanged_energy + B_t  # generation + B_t - consumption
    return {'B_t': B_t,
            'E_t': E_t,
            'E_max_t': E_max_t,
            'N_t': N_t}


def calculate_storage_timeseries(exchanged_energy, initial_stored_energy, maximum_storage,
                                 charging_efficiency=0.7, discharging_efficiency=0.9):
    """
    Obtain the timeseries of the stored energy 'E_k_max[0]' ... 'E_k_max[N]',
    given the timeseries of the energy flows 'B_k'

    Parameters
    ---------
    exchanged_energy : energy flows in the grid 'B_k[1]' ... 'b_k[N]' (kWh). Ideally, 0.

    initial_stored_energy : energy 'k' stored at timestep 't'=0 (kWh)

    maximum_storage : maximum energy 'k' that can be stored (kWh)

    charging_efficiency : 'e_(k,CH)', efficiency of the battery while charging

    discharging_efficiency : 'e_(k,DIS)', efficiency of the battery while discharging
    """
    length = len(exchanged_energy)
    B = np.empty(length)
    E = np.empty(length)
    N = np.empty(length)
    E_max = np.empty(length)
    previous_storage_level = initial_stored_energy
    for t, l in enumerate(exchanged_energy):
        battery_dict = calculate_storage(previous_storage_level=previous_storage_level,
                                         exchanged_energy=l,
                                         maximum_storage=maximum_storage,
                                         charging_efficiency=charging_efficiency,
                                         discharging_efficiency=discharging_efficiency)
        previous_storage_level = battery_dict['E_max_t']
        B[t] = battery_dict['B_t']
        E[t] = battery_dict['E_t']
        N[t] = battery_dict['N_t']
        E_max[t] = battery_dict['E_max_t']
    return {'B': B,
            'E': E,
            'E_max': E_max}


def max_storage(exchanged_energy_timeseries, initial_stored_energy, timestep,
                charging_efficiency=0.7, discharging_efficiency=0.9):
    """
    Obtain a specific storage level 'E_k_max' at timestep [t]

    Parameters
    ---------
    exchanged_energy_timeseries : timeseries of the energy flows 'B_k[1]' ... 'b_k[N]' (kWh)

    initial_stored_energy : energy 'k' stored at timestep t=0 (kWh)

    timestep : the time

    charging_efficiency : 'e_(k,CH)', efficiency of the battery while charging

    discharging_efficiency : 'e_(k,DIS)', efficiency of the battery while discharging

    """
    return max_storage_timeseries(exchanged_energy_timeseries=exchanged_energy_timeseries,
                                  initial_stored_energy=initial_stored_energy,
                                  charging_efficiency=charging_efficiency,
                                  discharging_efficiency=discharging_efficiency)[timestep]
