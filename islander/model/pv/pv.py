def get_pl(panel_area, solar_irradiance):
    """
    Obtain inlet solar power, in Watts

    Parameters
    -----------
        panel_area : installed area of solar panels, m2.

        solar_irradiance: solar irradiance per area, W / m2

    """
    return panel_area * solar_irradiance


def get_power_pv(short_circuit_current, open_circuit_voltage, form_factor):
    """
    Obtain solar power by PV, in Watts.

    Parameters
    ------------
        short_circuit_current : Short-circuit current, A

        open_circuit_voltage : Open-circuit voltage, V

        form_factor :  form factor.
    """
    return short_circuit_current * open_circuit_voltage * form_factor


def get_power_pv_kw(short_circuit_current, open_circuit_voltage, form_factor):
    """
    Obtain solar power by PV, in KiloWatts.

    Parameters
    ------------
        short_circuit_current : Short-circuit current, A

        open_circuit_voltage : Open-circuit voltage, V

        form_factor :  form factor.
    """
    return 10**-3 * short_circuit_current * open_circuit_voltage * form_factor


def pv_efficiency(maximum_power, inlet_power):
    """
    Efficiency of the photovoltaic panel.

    Parameters
    ------------
        maximum_power : Pm, maximum power of the photovoltaic panel,
            also called Peak Power

        inlet_power: Pl, inlet solar power.
    """
    return maximum_power / inlet_power


def get_form_factor(peak_v, peak_i, short_circuit_current, open_circuit_voltage):
    """
    The form factor is an adimensional number that relates the peak power
    with the product of the open circuit voltage and the short-circuit current.

    Note: Use in case you have peak_v and peak_i. Otherwise, it is a fixed value.


    Parameters
    -----------
        peak_v : peak voltage, V

        peak_i : peak intensity, A

        short_circuit_current : Short-circuit current, A

        open_circuit_voltage : Open-circuit voltage, V
    """
    return (peak_v * peak_i) / (open_circuit_voltage * short_circuit_current)


def get_intesity_short_circuit(G, I_sc_std):
    """
    The short-circuit intensity varies linearly with solar irradiance.

    Parameters
    -----------
        G : solar irradiance, W / m2

        I_sc_std : short circuit current when solar irradiance is 1000, A * W / m2
    """
    return G * I_sc_std / 1000


def get_cell_temperature(T_amb, G, T_onc):
    """
    Temperature in the cell of the photovoltaic panel.

    Parameters
    -------------
        T_amb : ambient temperature, ºC

        G : solar irradiance, W / m2

        T_onc : nominal cell temperature, º C
    """
    return T_amb + G * (T_onc - 20) / 800


def get_voltage_open_circuit(T_onc, V_oc_std, T_c):
    """
    Get the voltage in the open circuit.

    Parameters
    ------------
        T_onc : the temperature coefficient of the open-circuit voltage [V/ºC]
            nominal cell temperature, ºC
        V_oc_std : the voltage at the maximum power point under standard
            test conditions [V]
        T_c : cell temperature, ºC
    """
    return V_oc_std - T_c * T_onc / V_oc_std


def get_A(N, A_N):
    """
    Get the installed panel area

    Parameters
    -----------
        N: Number of panels

        A_N: Area of individual panel
    """
    return N * A_N


def get_N(N_p, N_s):
    """
    Number of panels.

    Parameters
    -----------
        N_p: Number of panels in parallel.
        N_s: Number of panels in series.
    """
    return N_p * N_s


def get_N_p_max(I_max, I_sc_panel):
    """
    The PV installation connects the grid through a
    regulator DV/DV and an inverter as typical installations.
    These devices limit maximum voltage and maximum value of electrical current.

    Parameters
    -----------
        I_max: maximum intensity
        I_sc_panel: intensity per panel.
    """
    return I_max / I_sc_panel


def get_N_s_max(V_max, V_oc_panel):
    """
    The PV installation connects the grid through a
    regulator DV/DV and an inverter as typical installations.
    These devices limit maximum voltage and maximum value of electrical current.

    Parameters
    -----------
        V_max: maximum voltage
        V_oc_panel: voltage per panel.
    """
    return V_max / V_oc_panel
