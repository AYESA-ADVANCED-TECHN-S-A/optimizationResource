from torch import nn
import torch
from torch.utils.data import DataLoader
from pytorch_lightning import LightningModule, Trainer, metrics
from sklearn.model_selection import train_test_split
from islander.preprocess.scaler import StandardScaler
from islander.preprocess.load import get_feedin_df, get_tourism_df
import os
from collections import OrderedDict
from islander.model.dataset_full import SeriesDataset
from islander.metric.loss import loss_dict
import wandb
import matplotlib.pyplot as plt


def get_learning_rate(optimizer):
    """
    Get the learning rate.
    """
    for param_group in optimizer.param_groups:
        return param_group['lr']


class TorchNN(LightningModule):
    def __init__(self,
                 train_dataset,
                 prev_days: int = 10,
                 next_days: int = 1,
                 prev_weeks: int = 1,
                 prev_months: int = 3,
                 prev_year: int = 1,
                 batch_size: int = 32,
                 scaler=None,
                 val_dataset=None,
                 loss='mse'):
        super().__init__()
        self._set_hparams({'batch_size': batch_size, 'learning_rate': 5e-4})
        W = 100
        self.nn_consumption_prev = nn.Sequential(
            nn.Linear(prev_days * 24, 2 * W),  # In
            nn.ReLU(True),
            nn.Linear(2 * W, W),
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
        )
        W = 50
        self.nn_consumption_weekly = nn.Sequential(
            nn.Linear(prev_weeks * 24, 2 * W),
            nn.ReLU(True),
            nn.Linear(2 * W, W),
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
        )
        W = 50
        self.nn_consumption_seasonal = nn.Sequential(
            nn.Linear(prev_year * 24, 2 * W),
            nn.ReLU(True),
            nn.Linear(2 * W, W),
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
        )
        W = 190
        self.nn_consumption = nn.Sequential(
            nn.Linear(200, W),
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
        )
        W = 6
        self.nn_tourism_prev = nn.Sequential(nn.Linear(prev_months, 2 * W),
                                             nn.ReLU(True),
                                             nn.Linear(2 * W, W),
                                             nn.ReLU(True),
                                             )
        W = 4
        self.nn_tourism_seasonal = nn.Sequential(nn.Linear(1, 2 * W),
                                                 nn.ReLU(True),
                                                 nn.Linear(2 * W, W),
                                                 nn.ReLU(True),
                                                 )
        W = 10
        self.nn_tourism = nn.Sequential(nn.Linear(10, 2 * W),
                                        nn.ReLU(True),
                                        nn.Linear(2 * W, W),
                                        nn.ReLU(True),
                                        )
        W = 100
        self.nn_output = nn.Sequential(nn.Linear(200, 2 * W),
                                      nn.ReLU(True),
                                      nn.Linear(2 * W, W),
                                      nn.ReLU(True),
                                      nn.Linear(W, W),
                                      nn.ReLU(True),
                                      nn.Linear(W, next_days * 24),
                                      )

        self.train_dataset = train_dataset
        if val_dataset is not None:
            self.val_dataset = val_dataset
        self.scaler = scaler
        # LOSS
        # self.loss = nn.L1Loss()
        self.loss = loss_dict['mse']()
        if self.scaler:
            self.kwh_loss = loss_dict['kwh_loss'](self.scaler)
            self.house_loss = loss_dict['house_loss'](self.scaler)

    def train_dataloader(self):
        return DataLoader(self.train_dataset,
                          shuffle=True,
                          num_workers=4,
                          batch_size=self.hparams.batch_size,
                          pin_memory=True)

    def val_dataloader(self):
        return DataLoader(self.val_dataset,
                          shuffle=False,
                          num_workers=4,
                          batch_size=self.hparams.batch_size,  # validate one image (H*W rays) at a time
                          pin_memory=True)

    def configure_optimizers(self):
        self.optimizer = torch.optim.Adam(self.parameters(), lr=self.hparams.learning_rate)
        self.scheduler = torch.optim.lr_scheduler.StepLR(self.optimizer, step_size=3, gamma=0.05)
        return [self.optimizer], [self.scheduler]

    def forward(self, x):
        # x = {'consumption': {'previous': torch.tensor(consumption_prev.values[:, 0]).float(),
        #                      'weekly': torch.tensor(consumption_week.values[:, 0]).float(),
        #                      'seasonal': torch.tensor(consumption_year.values[:, 0]).float()},
        #      'tourism': {'previous': torch.tensor(tourist_prev).float(),
        #                  'seasonal': torch.tensor(tourist_year).float()}}
        consumption_seasonal = x['consumption']['seasonal']
        # print('consumption_seasonal', consumption_seasonal.shape)
        processed_consumption_seasonal = self.nn_consumption_seasonal(consumption_seasonal)
        consumption_weekly = x['consumption']['weekly']
        # print('consumption_weekly', consumption_weekly.shape)
        processed_consumption_weekly = self.nn_consumption_weekly(consumption_weekly)
        consumption_prev = x['consumption']['previous']
        # print('consumption_prev', consumption_prev.shape)
        processed_consumption_prev = self.nn_consumption_prev(consumption_prev)
        processed_consumption = torch.cat([processed_consumption_seasonal, processed_consumption_weekly, processed_consumption_prev], -1)
        # print('processed_consumption', processed_consumption.shape)
        out_1 = self.nn_consumption(processed_consumption)
        # Tourists
        tourism_seasonal = x['tourism']['seasonal']
        # print('tourism_seasonal', tourism_seasonal.shape)
        processed_tourism_seasonal = self.nn_tourism_seasonal(tourism_seasonal)
        tourism_prev = x['tourism']['previous']
        # print('tourism_prev', tourism_prev.shape)
        processed_tourism_prev = self.nn_tourism_prev(tourism_prev)
        processed_tourism = torch.cat([processed_tourism_seasonal, processed_tourism_prev], -1)
        # print('processed_tourism', processed_tourism.shape)
        out_2 = self.nn_tourism(processed_tourism)
        out_3 = torch.cat([out_1, out_2], -1)
        y = self.nn_output(out_3)
        y[torch.isnan(y)] = 0.0
        return y

    def training_step(self, batch, batch_idx):
        x, y = batch
        y_pred = self(x)
        assert y_pred.shape == y.shape
        loss = self.loss(y_pred, y)
        output = {'loss': loss}
        # Log training loss
        self.log('train/loss', loss)
        self.log('lr', get_learning_rate(self.optimizer))

        # Scaled metrics
        if self.scaler:
            kwh_error = self.kwh_loss(y_pred, y)
            output['train_kwh_error'] = kwh_error
            self.log('train/kwh_error', kwh_error)
            house_error = self.house_loss(y_pred, y)
            output['train_house_error'] = house_error
            self.log('train/house_error', house_error)

        return output

    def validation_step(self, batch, batch_nb):
        x, y = batch
        y_pred = self.forward(x)
        loss = self.loss(y_pred, y)
        output = {'val_loss': loss}
        self.log('val/loss', loss)

        # Scaled metrics
        if self.scaler:
            kwh_error = self.kwh_loss(y_pred, y)
            output['val_kwh_error'] = kwh_error
            self.log('val/kwh_error', kwh_error)
            house_error = self.house_loss(y_pred, y)
            output['val_house_error'] = house_error
            self.log('val/house_error', house_error)

        return output

    def validation_end(self, outputs):
        avg_loss = torch.stack([x['val_loss'] for x in outputs]).mean()
        output = {'avg_val_loss': avg_loss}
        if self.scaler:
            avg_kwh_error = torch.stack([x['val_kwh_error'] for x in outputs]).mean()
            output['log']['avg_val_kwh_error'] = avg_kwh_error
            avg_house_error = torch.stack([x['val_house_error'] for x in outputs]).mean()
            output['log']['avg_val_house_error'] = avg_house_error
        return output

    def test_step(self, data_batch, batch_nb):
        x, y = data_batch
        y_pred = self(x)
        loss = self.loss(y_pred, y)
        output = {'test_loss': loss}
        self.log('test/loss', loss)

        # Scaled metrics
        if self.scaler:
            kwh_error = self.kwh_loss(y_pred, y)
            output['test_kwh_error'] = kwh_error
            self.log('test/kwh_error', kwh_error)
            house_error = self.house_loss(y_pred, y)
            output['test_house_error'] = house_error
            self.log('test/house_error', house_error)
        return output

    def test_epoch_end(self, outputs):
        avg_loss = torch.stack([x['test_loss'] for x in outputs]).mean()
        self.log('avg_test_loss', avg_loss)
        if self.scaler:
            avg_kwh_error = torch.stack([x['test_kwh_error'] for x in outputs]).mean()
            self.log('avg_test_kwh_error', avg_kwh_error)
            avg_house_error = torch.stack([x['test_house_error'] for x in outputs]).mean()
            self.log('avg_test_house_error', avg_house_error)
            # Graph of a day
            x, y = self.val_dataset.__getitem__(0)
            y = self.scaler.inverse_transform(y.detach().clone())
            y_pred = self(x)
            y_pred = self.scaler.inverse_transform(y_pred.detach().clone())
            hours = torch.arange(y.shape[0])

            # # Matplotlib
            # plt.figure(1)
            # plt.plot(hours, y)
            # plt.ylabel("Real consumption")
            # self.log("chart/consumption", plt)
            #
            # plt.figure(2)
            # plt.plot(hours, y_pred)
            # plt.ylabel("Pred consumption")
            # self.log("chart/consumption", plt)

            # # Wandb plotting
            # real_data = [[x, y] for (x, y) in zip(hours, y)]
            # pred_data = [[x, y_pred] for (x, y_pred) in zip(hours, y_pred)]
            # real_table = wandb.Table(data=real_data, columns=["hours", "consumption"])
            # self.log("real_data", wandb.plot.line(real_table,
            #                                       "hours", "consumption",
            #                                       title="Real consumption"))
            # pred_table = wandb.Table(data=pred_data, columns=["hours", "consumption"])
            # self.log("pred_data", wandb.plot.line(pred_table,
            #                                       "hours", "y",
            #                                       title="Pred consumption"))

            # Wandb table
            real_data = [[x, y, "real"] for (x, y) in zip(hours, y)]
            pred_data = [[x, y_pred, "pred"] for (x, y_pred) in zip(hours, y_pred)]
            table_data = wandb.Table(data=[element for lis in [real_data, pred_data] for element in lis],
                                     columns=["hours", "consumption", "category"])
            self.log("prediction", wandb.plot.line(table_data,
                                                   "hours", "consumption"))

            # # Unique table
            # real_pred_data = [[x_t, y_pred_t, y_t] for (x_t, y_pred_t, y_t) in zip(hours, y_pred, y)]
            # real_pred_table = wandb.Table(data=real_pred_data, columns=["hours", "pred_consumption", "real_consumption"])
            # self.log("real_data", real_pred_table)
