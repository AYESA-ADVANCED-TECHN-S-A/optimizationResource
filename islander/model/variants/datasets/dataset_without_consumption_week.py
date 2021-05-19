import pandas as pd
import torch

from islander.model.dataset_full import OwnDf


class OwnDfWithoutConsumptionWeek(OwnDf):
    """
    Custom Dataframe.
    It serves as input to Dataset to extract data from
    dataframes.
    """
    def get_consumption(self, now):
        start_date = now - pd.tseries.offsets.Day(self.prev_days)
        mask_1 = (self.feed_in_series_hour.index >= start_date) & (self.feed_in_series_hour.index < now)
        consumption_prev = self.feed_in_series_hour[mask_1]
        start_date = now - pd.tseries.offsets.Day(365)
        end_date = now - pd.tseries.offsets.Day(365 - self.next_days)
        mask_2 = (self.feed_in_series_hour.index > start_date) & (self.feed_in_series_hour.index <= end_date)
        consumption_year = self.feed_in_series_hour[mask_2]
        return consumption_prev, consumption_year

    def get_x(self, now):
        month, year = now.month, now.year
        tourist_prev, tourist_year = self.get_tourist(month, year)
        consumption_prev, consumption_year = self.get_consumption(now=now)
        x = {'consumption': {'previous': torch.tensor(consumption_prev.values[:, 0]).float(),
                             'seasonal': torch.tensor(consumption_year.values[:, 0]).float()},
             'tourism': {'previous': torch.tensor(tourist_prev.values).float(),
                         'seasonal': torch.tensor(tourist_year.values).float()}}
        return x
