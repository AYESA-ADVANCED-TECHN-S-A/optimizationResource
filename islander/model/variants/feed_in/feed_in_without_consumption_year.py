from torch import nn
import torch
from islander.metric.loss import loss_dict
from islander.model.feed_in_full import TorchNN


def get_learning_rate(optimizer):
    """
    Get the learning rate.
    """
    for param_group in optimizer.param_groups:
        return param_group['lr']


class TorchNNWithoutConsumptionYear(TorchNN):
    def __init__(self,
                 train_dataset=None,
                 prev_days: int = 10,
                 next_days: int = 1,
                 prev_weeks: int = 1,
                 prev_months: int = 3,
                 prev_year: int = 1,
                 batch_size: int = 32,
                 scaler=None,
                 val_dataset=None,
                 loss='mse'):
        super().__init__(train_dataset=train_dataset,
                         prev_days=prev_days,
                         next_days=next_days,
                         prev_weeks=prev_weeks,
                         prev_months=prev_months,
                         prev_year=prev_year,
                         batch_size=batch_size,
                         scaler=scaler,
                         val_dataset=val_dataset,
                         loss=loss)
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
        W = 190
        self.nn_consumption = nn.Sequential(
            nn.Linear(150, W),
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
        self.loss = loss_dict['mse']()
        if self.scaler:
            self.kwh_loss = loss_dict['kwh_loss'](self.scaler)
            self.house_loss = loss_dict['house_loss'](self.scaler)

    def forward(self, x):
        consumption_weekly = x['consumption']['weekly']
        processed_consumption_weekly = self.nn_consumption_weekly(consumption_weekly)
        consumption_prev = x['consumption']['previous']
        processed_consumption_prev = self.nn_consumption_prev(consumption_prev)
        processed_consumption = torch.cat([processed_consumption_weekly, processed_consumption_prev], -1)
        out_1 = self.nn_consumption(processed_consumption)
        # Tourists
        tourism_seasonal = x['tourism']['seasonal']
        processed_tourism_seasonal = self.nn_tourism_seasonal(tourism_seasonal)
        tourism_prev = x['tourism']['previous']
        processed_tourism_prev = self.nn_tourism_prev(tourism_prev)
        processed_tourism = torch.cat([processed_tourism_seasonal, processed_tourism_prev], -1)
        out_2 = self.nn_tourism(processed_tourism)
        out_3 = torch.cat([out_1, out_2], -1)

        y = self.nn_output(out_3)
        y[torch.isnan(y)] = 0.0
        return y
