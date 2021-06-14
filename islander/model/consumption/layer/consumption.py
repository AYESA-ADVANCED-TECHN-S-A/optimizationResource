import torch
from torch import nn
from .empty import EmptyLayer


class ConsumptionPrev(nn.Module):
    def __init__(self,
                 prev_days: int = 365,
                 next_days: int = 1,
                 w: int = 100):
        super().__init__()
        self.w_prev = w * next_days
        self.layers = nn.Sequential(
            nn.Linear(prev_days * 24, 2 * self.w_prev),
            nn.ReLU(True),
            nn.Linear(2 * self.w_prev, self.w_prev),
            nn.ReLU(True),
            nn.Linear(self.w_prev, self.w_prev),
            nn.ReLU(True),
        )

    def forward(self, x):
        return self.layers(x)


class ConsumptionWeek(nn.Module):
    def __init__(self,
                 prev_weeks: int = 1,
                 next_days: int = 1,
                 w: int = 50):
        super().__init__()
        self.w_week = w * next_days
        self.layers = nn.Sequential(
            nn.Linear(prev_weeks * 24, 2 * self.w_week),
            nn.ReLU(True),
            nn.Linear(2 * self.w_week, self.w_week),
            nn.ReLU(True),
            nn.Linear(self.w_week, self.w_week),
            nn.ReLU(True),
            nn.Linear(self.w_week, self.w_week),
            nn.ReLU(True),
        )

    def forward(self, x):
        return self.layers(x)


class ConsumptionYear(nn.Module):
    def __init__(self,
                 prev_years: int = 1,
                 next_days: int = 1,
                 w: int = 50):
        super().__init__()
        self.w_year = w * next_days
        self.layers = nn.Sequential(
            nn.Linear(prev_years * 24, 2 * self.w_year),
            nn.ReLU(True),
            nn.Linear(2 * self.w_year, self.w_year),
            nn.ReLU(True),
            nn.Linear(self.w_year, self.w_year),
            nn.ReLU(True),
            nn.Linear(self.w_year, self.w_year),
            nn.ReLU(True),
        )
    
    def forward(self, x):
        return self.layers(x)


class ConsumptionLayers(nn.Module):
    w_prev: int
    w_week: int
    w_year: int

    def __init__(self,
                 next_days: int = 1,
                 prev_days: int = 365,
                 prev_weeks: int = 1,
                 prev_years: int = 1,
                 w: int = 50):
        super().__init__()
        if prev_days != 0:
            self.layers_prev = ConsumptionPrev(next_days=next_days,
                                               prev_days=prev_days)
            self.w_prev = self.layers_prev.w_prev
        else:
            self.layers_prev = EmptyLayer()
            self.w_prev = 0
        
        if prev_weeks != 0:
            self.layers_week = ConsumptionWeek(next_days=next_days,
                                               prev_weeks=prev_weeks)
            self.w_week = self.layers_week.w_week
        else:
            self.layers_week = EmptyLayer()
            self.w_week = 0

        if prev_years != 0:
            self.layers_year = ConsumptionYear(next_days=next_days,
                                               prev_years=prev_years)
            self.w_year = self.layers_year.w_year
        else:
            self.layers_year = EmptyLayer()
            self.w_year = 0
        
        self.w_consumption = w * next_days
        self.nn_consumption = nn.Sequential(
            nn.Linear(self.w_prev + self.w_week + self.w_year,
                      2 * self.w_consumption),
            nn.ReLU(True),
            nn.Linear(2 * self.w_consumption, self.w_consumption),
            nn.ReLU(True),
            nn.Linear(self.w_consumption, self.w_consumption),
            nn.ReLU(True),
            nn.Linear(self.w_consumption, self.w_consumption),
            nn.ReLU(True),
        )

    def forward(self, x_consumption: dict):
        """
        x_consumption is a dict with keys:
            - 'previous': previous days.
            - 'year': number of previous years.
            - 'week': number of previous weeks
        """
        # consumption_prev = x_consumption['previous']
        consumption_prev = x_consumption.get('previous', torch.empty(0))
        processed_consumption_prev = self.layers_prev(consumption_prev)

        # consumption_weekly = x_consumption['week']
        consumption_week = x_consumption.get('week', torch.empty(0))
        processed_consumption_week = self.layers_week(consumption_week)

        # consumption_seasonal = x_consumption['year']
        consumption_year = x_consumption.get('year', torch.empty(0))
        processed_consumption_seasonal = self.layers_year(consumption_year)

        processed_consumption = torch.cat(
            [processed_consumption_seasonal,
             processed_consumption_week,
             processed_consumption_prev],
            -1)
        return self.nn_consumption(processed_consumption)
