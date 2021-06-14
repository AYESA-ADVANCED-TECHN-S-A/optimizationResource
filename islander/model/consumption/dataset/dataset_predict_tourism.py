import torch
import pandas as pd
from islander.model.consumption.dataset.dataset_full import DfWrapper


class DfWrapperPredictTourism(DfWrapper):
    """
    Custom Dataframe.
    It serves as input to Dataset to extract data from
    dataframes.
    """
    def get_tourist(self, month, year):
        now = pd.to_datetime('-'.join([str(year), str(month)]), format='%Y/%m')
        start_date = now - pd.tseries.offsets.MonthBegin(self.prev_months)
        end_date = now - pd.tseries.offsets.MonthBegin(3)  # Limit established by Lennart
        # print('Now:', now)
        # print('Tourism:', start_date, end_date)
        mask_1 = (self.tourist_series.index >= start_date) & (self.tourist_series.index <= end_date)
        # print('previous tourism', mask_1.sum())
        # print()
        # Same month to predict, but last year
        start_date = now - pd.tseries.offsets.MonthBegin(12)
        end_date = now - pd.tseries.offsets.MonthBegin(11)
        mask_2 = (self.tourist_series.index >= start_date) & (self.tourist_series.index < end_date)
        return self.tourist_series[mask_1], self.tourist_series[mask_2]

    def get_y(self, now):
        # Consumption
        start_date = now
        end_date = now + pd.tseries.offsets.Day(self.next_days)
        mask_consumption = (self.feed_in_series_hour.index >= start_date) & (self.feed_in_series_hour.index < end_date)
        consumption = self.feed_in_series_hour.loc[mask_consumption]
        consumption = torch.tensor(consumption.values[:, 0]).float()
        # print('Consumption shape', consumption.shape)
        # Tourism
        year, month = now.year, now.month
        now = pd.to_datetime('-'.join([str(year), str(month)]), format='%Y/%m')
        start_date = now - pd.tseries.offsets.MonthBegin(3)  # Limit established by Lennart
        end_date = now
        # print('Now:', now)
        # print('Tourism:', start_date, end_date)
        mask_tourism = (self.tourist_series.index > start_date) & (self.tourist_series.index <= end_date)
        # print('predict tourism', mask_tourism.sum())
        # print()
        tourism = self.tourist_series.loc[mask_tourism].values
        tourism = torch.tensor(tourism).float()
        # print('Tourism shape', tourism.shape)
        return {'consumption': consumption, 'tourism': tourism}
