import argparse
import configparser


def read_config(config_file: str):
    """
    This function is used to read a config file.
    Main use is to avoid arguments by line.
    """
    config = configparser.ConfigParser()
    config.read(config_file)
    return config


def get_opts_config(config_file: str, parser=argparse.ArgumentParser()):
    """
    Read the configuration options by config.ini file.
    It defines default values.
    It returns a Namespace.
    """
    config = read_config(config_file)  # Read
    default_wandb = {
        'project': config.get('WANDB', 'project', fallback='ISLANDER'),
        'exp_name': config.get('WANDB', 'exp_name', fallback=''),
    }

    default_data = {
        'folder': config.get('DATA', 'folder', fallback='data/'),
        'prev_days': int(config.get('DATA', 'prev_days', fallback='365')),
        'prev_months': int(config.get('DATA', 'prev_months', fallback='3')),
        'next_days': int(config.get('DATA', 'next_days', fallback='1')),
        'val_perc': float(config.get('DATA', 'val_perc', fallback='0.2')),
    }

    default_model = {
        'batch_size': int(config.get('MODEL', 'batch_size', fallback='100')),
        'epochs': int(config.get('MODEL', 'epochs', fallback='1')),
        'model': config.get('MODEL', 'model', fallback='without_tourism'),
        'checkpoint_dirpath': config.get('MODE', 'checkpoint_dirpath', fallback='checkpoints')
    }

    default_storage = {
        'storage_folder': config.get('STORAGE', 'storage_folder', fallback='data'),
        'storage_file': config.get('STORAGE', 'storage_file', fallback='avg_day_month_2019.csv'),
        'result_storage_folder': config.get('STORAGE', 'result_storage_folder', fallback='results'),
        'figure_storage_folder': config.get('STORAGE', 'figure_storage_folder', fallback='images'),
        'excel': config.getboolean('STORAGE', 'excel', fallback=True),
    }

    default_daycharts = {
        'daycharts_number': int(config.get('DAYCHARTS', 'random_val_day', fallback='0')),
        'daycharts_folder': config.get('DAYCHARTS', 'daycharts_folder', fallback='daycharts'),
        'checkpoint': config.get('DAYCHARTS', 'checkpoint', fallback='checkpoints'),
        'dates': config.get('DAYCHARTS', 'dates', fallback=None)
    }

    default_pyomo = {
        'data_folder': config.get('PYOMO', 'data_folder', fallback='data'),
        'consumption_file': config.get('PYOMO', 'consumption', fallback='consumption_hour.csv'),
        'temperature_irradiance_file': config.get('PYOMO', 'temperature_irradiance',
                                                  fallback='temperature_irradiance_hour.csv'),
        'wind_file': config.get('PYOMO', 'wind', fallback='wind_50_hour.csv'),
        'verbose': config.getboolean('PYOMO', 'verbose', fallback=False),
        'starting_day': config.get('PYOMO', 'starting_day', fallback='2019-01-01'),
        'timesteps_number': config.getint('PYOMO', 'timesteps_number', fallback=50),
        'hours_per_timestep': config.getint('PYOMO', 'hours_per_timestep', fallback=1),
        # Flags
        'onshore_flag': config.getboolean('PYOMO', 'onshore_flag', fallback=True),
        'offshore_floating_flag': config.getboolean('PYOMO', 'offshore_floating_flag', fallback=True),
        'offshore_foundation_flag': config.getboolean('PYOMO', 'offshore_foundation_flag', fallback=True),
        'solar_park_flag': config.getboolean('PYOMO', 'solar_park_flag', fallback=True),
        'prosumer_flag': config.getboolean('PYOMO', 'prosumer_flag', fallback=True),
        'battery_flag': config.getboolean('PYOMO', 'battery_flag', fallback=True),
        'hydrogen_flag': config.getboolean('PYOMO', 'hydrogen_flag', fallback=True),
        'existing_interconnection_flag': config.getboolean('PYOMO', 'existing_interconnection_flag', fallback=True),
        'new_interconnection_flag': config.getboolean('PYOMO', 'new_interconnection_flag', fallback=True),
        # Parameters
        'onshore_parameters': config.get('PYOMO', 'onshore_parameters', fallback=dict(minimum_wind=5.0,
                                                                                      optimal_wind=18.91,
                                                                                      maximum_wind=34.0,
                                                                                      initial_installed_onshore_power=0.0,
                                                                                      onshore_installation_cost=0.02,
                                                                                      onshore_maintenance_cost=0.001,
                                                                                      onshore_installation_space=0.1,
                                                                                      total_onshore_space=10000.0))
    }

    step_timesteps = config.getint('TIME', 'step_timesteps', fallback=10)
    start_timesteps = config.getint('TIME', 'start_timesteps', fallback=step_timesteps)

    default_time = {
        'step_timesteps': step_timesteps,
        'start_timesteps': start_timesteps,
        'end_timesteps': config.getint('TIME', 'end_timesteps',
                                       fallback=5 * step_timesteps + start_timesteps)
    }

    default = dict()
    default.update(default_model)
    default.update(default_data)
    default.update(default_wandb)
    default.update(default_storage)
    default.update(default_daycharts)
    default.update(default_pyomo)
    default.update(default_time)
    # parser = argparse.ArgumentParser()
    parser.set_defaults(**default)
    return parser.parse_known_args()[0]
