from islander.model import model_dict, SeriesDataset
from pytorch_lightning import Trainer
from islander.preprocess.scaler import StandardScaler
from islander.preprocess.load import get_feedin_df, get_tourism_df
from islander.util.config import *
from torch.utils.data import DataLoader
from pytorch_lightning.loggers import WandbLogger
import wandb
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
    own_df = model_dict[opts.model]['dataset'](feed_in_series=feed_in_scaled,
                                               tourist_series=tourism_scaled,
                                               prev_days=prev_days,
                                               next_days=next_days,
                                               val_perc=opts.val_perc)
    train_dataset = SeriesDataset(own_df=own_df, mode='train')
    test_dataset = SeriesDataset(own_df=own_df, mode='test')
    # train_dataloader = DataLoader(dataset=train_dataset, batch_size=32, num_workers=4)
    batch_size = opts.batch_size

    model = model_dict[opts.model]['predictor'](batch_size=batch_size,
                                                prev_days=prev_days,
                                                next_days=next_days,
                                                train_dataset=train_dataset,
                                                val_dataset=test_dataset,
                                                scaler=scaler_feed_in)

    trainer = Trainer(max_epochs=opts.epochs, logger=wandb_logger)  # , gpus=-1)  # For GPUs
    trainer.fit(model=model)

    test_dataloader = DataLoader(dataset=test_dataset, batch_size=batch_size, num_workers=4)
    test_output = trainer.test(model=model, test_dataloaders=test_dataloader)
    wandb.finish()
