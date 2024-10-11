import sys, os
import json
from unittest.mock import patch
import importlib
from time import time

run = importlib.import_module("run-opt")

def run_custom():

    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_file_path = os.path.join(script_dir, 'config', 'config.yml')
    config_data = run.load_config(config_file_path)

    environment = sys.argv[1] if len(sys.argv) > 1 else 'prod'

    result_exchange = config_data['result_exchange']
    max_time_steps = config_data[environment]['max_time_steps']

    opts = open(os.path.join("config", 'config_pyomo.json'))

    opts = json.load(opts)
    rabbit_input = {'userId': 'test_user', 'executionParams': json.dumps(opts)}


    with patch.object(run, 'publish_rabbit', return_value=None):
        result, user_id, algorithm_exec_id = run.algorithm_input(rabbit_input=rabbit_input, algorithm_exec_id=None, max_time_steps=max_time_steps, exchange_publish=result_exchange, channel=None)
    print(result)

if __name__ == "__main__":
    run_custom()