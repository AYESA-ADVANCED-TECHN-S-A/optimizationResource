from torch.nn import MSELoss
import torch
from islander.preprocess.scaler import Scaler


class KWHLoss(MSELoss):
    """
    Since Mean Squared Error can be understand as a margin of error,

        real_prediction = prediction +- sqrt(MSE),

    this loss unscaling the prediction, calculates MSE and then applies the sqrt.
    """
    def __init__(self, scaler: Scaler):
        super().__init__()
        self.inverse_transform = scaler.inverse_transform
        self.mse = super().forward

    def forward(self, input, target):
        unscaled_input = self.inverse_transform(input)
        unscaled_target = self.inverse_transform(target)
        mse_error = self.mse(unscaled_input,
                             unscaled_target)
        kwh_error = torch.sqrt(mse_error)
        return kwh_error


class HouseMSELoss(KWHLoss):
    """
    Approximately, a house consumes 1.5Kw as average.
    This metric is the error of energy, expressed
    in average consumption in a house during a day.
    """
    hours_per_day: float = 24.0

    def __init__(self, scaler: Scaler, avg_house_power: float = 1.5):
        super().__init__(scaler=scaler)
        self.avg_house_consumption = self.hours_per_day * avg_house_power

    def forward(self, input, target):
        kwh_error = super().forward(input=input,
                                    target=target)
        return kwh_error / self.avg_house_consumption


loss_dict = {
    'mse': MSELoss,
    'house_loss': HouseMSELoss,
    'kwh_loss': KWHLoss,
}
