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
    }

    default_model = {
        'batch_size': int(config.get('MODEL', 'batch_size')),
        'epochs': int(config.get('MODEL', 'epochs')),
    }

    default = dict()
    default.update(default_model)
    default.update(default_data)
    default.update(default_wandb)
    # parser = argparse.ArgumentParser()
    parser.set_defaults(**default)
    return parser.parse_known_args()[0]
