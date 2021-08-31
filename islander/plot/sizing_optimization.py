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


def plot_results_abstract(litium_charging, litium_discharging, litium_charging_efficiency,
                          litium_discharging_efficiency, hydrogen_charging, hydrogen_discharging,
                          hydrogen_charging_efficiency,
                          hydrogen_discharging_efficiency, pv_generation, number_of_panels, wind_coefficient,
                          wind_speed,
                          max_installed_wind, consumption, hours_per_timestep: int = 1, initial_stored_energy=0.0,
                          initial_stored_hydrogen=0.0):
    if len(consumption) != len(wind_speed) != len(litium_charging) != len(litium_discharging) != len(hydrogen_charging) \
            != len(hydrogen_discharging) != len(pv_generation) != len(wind_coefficient):
        raise ValueError("Inputs do not have the same length. All input array must be of the same size")
    timesteps = range(len(litium_charging))
    plt.figure('results')
    plt.plot([initial_stored_energy + sum([litium_charging_efficiency * pyo.value(litium_charging[i]) -
                                           litium_discharging_efficiency * pyo.value(litium_discharging[i]) for i in
                                           range(t)])
              for t in timesteps])
    plt.plot([initial_stored_hydrogen + sum([hydrogen_charging_efficiency * pyo.value(
        hydrogen_charging[i]) - hydrogen_discharging_efficiency *
                                             pyo.value(hydrogen_discharging[i]) for i in range(t)]) for t in timesteps])
    plt.plot([pv_generation[i] * pyo.value(number_of_panels) for i in timesteps])
    plt.plot([wind_coefficient[t] * wind_speed[t] * pyo.value(max_installed_wind) for t in timesteps])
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
    plot_results_abstract(litium_charging=model.litium_charging, litium_discharging=model.litium_discharging,
                          litium_charging_efficiency=model.litium_charging_efficiency,
                          litium_discharging_efficiency=model.litium_discharging_efficiency,
                          hydrogen_charging=model.hydrogen_charging, hydrogen_discharging=model.hydrogen_discharging,
                          hydrogen_charging_efficiency=model.hydrogen_charging_efficiency,
                          hydrogen_discharging_efficiency=model.hydrogen_discharging_efficiency,
                          pv_generation=model.pv_generation,
                          number_of_panels=model.number_of_panels, wind_coefficient=model.wind_coefficient,
                          wind_speed=model.wind_speed,
                          max_installed_wind=model.max_installed_wind, consumption=model.consumption,
                          hours_per_timestep=model.hours_per_timestep,
                          initial_stored_energy=initial_stored_energy,
                          initial_stored_hydrogen=initial_stored_hydrogen
                          )

    plt.legend(['Li-ion storage', 'h2 storage', 'solar gen', 'wind gen', 'consumption'])
    plt.title('Sizing results problem 1. Obj: ' + str(round(pyo.value(model.obj), 2)))
    now = dt.datetime.today()
    now_str = now.strftime('%Y%m%d%H%M')
    filename = now_str + filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.litium_charging))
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
    plot_results_abstract(litium_charging=model.litium_charging, litium_discharging=model.litium_discharging,
                          litium_charging_efficiency=model.litium_charging_efficiency,
                          litium_discharging_efficiency=model.litium_discharging_efficiency,
                          hydrogen_charging=model.hydrogen_charging, hydrogen_discharging=model.hydrogen_discharging,
                          hydrogen_charging_efficiency=model.hydrogen_charging_efficiency,
                          hydrogen_discharging_efficiency=model.hydrogen_discharging_efficiency,
                          pv_generation=model.pv_generation,
                          number_of_panels=model.number_of_panels, wind_coefficient=model.wind_coefficient,
                          wind_speed=model.wind_speed,
                          max_installed_wind=model.max_installed_wind, consumption=model.consumption,
                          hours_per_timestep=model.hours_per_timestep,
                          initial_stored_energy=initial_stored_energy,
                          initial_stored_hydrogen=initial_stored_hydrogen
                          )
    plt.plot([pyo.value(model.net[t]) for t in range(len(model.litium_charging))])
    plt.legend(['Li-ion storage', 'h2 storage', 'solar gen', 'wind gen', 'consumption', 'net'])
    plt.title('Sizing results problem 2 proposal 2. Obj: ' + str(round(pyo.value(model.obj), 2)))
    filename = filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.litium_charging))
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
    plot_results_abstract(litium_charging=model.litium_charging, litium_discharging=model.litium_discharging,
                          litium_charging_efficiency=model.litium_charging_efficiency,
                          litium_discharging_efficiency=model.litium_discharging_efficiency,
                          hydrogen_charging=model.hydrogen_charging, hydrogen_discharging=model.hydrogen_discharging,
                          hydrogen_charging_efficiency=model.hydrogen_charging_efficiency,
                          hydrogen_discharging_efficiency=model.hydrogen_discharging_efficiency,
                          pv_generation=model.pv_generation,
                          number_of_panels=model.number_of_panels, wind_coefficient=model.wind_coefficient,
                          wind_speed=model.wind_speed,
                          max_installed_wind=model.max_installed_wind, consumption=model.consumption,
                          hours_per_timestep=model.hours_per_timestep,
                          initial_stored_energy=initial_stored_energy,
                          initial_stored_hydrogen=initial_stored_hydrogen
                          )
    plt.plot([pyo.value(model.importation[t]) for t in range(len(model.litium_charging))])
    plt.plot([pyo.value(model.exportation[t]) for t in range(len(model.litium_charging))])
    plt.legend(['Li-ion storage', 'h2 storage', 'solar gen', 'wind gen', 'consumption', 'importation', 'exportation'])
    plt.title('Sizing results problem 2 proposal 3. Obj: ' + str(round(pyo.value(model.obj), 2)))
    filename = filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.litium_charging))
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
    plot_results_abstract(litium_charging=model.litium_charging, litium_discharging=model.litium_discharging,
                          litium_charging_efficiency=model.litium_charging_efficiency,
                          litium_discharging_efficiency=model.litium_discharging_efficiency,
                          hydrogen_charging=model.hydrogen_charging, hydrogen_discharging=model.hydrogen_discharging,
                          hydrogen_charging_efficiency=model.hydrogen_charging_efficiency,
                          hydrogen_discharging_efficiency=model.hydrogen_discharging_efficiency,
                          pv_generation=model.pv_generation,
                          number_of_panels=model.number_of_panels, wind_coefficient=model.wind_coefficient,
                          wind_speed=model.wind_speed,
                          max_installed_wind=model.max_installed_wind, consumption=model.consumption,
                          hours_per_timestep=model.hours_per_timestep,
                          initial_stored_energy=initial_stored_energy,
                          initial_stored_hydrogen=initial_stored_hydrogen
                          )
    plt.plot([pyo.value(model.importation[t]) for t in range(len(model.litium_charging))])
    plt.plot([pyo.value(model.exportation[t]) for t in range(len(model.litium_charging))])
    plt.legend(['Li-ion storage', 'h2 storage', 'solar gen', 'wind gen', 'consumption', 'importation', 'exportation'])
    plt.title('Sizing results problem 2 proposal 4. Obj: ' + str(round(pyo.value(model.obj), 2)))
    filename = filename + '_start_' + str(starting_hour) + '_length_' + str(len(model.litium_charging))
    if model.hours_per_timestep > 1:
        filename = filename + '_cluster_' + str(model.hours_per_timestep)
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()


def plot_litium_B(litium_charging,
                  litium_discharging,
                  starting_hour,
                  folder=os.path.join('optimization_results',
                                      'images'),
                  filename='Litium_B'):
    if len(litium_charging) != len(litium_discharging):
        raise ValueError(
            "Inputs do not have the same length."
            "Found lengths are: {charging_length} and {discharging_length}".format(
                charging_length=len(litium_charging), discharging_length=len(litium_discharging)))
    timesteps = len(litium_charging)
    plt.figure("litium")
    plt.title("Litium_charging_discharging_B")
    plt.plot([pyo.value(litium_charging[i]) for i in range(timesteps)])
    plt.plot([pyo.value(litium_discharging[i]) for i in range(timesteps)], linestyle='--')
    plt.legend(['charging', 'discharging'])
    filename = filename + '_start_' + str(starting_hour) + '_length_' + str(len(litium_charging))
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()


def plot_litium_E(litium_charging, litium_discharging, starting_hour, folder='images\\sizing_optimization\\litium\\',
                  filename='Litium_E'):
    if len(litium_charging) != len(litium_discharging):
        raise ValueError(
            "Inputs do not have the same length."
            "Found lengths are: {charging_length} and {discharging_length}".format(
                charging_length=len(litium_charging), discharging_length=len(litium_discharging)))
    timesteps = len(litium_charging)
    plt.figure("litium")
    plt.title("Litium_charging_discharging_E")
    plt.plot([pyo.value(litium_charging[i]) for i in range(timesteps)])
    plt.plot([pyo.value(litium_discharging[i]) for i in range(timesteps)], linestyle='--')
    plt.legend(['charging', 'discharging'])
    filename = filename + '_start_' + str(starting_hour) + '_length_' + str(len(litium_charging))
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()


def plot_hydrogen_B(hydrogen_charging, hydrogen_discharging, starting_hour,
                    folder='images\\sizing_optimization\\hydrogen\\',
                    filename='Hydrogen_B'):
    if len(hydrogen_charging) != len(hydrogen_discharging):
        raise ValueError(
            "Inputs do not have the same length."
            "Found lengths are: {charging_length} and {discharging_length}".format(
                charging_length=len(hydrogen_charging), discharging_length=len(hydrogen_discharging)))
    timesteps = len(hydrogen_charging)
    plt.figure("Hydrogen")
    plt.title("Hydrogen_charging_discharging_B")
    plt.plot([pyo.value(hydrogen_charging[i]) for i in range(timesteps)])
    plt.plot([pyo.value(hydrogen_discharging[i]) for i in range(timesteps)], linestyle='--')
    plt.legend(['charging', 'discharging'])
    filename = filename + '_start_' + str(starting_hour) + '_length_' + str(len(hydrogen_charging))
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()


def plot_hydrogen_E(hydrogen_charging, hydrogen_discharging, starting_hour,
                    folder='images\\sizing_optimization\\hydrogen\\',
                    filename='Hydrogen_E'):
    if len(hydrogen_charging) != len(hydrogen_discharging):
        raise ValueError(
            "Inputs do not have the same length."
            "Found lengths are: {charging_length} and {discharging_length}".format(
                charging_length=len(hydrogen_charging), discharging_length=len(hydrogen_discharging)))
    timesteps = len(hydrogen_charging)
    plt.figure("Hydrogen")
    plt.title("Hydrogen_charging_discharging_E")
    plt.plot([pyo.value(hydrogen_charging[i]) for i in range(timesteps)])
    plt.plot([pyo.value(hydrogen_discharging[i]) for i in range(timesteps)], linestyle='--')
    plt.legend(['charging', 'discharging'])
    filename = filename + '_start_' + str(starting_hour) + '_length_' + str(len(hydrogen_charging))
    os.makedirs(folder, exist_ok=True)
    plt.savefig(os.path.join(folder, filename))
    plt.clf()
