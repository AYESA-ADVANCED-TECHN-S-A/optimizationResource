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
        'exp_name': config.get('WANDB', 'exp_name'),
    }

    default_data = {
        'folder': config.get('DATA', 'folder', fallback='data/'),
        'prev_days': int(config.get('DATA', 'prev_days', fallback='10')),
        'next_days': int(config.get('DATA', 'next_days', fallback='1')),
        'val_perc': float(config.get('DATA', 'val_perc', fallback='0.2')),
    }

    default_model = {
        'batch_size': int(config.get('MODEL', 'batch_size')),
        'epochs': int(config.get('MODEL', 'epochs')),
        'model': config.get('MODEL', 'model', fallback='without_consumption_year'),
    }

    default_storage = {
        'storage_folder': config.get('STORAGE', 'storage_folder', fallback='data'),
        'storage_file': config.get('STORAGE', 'storage_file', fallback='avg_day_month_2019.csv'),
        'result_storage_folder': config.get('STORAGE', 'result_storage_folder', fallback='results'),
        'figure_storage_folder': config.get('STORAGE', 'figure_storage_folder', fallback='images'),
        'excel': config.getboolean('STORAGE', 'excel', fallback=True),
    }

    default = dict()
    default.update(default_model)
    default.update(default_data)
    default.update(default_wandb)
    default.update(default_storage)
    # parser = argparse.ArgumentParser()
    parser.set_defaults(**default)
    return parser.parse_known_args()[0]
