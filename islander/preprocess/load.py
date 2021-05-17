import os
import pandas as pd


def get_avg_day_month(folder, file):
    """
    """
    df = pd.read_csv(os.path.join(folder, file),
                     sep=';',
                     index_col=[0, 1])
    return df


def get_feedin_df(folder=None, file='feed_in.csv'):
    """
    """
    if folder:
        path_file = os.path.join(folder, file)
    else:
        path_file = file
    df = pd.read_csv(path_file,
                     sep=';',
                     header=0,
                     index_col=0,
                     parse_dates=True)
    columns = df.columns
    df = df['Feed In']
    return df


def get_tourism_df(folder=None, column='Number_of_Tourists'):
    """
    """
    if folder is None:
        folder = ''
    list_tourism_files = [f for f in os.listdir(folder)
                          if 'tourist' in f]
    list_df = list()
    for tourism_file in list_tourism_files:
        df = pd.read_csv(os.path.join(folder, tourism_file),
                         sep=';',
                         header=0,)
        year = tourism_file.split('_')[1].split('.')[0]
        index = pd.date_range(year, periods=12, freq="m") + pd.tseries.offsets.Day(1) - pd.tseries.offsets.MonthBegin(1)
        df = df.set_index(index)[column]
        list_df.append(df)
    final_df = pd.concat(list_df)
    return final_df
