from torch import nn
import torch
from torch import functional as F
from torch.utils.data import Dataset, DataLoader
from pytorch_lightning import LightningModule, Trainer, metrics
from sklearn.model_selection import train_test_split
from islander.preprocess.scaler import StandardScaler
from islander.preprocess.load import get_feedin_df, get_tourism_df
import pandas as pd
import numpy as np
import os
from collections import OrderedDict
from calendar import monthrange


class SeriesDataset(Dataset):
    """
    Custom Dataset subclass.
    It serves as input to DataLoader to transform X
      into sequence data using rolling window.
    DataLoader using this dataset will output batches
      of `(batch_size, seq_len, n_features)` shape.
    """
    def __init__(self,
                 feed_in_series: pd.Series,
                 tourist_series: pd.Series,
                 prev_days: int = 10,
                 next_days: int = 1,
                 prev_weeks: int = 2,
                 prev_month: int = 3,
    ):
        self.feed_in_series = feed_in_series
        self.tourist_series = tourist_series
        self.prev_days = prev_days
        self.next_days = next_days
        self.prev_weeks = prev_weeks
        self.prev_month = prev_month
        # Store feed_in series by 1 hour granularity:
        self.feed_in_series_hour = self.get_series_hour()

    def get_series_hour(self):
        first_year = self.feed_in_series.index[0].year
        last_year = self.feed_in_series.index[-1].year
        last_month = self.feed_in_series.index[-1].month
        last_day = self.feed_in_series.index[-1].day
        last_hour = self.feed_in_series.index[-1].hour

        new_dict = {'Date': list(),
                    'Feed-in': list()}

        for year in range(first_year, last_year, 1):
            print('year:', year)
            for month in range(1, 12, 1):
                days = monthrange(year, month)[1]
                print('month:', month)
                for day in range(days):
                    print('day:', day)
                    for hour in range(24):
                        print('hour:', hour)
                        first_element = pd.to_datetime('-'.join([str(year),
                                                                 str(month),
                                                                 str(day)]) +
                                                       ' ' + str(hour) + ':00',
                                                       format='%Y-%m-%d %hh:%mm')
                        print(first_element)
                        last_element = pd.to_datetime('-'.join([str(year),
                                                                 str(month),
                                                                 str(day)]) +
                                                       ' ' + str(hour + 1) + ':00',
                                                      format='%Y-%m-%d %hh:%mm')
                        print(last_element)
                        mask = (self.feed_in_series.index >= first_element) & (self.feed_in_series.index < last_element)
                        avg_feed_in = np.mean(self.feed_in_series[mask])
                        # Store
                        new_dict['Date'].append(first_element)
                        new_dict['Feed-in'].append(avg_feed_in)
                        print()
        # Until the last index
        print('Until the last index')
        year = last_year
        print('year:', year)
        for month in range(1, last_month + 1, 1):
            print('month:', month)
            for day in range(1, last_day + 1, 1):
                print('day:', day)
                for hour in range(last_hour):
                    print('hour:', hour)
                    first_element = pd.to_datetime('-'.join([str(year),
                                                             str(month),
                                                             str(day)]) +
                                                   ' ' + str(hour) + ':00',
                                                   format='%Y-%m-%d %hh:%mm')
                    print(first_element)
                    last_element = pd.to_datetime('-'.join([str(year),
                                                            str(month),
                                                            str(day)]) +
                                                  ' ' + str(hour + 1) + ':00',
                                                  format='%Y-%m-%d %hh:%mm')
                    print(last_element)
                    mask = (self.feed_in_series.index >= first_element) & (self.feed_in_series.index < last_element)
                    avg_feed_in = np.mean(self.feed_in_series[mask])
                    # Store
                    new_dict['Date'].append(first_element)
                    new_dict['Feed-in'].append(avg_feed_in)
                    print()
        return pd.DataFrame(new_dict).set_index('Date')

    def __len__(self):
        ahead = self.next_days * 24
        before = 24 * 365  # A year
        len = len(self.feed_in_series_hour.index) - ahead - before
        print('Length of dataset is', len, 'hours')
        return len

    def get_tourist(self, month, year):
        now = pd.to_datetime('-'.join([str(year), str(month)]), format='%Y-%m')
        start_date = now - pd.tseries.offsets.MonthBegin(self.prev_month)
        end_date = now
        mask_1 = (self.tourist_series.index >= start_date) & (self.tourist_series.index < end_date)
        # Same month to predict, but last year
        start_date = now - pd.tseries.offsets.MonthBegin(12)
        end_date = now - pd.tseries.offsets.MonthBegin(11)
        mask_2 = (self.tourist_series.index >= start_date) & (self.tourist_series.index < end_date)
        return self.tourist_series[mask_1], self.tourist_series[mask_2]

    def get_prev(self, now):
        start_date = now - pd.tseries.offsets.Day(self.prev_days)
        mask_1 = (self.feed_in_series_hour.index >= start_date) & (self.feed_in_series_hour.index < now)
        # Same day to predict, but last week
        start_date = now - pd.tseries.offsets.Day(7)
        end_date = now - pd.tseries.offsets.Day(7 - self.next_days)
        mask_2 = (self.feed_in_series_hour.index > start_date) & (self.feed_in_series_hour.index <= end_date)
        return self.feed_in_series_hour[mask_1], self.feed_in_series_hour[mask_2]

    def get_y(self, now):
        start_date = now
        end_date = now + pd.tseries.offsets.Day(self.next_days)
        mask_y = (self.feed_in_series_hour.index > start_date) & (self.feed_in_series_hour.index <= end_date)
        y = self.feed_in_series_hour[mask_y]
        return torch.tensor(y).float()

    def __getitem__(self, index):
        df = self.feed_in_series_hour.iloc[index]
        df_index = df.index
        month, year = df_index.month, df_index.year
        tourist_prev, tourist_year = self.get_tourist(month, year)
        consumption_prev, consumption_week = self.get_prev(now=df_index)
        x = {'consumption': {'previous': torch.tensor(consumption_prev).float(),
                             'seasonal': torch.tensor(consumption_week).float()},
             'tourism': {'previous': torch.tensor(tourist_prev).float(),
                         'seasonal': torch.tensor(tourist_prev).float()}}
        y = self.get_y(now=df_index)
        return x, y


class ClassicNN(LightningModule):
    def __init__(self,
                 prev_seq: int,
                 next_seq: int = 24,
                 train_dataset,
                 batch_size=32):
        super().__init__()
        self._set_hparams({'batch_size': batch_size, 'learning_rate': 5e-3})
        W = 100
        self.nn_consumption_prev = nn.Sequential(
            nn.Linear(10 * 24, W),  # In
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
            nn.Linear(W, W // 2),
            nn.ReLU(True),
        )
        W = 50
        self.nn_consumption_seasonal = nn.Sequential(
            nn.Linear(24, W),
            nn.ReLU(True),
            nn.Linear(W, W // 2),
            nn.ReLU(True),
        )
        W = 100
        self.nn_consumption = nn.Sequential(
            nn.Linear(150, W),
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
        )
        W = 6
        self.nn_tourism_prev = nn.Sequential(nn.Linear(3, W),
                                             nn.ReLU(True),
                                             nn.Linear(W, W),
                                             nn.ReLU(True),
                                             )
        W = 3
        self.nn_tourism_seasonal = nn.Sequential(nn.Linear(1, W),
                                                 nn.ReLU(True),
                                                 nn.Linear(W, W),
                                                 nn.ReLU(True),
                                                 )
        W = 10
        self.nn_tourism = nn.Sequential(nn.Linear(9, W),
                                       nn.ReLU(True),
                                       nn.Linear(W, W),
                                       nn.ReLU(True),
                                       nn.Linear(W, W),
                                       nn.ReLU(True),
                                       )
        W = 50
        self.nn_output = nn.Sequential(nn.Linear(110, W),
                                      nn.ReLU(True),
                                      nn.Linear(W, W),
                                      nn.ReLU(True),
                                      nn.Linear(W, W),
                                      nn.ReLU(True),
                                      nn.Linear(W, 24),
                                      nn.Linear(24, 24),
                                      )

        # self.loss = nn.L1Loss()
        self.loss = nn.MSELoss()
        self.train_dataset = train_dataset
        self.mse = nn.MSELoss()

    def train_dataloader(self):
        return DataLoader(self.train_dataset,
                          shuffle=False,
                          num_workers=4,
                          batch_size=self.hparams.batch_size,
                          pin_memory=True)

    def configure_optimizers(self):
        optimizer = torch.optim.Adam(self.parameters(), lr=self.hparams.learning_rate)
        scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=3, gamma=0.05)
        return [optimizer], [scheduler]

    def forward(self, x):
        # x = {'consumption': {'previous': torch.tensor(consumption_prev).float(),
        #                      'seasonal': torch.tensor(consumption_week).float()},
        #      'tourism': {'previous': torch.tensor(tourist_prev).float(),
        #                  'seasonal': torch.tensor(tourist_prev).float()}}
        consumption_seasonal = x['consumption']['seasonal']
        processed_consumption_seasonal = self.nn_consumption_seasonal(consumption_seasonal)
        consumption_prev = x['consumption']['previous']
        processed_consumption_prev = self.nn_consumption_prev(consumption_prev)
        processed_consumption = torch.cat([processed_consumption_seasonal, processed_consumption_prev])
        out_1 = self.nn_consumption(processed_consumption)
        # Tourists
        tourism_seasonal = x['tourism']['seasonal']
        processed_tourism_seasonal = self.nn_tourism_seasonal(tourism_seasonal)
        tourism_prev = x['tourism']['previous']
        processed_tourism_prev = self.nn_tourism_prev(tourism_prev)
        processed_tourism = torch.cat([processed_tourism_seasonal, processed_tourism_prev])
        out_2 = self.nn_tourism(processed_tourism)
        out_3 = torch.cat([out_1, out_2])
        y = self.nn_output(out_3)
        return y

    def validation_step(self, batch, batch_nb):
        x, y = batch
        y_hat = self.forward(x)
        return {'val_loss': self.loss(y_hat, y)}

    # def validation_end(self, outputs):
    #     avg_loss = torch.stack([x['val_loss'] for x in outputs]).mean()
    #     return {'avg_val_loss': avg_loss}

    def test_step(self, data_batch, batch_nb):
        x, y = data_batch
        y_pred = self(x)
        loss = self.loss(y_pred, y)
        output = dict({
            'test_loss': loss  # everything must be a tensor
        })
        return output

    def training_step(self, batch, batch_idx):
        x, y = batch
        y_pred = self(x)
        loss = self.loss(y_pred, y)
        mse = self.mse(y_pred, y)

        output = OrderedDict({
            'loss': loss,
            'mse': mse
        })
        return output

    def test_epoch_end(self, outputs):
        avg_loss = torch.stack([x['test_loss'] for x in outputs]).mean()
        results = {'log': {'avg_test_loss': avg_loss}}
        return results


if __name__ == '__main__':
    # Data
    folder = 'data/'
    data = get_feedin_df(folder)
    scaler_feed_in = StandardScaler()
    feed_in_scaled = scaler_feed_in.fit_transform(data)
    tourism_data = get_tourism_df(folder)
    scaler_tourism = StandardScaler()
    tourist_scaled = scaler_tourism.fit_transform(tourism_data)
    # # After scaling, a default model (only give 0) would give MSE error of 1
    # train_scaled_data, test_scaled_data = scaled_data[scaled_data.index <= pd.to_datetime('2020')], \
    #                                       scaled_data[scaled_data.index > pd.to_datetime('2020')]

    prev_days = 10
    next_days = 1  # 24 hours
    batch_size = 100
    W = 24 * 20
    train_dataset = SeriesDataset(feed_in_series=feed_in_scaled,
                                  tourist_series=tourist_scaled,
                                  prev_days=prev_days, next_days=next_days)
    # train_dataloader = DataLoader(dataset=train_dataset, batch_size=32, num_workers=4)
    model = ClassicNN(batch_size=batch_size, train_dataset=train_dataset)
    trainer = Trainer(max_epochs=1)  # , gpus=-1)  # For GPUs
    trainer.fit(model=model)

    # test_dataset = SeriesDataset(test_scaled_data, prev_seq=prev_seq, next_seq=next_seq)
    # test_dataloader = DataLoader(dataset=test_dataset, batch_size=batch_size, num_workers=4)
    # test_output = trainer.test(model=model, test_dataloaders=test_dataloader, verbose=True)
