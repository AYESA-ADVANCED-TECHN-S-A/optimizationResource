from torch.utils.data import Dataset
import torch
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from calendar import monthrange


class OwnDf:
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
                 prev_month: int = 3,
    ):
        self.tourist_series = tourist_series
        self.prev_days = prev_days
        self.next_days = next_days
        self.prev_weeks = prev_weeks
        self.prev_month = prev_month
        # Store feed_in series by 1 hour granularity:
        self.feed_in_series_hour = self.get_series_hour(feed_in_series)
        self.ahead = self.next_days * 24
        self.before = 24 * 365  # A year
        # Length
        length = self.__len__()
        self.train_index, self.test_index = train_test_split(np.arange(length), test_size=0.2)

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
        start_date = now - pd.tseries.offsets.MonthBegin(self.prev_month)
        end_date = now
        mask_1 = (self.tourist_series.index >= start_date) & (self.tourist_series.index < end_date)
        # Same month to predict, but last year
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
        try:
            assert len(y) == 24
        except Exception as e:
            print(start_date, end_date)
            print(y)
            raise ValueError(e)
        y = torch.tensor(y.values[:, 0]).float()
        return y

    def get_full_index(self, mode):
        return self.train_index if mode == 'train' else self.test_index

    def get_x_y(self, index, mode):
        mode_index = self.get_full_index(mode)[index]
        mode_index += self.before
        # print('Index', index,
        #       ', before', self.before,
        #       ', length', self.__len__(),
        #       ', after', self.next_days * 24)
        df_index = self.feed_in_series_hour.index[mode_index]
        # print('Now:', df_index)
        # df = self.feed_in_series_hour.loc[df_index]
        month, year = df_index.month, df_index.year
        tourist_prev, tourist_year = self.get_tourist(month, year)
        consumption_prev, consumption_week, consumption_year = self.get_consumption(now=df_index)
        x = {'consumption': {'previous': torch.tensor(consumption_prev.values[:, 0]).float(),
                             'weekly': torch.tensor(consumption_week.values[:, 0]).float(),
                             'seasonal': torch.tensor(consumption_year.values[:, 0]).float()},
             'tourism': {'previous': torch.tensor(tourist_prev.values).float(),
                         'seasonal': torch.tensor(tourist_year.values).float()}}
        y = self.get_y(now=df_index)
        # print('y.shape', y.shape)
        # for key, value in x.items():
        #     for subkey, subvale in value.items():
        #         print(key, subkey, subvale.shape)
        # print()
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
                 own_df: OwnDf,
                 mode: str ='train',
    ):
        self.own_df = own_df
        self.mode = mode

    def __len__(self):
        length = len(self.own_df.get_full_index(self.mode))
        return length

    def __getitem__(self, index):
        x, y = self.own_df.get_x_y(index=index,
                                   mode=self.mode)
        return x, y
