from islander.plot.daychart import save_plot_daychart
from random import sample
from datetime import datetime


def print_daycharts(model, df_wrapper, random_daycharts_number: int = 0, folder='daycharts',
                    dates=None):  # change model -> model_or_checkpoint
    """
    Create a number of graphics, comparing a real day with a predicted day from the validation set.
    They will be saved in the folder 'daycharts'.
    If 'random_daycharts_number' is non-zero the graphics will be printed randomly from the validation set
    Else the days to print can be selected through the list 'dates' (both from the training and the validation set)
    """
    if random_daycharts_number:
        dates = sample(range(model.val_dataset.__len__()), random_daycharts_number)
        dates = df_wrapper.get_df_index(index=dates)
    # Dates can be a list of dates or a string of dates separated by commas
    if isinstance(dates, str):
        dates = [datetime.strptime(date, "%Y-%m-%d") for date in dates.split(sep=',')]
    for date in dates:
        x = df_wrapper.get_x(date)
        y = df_wrapper.get_y(date)
        y = model.scaler.inverse_transform(y['consumption'].detach().clone())
        y_pred = model.scaler.inverse_transform(model.forward(x)['consumption'].detach().clone())
        save_plot_daychart(y=y,
                           y_pred=y_pred,
                           date=date,
                           folder=folder)
