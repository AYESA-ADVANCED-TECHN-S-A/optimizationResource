def get_exchanged_energy(energy_to_and_from_the_grid, storage_level):
    """
    Obtain the exchanged energy 'B_H2' given the energy from/to the grid 'B'_H2' and the stored energy 'E_H2_max'

    Parameters
    ---------
    energy_to_and_from_the_grid : float
        the energy given or requested by the grid to the H2 storage system 'B'_H2[t]' (kWh)

    storage_level : float
        'E_H2_max[t]' energy stored in the vessel (kWh)
    """
    if energy_to_and_from_the_grid >= 0:
        return energy_to_and_from_the_grid
    if - energy_to_and_from_the_grid < storage_level:
        return energy_to_and_from_the_grid
    return - storage_level


def get_energy_flow(exchanged_energy, charging_efficiency=0.47, discharging_efficiency=0.65):
    """
    Obtain the actual energy flow 'E_H2[t]', given the energy going in the electroliser or out of the fuel cell

    Parameters
    ---------
        exchanged_energy : float
            'B_H2[t]', energy going in or out of the battery, (kWh)


        charging_efficiency : float, default=0.47
            'e_E', efficiency of the electrolizer

        discharging_efficiency : float, default=0.65
            'e_FC', efficiency of the fuel cell
    """
    if exchanged_energy >= 0.0:
        return exchanged_energy * charging_efficiency
    return exchanged_energy * (1.0 / discharging_efficiency)


def get_storage_level(current_energy_flow, previous_storage_level):
    """
    Obtain current storage level 'E_H2_max[t]' (kWh)

    Parameters
    ---------
    current_energy_flow : float
        'E_H2[t]' delta of stored energy at current timestep (kWh)

    previous_storage_level : float
        'E_H2_max[t-1]' stored energy at previous timestep (kWh)
    """
    return max(0.0, previous_storage_level + current_energy_flow)


def get_storage_timeseries(energy_to_and_from_the_grid_timeseries, initial_stored_energy,
                           charging_efficiency=0.47, discharging_efficiency=0.65):
    """
    Obtain the timeseries of the energy flow 'E_H2[0]' ... 'E_H2[N]'
    and of the level of storage 'E_H2_max[0]' ... 'E_H2_max[N]'
    given the timeseries of the energy flows 'B_H2'

    Parameters
    ---------
    energy_to_and_from_the_grid_timeseries : [float]
        the series of energy given or requested by the grid to the H2 storage system 'B'_H2[1]' ... 'B'_H2[N]' (kWh)

    initial_stored_energy : float
        energy stored at timestep 't'=0 (kWh)

    charging_efficiency : float, default=0.47
            'e_E', efficiency of the electrolizer

    discharging_efficiency : float, default=0.65
            'e_FC', efficiency of the fuel cell
    """
    timesteps = len(energy_to_and_from_the_grid_timeseries)
    exchanged_energy = []
    energy_flow = []
    storage_level = [initial_stored_energy]
    for i in range(timesteps):
        current_exchanged_energy = get_exchanged_energy(
            energy_to_and_from_the_grid=energy_to_and_from_the_grid_timeseries[i],
            storage_level=storage_level[i])
        exchanged_energy.append(current_exchanged_energy)
        current_energy_flow = get_energy_flow(exchanged_energy=current_exchanged_energy,
                                              charging_efficiency=charging_efficiency,
                                              discharging_efficiency=discharging_efficiency)
        energy_flow.append(current_energy_flow)
        storage_level.append(get_storage_level(previous_storage_level=storage_level[i],
                                               current_energy_flow=current_energy_flow))
    timeseries_dict = {'exchanged_energy_timeseries': exchanged_energy,
                       'energy_flow_timeseries': energy_flow,
                       'storage_level_timeseries': storage_level}
    return timeseries_dict


def get_electrolizer_mass_flow(energy_flow, pci_h2=33.33):
    """
    Obtain 'm_E' the mass of H2 flowing through the electrolizer (kg/h)
    given the energy flow

    Parameters
    ---------
    energy_flow : float
        energy 'E_H2[t]' going through the electrolizer or coming out of the fuel cell (kWh)

    pci_h2 : float, default=33.33
        'PCI_H2' usable energy in 1kg of H2 (kWh/kg)
    """
    if energy_flow <= 0.0:
        return 0.0
    return energy_flow / pci_h2


def get_fuel_cell_mass_flow(energy_flow, pci_h2=33.33):
    """
    Obtain 'm_FC', the mass of H2 flowing through the fuel cell(kg/h)
    given the energy flow

    Parameters
    ---------
    energy_flow : float
        energy 'B_H2[t]' going in the electrolizer or coming out of the fuel cell (kWh)

    pci_h2 : float, default=33.33
        'PCI_H2' usable energy in 1kg of H2 (kWh/kg)
    """

    if energy_flow >= 0.0:
        return 0.0
    return - energy_flow / pci_h2


def get_max_electrolizer_mass_flow(max_conversion_capacity, charging_efficiency=0.47, pci_h2=33.33):
    """
    Obtain 'm_E_max' the maximum H2 mass flow through the electrolizer (kg/h)

    Parameters
    ---------
    max_conversion_capacity : float
        'B_E_max' maximum conversion capacity of the electrolizer (kWh)

    charging_efficiency : float, default=0.47
        'e_E', efficiency of the electrolizer

    pci_h2 : float, default=33.33
        'PCI_H2' usable energy in 1kg of H2 (kWh/kg)
    """
    return max_conversion_capacity * charging_efficiency / pci_h2


def get_max_fuel_cell_mass_flow(max_conversion_capacity, discharging_efficiency=0.65, pci_h2=33.33):
    """
    Obtain 'm_FC_max', the maximum H2 mass flow through the fuel cell (kg/h)


    Parameters
    ---------
    max_conversion_capacity : float
        'B_E_max' maximum conversion capacity of the fuel cell (kWh)

    discharging_efficiency : float, default=0.65
        'e_FC', efficiency of the fuel cell

    pci_h2 : float, default=33.33
        'PCI_H2' usable energy in 1kg of H2 (kWh/kg)
    """
    return (max_conversion_capacity / discharging_efficiency) / pci_h2
