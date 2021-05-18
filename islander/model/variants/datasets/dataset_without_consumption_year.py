import torch
import pandas as pd
from islander.model.dataset_full import OwnDf


class OwnDfWithoutConsumptionYear(OwnDf):
    """
    Custom Dataframe.
    It serves as input to Dataset to extract data from
    dataframes.
    """

    def __init__(self,
                 feed_in_series: pd.Series,
                 tourist_series: pd.Series,
                 prev_days: int = 10,
                 next_days: int = 1,
                 prev_weeks: int = 2,
                 prev_month: int = 3):
        super().__init__(feed_in_series=feed_in_series,
                         tourist_series=tourist_series,
                         prev_days=prev_days,
                         next_days=next_days,
                         prev_weeks=prev_weeks,
                         prev_month=prev_month)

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

    def get_x_y(self, index, mode):
        mode_index = self.get_full_index(mode)[index]
        mode_index += self.before
        df_index = self.feed_in_series_hour.index[mode_index]
        month, year = df_index.month, df_index.year
        tourist_prev, tourist_year = self.get_tourist(month, year)
        consumption_prev, consumption_week = self.get_consumption(now=df_index)
        x = {'consumption': {'previous': torch.tensor(consumption_prev.values[:, 0]).float(),
                             'weekly': torch.tensor(consumption_week.values[:, 0]).float()},
             'tourism': {'previous': torch.tensor(tourist_prev.values).float(),
                         'seasonal': torch.tensor(tourist_year.values).float()}}
        y = self.get_y(now=df_index)
        return x, y
