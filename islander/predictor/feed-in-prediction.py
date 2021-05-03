from torch import nn
import torch
from torch import functional as F
from torch.utils.data import Dataset, DataLoader
from pytorch_lightning import LightningModule, Trainer, metrics
from sklearn.model_selection import train_test_split
from islander.preprocess.scaler import StandardScaler
from islander.preprocess.load import get_feedin_df, get_tourism_df
import os
from collections import OrderedDict
from islander.predictor.dataset import SeriesDataset


class ClassicNN(LightningModule):
    def __init__(self,
                 train_dataset,
                 batch_size=32):
        super().__init__()
        self._set_hparams({'batch_size': batch_size, 'learning_rate': 5e-4})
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
        W = 4
        self.nn_tourism_seasonal = nn.Sequential(nn.Linear(1, W),
                                                 nn.ReLU(True),
                                                 nn.Linear(W, W),
                                                 nn.ReLU(True),
                                                 )
        W = 10
        self.nn_tourism = nn.Sequential(nn.Linear(10, W),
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

        self.loss = nn.L1Loss()
        # self.loss = nn.MSELoss()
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
        assert y_pred.shape == y.shape
        loss = self.loss(y_pred, y)

        output = OrderedDict({
            'loss': loss,
            'mse': self.mse(y_pred, y)
        })
        return output

    def test_epoch_end(self, outputs):
        avg_loss = torch.stack([x['test_loss'] for x in outputs]).mean()
        results = {'log': {'avg_test_loss': avg_loss}}
        return results


if __name__ == '__main__':
    print('From here, I can see', os.listdir())
    print()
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
    batch_size = 500
    W = 24 * 20
    train_dataset = SeriesDataset(feed_in_series=feed_in_scaled,
                                  tourist_series=tourist_scaled,
                                  prev_days=prev_days, next_days=next_days)
    # train_dataloader = DataLoader(dataset=train_dataset, batch_size=32, num_workers=4)
    model = ClassicNN(batch_size=batch_size, train_dataset=train_dataset)
    trainer = Trainer(max_epochs=10)  # , gpus=-1)  # For GPUs
    trainer.fit(model=model)

    # test_dataset = SeriesDataset(test_scaled_data, prev_seq=prev_seq, next_seq=next_seq)
    # test_dataloader = DataLoader(dataset=test_dataset, batch_size=batch_size, num_workers=4)
    # test_output = trainer.test(model=model, test_dataloaders=test_dataloader, verbose=True)
