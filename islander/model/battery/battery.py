def get_exchanged_energy(energy_to_and_from_the_grid, storage_level):
    """
    Obtain the exchanged energy 'B_k' given the energy from/to the grid 'B'_k' and the stored energy 'E_k_max'

    Parameters
    ---------
    energy_to_and_from_the_grid : float
        the energy given or requested by the grid to the H2 storage system 'B'_k[t]' (kWh)

    storage_level : float
        'E_k_max[t]' energy stored in the vessel (kWh)
    """
    if energy_to_and_from_the_grid >= 0:
        return energy_to_and_from_the_grid
    if - energy_to_and_from_the_grid < storage_level:
        return energy_to_and_from_the_grid
    return - storage_level


def get_energy_flow(exchanged_energy, charging_efficiency=0.7, discharging_efficiency=0.9):
    """
    Obtain the actual energy flow 'E_k[t]', given the energy going in and out of the battery

    Parameters
    ---------
        exchanged_energy : float
            'B_H2[t]', energy going in or out of the battery, (kWh)


        charging_efficiency : float, default=0.7
            'e_E', charging efficiency

        discharging_efficiency : float, default=0.9
            'e_FC', discharging efficiency
    """
    if exchanged_energy >= 0.0:
        return exchanged_energy * charging_efficiency
    return exchanged_energy * (1.0 / discharging_efficiency)


def get_storage_level(current_energy_flow, previous_storage_level, selfconsumption_factor=0.99):
    """
    Obtain current storage level 'E_k_max[t]' (kWh)

    Parameters
    ---------
    current_energy_flow : float
        'E_k[t]' delta of stored energy at current timestep (kWh)

    previous_storage_level : float
        'E_k_max[t-1]' stored energy at previous timestep (kWh)

    selfconsumption_factor : float
        factor which models the self-consumption of the battery due to degradation
    """
    if current_energy_flow < 0:
        selfconsumption_factor = 1.0
    return max(0.0, selfconsumption_factor * previous_storage_level + current_energy_flow)


def get_storage_timeseries(energy_to_and_from_the_grid_timeseries, initial_stored_energy,
                           charging_efficiency=0.7, discharging_efficiency=0.9, selfconsumption_factor=0.99):
    """
    Obtain the timeseries of the energy flow 'E_k[0]' ... 'E_k[N]'
    and of the level of storage 'E_k_max[0]' ... 'E_k_max[N]'
    given the timeseries of the energy flows 'B_k'

    Parameters
    ---------
    energy_to_and_from_the_grid_timeseries : [float]
        the series of energy given or requested by the grid to the H2 storage system 'B'_k[1]' ... 'B'_k[N]' (kWh)

    initial_stored_energy : float
        energy stored at timestep 't'=0 (kWh)

    charging_efficiency : float, default=0.7
        'e_(k,CH))', efficiency of the electrolizer

    discharging_efficiency : float, default=0.9
        'e_(k,DIS)', efficiency of the fuel cell

    selfconsumption_factor : float
        factor which models the self-consumption of the battery due to degradation
    """
    timesteps = len(energy_to_and_from_the_grid_timeseries)
    exchanged_energy = []
    energy_flow = []
    storage_level = [initial_stored_energy]
    charging_counter = 0
    for i in range(timesteps):
        current_exchanged_energy = get_exchanged_energy(
            energy_to_and_from_the_grid=energy_to_and_from_the_grid_timeseries[i],
            storage_level=storage_level[i])
        if current_exchanged_energy >= 0.0:
            charging_counter += 1
        else:
            charging_counter = 0
        if charging_counter >= 24:
            selfconsumption_factor = selfconsumption_factor * 0.99
        exchanged_energy.append(current_exchanged_energy)
        current_energy_flow = get_energy_flow(exchanged_energy=current_exchanged_energy,
                                              charging_efficiency=charging_efficiency,
                                              discharging_efficiency=discharging_efficiency)
        energy_flow.append(current_energy_flow)
        storage_level.append(get_storage_level(previous_storage_level=storage_level[i],
                                               current_energy_flow=current_energy_flow,
                                               selfconsumption_factor=selfconsumption_factor))
    timeseries_dict = {'exchanged_energy_timeseries': exchanged_energy,
                       'energy_flow_timeseries': energy_flow,
                       'storage_level_timeseries': storage_level}
    return timeseries_dict
