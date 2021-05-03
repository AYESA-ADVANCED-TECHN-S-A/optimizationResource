from torch import nn
import torch
from torch import functional as F
from torch.utils.data import Dataset, DataLoader
from pytorch_lightning import LightningModule, Trainer, metrics
from sklearn.model_selection import train_test_split
from islander.preprocess.scaler import StandardScaler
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
                 feedin_series: pd.Series,
                 tourist_series: pd.Series):
        # torch.tensor(full_series).float()
        self.feedin_series = feedin_series
        self.tourist_series = tourist_series
        self.prev_days = 10
        self.next_days = 1
        self.prev_weeks = 2
        self.prev_month = 3
        # Store feed_in series by 1 hour granularity:
        self.feedin_series_hour = self.get_series_hour()

    def get_series_hour(self):
        first_year = self.feedin_series.index[0].year
        last_year = self.feedin_series.index[-1].year
        last_month = self.feedin_series.index[-1].month
        last_day = self.feedin_series.index[-1].day
        last_hour = self.feedin_series.index[-1].hour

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
                        mask = (self.feedin_series.index >= first_element) & (self.feedin_series.index < last_element)
                        avg_feed_in = np.mean(self.feedin_series[mask])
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
                    mask = (self.feedin_series.index >= first_element) & (self.feedin_series.index < last_element)
                    avg_feed_in = np.mean(self.feedin_series[mask])
                    # Store
                    new_dict['Date'].append(first_element)
                    new_dict['Feed-in'].append(avg_feed_in)
                    print()
        return pd.DataFrame(new_dict).set_index('Date')

    def __len__(self):
        len = len(self.feedin_series_hour.index) - 24
        print('Length of dataset is', len)
        return len

    def get_tourist(self, month, year):
        now = pd.to_datetime('-'.join([str(year), str(month)]), format='%Y-%m')
        start_date = now - pd.tseries.offsets.MonthBegin(self.prev_month)
        end_date = now
        mask_1 = (self.tourist_series.index >= start_date) & (self.feedin_series.index < now)
        mask_2 = now - pd.tseries.offsets.MonthBegin(12)  # Same month, last year
        return self.tourist_series[mask_1], self.tourist_series[mask_2]

    def get_prev(self, now):
        start_date = now
        end_date = now - pd.tseries.offsets.Day(self.prev_days)
        return self.feedin_series_hour

    def __getitem__(self, index):
        df = self.feedin_series_hour.iloc[index]
        df_index = df.index
        month, year = df_index.month, df_index.year
        tourist_prev, tourist_year = self.get_tourist(month, year)
        consumption = self.get_prev(now=df_index)
        return x, y


def get_feedin_df(folder=None, file='feed_in.csv'):
    """
    """
    if folder:
        path_file = os.path.join(folder, file)
    else:
        path_file = file
    df = pd.read_csv(path_file,
                     sep=';',
                     header=0,
                     index_col=0,
                     parse_dates=True)
    columns = df.columns
    series_dict = {columns[0]: df[columns[0]],
                   columns[1]: df[columns[1]]}
    return series_dict


def get_tourist_df(folder=None, file='tourist_2017.csv'):
    """
    """
    if folder:
        path_file = os.path.join(folder, file)
    else:
        path_file = file
    df = pd.read_csv(path_file,
                     sep=';',
                     header=0,
                     index_col=0,
                     parse_dates=True)
    return df


class ClassicNN(LightningModule):
    def __init__(self,
                 prev_seq: int,
                 next_seq: int,
                 train_dataset,
                 W=None,
                 batch_size=32):
        super().__init__()
        self._set_hparams({'batch_size': batch_size, 'learning_rate': 5e-3})
        self.layers_1 = nn.Sequential(nn.Linear(prev_seq, W),  # In
                                      nn.ReLU(True),
                                      nn.Linear(W, W),
                                      nn.ReLU(True),
                                      nn.Linear(W, W),
                                      nn.ReLU(True),
                                      nn.Linear(W, W),
                                      nn.ReLU(True),
                                      nn.Linear(W, next_seq),
                                      nn.Linear(next_seq, next_seq),  # Out
                                      )
        # self.layers_2 = nn.Sequential(nn.Linear(prev_seq, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, next_seq),
        #                               nn.Linear(next_seq, next_seq),
        #                               )
        # self.layers_3 = nn.Sequential(nn.Linear(prev_seq, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, next_seq),
        #                               nn.Linear(next_seq, next_seq),
        #                               )
        # self.layers_4 = nn.Sequential(nn.Linear(prev_seq, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, next_seq),
        #                               nn.Linear(next_seq, next_seq),
        #                               )
        # self.layers_5 = nn.Sequential(nn.Linear(prev_seq, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, W),
        #                               nn.ReLU(True),
        #                               nn.Linear(W, next_seq),
        #                               nn.Linear(next_seq, next_seq),
        #                               )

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
        y = self.layers_1(x)
        # y += self.layers_2(x)
        # y += self.layers_3(x)
        # y += self.layers_4(x)
        # y += self.layers_5(x)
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
    folder = '01_Data storage/experiment/'
    series_dict = get_pandas_series()
    print('Keys:', series_dict.keys())
    data = series_dict['Feed In']
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(data)
    # # After scaling, a default model (only give 0) would give MSE error of 1
    train_scaled_data, test_scaled_data = scaled_data[scaled_data.index <= pd.to_datetime('2020')], \
                                          scaled_data[scaled_data.index > pd.to_datetime('2020')]

    prev_seq = 30 * 24 * 4  # Days * hours * 4 (15 mins)
    next_seq = 1 * 24 * 4  # 24 hours
    W = (prev_seq + next_seq) // 2
    batch_size = 100

    train_dataset = SeriesDataset(train_scaled_data, prev_seq=prev_seq, next_seq=next_seq)
    # train_dataloader = DataLoader(dataset=train_dataset, batch_size=32, num_workers=4)
    model = ClassicNN(W=W, prev_seq=prev_seq, next_seq=next_seq,
                      batch_size=batch_size, train_dataset=train_dataset)
    trainer = Trainer(max_epochs=1)  # , gpus=-1)  # For GPUs
    trainer.fit(model=model)

    test_dataset = SeriesDataset(test_scaled_data, prev_seq=prev_seq, next_seq=next_seq)
    test_dataloader = DataLoader(dataset=test_dataset, batch_size=batch_size, num_workers=4)
    test_output = trainer.test(model=model, test_dataloaders=test_dataloader, verbose=True)
