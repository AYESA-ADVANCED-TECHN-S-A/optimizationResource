import torch
import pandas as pd
from islander.model.dataset_full import OwnDf


class OwnDfWithoutConsumptionYear(OwnDf):
    """
    Custom Dataframe.
    It serves as input to Dataset to extract data from
    dataframes.
    """
    def get_consumption(self, now):
        start_date = now - pd.tseries.offsets.Day(self.prev_days)
        mask_1 = (self.feed_in_series_hour.index >= start_date) & (self.feed_in_series_hour.index < now)
        consumption_prev = self.feed_in_series_hour[mask_1]
        # Same day to predict, but last week
        start_date = now - pd.tseries.offsets.Day(7)
        end_date = now - pd.tseries.offsets.Day(7 - self.next_days)
        mask_2 = (self.feed_in_series_hour.index > start_date) & (self.feed_in_series_hour.index <= end_date)
        consumption_week = self.feed_in_series_hour[mask_2]
        return consumption_prev, consumption_week

    def get_x(self, now):
        month, year = now.month, now.year
        tourist_prev, tourist_year = self.get_tourist(month, year)
        consumption_prev, consumption_week = self.get_consumption(now=now)
        x = {'consumption': {'previous': torch.tensor(consumption_prev.values[:, 0]).float(),
                             'weekly': torch.tensor(consumption_week.values[:, 0]).float()},
             'tourism': {'previous': torch.tensor(tourist_prev.values).float(),
                         'seasonal': torch.tensor(tourist_year.values).float()}}
        return x
