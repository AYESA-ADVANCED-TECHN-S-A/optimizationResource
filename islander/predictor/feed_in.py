from torch import nn
import torch
from torch.utils.data import DataLoader
from pytorch_lightning import LightningModule, Trainer, metrics
from sklearn.model_selection import train_test_split
from islander.preprocess.scaler import StandardScaler
from islander.preprocess.load import get_feedin_df, get_tourism_df
import os
from collections import OrderedDict
from islander.predictor.dataset import SeriesDataset


class TorchNN(LightningModule):
    def __init__(self,
                 train_dataset,
                 batch_size: int = 32,
                 scaler=None,
                 val_dataset=None):
        super().__init__()
        self._set_hparams({'batch_size': batch_size, 'learning_rate': 5e-4})
        W = 100
        self.nn_consumption_prev = nn.Sequential(
            nn.Linear(10 * 24, 2 * W),  # In
            nn.ReLU(True),
            nn.Linear(2 * W, W),
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
        )
        W = 50
        self.nn_consumption_seasonal = nn.Sequential(
            nn.Linear(24, W),
            nn.ReLU(True),
            nn.Linear(W, W),
            nn.ReLU(True),
            nn.Linear(W, W),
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
                                             )
        W = 4
        self.nn_tourism_seasonal = nn.Sequential(nn.Linear(1, W),
                                                 nn.ReLU(True),
                                                 )
        W = 10
        self.nn_tourism = nn.Sequential(nn.Linear(10, W),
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
                                      )

        self.train_dataset = train_dataset
        if val_dataset is not None:
            self.val_dataset = val_dataset
        # self.loss = nn.L1Loss()
        self.loss = nn.MSELoss()
        self.mse = nn.MSELoss()
        self.scaler = scaler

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
        optimizer = torch.optim.Adam(self.parameters(), lr=self.hparams.learning_rate)
        scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=3, gamma=0.05)
        return [optimizer], [scheduler]

    def forward(self, x):
        # x = {'consumption': {'previous': torch.tensor(consumption_prev).float(),
        #                      'seasonal': torch.tensor(consumption_week).float()},
        #      'tourism': {'previous': torch.tensor(tourist_prev).float(),
        #                  'seasonal': torch.tensor(tourist_prev).float()}}
        consumption_seasonal = x['consumption']['seasonal']
        # print('consumption_seasonal', consumption_seasonal.shape)
        processed_consumption_seasonal = self.nn_consumption_seasonal(consumption_seasonal)
        consumption_prev = x['consumption']['previous']
        # print('consumption_prev', consumption_prev.shape)
        processed_consumption_prev = self.nn_consumption_prev(consumption_prev)
        processed_consumption = torch.cat([processed_consumption_seasonal, processed_consumption_prev], -1)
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

        # Log metrics
        if self.scaler:
            y_pred_descaled = self.scaler.inverse_transform(y_pred)
            y_descaled = self.scaler.inverse_transform(y)
            unscaled_loss = self.loss(y_pred_descaled, y_descaled)
            self.log('train/unscaled_loss', unscaled_loss)
            output['unscaled'] = unscaled_loss

        return output

    def validation_step(self, batch, batch_nb):
        x, y = batch
        y_pred = self.forward(x)
        loss = self.loss(y_pred, y)
        output = {'val_loss': loss}
        self.log('val/loss', loss)

        # Log metrics
        if self.scaler:
            y_pred_descaled = self.scaler.inverse_transform(y_pred)
            y_descaled = self.scaler.inverse_transform(y)
            unscaled_loss = self.loss(y_pred_descaled, y_descaled)
            output['val_unscaled'] = unscaled_loss
            self.log('val/unscaled_loss', unscaled_loss)

        return output

    def validation_end(self, outputs):
        avg_loss = torch.stack([x['val_loss'] for x in outputs]).mean()
        output = {'avg_val_loss': avg_loss}
        if self.scaler:
            avg_unscaled = torch.stack([x['val_unscaled'] for x in outputs]).mean()
            output['avg_val_unscaled'] = avg_unscaled
        return output

    def test_step(self, data_batch, batch_nb):
        x, y = data_batch
        y_pred = self(x)
        loss = self.loss(y_pred, y)
        output = {'test/loss': loss}

        # Log metrics
        if self.scaler:
            y_pred_descaled = self.scaler.inverse_transform(y_pred)
            y_descaled = self.scaler.inverse_transform(y)
            unscaled_loss = self.loss(y_pred_descaled, y_descaled)
            output['test_unscaled'] = unscaled_loss
            self.log('test/unscaled_loss', unscaled_loss)
        return output

    def test_epoch_end(self, outputs):
        avg_loss = torch.stack([x['test_loss'] for x in outputs]).mean()
        output = {'log': {'avg_test_loss': avg_loss}}
        if self.scaler:
            avg_unscaled = torch.stack([x['val_unscaled'] for x in outputs]).mean()
            output['avg_val_unscaled'] = avg_unscaled
        return results

