import os
import pyomo.environ as pyo
import matplotlib.pyplot as plt
import datetime as dt


def plot_input_data(consumption, wind_speed, irradiance, temperature, problem_name,
                    filename='Input_data', folder='images\\sizing_optimization\\'):
    if len(consumption) != len(wind_speed) != len(irradiance) != len(temperature):
        raise ValueError(
            "Inputs do not have the same length."
            "Found lengths are: {cons_length}, {wind_speed_length}, {irr_length} and {temp_length}".format(
                cons_length=len(consumption), wind_speed_length=len(wind_speed),
                irr_length=len(irradiance), temp_length=len(temperature)))
    plt.figure('data')
    plt.title('Input_data ' + problem_name)
    plt.plot(consumption)
    plt.plot(wind_speed)
    plt.plot(irradiance)
    plt.plot(temperature)
    plt.legend(['consumption', 'wind_speed', 'irradiance', 'temperature'])
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()


def plot_results_abstract(lithium, hydrogen, pv_park_generation, pv_prosumers_generation, onshore_generation,
                          offshore_generation, consumption, hours_per_timestep: int = 1,
                          initial_stored_energy=0.0,
                          initial_stored_hydrogen=0.0):
    if len(consumption) != len(onshore_generation) != len(lithium) != len(hydrogen) != len(pv_park_generation):
        raise ValueError("Inputs do not have the same length. All input array must be of the same size")

    timesteps = range(len(lithium))
    plt.figure('results')
    plt.plot([initial_stored_energy + lithium[t] for t in timesteps])
    plt.plot([initial_stored_hydrogen + hydrogen[t] for t in timesteps])
    plt.plot(pv_park_generation)
    plt.plot(pv_prosumers_generation)
    plt.plot(onshore_generation)
    plt.plot(offshore_generation)
    plt.plot(consumption)

    if hours_per_timestep <= 0:
        raise ValueError("hours_per_timestep should be a positive integer")
    elif hours_per_timestep > 1:
        plt.xlabel(str(hours_per_timestep) + ' Hours')
    else:
        plt.xlabel('Hours')
    plt.ylabel('kWh')


def plot_results_problem_1(model, starting_hour, initial_stored_energy=0.0,
                           initial_stored_hydrogen=0.0,
                           folder=os.path.join('optimization_results',
                                               'images'),
                           filename='Results_problem_1'):
    plot_results_abstract(lithium=model.table_of_operational_results['Battery_level'],
                          hydrogen=model.table_of_operational_results['Hydrogen_level'],
                          pv_park_generation=model.table_of_operational_results['Solar_park_generation'],
                          pv_prosumers_generation=model.table_of_operational_results['Solar_prosumers_generation'],
                          onshore_generation=model.table_of_operational_results['Onshore_generation'],
                          offshore_generation=model.table_of_operational_results['Offshore_generation'],
                          consumption=model.consumption,
                          hours_per_timestep=model.hours_per_timestep,
                          initial_stored_energy=initial_stored_energy,
                          initial_stored_hydrogen=initial_stored_hydrogen
                          )

    plt.plot(model.table_of_operational_results['B_k'])
    plt.legend(['Li-ion', 'H2', 'pv park', 'prosumers', 'onshore', 'offshore', 'consumption', 'battery'])
    plt.title('Sizing results problem 1. Obj: ' + str(round(pyo.value(model.obj), 2)))
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.lithium_net))
    if model.hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()


def plot_results_problem_2_proposal_2(model, starting_hour, initial_stored_energy=0.0,
                                      initial_stored_hydrogen=0.0,
                                      folder=os.path.join('optimization_results',
                                                          'images'),
                                      filename='Results_problem_2_proposal_2'):
    plot_results_abstract(lithium=model.table_of_operational_results['Battery_level'],
                          hydrogen=model.table_of_operational_results['Hydrogen_level'],
                          pv_park_generation=model.table_of_operational_results['Solar_park_generation'],
                          pv_prosumers_generation=model.table_of_operational_results['Solar_prosumers_generation'],
                          onshore_generation=model.table_of_operational_results['Onshore_generation'],
                          offshore_generation=model.table_of_operational_results['Offshore_generation'],
                          consumption=model.consumption,
                          hours_per_timestep=model.hours_per_timestep,
                          initial_stored_energy=initial_stored_energy,
                          initial_stored_hydrogen=initial_stored_hydrogen
                          )
    plt.plot([model.hours_per_timestep * pyo.value(model.net[t]) for t in range(len(model.net))])
    plt.plot(model.table_of_operational_results['Battery_operation'])
    plt.legend(['Li-ion storage', 'h2 storage', 'solar gen', 'onshore', 'consumption', 'net', 'battery'])
    plt.title('Sizing results problem 2 proposal 2. Obj: ' + str(round(pyo.value(model.obj), 2)))
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.lithium_net))
    if model.hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()


def plot_results_problem_2_proposal_3(model, starting_hour,
                                      initial_stored_energy=0.0,
                                      initial_stored_hydrogen=0.0,
                                      folder=os.path.join('optimization_results',
                                                          'images'),
                                      filename='Results_problem_2_proposal_3'):
    plot_results_abstract(lithium=model.table_of_operational_results['Battery_level'],
                          hydrogen=model.table_of_operational_results['Hydrogen_level'],
                          pv_park_generation=model.table_of_operational_results['Solar_park_generation'],
                          pv_prosumers_generation=model.table_of_operational_results['Solar_prosumers_generation'],
                          onshore_generation=model.table_of_operational_results['Onshore_generation'],
                          offshore_generation=model.table_of_operational_results['Offshore_generation'],
                          consumption=model.consumption,
                          hours_per_timestep=model.hours_per_timestep,
                          initial_stored_energy=initial_stored_energy,
                          initial_stored_hydrogen=initial_stored_hydrogen
                          )
    plt.plot([model.hours_per_timestep * pyo.value(model.importation[t]) for t in range(len(model.importation))])
    plt.plot([model.hours_per_timestep * pyo.value(model.exportation[t]) for t in range(len(model.importation))])
    plt.legend(['Li-ion storage', 'h2 storage', 'solar gen', 'wind gen', 'consumption', 'importation', 'exportation'])
    plt.title('Sizing results problem 2 proposal 3. Obj: ' + str(round(pyo.value(model.obj), 2)))
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.lithium_net))
    if model.hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()


def plot_results_problem_2_proposal_4(model, starting_hour, initial_stored_energy=0.0,
                                      initial_stored_hydrogen=0.0,
                                      folder=os.path.join('optimization_results',
                                                          'images'),
                                      filename='Results_problem_2_proposal_4'):
    plot_results_abstract(lithium=model.table_of_operational_results['Battery_level'],
                          hydrogen=model.table_of_operational_results['Hydrogen_level'],
                          pv_park_generation=model.table_of_operational_results['Solar_park_generation'],
                          pv_prosumers_generation=model.table_of_operational_results['Solar_prosumers_generation'],
                          onshore_generation=model.table_of_operational_results['Onshore_generation'],
                          offshore_generation=model.table_of_operational_results['Offshore_generation'],
                          consumption=model.consumption,
                          hours_per_timestep=model.hours_per_timestep,
                          initial_stored_energy=initial_stored_energy,
                          initial_stored_hydrogen=initial_stored_hydrogen
                          )
    plt.plot([model.hours_per_timestep * pyo.value(model.importation[t]) for t in range(len(model.importation))])
    plt.plot([model.hours_per_timestep * pyo.value(model.exportation[t]) for t in range(len(model.importation))])
    plt.legend(['Li-ion storage', 'h2 storage', 'solar gen', 'wind gen', 'consumption', 'importation', 'exportation'])
    plt.title('Sizing results problem 2 proposal 4. Obj: ' + str(round(pyo.value(model.obj), 2)))
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.lithium_net))
    if model.hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()

# def plot_lithium_B(lithium_net,
#                   lithium_discharging,
#                   starting_hour,
#                   folder=os.path.join('optimization_results',
#                                       'images'),
#                   filename='Lithium_B'):
#     if len(lithium_net) != len(lithium_discharging):
#         raise ValueError(
#             "Inputs do not have the same length."
#             "Found lengths are: {charging_length} and {discharging_length}".format(
#                 charging_length=len(lithium_net), discharging_length=len(lithium_discharging)))
#     timesteps = len(lithium_net)
#     plt.figure("lithium")
#     plt.title("lithium_net_discharging_B")
#     plt.plot([pyo.value(lithium_net[i]) for i in range(timesteps)])
#     plt.plot([pyo.value(lithium_discharging[i]) for i in range(timesteps)], linestyle='--')
#     plt.legend(['charging', 'discharging'])
#     filename = filename + '_start_' + str(starting_hour) + '_length_' + str(len(lithium_net))
#     os.makedirs(folder, exist_ok=True)
#     plt.savefig(os.path.join(folder, filename))
#     plt.clf()
#
#
# def plot_lithium_E(lithium_net, lithium_discharging, starting_hour, folder='images\\sizing_optimization\\lithium\\',
#                   filename='Lithium_E'):
#     if len(lithium_net) != len(lithium_discharging):
#         raise ValueError(
#             "Inputs do not have the same length."
#             "Found lengths are: {charging_length} and {discharging_length}".format(
#                 charging_length=len(lithium_net), discharging_length=len(lithium_discharging)))
#     timesteps = len(lithium_net)
#     plt.figure("lithium")
#     plt.title("lithium_net_discharging_E")
#     plt.plot([pyo.value(lithium_net[i]) for i in range(timesteps)])
#     plt.plot([pyo.value(lithium_discharging[i]) for i in range(timesteps)], linestyle='--')
#     plt.legend(['charging', 'discharging'])
#     filename = filename + '_start_' + str(starting_hour) + '_length_' + str(len(lithium_net))
#     os.makedirs(folder, exist_ok=True)
#     plt.savefig(os.path.join(folder, filename))
#     plt.clf()
#
#
# def plot_hydrogen_B(hydrogen_charging, hydrogen_discharging, starting_hour,
#                     folder='images\\sizing_optimization\\hydrogen\\',
#                     filename='Hydrogen_B'):
#     if len(hydrogen_charging) != len(hydrogen_discharging):
#         raise ValueError(
#             "Inputs do not have the same length."
#             "Found lengths are: {charging_length} and {discharging_length}".format(
#                 charging_length=len(hydrogen_charging), discharging_length=len(hydrogen_discharging)))
#     timesteps = len(hydrogen_charging)
#     plt.figure("Hydrogen")
#     plt.title("Hydrogen_charging_discharging_B")
#     plt.plot([pyo.value(hydrogen_charging[i]) for i in range(timesteps)])
#     plt.plot([pyo.value(hydrogen_discharging[i]) for i in range(timesteps)], linestyle='--')
#     plt.legend(['charging', 'discharging'])
#     filename = filename + '_start_' + str(starting_hour) + '_length_' + str(len(hydrogen_charging))
#     os.makedirs(folder, exist_ok=True)
#     plt.savefig(os.path.join(folder, filename))
#     plt.clf()
#
#
# def plot_hydrogen_E(hydrogen_charging, hydrogen_discharging, starting_hour,
#                     folder='images\\sizing_optimization\\hydrogen\\',
#                     filename='Hydrogen_E'):
#     if len(hydrogen_charging) != len(hydrogen_discharging):
#         raise ValueError(
#             "Inputs do not have the same length."
#             "Found lengths are: {charging_length} and {discharging_length}".format(
#                 charging_length=len(hydrogen_charging), discharging_length=len(hydrogen_discharging)))
#     timesteps = len(hydrogen_charging)
#     plt.figure("Hydrogen")
#     plt.title("Hydrogen_charging_discharging_E")
#     plt.plot([pyo.value(hydrogen_charging[i]) for i in range(timesteps)])
#     plt.plot([pyo.value(hydrogen_discharging[i]) for i in range(timesteps)], linestyle='--')
#     plt.legend(['charging', 'discharging'])
#     filename = filename + '_start_' + str(starting_hour) + '_length_' + str(len(hydrogen_charging))
#     os.makedirs(folder, exist_ok=True)
#     plt.savefig(os.path.join(folder, filename))
#     plt.clf()
