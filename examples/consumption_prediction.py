import os
from glob import glob
from islander.model import model_dict
from pytorch_lightning import Trainer

from islander.model.consumption.dataset.dataset_full import SeriesDataset
from islander.preprocess.scaler import StandardScaler
from islander.preprocess.load import get_feedin_df, get_tourism_df
from islander.util.config import *
from islander.util.save import save_model_to_json, load_model_to_json
from torch.utils.data import DataLoader
from pytorch_lightning.loggers import WandbLogger
from pytorch_lightning.callbacks import ModelCheckpoint
import wandb
import torch
from datetime import datetime
import sys


if __name__ == '__main__':
    print('Config file:', sys.argv[1])
    # Read config and process config
    opts = get_opts_config(sys.argv[1])
    # Weight and Bias
    now = datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    wandb.login()
    wandb_logger = WandbLogger(project=opts.project,
                               name='_'.join([opts.exp_name, now_str]))
    wandb_logger.log_hyperparams(opts)
    # Data
    folder = opts.folder
    data = get_feedin_df(folder)
    scaler_feed_in = StandardScaler()
    feed_in_scaled = scaler_feed_in.fit_transform(data)
    # feed_in_scaled = data
    # scaler_feed_in = None

    tourism_data = get_tourism_df(folder)
    scaler_tourism = StandardScaler()
    tourism_scaled = scaler_tourism.fit_transform(tourism_data)
    # tourism_scaled = tourism_data
    # scaler_tourism = None

    # # After scaling, a default model (only give 0) would give MSE error of 1
    # train_scaled_data, test_scaled_data = scaled_data[scaled_data.index <= pd.to_datetime('2020')], \
    #                                       scaled_data[scaled_data.index > pd.to_datetime('2020')]

    prev_days = opts.prev_days
    next_days = opts.next_days
    prev_months = opts.prev_months
    # prev_months = opts.prev_months if opts.model != 'without_tourism' else 0
    df_wrapper = model_dict[opts.model]['dataset'](feed_in_series=feed_in_scaled,
                                                   tourist_series=tourism_scaled,
                                                   prev_days=prev_days,
                                                   prev_months=prev_months,
                                                   next_days=next_days,
                                                   val_perc=opts.val_perc
                                                   )
    train_dataset = SeriesDataset(df_wrapper=df_wrapper, mode='train')
    test_dataset = SeriesDataset(df_wrapper=df_wrapper, mode='test')
    # train_dataloader = DataLoader(dataset=train_dataset, batch_size=32, num_workers=4)
    batch_size = opts.batch_size

    model = model_dict[opts.model]['predictor'](batch_size=batch_size,
                                                prev_days=prev_days,
                                                prev_months=prev_months,
                                                next_days=next_days,
                                                train_dataset=train_dataset,
                                                val_dataset=test_dataset,
                                                scaler=scaler_feed_in
                                                )

    # Checkpoints
    os.makedirs(opts.checkpoint_dirpath, exist_ok=True)
    checkpoints_dirpath = os.path.join(opts.checkpoint_dirpath,
                                       '_'.join([now.strftime("%Y%m%d"),
                                                 opts.model],
                                                )
                                       )
    os.makedirs(checkpoints_dirpath, exist_ok=True)
    print('Checkpoints and dataset saved in', opts.checkpoint_dirpath)
    checkpoint_callback = ModelCheckpoint(monitor='val/loss',
                                          dirpath=checkpoints_dirpath,
                                          filename='{epoch:01d}',
                                          mode='min',
                                          )
    torch.save(df_wrapper, os.path.join(checkpoints_dirpath, 'df_wrapper.dt'))
    # Checkpoints
    os.makedirs(opts.checkpoint_dirpath, exist_ok=True)
    checkpoints_dirpath = os.path.join(opts.checkpoint_dirpath,
                                       '_'.join([now.strftime("%Y%m%d"),
                                                 opts.model],
                                                )
                                       )
    os.makedirs(checkpoints_dirpath, exist_ok=True)
    print('Checkpoints saved in', opts.checkpoint_dirpath)
    checkpoint_callback = ModelCheckpoint(monitor='val/loss',
                                          dirpath=checkpoints_dirpath,
                                          filename='{epoch:01d}',
                                          mode='min',
                                          )

    trainer = Trainer(max_epochs=opts.epochs,
                      logger=wandb_logger,
                      callbacks=[checkpoint_callback],
                      )  # , gpus=-1)  # For GPUs
    trainer.fit(model=model)

    # Model to JSON, testing saving and loading
    save_model_to_json(model, filename='example.json')
    empty_model = model_dict[opts.model]['predictor'](batch_size=batch_size,
                                                      prev_days=prev_days,
                                                      prev_months=prev_months,
                                                      next_days=next_days,
                                                      train_dataset=train_dataset,
                                                      val_dataset=test_dataset,
                                                      scaler=scaler_feed_in)
    load_model_to_json(empty_model, filename='example.json')

    # Upload checkpoint to wandb
    list_of_checkpoints = glob(os.path.join(checkpoints_dirpath, '*.ckpt'))
    latest_checkpoints = max(list_of_checkpoints, key=os.path.getctime)
    print('Uploading model', latest_checkpoints)
    wandb.save(latest_checkpoints, '.')

    # Example of how to restore the checkpoint
    try:
        wandb.restore(latest_checkpoints)
        model = model_dict[opts.model]['predictor'](batch_size=batch_size,
                                                    prev_days=prev_days,
                                                    prev_months=prev_months,
                                                    next_days=next_days,
                                                    train_dataset=train_dataset,
                                                    val_dataset=test_dataset,
                                                    scaler=scaler_feed_in)
        model.load_from_checkpoint(latest_checkpoints)
    except wandb.errors.CommError:
        print('Error connection with WandB')
        pass

    # Test metrics
    test_dataloader = DataLoader(dataset=test_dataset, batch_size=batch_size, num_workers=4)
    test_output = trainer.test(model=model, test_dataloaders=test_dataloader)

    # Finish wandb connection
    wandb.finish()
