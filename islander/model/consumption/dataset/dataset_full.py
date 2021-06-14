from torch.utils.data import Dataset
import torch
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from calendar import monthrange


class DfWrapper:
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
                 prev_months: int = 3,
                 val_perc: float = 0.2
    ):
        self.tourist_series = tourist_series
        self.prev_days = prev_days
        self.next_days = next_days
        self.prev_weeks = prev_weeks
        self.prev_months = prev_months
        # Store feed_in series by 1 hour granularity:
        self.feed_in_series_hour = self.get_series_hour(feed_in_series)
        self.ahead = self.next_days * 24
        self.before = 24 * max(365, self.prev_days)  # Maximum of a year or previous days
        # Length
        length = self.__len__()
        self.train_index, self.test_index = train_test_split(np.arange(length),
                                                             test_size=val_perc)

    @staticmethod
    def get_series_hour(feed_in_series):
        first_year = feed_in_series.index[0].year
        last_year = feed_in_series.index[-1].year
        last_month = feed_in_series.index[-1].month
        last_day = feed_in_series.index[-1].day
        last_hour = feed_in_series.index[-1].hour

        new_dict = {'Date': list(),
                    'Feed-in': list()}

        for year in range(first_year, last_year, 1):
            # print('year:', year)
            for month in range(1, 12 + 1, 1):
                days = monthrange(year, month)[1]
                # print('month:', month)
                for day in range(1, days + 1, 1):
                    # print('day:', day)
                    for hour in range(24):
                        # print('hour:', hour)
                        first_element = pd.to_datetime('-'.join([str(year),
                                                                 str(month),
                                                                 str(day)]) +
                                                       ' ' + str(hour) + ':00',
                                                       format='%Y/%m/%d %H:%M')
                        # print(first_element)
                        last_element = first_element + pd.tseries.offsets.Hour(1)
                        # print(last_element)
                        mask = (feed_in_series.index >= first_element) & (feed_in_series.index < last_element)
                        avg_feed_in = np.mean(feed_in_series[mask])
                        # Store
                        new_dict['Date'].append(first_element)
                        new_dict['Feed-in'].append(avg_feed_in)
                        # print()
                    # print()
                # print()
        # Until the last index
        print('Until the last index')
        year = last_year
        print('year:', year)
        for month in range(1, last_month + 1, 1):
            print('month:', month)
            for day in range(1, last_day + 1, 1):
                print('day:', day)
                for hour in range(last_hour):
                    print('hour:', hour)
                    first_element = pd.to_datetime('-'.join([str(year),
                                                             str(month),
                                                             str(day)]) +
                                                   ' ' + str(hour) + ':00',
                                                   format='%Y/%m/%d %H:%M')
                    print(first_element)
                    last_element = first_element + pd.tseries.offsets.Hour(1)
                    print(last_element)
                    mask = (feed_in_series.index >= first_element) & (feed_in_series.index < last_element)
                    avg_feed_in = np.mean(feed_in_series[mask])
                    # Store
                    new_dict['Date'].append(first_element)
                    new_dict['Feed-in'].append(avg_feed_in)
                    print()
        return pd.DataFrame(new_dict).set_index('Date')

    def __len__(self):
        length = len(self.feed_in_series_hour.index) - self.ahead - self.before - 1
        # print('Length of dataset is', length, 'hours')
        return length

    def get_tourist(self, month, year):
        now = pd.to_datetime('-'.join([str(year), str(month)]), format='%Y/%m')
        start_date = now - pd.tseries.offsets.MonthBegin(self.prev_months)
        end_date = now - pd.tseries.offsets.MonthBegin(3)  # Limit established by Lennart
        mask_1 = (self.tourist_series.index >= start_date) & (self.tourist_series.index <= end_date)
        start_date = now - pd.tseries.offsets.MonthBegin(12)
        end_date = now - pd.tseries.offsets.MonthBegin(11)
        mask_2 = (self.tourist_series.index >= start_date) & (self.tourist_series.index < end_date)
        return self.tourist_series[mask_1], self.tourist_series[mask_2]

    def get_consumption(self, now):
        start_date = now - pd.tseries.offsets.Day(self.prev_days)
        mask_1 = (self.feed_in_series_hour.index >= start_date) & (self.feed_in_series_hour.index < now)
        consumption_prev = self.feed_in_series_hour[mask_1]
        # Same day to predict, but last week
        start_date = now - pd.tseries.offsets.Day(7)
        end_date = now - pd.tseries.offsets.Day(7 - self.next_days)
        mask_2 = (self.feed_in_series_hour.index > start_date) & (self.feed_in_series_hour.index <= end_date)
        consumption_week = self.feed_in_series_hour[mask_2]
        start_date = now - pd.tseries.offsets.Day(365)
        end_date = now - pd.tseries.offsets.Day(365 - self.next_days)
        mask_3 = (self.feed_in_series_hour.index > start_date) & (self.feed_in_series_hour.index <= end_date)
        consumption_year = self.feed_in_series_hour[mask_3]
        return consumption_prev, consumption_week, consumption_year

    def get_y(self, now):
        start_date = now
        end_date = now + pd.tseries.offsets.Day(self.next_days)
        mask_y = (self.feed_in_series_hour.index >= start_date) & (self.feed_in_series_hour.index < end_date)
        y = self.feed_in_series_hour.loc[mask_y]
        y = torch.tensor(y.values[:, 0]).float()
        return {'consumption': y}

    def get_full_index(self, mode):
        return self.train_index if mode == 'train' else self.test_index

    def get_x(self, now):
        month, year = now.month, now.year
        tourist_prev, tourist_year = self.get_tourist(month, year)
        consumption_prev, consumption_week, consumption_year = self.get_consumption(now=now)
        return {'consumption': {'previous': torch.tensor(consumption_prev.values[:, 0]).float(),
                                'week': torch.tensor(consumption_week.values[:, 0]).float(),
                                'year': torch.tensor(consumption_year.values[:, 0]).float()},
                'tourism': {'previous': torch.tensor(tourist_prev.values).float(),
                            'seasonal': torch.tensor(tourist_year.values).float()}}

    def get_df_index(self, index, mode='val'):
        mode_index = self.get_full_index(mode)[index]
        mode_index += self.before
        df_index = self.feed_in_series_hour.index[mode_index]
        return df_index

    def get_x_y(self, index, mode):
        df_index = self.get_df_index(index, mode)
        x = self.get_x(now=df_index)
        y = self.get_y(now=df_index)
        return x, y

    def __call__(self, df_index: pd._libs.tslibs.timestamps.Timestamp):
        """
        Get X and Y values from pandas datetime index.
        """
        x = self.get_x(now=df_index)
        y = self.get_y(now=df_index)
        return x, y


class SeriesDataset(Dataset):
    """
    Custom Dataset subclass.
    It serves as input to DataLoader to transform X
      into sequence data using rolling window.
    DataLoader using this dataset will output batches
      of `(batch_size, seq_len, n_features)` shape.
    """
    def __init__(self,
                 df_wrapper: DfWrapper,
                 mode: str = 'train',
                 ):
        self.df_wrapper = df_wrapper
        self.mode = mode

    def __len__(self):
        length = len(self.df_wrapper.get_full_index(self.mode))
        return length

    def __getitem__(self, index):
        x, y = self.df_wrapper.get_x_y(index=index,
                                   mode=self.mode)
        return x, y

