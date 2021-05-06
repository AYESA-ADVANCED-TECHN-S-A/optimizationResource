from islander.preprocess.load import get_tourism_df, get_feedin_df
from islander.preprocess.scaler import StandardScaler
from islander.predictor.feed_in import TorchNN
from islander.predictor.dataset import SeriesDataset, OwnDf
from pytorch_lightning import Trainer
from sklearn.model_selection import train_test_split
from islander.preprocess.scaler import StandardScaler
from islander.preprocess.load import get_feedin_df, get_tourism_df
import os
from torch.utils.data import DataLoader
from pytorch_lightning.loggers import WandbLogger
import wandb
from datetime import datetime


if __name__ == '__main__':
    print('From here, I can see', os.listdir())
    print()
    # Weight and Bias
    now = datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%m:%S")
    wandb.login()
    wandb_logger = WandbLogger(project="ISLANDER",
                               name='_'.join(['consumption', now_str]))
    # Data
    folder = 'data'
    if folder not in os.listdir():
        print('Code is not running where it is supposed')
    data = get_feedin_df(folder)
    scaler_feed_in = StandardScaler()
    feed_in_scaled = scaler_feed_in.fit_transform(data)
    # feed_in_scaled = data
    tourism_data = get_tourism_df(folder)
    scaler_tourism = StandardScaler()
    tourism_scaled = scaler_tourism.fit_transform(tourism_data)
    # tourism_scaled = tourism_data
    # # After scaling, a default model (only give 0) would give MSE error of 1
    # train_scaled_data, test_scaled_data = scaled_data[scaled_data.index <= pd.to_datetime('2020')], \
    #                                       scaled_data[scaled_data.index > pd.to_datetime('2020')]

    prev_days = 10
    next_days = 1  # 24 hours
    batch_size = 100
    own_df = OwnDf(feed_in_series=feed_in_scaled,
                   tourist_series=tourism_scaled,
                   prev_days=prev_days, next_days=next_days)
    train_dataset = SeriesDataset(own_df=own_df, mode='train')
    test_dataset = SeriesDataset(own_df=own_df, mode='test')
    # train_dataloader = DataLoader(dataset=train_dataset, batch_size=32, num_workers=4)
    model = TorchNN(batch_size=batch_size,
                    train_dataset=train_dataset,
                    val_dataset=test_dataset,
                    scaler=scaler_feed_in)
    trainer = Trainer(max_epochs=20, logger=wandb_logger)  # , gpus=-1)  # For GPUs
    trainer.fit(model=model)

    test_dataloader = DataLoader(dataset=test_dataset, batch_size=batch_size, num_workers=4)
    test_output = trainer.test(model=model, test_dataloaders=test_dataloader)
    wandb.finish()
