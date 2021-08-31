import torch
from islander.model.consumption.consumption_full import TorchNN
from islander.model.consumption.metric.loss import loss_dict
from islander.model.consumption.layer.output import PredictTourismOutputLayers


class TorchNNPredictTourism(TorchNN):
    def __init__(self,
                 train_dataset=None,
                 prev_days: int = 10,
                 next_days: int = 1,
                 prev_weeks: int = 1,
                 prev_months: int = 12,
                 prev_years: int = 1,
                 batch_size: int = 32,
                 scaler=None,
                 val_dataset=None):
        super().__init__(train_dataset=train_dataset,
                         prev_days=prev_days,
                         next_days=next_days,
                         prev_weeks=prev_weeks,
                         prev_months=prev_months,
                         prev_years=prev_years,
                         batch_size=batch_size,
                         scaler=scaler,
                         val_dataset=val_dataset)
        # self._set_hparams({'batch_size': batch_size, 'learning_rate': 5e-3})
        self.loss = loss_dict['ensemble_mse']()
        self.layers = PredictTourismOutputLayers(next_days=next_days,
                                                 prev_days=prev_days,
                                                 prev_weeks=prev_weeks,
                                                 prev_years=prev_years,
                                                 prev_months=prev_months,
                                                 season=True)

    def validation_step(self, batch, batch_nb):
        x, y = batch
        y_pred = self.forward(x)
        loss = self.loss(y_pred, y)
        output = {'val_loss': loss}
        self.log('val/loss', loss)
        # print('ensemble parameter =', torch.clamp(self.loss.alpha, min=0.0, max=1.0))
        # Scaled metrics
        if self.scaler:
            kwh_error = self.kwh_loss(y_pred, y)
            output['val_kwh_error'] = kwh_error
            self.log('val/kwh_error', kwh_error)
            house_error = self.house_loss(y_pred, y)
            output['val_house_error'] = house_error
            self.log('val/house_error', house_error)

        return output

    def test_step(self, data_batch, batch_nb):
        x, y = data_batch
        y_pred = self(x)
        loss = self.loss(y_pred, y)
        output = {'test_loss': loss}
        self.log('test/loss', loss)
        alpha = torch.clamp(self.loss.alpha, min=0.0, max=1.0)
        self.log('alpha', alpha)
        output['alpha'] = alpha
        # Scaled metrics
        if self.scaler:
            kwh_error = self.kwh_loss(y_pred, y)
            output['test_kwh_error'] = kwh_error
            self.log('test/kwh_error', kwh_error)
            house_error = self.house_loss(y_pred, y)
            output['test_house_error'] = house_error
            self.log('test/house_error', house_error)
        return output
