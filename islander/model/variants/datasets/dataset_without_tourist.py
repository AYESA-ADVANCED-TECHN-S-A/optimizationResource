import torch
import pandas as pd
from islander.model.dataset_full import OwnDf


class OwnDfWithoutTourist(OwnDf):
    """
    Custom Dataframe.
    It serves as input to Dataset to extract data from
    dataframes.
    """
    def get_x(self, now):
        now = self.feed_in_series_hour.index[mode_index]
        # month, year = now.month, now.year
        consumption_prev, consumption_week, consumption_year = self.get_consumption(now=now)
        x = {'consumption': {'previous': torch.tensor(consumption_prev.values[:, 0]).float(),
                             'weekly': torch.tensor(consumption_week.values[:, 0]).float(),
                             'seasonal': torch.tensor(consumption_year.values[:, 0]).float()}}
        return x
