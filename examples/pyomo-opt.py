from islander.optimization.pyomo import island_sizing_problem
from islander.optimization.pyomo.deprecated.island_sizing import solve_model
from islander.optimization.pyomo.island_sizing_problem import get_model, save_sizing_results, save_operational_results
from islander.optimization.pyomo.deprecated.problem1.problem_1 import get_model_1, save_sizing_results_problem_1, \
    save_operational_results_problem_1
from islander.optimization.pyomo.deprecated.problem2.proposal_2 import get_model_2_2, save_sizing_results_problem_2_proposal_2, \
    save_operational_results_problem_2_proposal_2
from islander.optimization.pyomo.deprecated.problem2.proposal_3 import get_model_2_3, save_sizing_results_problem_2_proposal_3, \
    save_operational_results_problem_2_proposal_3
from islander.optimization.pyomo.deprecated.problem2.proposal_4 import get_model_2_4, save_sizing_results_problem_2_proposal_4, \
    save_operational_results_problem_2_proposal_4
from islander.plot.deprecated.sizing_optimization import plot_results_problem_1, \
    plot_results_problem_2_proposal_3, plot_results_problem_2_proposal_2, plot_results_problem_2_proposal_4
from islander.plot.sizing_optimization import plot_results_sizing_problem
from islander.util.config import get_opts_config
import os
import pandas as pd
from time import time
import datetime


if __name__ == '__main__':
    start = time()
    opts = get_opts_config(os.path.join('config', 'config_pyomo.ini'))
    starting_day = pd.to_datetime(opts.starting_day)
    timesteps_number = opts.timesteps_number
    hours_per_timestep = opts.hours_per_timestep
    # Because now it is working up to one year
    timesteps_number = min(timesteps_number, 365 * 24 // hours_per_timestep)
    switch_case_problem = {'problem_1': {'model': get_model_1, 'plot': plot_results_problem_1,
                                         'sizing_results': save_sizing_results_problem_1,
                                         'operational_results': save_operational_results_problem_1,
                                         'solver': solve_model},
                           'problem_2_proposal_2': {'model': get_model_2_2, 'plot': plot_results_problem_2_proposal_2,
                                                    'sizing_results': save_sizing_results_problem_2_proposal_2,
                                                    'operational_results': save_operational_results_problem_2_proposal_2,
                                                    'solver': solve_model},
                           'problem_2_proposal_3': {'model': get_model_2_3, 'plot': plot_results_problem_2_proposal_3,
                                                    'sizing_results': save_sizing_results_problem_2_proposal_3,
                                                    'operational_results': save_operational_results_problem_2_proposal_3,
                                                    'solver': solve_model},
                           'problem_2_proposal_4': {'model': get_model_2_4, 'plot': plot_results_problem_2_proposal_4,
                                                    'sizing_results': save_sizing_results_problem_2_proposal_4,
                                                    'operational_results': save_operational_results_problem_2_proposal_4,
                                                    'solver': solve_model},
                           'general_problem': {'model': get_model, 'plot': plot_results_sizing_problem,
                                               'sizing_results': save_sizing_results,
                                               'operational_results': save_operational_results,
                                               'solver': island_sizing_problem.solve_model}
                           }
    model = switch_case_problem[opts.problem]['model'](starting_day=starting_day,
                                                       timesteps_number=timesteps_number,
                                                       hours_per_timestep=hours_per_timestep,
                                                       plot_input=False,
                                                       data_folder=opts.data_folder,
                                                       consumption_file=opts.consumption_file,
                                                       wind_file=opts.wind_file,
                                                       temperature_irradiance_file=opts.temperature_irradiance_file)
    model, results = switch_case_problem[opts.problem]['solver'](model=model, verbose=opts.verbose)
    # save results
    switch_case_problem[opts.problem]['plot'](model=model,
                                              starting_hour=starting_day.date())

    switch_case_problem[opts.problem]['sizing_results'](model=model,
                                                        starting_day=starting_day)
    switch_case_problem[opts.problem]['operational_results'](model=model,
                                                             starting_day=starting_day)
    end = time()
    print('Characteristics of the model')
    model.compute_statistics()
    print('Variables of the model =', model.statistics.number_of_variables)
    print('Constraints of the model =', model.statistics.number_of_constraints)
    print('Objectives of the model =', model.statistics.number_of_objectives)
    print('Finish!')
    elapsed_time = int(end - start)  # Seconds
    print('Elapsed time', str(datetime.timedelta(seconds=elapsed_time)))
