import os
from glob import glob
import torch
from islander.model import model_dict
from islander.util.config import *
from islander.util.daychart import print_daycharts
import sys


def get_latest_checkpoint(checkpoint_folder):
    if os.path.isfile(checkpoint_folder):
        latest_checkpoint = checkpoint_folder
    else:
        list_of_checkpoints = glob(os.path.join(checkpoint_folder, '*.ckpt'))
        latest_checkpoint = max(list_of_checkpoints, key=os.path.getctime)
    return latest_checkpoint


if __name__ == '__main__':
    print('Config file:', sys.argv[1])
    # Read config and process config
    opts = get_opts_config(sys.argv[1])
    # Create folder to save the figures
    folder = opts.daycharts_folder
    os.makedirs(folder, exist_ok=True)
    # Load model
    checkpoint = get_latest_checkpoint(opts.checkpoint)
    empty_model = model_dict[opts.model]['predictor'](batch_size=opts.batch_size,
                                                      prev_days=opts.prev_days,
                                                      prev_months=opts.prev_months,
                                                      next_days=opts.next_days)
    model = empty_model.load_from_checkpoint(checkpoint_path=checkpoint)
    model.eval()
    model.freeze()
    # Load Df wrapper
    df_wrapper = torch.load(os.path.join(opts.checkpoint, 'df_wrapper.dt'))
    # Print daycharts
    print_daycharts(model=model,
                    df_wrapper=df_wrapper,
                    dates=opts.dates,
                    random_daycharts_number=opts.daycharts_number,
                    folder=opts.daycharts_folder)
