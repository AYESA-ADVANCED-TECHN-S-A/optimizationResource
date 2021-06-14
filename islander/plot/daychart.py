from matplotlib import pyplot as plt
import numpy as np
import os


def save_plot_daychart(y, y_pred, date, folder):
    """
    Create a figure and save it.
    """
    hours = np.arange(y.shape[0])

    plt.figure(1)
    plt.ylabel("Consumption")
    plt.xlabel("Hours")

    plt.plot(hours, y, 'r')  # Real
    plt.plot(hours, y_pred, 'b')  # Forecasted

    plt.legend(['Real', 'Forecasted'])
    plt.xticks(np.arange(hours.min(), hours.max() + 1, step=2.0))

    os.makedirs(folder, exist_ok=True)
    fig_name = os.path.join(folder, '_'.join(['daychart', str(date.date())]))
    plt.savefig(fig_name)
    plt.clf()
