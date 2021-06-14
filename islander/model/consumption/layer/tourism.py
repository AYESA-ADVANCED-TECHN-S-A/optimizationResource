import torch
from torch import nn
from .empty import EmptyLayer


class TourismLayers(nn.Module):
    w_tourism: int 

    def __init__(self,
                 next_days: int = 1,
                 prev_months: int = 12,
                 season: bool = True,
                 w: int = 10):
        super().__init__()
        if prev_months != 0:
            self.w_tourism = w * next_days
            input_neurons = prev_months - 2
            if season is True:
                input_neurons += 1
            self.nn_tourism = nn.Sequential(nn.Linear(input_neurons, 2 * self.w_tourism),
                                            nn.ReLU(True),
                                            nn.Linear(2 * self.w_tourism, self.w_tourism),
                                            nn.ReLU(True),
                                            nn.Linear(self.w_tourism, self.w_tourism),
                                            nn.ReLU(True),
                                            nn.Linear(self.w_tourism, self.w_tourism),
                                            nn.ReLU(True),
                                            )
        else:
            self.nn_tourism = EmptyLayer()
            self.w_tourism = 0

    def forward(self, x_tourism):
        """
        x is a dictionary, with keys:
            - previous
            - seasonal
        """
        tourism_seasonal = x_tourism.get('seasonal', torch.empty(0))
        tourism_prev = x_tourism.get('previous', torch.empty(0))
        tourism = torch.cat([tourism_seasonal, tourism_prev], -1)
        return self.nn_tourism(tourism)


class PredictTourismLayers(nn.Module):
    w_tourism: int

    def __init__(self,
                 next_days: int = 1,
                 prev_months: int = 12,
                 season: bool = True,
                 w: int = 10):
        super().__init__()
        if prev_months == 0:
            raise ValueError('You can\'t assign prev_months = 0 and predict_tourism = True')
        else:
            self.w_tourism = w * next_days
            input_neurons = prev_months - 2
            if season is True:
                input_neurons += 1
            self.nn_tourism = nn.Sequential(nn.Linear(input_neurons, 2 * self.w_tourism),
                                            nn.ReLU(True),
                                            nn.Linear(2 * self.w_tourism, self.w_tourism),
                                            nn.ReLU(True),
                                            nn.Linear(self.w_tourism, self.w_tourism),
                                            nn.ReLU(True),
                                            nn.Linear(self.w_tourism, self.w_tourism),
                                            nn.ReLU(True),
                                            nn.Linear(self.w_tourism, 3),
                                            )

    def forward(self, x_tourism):
        """
        x is a dictionary, with keys:
            - previous
            - seasonal
        """
        tourism_seasonal = x_tourism.get('seasonal', torch.empty(0))
        tourism_prev = x_tourism.get('previous', torch.empty(0))
        tourism = torch.cat([tourism_seasonal, tourism_prev], -1)
        return self.nn_tourism(tourism)
