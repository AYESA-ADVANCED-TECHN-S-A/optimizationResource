import torch
from torch import nn
from .consumption import ConsumptionLayers
from .tourism import TourismLayers, PredictTourismLayers


class OutputLayers(nn.Module):
    w_output: int

    def __init__(self,
                 next_days: int = 1,
                 prev_days: int = 365,
                 prev_weeks: int = 1,
                 prev_years: int = 1,
                 prev_months: int = 12,
                 season: bool = True,
                 w: int = 24 * 2):
        super().__init__()
        self.w_output = w * next_days
        self.nn_tourism = TourismLayers(next_days=next_days,
                                        prev_months=prev_months,
                                        season=season)
        self.nn_consumption = ConsumptionLayers(next_days=next_days,
                                                prev_days=prev_days,
                                                prev_weeks=prev_weeks,
                                                prev_years=prev_years)
        input_neurons = self.nn_tourism.w_tourism + self.nn_consumption.w_consumption
        self.nn_output = nn.Sequential(nn.Linear(input_neurons, self.w_output),
                                       nn.ReLU(True),
                                       nn.Linear(self.w_output, next_days * 24),
                                       )

    def forward(self, x):
        """
        x is a dict with:
            - 'consumption'
            - 'tourism'
        """
        out_1 = self.nn_consumption(x.get('consumption', dict()))
        out_2 = self.nn_tourism(x.get('tourism', dict()))
        out_3 = torch.cat([out_1, out_2], -1)
        return {'consumption': self.nn_output(out_3)}


class PredictTourismOutputLayers(OutputLayers):
    def __init__(self,
                 next_days: int = 1,
                 prev_days: int = 365,
                 prev_weeks: int = 1,
                 prev_years: int = 1,
                 prev_months: int = 12,
                 season: bool = True,
                 w: int = 24 * 2):
        super().__init__(next_days=next_days,
                         prev_days=prev_days,
                         prev_weeks=prev_weeks,
                         prev_years=prev_years,
                         prev_months=prev_months,
                         season=season,
                         w=w)
        self.nn_tourism = PredictTourismLayers(next_days=next_days,
                                               prev_months=prev_months,
                                               season=season)
        input_neurons = 1 + self.nn_consumption.w_consumption
        self.nn_output = nn.Sequential(nn.Linear(input_neurons, self.w_output),
                                       nn.ReLU(True),
                                       nn.Linear(self.w_output, next_days * 24),
                                       )

    def forward(self, x):
        y_consumption = self.nn_consumption(x.get('consumption', dict()))
        y_tourism = self.nn_tourism(x.get('tourism', dict()))
        tourism_now = y_tourism[:, -1].unsqueeze(-1)

        # # Concatenate and output
        out_3 = torch.cat([y_consumption, tourism_now], -1)
        y_consumption_final = self.nn_output(out_3)

        return {'consumption': y_consumption_final,
                'tourism': y_tourism}
