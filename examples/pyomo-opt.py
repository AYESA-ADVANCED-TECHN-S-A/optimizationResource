from islander.optimization.pyomo.island_sizing import solve_model
from islander.optimization.pyomo.problem1.problem_1 import get_model_1, save_sizing_results_problem_1, \
    save_operational_results_problem_1
from islander.optimization.pyomo.problem2.proposal_2 import get_model_2_2, save_sizing_results_problem_2_proposal_2, \
    save_operational_results_problem_2_proposal_2
from islander.optimization.pyomo.problem2.proposal_3 import get_model_2_3, save_sizing_results_problem_2_proposal_3, \
    save_operational_results_problem_2_proposal_3
from islander.optimization.pyomo.problem2.proposal_4 import get_model_2_4, save_sizing_results_problem_2_proposal_4, \
    save_operational_results_problem_2_proposal_4
from islander.plot.sizing_optimization import plot_lithium_B, \
    plot_hydrogen_B, plot_lithium_E, plot_hydrogen_E, plot_results_problem_1, \
    plot_results_problem_2_proposal_3, plot_results_problem_2_proposal_2, plot_results_problem_2_proposal_4
from islander.util.config import get_opts_config
import os
import pandas as pd


if __name__ == '__main__':
    opts = get_opts_config(os.path.join('config', 'config_pyomo.ini'))
    starting_day = pd.to_datetime(opts.starting_day)
    timesteps_number = opts.timesteps_number
    hours_per_timestep = opts.hours_per_timestep
    # Because now it is working up to one year
    timesteps_number = min(timesteps_number, 365 * 24 // hours_per_timestep)
    switch_case_problem = {'problem_1': {'model': get_model_1, 'plot': plot_results_problem_1,
                                         'sizing_results': save_sizing_results_problem_1,
                                         'operational_results': save_operational_results_problem_1},
                           'problem_2_proposal_2': {'model': get_model_2_2, 'plot': plot_results_problem_2_proposal_2,
                                                    'sizing_results': save_sizing_results_problem_2_proposal_2,
                                                    'operational_results': save_operational_results_problem_2_proposal_2},
                           'problem_2_proposal_3': {'model': get_model_2_3, 'plot': plot_results_problem_2_proposal_3,
                                                    'sizing_results': save_sizing_results_problem_2_proposal_3,
                                                    'operational_results': save_operational_results_problem_2_proposal_3},
                           'problem_2_proposal_4': {'model': get_model_2_4, 'plot': plot_results_problem_2_proposal_4,
                                                    'sizing_results': save_sizing_results_problem_2_proposal_4,
                                                    'operational_results': save_operational_results_problem_2_proposal_4}
                           }
    model = switch_case_problem[opts.problem]['model'](starting_day=starting_day,
                                                       timesteps_number=timesteps_number,
                                                       hours_per_timestep=hours_per_timestep,
                                                       plot_input=False,
                                                       data_folder=opts.data_folder,
                                                       consumption_file=opts.consumption_file,
                                                       wind_file=opts.wind_file,
                                                       temperature_irradiance_file=opts.temperature_irradiance_file)
    model, results = solve_model(model=model, verbose=opts.verbose)
    # save results
    switch_case_problem[opts.problem]['plot'](model=model,
                                              starting_hour=starting_day.date())

    switch_case_problem[opts.problem]['sizing_results'](model=model,
                                                        hours_per_timestep=hours_per_timestep,
                                                        starting_day=starting_day)
    switch_case_problem[opts.problem]['operational_results'](model=model,
                                                             hours_per_timestep=hours_per_timestep,
                                                             starting_day=starting_day)

    print('Finish!')

    # plot_lithium_B(lithium_charging=model.lithium_charging, lithium_discharging=model.lithium_discharging,
    #               filename="Lithium_v2_2_B_", starting_hour=starting_day.date())
    #
    # plot_hydrogen_B(hydrogen_charging=model.hydrogen_charging, hydrogen_discharging=model.hydrogen_discharging,
    #                 filename="Hydrogen_v2_2_B_", starting_hour=starting_day.date())
    #
    # plot_lithium_E(
    #     lithium_charging=[model.lithium_charging[i] * model.lithium_charging_efficiency for i in model.timesteps],
    #     lithium_discharging=[model.lithium_discharging[i] * model.lithium_discharging_efficiency for i in model.timesteps],
    #     filename="Lithium_v2_2_E_", starting_hour=starting_day.date())
    #
    # plot_hydrogen_E(
    #     hydrogen_charging=[model.hydrogen_charging[i] * model.hydrogen_charging_efficiency for i in model.timesteps],
    #     hydrogen_discharging=[model.hydrogen_discharging[i] * model.hydrogen_discharging_efficiency for i in
    #                           model.timesteps],
    #     filename="Hydrogen_v2_2_E_", starting_hour=starting_day.date())
