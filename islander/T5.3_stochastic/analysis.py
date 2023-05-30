import matplotlib.pyplot as plt
import numpy as np


def pv_load_forecasts(data_list, nsc, prosumer_index):
    pv = data_list[prosumer_index][1]
    load = data_list[prosumer_index][2]

    # Create a new figure and axis with a subplot structure
    fig, axs = plt.subplots(1, 2, figsize=(12, 4))

    # PV Forecasts subplot
    pv_ax = axs[0]

    # Create an array to store the PV data for each scenario
    pv_data_array = np.zeros((nsc, len(pv['pv_data_1'])))  # Initialize array

    # Iterate over the scenario keys and store the PV data in the array
    for i in range(1, nsc + 1):
        pv_data = pv[f'pv_data_{i}']
        pv_data_array[i - 1] = pv_data
        x = range(len(pv_data))
        pv_ax.plot(x, pv_data, color='gray', label=f'Scenario {i}')

    # Calculate the average PV generation for each hour
    average_pv = np.mean(pv_data_array, axis=0)

    # Plot the average PV generation as a black line
    pv_ax.plot(x, average_pv, color='black', label='Average')

    # Customize the PV Forecasts subplot
    pv_ax.set_xlabel('Time Period')
    pv_ax.set_ylabel('kW')
    pv_ax.set_title(f'Forecasted PV generation for prosumer #{prosumer_index}')
    # pv_ax.legend()
    x_ticks = np.arange(0, 24)  # Tick positions for each hour
    pv_ax.set_xticks(x_ticks)
    # pv_ax.legend(loc='center right')
    pv_ax.grid(True)  # Add a grid to the plot

    # Load Forecasts subplot
    load_ax = axs[1]

    # Iterate over the scenario keys and plot the load data
    load_values = []  # List to store load values for each hour

    for i in range(1, nsc + 1):
        load_data = load[f'load_data_{i}']
        x = range(len(load_data))
        load_ax.plot(x, load_data, color=f'0.{i}', alpha=0.5, label=f'Scenario {i}')  # Plot scenarios in gray colors
        load_values.append(load_data)

    # Calculate the average load values for each hour
    average_load = np.mean(load_values, axis=0)

    # Plot the average load as a black line
    load_ax.plot(x, average_load, color='black', linewidth=2, label='Average Load')

    # Customize the Load Forecasts subplot
    load_ax.set_xlabel('Time Period')
    load_ax.set_ylabel('kW')
    load_ax.set_ylim((0.1, 0.6))
    load_ax.set_title(f'Forecasted inflexible load for prosumer #{prosumer_index}')
    # load_ax.legend()
    load_ax.grid(True)  # Add a grid to the plot
    load_ax.set_xticks(x_ticks)
    # load_ax.legend(loc='center right')

    # Adjust the spacing between subplots
    plt.tight_layout()

    # Display the plot
    plt.show()

def plot_model_variables(model, nd, forecasted_data):
    period = range(24 * nd)
    # Get variable values, checking for None values
    day_ahead_values = [model.day_ahead[t].value if model.day_ahead[t].value is not None else 0 for t in period]
    regdown_da_values = [model.regdown_da[t].value if model.regdown_da[t].value is not None else 0 for t in period]
    regup_da_values = [model.regup_da[t].value if model.regup_da[t].value is not None else 0 for t in period]

    # Set up the figure and axis
    fig, ax1 = plt.subplots()
    ax1.set_xlabel('Period')
    ax1.set_ylabel('Value')
    ax1.set_title('Model Variables')

    # Create the x-axis ticks and labels for each day
    x_ticks = np.arange(0, len(period), 24)
    x_labels = np.arange(1, nd + 1)

    # Plot the day ahead bars as light gray bars
    ax1.bar(period, day_ahead_values, color='lightgray', label='Day Ahead')

    # Plot the reg down bars as light red bars above day ahead if day ahead is positive, or above the x line if day ahead is negative
    regdown_bottom = np.where(np.array(day_ahead_values) >= 0, day_ahead_values, 0)
    ax1.bar(period, regdown_da_values, color='lightcoral', label='Reg Down', bottom=regdown_bottom)

    # Plot the reg up bars as light blue bars below day ahead if day ahead is negative, or below the x line if day ahead is positive
    regup_bottom = np.where(np.array(day_ahead_values) < 0, day_ahead_values, 0)
    ax1.bar(period, regup_da_values, color='lightblue', label='Reg Up', bottom=regup_bottom)

    # Customize the plot
    ax1.set_xticks(x_ticks)
    ax1.set_xticklabels(x_labels)
    ax1.legend()

    # Create a second y-axis on the right side for prices
    ax2 = ax1.twinx()
    ax2.set_ylabel('Price ($/kWh)')

    # Plot the DAM price as a light gray line
    dam_price = forecasted_data['dam'].flatten()
    ax2.plot(period, dam_price, color='lightgray', linewidth=1, label='DAM Price')

    # Plot the BAND price as a light green line
    band_price = forecasted_data['band'].flatten()
    ax2.plot(period, band_price, color='lightgreen', linewidth=1, label='BAND Price')

    # Customize the second y-axis
    ax2.spines['right'].set_visible(True)
    ax2.yaxis.tick_right()
    ax2.yaxis.set_label_position('right')
    ax2.legend()

    # Display the plot
    plt.show()


import matplotlib.pyplot as plt
import numpy as np


def plot_price_forecast(forecasted_data, ndays):
    hours_per_day = 24

    fig, ax = plt.subplots()

    # Plotting the prices
    for key, values in forecasted_data.items():
        if key not in ['imb_pos', 'imb_neg']:
            prices = values.squeeze()
            ax.plot(prices, label=key)

    # Setting x-axis labels
    x_ticks = np.arange(0, 24)
    ax.set_xticks(x_ticks)
    ax.set_xticklabels([str(hour % 24) for hour in x_ticks])

    # Adding legend to the right side of the figure
    ax.legend(loc='center left', bbox_to_anchor=(1, 0.5))

    # Displaying grid
    ax.grid(True)

    # Adding labels and title
    ax.set_xlabel('Hours')
    ax.set_ylabel('$/kWh')
    ax.set_title('Price Forecast')

    # Show the plot
    plt.show()
