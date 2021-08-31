from torch import nn
import torch
from torch.utils.data import DataLoader, Dataset
from pytorch_lightning import LightningModule
from islander.util.lr import get_learning_rate
from islander.model.consumption.metric.loss import loss_dict
from islander.model.consumption.dataset.dataset_full import DfWrapper
from islander.model.consumption.layer.output import OutputLayers


class TorchNN(LightningModule):
    train_dataset: Dataset
    df_wrapper: DfWrapper
    scaler = None
    val_dataset = None
    loss: nn.Module
    kwh_loss: nn.Module
    house_loss: nn.Module

    def __init__(self,
                 train_dataset=None,
                 prev_days: int = 10,
                 next_days: int = 1,
                 prev_weeks: int = 1,
                 prev_months: int = 3,
                 prev_years: int = 1,
                 batch_size: int = 100,
                 scaler=None,
                 val_dataset=None
                 ):
        super().__init__()
        self._set_hparams({'batch_size': batch_size, 'learning_rate': 5e-4})
        self.layers = OutputLayers(next_days=next_days,
                                   prev_days=prev_days,
                                   prev_weeks=prev_weeks,
                                   prev_years=prev_years,
                                   prev_months=prev_months,
                                   season=True
                                   )

        self.set_dataset(train_dataset=train_dataset,
                         val_dataset=val_dataset,
                         scaler=scaler)

        self.set_loss()
        self.save_hyperparameters()

    def set_dataset(self, train_dataset, val_dataset=None, scaler=None):
        self.train_dataset = train_dataset
        self.scaler = scaler
        if val_dataset is not None:
            self.val_dataset = val_dataset

    def set_loss(self):
        """
        Set the loss and the metrics.
        """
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
        return self.layers(x)
        # return {'consumption': y_consumption}

    def training_step(self, batch, batch_idx):
        x, y = batch
        y_pred = self(x)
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

            # # Graph of a day
            # x, y = self.val_dataset.__getitem__(0)
            # y = y['consumption']
            # y = self.scaler.inverse_transform(y.detach().clone())
            # y_pred = self(x)['consumption']
            # y_pred = self.scaler.inverse_transform(y_pred.detach().clone())
            # hours = torch.arange(y.shape[0])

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

            # # Wandb table
            # real_data = [[x, y, "real"] for (x, y) in zip(hours, y)]
            # pred_data = [[x, y_pred, "pred"] for (x, y_pred) in zip(hours, y_pred)]
            # table_data = wandb.Table(data=[element for lis in [real_data, pred_data] for element in lis],
            #                          columns=["hours", "consumption", "category"])
            # self.log("prediction", wandb.plot.line(table_data,
            #                                        "hours", "consumption"))

            # # Unique table
            # real_pred_data = [[x_t, y_pred_t, y_t] for (x_t, y_pred_t, y_t) in zip(hours, y_pred, y)]
            # real_pred_table = wandb.Table(data=real_pred_data, columns=["hours",
            # "pred_consumption", "real_consumption"])
            # self.log("real_data", real_pred_table)
