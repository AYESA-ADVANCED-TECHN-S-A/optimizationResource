import sys, os
import json
from unittest.mock import patch
import importlib.util
import traceback

pyomo_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(pyomo_path)
sys.path.append(pyomo_path)
run_opt_path = os.path.join(pyomo_path, "run-opt.py")

spec = importlib.util.spec_from_file_location("run-opt", run_opt_path)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


def run_custom():
    script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config_file_path = os.path.join(script_dir, 'config', 'config.yml')
    config_data = run.load_config(config_file_path)

    environment = sys.argv[1] if len(sys.argv) > 1 else 'prod'

    result_exchange = config_data['result_exchange']
    max_time_steps = config_data[environment]['max_time_steps']

    current_dir = os.getcwd()
    file_path = os.path.join(current_dir, 'use_cases', 'cases_data', 'custom_data_sample.json')
    with open(file_path, 'r') as file:
        opts = json.load(file)

    rabbit_input = {'userId': 'test_user', 'executionParams': json.dumps(opts)}

    with patch.object(run, 'publish_rabbit', return_value=None):
        result, user_id, algorithm_exec_id = run.algorithm_input(rabbit_input=rabbit_input, algorithm_exec_id=None,
                                                                 max_time_steps=max_time_steps,
                                                                 exchange_publish=result_exchange, channel=None)
    print(result)


if __name__ == "__main__":

    try:
        run_custom()
    except:
        print(traceback.format_exc())
