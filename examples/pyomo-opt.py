import pandas as pd
import pyomo.environ as pyo

from islander.optimization.sizing.island_sizing import solve_model
from islander.optimization.sizing.problem1.problem_1 import get_model_1, save_sizing_results_problem_1, \
    save_operational_results_problem_1
from islander.optimization.sizing.problem2.proposal_2 import get_model_2_2, save_sizing_results_problem_2_proposal_2, \
    save_operational_results_problem_2_proposal_2
from islander.optimization.sizing.problem2.proposal_3 import get_model_2_3, save_sizing_results_problem_2_proposal_3, \
    save_operational_results_problem_2_proposal_3
from islander.optimization.sizing.problem2.proposal_4 import get_model_2_4, save_sizing_results_problem_2_proposal_4, \
    save_operational_results_problem_2_proposal_4
from islander.plot.sizing_optimization import plot_litium_B, \
    plot_hydrogen_B, plot_litium_E, plot_hydrogen_E, plot_results_problem_1, \
    plot_results_problem_2_proposal_3, plot_results_problem_2_proposal_2, plot_results_problem_2_proposal_4

if __name__ == '__main__':
    starting_day = pd.to_datetime('2018-01-01')
    timesteps_number = 50
    hours_per_timestep = 1
    model_dict = {'problem_1': {'model': get_model_1, 'plot': plot_results_problem_1,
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
    model = model_dict['problem_2_proposal_2']['model'](starting_day=starting_day,
                                                        timesteps_number=timesteps_number,
                                                        hours_per_timestep=hours_per_timestep,
                                                        plot_input=False)
    model, results = solve_model(model=model)
    # save results
    model_dict['problem_2_proposal_2']['plot'](model=model,
                                               starting_hour=starting_day.date())

    model_dict['problem_2_proposal_2']['sizing_results'](model=model, hours_per_timestep=hours_per_timestep,
                                                         starting_day=starting_day)
    model_dict['problem_2_proposal_2']['operational_results'](model=model, hours_per_timestep=hours_per_timestep,
                                                              starting_day=starting_day)

    # plot_litium_B(litium_charging=model.litium_charging, litium_discharging=model.litium_discharging,
    #               filename="Litium_v2_2_B_", starting_hour=starting_day.date())
    #
    # plot_hydrogen_B(hydrogen_charging=model.hydrogen_charging, hydrogen_discharging=model.hydrogen_discharging,
    #                 filename="Hydrogen_v2_2_B_", starting_hour=starting_day.date())
    #
    # plot_litium_E(
    #     litium_charging=[model.litium_charging[i] * model.litium_charging_efficiency for i in model.timesteps],
    #     litium_discharging=[model.litium_discharging[i] * model.litium_discharging_efficiency for i in model.timesteps],
    #     filename="Litium_v2_2_E_", starting_hour=starting_day.date())
    #
    # plot_hydrogen_E(
    #     hydrogen_charging=[model.hydrogen_charging[i] * model.hydrogen_charging_efficiency for i in model.timesteps],
    #     hydrogen_discharging=[model.hydrogen_discharging[i] * model.hydrogen_discharging_efficiency for i in
    #                           model.timesteps],
    #     filename="Hydrogen_v2_2_E_", starting_hour=starting_day.date())
