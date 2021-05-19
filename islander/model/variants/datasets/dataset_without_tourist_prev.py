import torch
import pandas as pd

from islander.model.dataset_full import OwnDf


class OwnDfWithoutTouristPrev(OwnDf):
    """
    Custom Dataframe.
    It serves as input to Dataset to extract data from
    dataframes.
    """
    def get_tourist(self, month, year):
        now = pd.to_datetime('-'.join([str(year), str(month)]), format='%Y/%m')
        start_date = now - pd.tseries.offsets.MonthBegin(12)
        end_date = now - pd.tseries.offsets.MonthBegin(11)
        mask = (self.tourist_series.index >= start_date) & (self.tourist_series.index < end_date)
        return self.tourist_series[mask]

    def get_x(self, now):
        month, year = now.month, now.year
        tourist_year = self.get_tourist(month, year)
        consumption_prev, consumption_week, consumption_year = self.get_consumption(now=now)
        x = {'consumption': {'previous': torch.tensor(consumption_prev.values[:, 0]).float(),
                             'weekly': torch.tensor(consumption_week.values[:, 0]).float(),
                             'seasonal': torch.tensor(consumption_year.values[:, 0]).float()},
             'tourism': {'seasonal': torch.tensor(tourist_year.values).float()}}
        return x
