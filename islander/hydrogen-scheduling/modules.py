import pandas as pd
import pyomo.environ
from pyomo.environ import *
import pyomo.environ as pyo
from load_json import *
from constraints import *
import datetime
import matplotlib.pyplot as plt


def add_hydrogen(model, opts, data_dict):
    starting_day = pd.to_datetime(data_dict["starting_forecast_date"])
    timesteps_number = opts["timesteps_number"]
    hours_per_timestep = opts["hours_per_timestep"]
    data_folder = opts["data_folder"]
    hydrogen_parameters = opts["hydrogen_parameters"],
    initial_charge = opts["initial_charge"]
    minimum_end_charge = opts["minimum_end_charge"]


    model.starting_day = starting_day
    model.timesteps_number = timesteps_number
    model.timesteps_range = RangeSet(0, model.timesteps_number - 1)  # Behaviour similar to range
    model.hours_per_timestep = hours_per_timestep
    model.hydrogen_discharging_efficiency = hydrogen_parameters[0]['hydrogen_discharging_efficiency']
    model.stored_hydrogen = hydrogen_parameters[0]['stored_hydrogen']
    model.pci_h2 = hydrogen_parameters[0]['pci_h2']
    model.maxP_fuel_cell = hydrogen_parameters[0]['max_power_fuel_cell']
    model.waiting_time_step_change = hydrogen_parameters[0]["waiting_time_step_change"]

    # Work with the data_dict
    model.genera_energy_cost = cluster_hours_array_mean(data_dict['energy_cost'][:hours_per_timestep*timesteps_number], hours_per_timestep)
    model.consumption = cluster_hours_array(data_dict['consumption'][:hours_per_timestep*timesteps_number], hours_per_timestep)
    model.generation = cluster_hours_array(data_dict['renewable_energy'][:hours_per_timestep*timesteps_number], hours_per_timestep)

    # Read different electrolyzers
    electrolizadores = []
    for l in opts["electrolyzers"]:
        electrolizadores.append(l)

    # Read price and generation file in each electrolyzer
    """We don´t use forecast for this data because we haven´t got any forecast to this and at the beginning are all 0"""
    for e in range(len(electrolizadores)):
        electrolizadores[e]["Energy_cost_data"] = data_dict["energy_cost_electrolyzers"][e]
        electrolizadores[e]["Generation_data"] = data_dict["renewable_energy_electrolyzer"][e]

    cost_energy_electrolyzer = [cluster_hours_array_mean(electrolizadores[i]["Energy_cost_data"], hours_per_timestep)
                                for i in range(len(electrolizadores))]
    generation_electrolyzer = [cluster_hours_array(electrolizadores[i]["Generation_data"], hours_per_timestep) for i in
                               range(len(electrolizadores))]
    model.hydrogen_charging_efficiency = [electrolizadores[i]["hydrogen_charging_efficiency"]
                                          for i in range(len(electrolizadores))]
    model.maxP_electrolizer = [electrolizadores[i]["max_power_electrolyzer"] for i in range(len(electrolizadores))]
    model.cost_energy_electrolyzer = cost_energy_electrolyzer
    model.generation_electrolyzer = generation_electrolyzer
    model.electrolyzer_num_range = RangeSet(0, len(electrolizadores) - 1)

    # If the user add more initial charge that the max storage, the max storage will be set as a charge
    if initial_charge > model.stored_hydrogen:
        model.initial_charge = model.sotored_hydrogen
    else:
        model.initial_charge = initial_charge

    # If the user add more end charge than the max storage, we set the max storage
    if minimum_end_charge > model.stored_hydrogen:
        model.minimum_end_charge = model.sotored_hydrogen
    else:
        model.minimum_end_charge = minimum_end_charge

    # Parameters to define different periods charge/discharge

    charge_period = []
    discharge_period = []
    ##########################################################################Todo: Controlar orden de fechas introducidas
    if opts["charge/discharge_period"]:  # We set the days of each period
        starting_day_charging = pd.to_datetime(opts["starting_day_charging"])
        ending_day_charging = pd.to_datetime(opts["ending_day_charging"])
        starting_day_discharging = pd.to_datetime(opts["starting_day_discharging"])
        ending_day_discharging = pd.to_datetime(opts["ending_day_discharging"])

        # Get the timestep in each period
        timesteps_previous_charging = (starting_day_charging - starting_day).value / (
                (60 * 60 * 1000000000) * hours_per_timestep)
        timesteps_charging = (ending_day_charging - starting_day_charging).value / (
                (60 * 60 * 1000000000) * hours_per_timestep)
        timesteps_previous_discharging = (starting_day_discharging - starting_day).value / (
                (60 * 60 * 1000000000) * hours_per_timestep)
        timesteps_discharging = (ending_day_discharging - starting_day_discharging).value / (
                (60 * 60 * 1000000000) * hours_per_timestep)

    else:  # If there aren´t period, the 2 period are available en all the timesteps
        timesteps_previous_charging = 0  # Number of timesteps before start the charge period
        timesteps_charging = timesteps_number
        timesteps_previous_discharging = 0  # Number of timesteps before start the discharge period
        timesteps_discharging = timesteps_number

    # Set true or false each timestep reference to charge array or discharge array
    for i in range(timesteps_number):
        if i > timesteps_previous_charging and i <= timesteps_previous_charging + timesteps_charging:
            charge_period.append(True)
        else:
            charge_period.append(False)

    for i in range(timesteps_number):
        if i > timesteps_previous_discharging and i <= timesteps_previous_discharging + timesteps_discharging:
            discharge_period.append(True)
        else:
            discharge_period.append(False)

    model.period_charge = charge_period
    model.period_discharge = discharge_period

    # Variables
    # List of different electrolyzer
    lisVarChar = []
    for i in range(len(electrolizadores)):
        model.add_component("charvar" + str(i), Var(model.timesteps_range, within=pyo.NonNegativeReals))
        auxlist = [model.component("charvar" + str(i))[t] for t in model.timesteps_range]
        lisVarChar.append(auxlist)
    model.hydrogen_charging = lisVarChar

    # Variable of discharging

    model.temp_hydrogen_discharging = Var(model.timesteps_range, within=pyo.NonNegativeReals)
    model.hydrogen_discharging = [model.temp_hydrogen_discharging[t] for t in model.timesteps_range]

    # Variable showing how much more energy has been saved at the end
    #model.hydrogen_saved_end = Var(within=pyo.NonNegativeReals)

    # Binary variables to control break times
    if model.waiting_time_step_change > 0:
        # Binary variables to control rest times before charge and after discarge
        model.temp_hydrogen_discharging_break = Var(model.timesteps_range, within=pyo.Binary)
        model.hydrogen_discharging_break = [model.temp_hydrogen_discharging_break[t] for t in model.timesteps_range]
        #Binary variables to control rest times before discharge and after charge
        model.temp_hydrogen_charging_break = Var(model.timesteps_range, within=pyo.Binary)
        model.hydrogen_charging_break = [model.temp_hydrogen_charging_break[t] for t in model.timesteps_range]


    # Constraints

    model.positive_hydrogen_storage_constraint = pyo.Constraint(model.timesteps_range,
                                                                rule=positive_hydrogen_storage_rule)

    model.max_hydrogen_storage_constraint = pyo.Constraint(model.timesteps_range, rule=max_hydrogen_storage_rule)
    model.hydrogen_energy_flow_constraint = pyo.Constraint(model.timesteps_range, rule=hydrogen_energy_flow_rule)

    if opts["charge/discharge_period"]:  # In order to optimize the problems without different periods
        model.hydrogen_discharge_periods = pyo.Constraint(model.timesteps_range, rule=hydrogen_period_discharge_rule)
        model.hydrogen_charge_periods = pyo.Constraint(model.timesteps_range, model.electrolyzer_num_range,
                                                       rule=hydrogen_period_charge_rule)

    model.hydrogen_pmax_electrolyzer_constraint = pyo.Constraint(model.timesteps_range, model.electrolyzer_num_range,
                                                                 rule=hydrogen_Pmax_electrolyzer_rule)
    model.hydrogen_pmax_fuel_cell_constraint = pyo.Constraint(model.timesteps_range, rule=hydrogen_Pmax_fuel_cell_rule)

    """Constraints to control the charge and discharge using surplus energy and needed energy"""
    model.hydrogen_surplus_constraint = pyo.Constraint(model.timesteps_range, rule=surplus_energy_rule)
    model.hydrogen_needed_constraint = pyo.Constraint(model.timesteps_range, rule=needed_energy_rule)
   # model.hydrogen_available_energy_electrolyzer = pyo.Constraint(model.timesteps_range, model.electrolyzer_num_range,
   #                                                             rule=available_energy_electrolyzer_rule)

    """Constraints to set a min charge to be in the storage at the end"""
    if opts["use_end_charge"]:
        model.minimum_end_charge_constraint = pyo.Constraint(rule=minimum_end_charge_rule)

    """Constraints to apply the break time into charge and discharge """


    if model.waiting_time_step_change > 0:
        model.set_binary_Var_charge = pyo.Constraint(model.timesteps_range, rule=set_binary_Var_charge_rule)
        model.waiting_after_charge_constraint = pyo.Constraint(model.timesteps_range, rule=hydrogen_break_charge_rule)

        model.set_binary_Var_discharge = pyo.Constraint(model.timesteps_range, rule=set_binary_Var_discharge_rule)
        model.waiting_after_discharge_constraint = pyo.Constraint(model.timesteps_range, rule=hydrogen_break_discharge_rule)

    # Create some variables needed to the objective function

    ### Calculate the surplus and needed energy to draw in the graphs
    surplus = []  # Surplus energy
    needed = []  # needed energy

    c = [model.consumption[t] for t in range(timesteps_number)]
    g = [model.generation[t] for t in range(timesteps_number)]

    for i in range(timesteps_number):
        if c[i] > g[i]:
            surplus.append(0)
            needed.append(c[i] - g[i])
        else:
            surplus.append(g[i] - c[i])
            needed.append(0)

    ### Set required values between 0 and 1

    """Normalize the discharging price"""
    disch_price_normalize = [
        (float(l) - min(model.genera_energy_cost)) / (max(model.genera_energy_cost) - min(model.genera_energy_cost)) for
        l in model.genera_energy_cost]

    """Normalize all the electrolyzer prices"""
    char_price_normalize = []
    for pe in model.cost_energy_electrolyzer:
        if max(pe) == 0 and min(pe) == 0:  # If all data are 0, there is an n/0 problem
            char_price_normalize.append(pe)
        else:
            aux = [(float(l) - min(pe)) / (max(pe) - min(pe)) for l in pe]
            char_price_normalize.append(aux)

    """Normalize the needed energy """
    needed_energy_normalize = [(float(l) - min(needed)) / (max(needed) - min(needed)) for l in needed]

    # Set objetive function
    v = 0.80

    obj_expr = (((1 - v) * fun_energy_price_obj(model, disch_price_normalize, char_price_normalize)) \
               + (v * fun_consumption_value_obj(model, needed_energy_normalize)))

    """
    obj_expr = (fun_energy_price_obj(model, disch_price_normalize, char_price_normalize)) - \
                sum(((needed[t]-model.hydrogen_discharging[t]*1000) for t in model.timesteps_range))
    """

    # if there is other objetive function in the model, the new objetive function is add. Else the hydrogen function is set in the model
    if hasattr(model, 'obj_fun'):
        obj_expr += model.obj_fun
    model.obj_fun = obj_expr
    return model


def fun_energy_price_obj(model, disch_price_normalize, char_price_normalize):
    """Function to the objective expression using the normalized price of charge and discharge """
    return sum(((model.temp_hydrogen_discharging[t] * disch_price_normalize[t])
                - sum(model.hydrogen_charging[i][t] * char_price_normalize[i][t]
                      for i in model.electrolyzer_num_range)
                for t in model.timesteps_range))


def fun_consumption_value_obj(model, needed_energy_normalize):
    """Function to the objective expression using the normalized value of needed energy """
    return sum((model.temp_hydrogen_discharging[t] * needed_energy_normalize[t]) for t in model.timesteps_range)


# def fun_penalty_unused_renewable_energy(model, surplus):
#   """Function to the objective expression to penalty don´t use all the renewable energy"""
#    return sum((
#                surplus[t] - sum(model.hydrogen_charging[i][t] for i in model.electrolyzer_num_range)
#            ) for t in model.timesteps_range)


module_dict = {
    'hydrogen': add_hydrogen
}





def hydrogen_results_graphic(results, m, opts):
    # This method paint a graphic with an overview of the result

    r_char = m.hydrogen_charging
    r_char_save = []
    for i in m.electrolyzer_num_range:
        r_char_save.append([rc.value * m.hydrogen_charging_efficiency[i] for rc in r_char[i]])
    r_dis = m.temp_hydrogen_discharging.get_values()
    r_dis_save = [rd * m.hydrogen_discharging_efficiency for rd in r_dis.values()]

    # List of date to the graph
    date = [m.starting_day + datetime.timedelta(hours=h) for h in
            range(0, opts["timesteps_number"] * opts["hours_per_timestep"], opts["hours_per_timestep"])]
    max_storage = [m.stored_hydrogen] * len(r_dis)  # List used to indicate maximum energy storage

    storage = []  # List containing the current battery storage
    s = m.initial_charge * m.pci_h2
    for i in range(len(r_dis_save)):
        s += sum([r_char_save[n][i] for n in m.electrolyzer_num_range]) - r_dis_save[i]
        storage.append(s / m.pci_h2)

    # Calculate the surplus and needed energy to draw in the graphs
    surplus = []  # Surplus energy
    needed = []  # needed energy

    timesteps_number = opts["timesteps_number"]
    c = [m.consumption[t] for t in range(timesteps_number)]
    g = [m.generation[t] for t in range(timesteps_number)]

    for i in range(timesteps_number):
        if c[i] > g[i]:
            surplus.append(0)
            needed.append(c[i] - g[i])
        else:
            surplus.append(g[i] - c[i])
            needed.append(0)

    # Paint the graphs
    fig, ax = plt.subplots(7, figsize=(15, 8), gridspec_kw={'height_ratios': [0.3, 0.3, 1, 1, 3, 7, 3]})
    ax[0].fill_between(date, m.period_charge, color='tab:red')
    ax[0].axes.get_xaxis().set_visible(False)
    ax[0].axes.get_yaxis().set_visible(False)
    ax[0].set_title("Charge period", y=0.5)
    ax[1].fill_between(date, m.period_discharge, color='tab:green')
    ax[1].axes.get_xaxis().set_visible(False)
    ax[1].axes.get_yaxis().set_visible(False)
    ax[1].set_title("Discharge period", y=0.5)

    color = ["red", "skyblue", "yellow", "pink", "violet", "beige", "gold", "orange"]
    legend = []
    for i in m.electrolyzer_num_range:
        ax[2].plot(date, r_char_save[i], color=color[i], label="Charge")
        legend.append("Charge " + str(i) + "(kWh)")
    ax[2].legend(legend, loc='upper right')
    ax[2].axes.get_xaxis().set_visible(False)
    ax[3].bar(date, surplus, color='tab:orange', label="surplus")
    ax[3].legend(["Surplus energy (kWh)"], loc='upper right')
    ax[3].axes.get_xaxis().set_visible(False)
    ax[4].bar(date, needed, color='tab:cyan', label="needed")
    ax[4].legend(["Needed energy (kWh)"], loc='upper right')
    ax[4].axes.get_xaxis().set_visible(False)
    ax[5].fill_between(date, r_dis_save, color='tab:green', label="Discharge")
    ax[5].plot(date, m.genera_energy_cost, color='tab:purple', label="Energy cost")
    ax[5].legend(["Discharge (kWh)", "Energy cost (€/kWh)"], loc='upper right')
    ax[5].axes.get_xaxis().set_visible(False)
    ax[6].fill_between(date, storage, color='tab:brown')
    ax[6].plot(date, max_storage, color='tab:blue', label="Maximum storage")
    ax[6].legend(["Storage", "Maximum storage"], loc='upper right')
    ax[6].axes.set_ylabel("Hydrogen (Kg)")

    # Save and show the graph
    plt.savefig(os.path.join(opts["solution_folder"],
                             "solution_Graph_" + str(
                                 opts["timesteps_number"]) + "Ts_" + datetime.datetime.now().strftime(
                                 '%Y%m%d%H%M') + ".png"))
    plt.show()



