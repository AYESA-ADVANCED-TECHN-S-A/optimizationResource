import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import os
from stochastic_simulator_prosumers import ProsumersData
import pyomo.environ as pe


# def first_stage_to_excel(model, ndays):
#     # Create an empty DataFrame
#     df = pd.DataFrame()
#     # Loop through each decision variable
#     for decision_var in [model.day_ahead, model.regdown_da, model.regup_da]:
#         # Extract decision variable values
#         values = [decision_var[key].value for key in decision_var]
#         # Create a column in the DataFrame with the decision variable name
#         col_name = decision_var.name
#         df[col_name] = values
#     # Set the index of the DataFrame
#     df.index = range(24 * ndays)
#     # Save DataFrame to Excel file
#     df.to_excel('first_stage_decision_variables.xlsx')


def second_stage_to_excel(model):
    # Create an empty DataFrame
    df = pd.DataFrame()

    # Loop through each second-stage decision variable
    for decision_var in [model.real_time, model.regdown_rt, model.regup_rt,
                         model.imb_pos, model.imb_neg, model.delta_regup,
                         model.delta_regdown]:
        # Extract decision variable values
        values = [decision_var[key].value for key in decision_var]
        # Create a column in the DataFrame with the decision variable name
        col_name = decision_var.name
        df[col_name] = values

    # Save DataFrame to Excel file
    df.to_excel('second_stage_decision_variables.xlsx')


def appliances_to_excel(model):
    # Create an empty DataFrame
    df = pd.DataFrame()

    # Loop through each second-stage decision variable
    for decision_var in [model.ev, model.ev_regup, model.ev_regdown, model.ev_soc, model.battery_operation,
                         model.battery_discharging, model.battery_charging, model.battery_regup, model.battery_regdown,
                         model.battery_soc, model.pv, model.pv_curt, model.pv_regup, model.pv_regdown, model.thermos,
                         model.thermos_temp_ru, model.thermos_temp_rd, model.thermos_regup, model.thermos_regdown]:
        # Extract decision variable values
        values = [decision_var[key].value for key in decision_var]
        # Create a column in the DataFrame with the decision variable name
        col_name = decision_var.name
        df[col_name] = values

    # Save DataFrame to Excel file
    df.to_excel('appliances_variables.xlsx')


def pv_load_forecasts(data_list, nsc, prosumer_index, ndays):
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

    # Adjust the spacing between subplots
    plt.tight_layout()

    # Display the plot
    plt.show()


def plot_price_forecast(forecasted_data):
    hours_per_day = 24

    fig, ax = plt.subplots()

    # Plotting the prices
    for key, values in forecasted_data.items():
        if key not in ['imb_pos', 'imb_neg']:
            prices = values.squeeze()
            if key == 'dam':
                label = 'Energy'
            elif key == 'band':
                label = 'AS'
            elif key == 'regup':
                label = 'AS deployment up'
            elif key == 'regdown':
                label = 'AS deployment down'
            elif key == 'bns':
                label = 'AS not supplied'
            else:
                label = key
            ax.plot(prices, label=label)

    # Adding legend to the right side of the figure
    ax.legend()

    # Displaying grid
    ax.grid(True)

    # Adding labels and title
    ax.set_xlabel('Hours')
    ax.set_ylabel('$/kWh')
    ax.set_title('Price Forecast')

    # Set the desired file size in kilobytes (1000kb = 1MB)
    desired_file_size = 1000

    # Calculate the dpi value to achieve the desired file size
    dpi = int(desired_file_size * 1024 / (plt.gcf().get_size_inches().prod() * 8))

    # Get the current working directory
    current_path = os.getcwd()

    # Set the file name and path to save the figure
    file_name = 'figure_prices.png'
    save_path = os.path.join(current_path, file_name)

    # Save the figure with the desired file size and dpi
    plt.savefig(save_path, dpi=dpi)

    # Display a message indicating the successful saving of the figure
    print(f"Figure saved successfully with a file size of {desired_file_size}kb in the current directory.")

    # Display the plot
    plt.show()


def count_nonzero_charging_discharging(model, ndays, n_prosumers, nscen):
    count = 0
    count2 = 0
    count3 = 0
    periods = range(24 * ndays)
    prosumers = range(n_prosumers)
    scenarios = range(nscen)

    for s in scenarios:
        for p in prosumers:
            for t in periods:
                if (round(model.battery_discharging[s, p, t].value, 2) != 0) & \
                        (round(model.battery_charging[s, p, t].value, 2) != 0):
                    print("Discharging in scenario", s, ",period", t, ",prosumer", p, ":",
                          round(model.battery_discharging[s, p, t].value, 2))
                    print("Charging in scenario", s, ",period", t, "prosumer", p, ":",
                          round(model.battery_charging[s, p, t].value, 2))
                    count += 1
                if round(model.battery_discharging[s, p, t].value, 2) < 0:
                    print(model.battery_discharging[s, p, t].value)
                    count2 += 1
                if round(model.battery_charging[s, p, t].value, 2) < 0:
                    print(model.battery_charging[s, p, t].value)
                    count3 += 1
    print("Number of charging and discharging happening at the same time:", count)
    print("Number of discharging negatives:", count2)
    print("Number of charging negatives:", count3)


def plot_bids_and_prices(model, forecasted_data, ndays):
    x = np.arange(1, 24 * ndays + 1).tolist()
    y1 = list(model.day_ahead.get_values().values())
    y1_up = list(model.regup_da.get_values().values())
    for key in range(len(y1_up)):
        y1_up[key] *= -1
    y1_down = list(model.regdown_da.get_values().values())

    # Create the bar chart trace for day-ahead bids
    bar_trace_da = go.Bar(x=x, y=y1, marker=dict(color='lightblue'), name='Day-Ahead Bids',
                          yaxis='y1')

    # Create the bar chart trace for day-ahead regup
    bar_regup_da = go.Bar(x=x, y=y1_up, marker=dict(color='lightgreen'), name='Day-Ahead Regulation Up',
                          yaxis='y1')

    # Create the bar chart trace for day-ahead regdown
    bar_regdown_da = go.Bar(x=x, y=y1_down, marker=dict(color='lightpink'), name='Day-Ahead Regulation Down',
                            yaxis='y1')

    # Create the layout
    layout = go.Layout(
        title='Bids and Prices',
        xaxis=dict(title='Hours', tickmode='linear', tick0=1, dtick=1),
        yaxis=dict(title='kW', side='left', position=0),
        yaxis2=dict(title='$/kW', overlaying='y', side='right', position=1)
    )

    # Create the figure
    fig = go.Figure(data=[bar_trace_da, bar_regup_da, bar_regdown_da], layout=layout)

    # Plotting the prices
    colors = {"dam": "blue", "band": "gold", "regup": "pink", "regdown": "green", "bns": "lightgray"}
    for key, values in forecasted_data.items():
        if key not in ['imb_pos', 'imb_neg']:
            prices = values.squeeze()
            fig.add_trace(go.Scatter(x=x, y=prices, marker=dict(color=colors[key]), name=key, yaxis="y2"))


def create_data(load_scen, data_to_read, nsc=None, n_prosumers=None, ndays=None):
    if load_scen == 0:
        prosumers = ProsumersData()
        data_list = []
        for _ in range(n_prosumers):
            data = prosumers.get_prosumers_data(nsc, ndays)
            data_list.append(data)
        forecasted_data = prosumers.get_forecast(ndays)
    else:
        with open(data_to_read, 'rb') as file:
            data_list = pickle.load(file)
            forecasted_data = pickle.load(file)
        # Extracting the values from the loaded data
        nsc = len(data_list[0][1])
        n_prosumers = len(data_list)
        ndays = len(forecasted_data)
    return nsc, n_prosumers, ndays, forecasted_data, data_list


def plot_day_ahead_awards(model, ndays):
    x = np.arange(1, 24 * ndays + 1).tolist()
    y1 = list(model.day_ahead.get_values().values())
    y1_up = list(model.regup_da.get_values().values())
    for key in range(len(y1_up)):
        y1_up[key] *= -1
    y1_down = list(model.regdown_da.get_values().values())

    # Create the bar chart for day-ahead bids
    plt.bar(x, y1, color='lightblue', label='Energy')
    # Create the bar chart for day-ahead regup
    plt.bar(x, y1_up, color='lightgreen', label='Secondary reserve - up')
    # Create the bar chart for day-ahead regdown
    plt.bar(x, y1_down, color='lightpink', label='Secondary reserve - down')

    # Set plot title and labels
    plt.title('Day-Ahead Awards')
    plt.xlabel('Hour')
    plt.ylabel('kWh')

    # Add a legend
    plt.legend()

    # Adjust the spacing between subplots
    plt.tight_layout()

    # Set the desired file size in kilobytes (1000kb = 1MB)
    desired_file_size = 1000

    # Calculate the dpi value to achieve the desired file size
    dpi = int(desired_file_size * 1024 / (plt.gcf().get_size_inches().prod() * 8))

    # Get the current working directory
    current_path = os.getcwd()

    # Set the file name and path to save the figure
    file_name = 'figure_bids_awards.png'
    save_path = os.path.join(current_path, file_name)

    # Save the figure with the desired file size and dpi
    plt.savefig(save_path, dpi=dpi)

    # Display a message indicating the successful saving of the figure
    print(f"Figure saved successfully with a file size of {desired_file_size}kb in the current directory.")

    # Display the plot
    plt.show()


def plot_battery_operation(model, prosumer, scenario, nd):
    period = range(24 * nd)
    battery_operation = [model.battery_operation[scenario, prosumer, t].value for t in period]

    # Create the bar plot
    plt.bar(period, battery_operation)

    # Add labels and title
    plt.xlabel('Hour')
    plt.ylabel('Battery Operation (kWh)')
    plt.title(f'Battery Operation - Prosumer {prosumer} - Scenario {scenario}')

    # Add grid
    plt.grid(True)

    # Set the desired file size in kilobytes (1000kb = 1MB)
    desired_file_size = 1000

    # Calculate the dpi value to achieve the desired file size
    dpi = int(desired_file_size * 1024 / (plt.gcf().get_size_inches().prod() * 8))

    # Get the current working directory
    current_path = os.getcwd()

    # Set the file name and path to save the figure
    file_name = f'figure_battery_scenario_{scenario}.png'
    save_path = os.path.join(current_path, file_name)

    # Save the figure with the desired file size and dpi
    plt.savefig(save_path, dpi=dpi)

    # Display a message indicating the successful saving of the figure
    print(f"Figure saved successfully with a file size of {desired_file_size}kb in the current directory.")

    # Display the plot
    plt.show()


def plot_battery_soc(prosumer, model, data_list, scenario, nd):
    period = range(24 * nd)
    soc_variation = [model.battery_soc[scenario, prosumer, t].value for t in period]
    soc_max = data_list[prosumer][0]['bat_soc_max']
    soc_min = data_list[prosumer][0]['bat_soc_min']

    # Create the line plot for SOC variation
    plt.plot(period, soc_variation, color='blue')

    # Add dashed lines for maximum and minimum SOC
    plt.axhline(y=soc_max, color='red', linestyle='--', label='Max SOC')
    plt.axhline(y=soc_min, color='black', linestyle='--', label='Min SOC')

    # Add labels and title
    plt.xlabel('Hour')
    plt.ylabel('SOC (kWh)')
    plt.title(f'Battery SOC Variation - Prosumer {prosumer} - Scenario {scenario}')

    # Add legend
    plt.legend()

    # Set the desired file size in kilobytes (1000kb = 1MB)
    desired_file_size = 1000

    # Calculate the dpi value to achieve the desired file size
    dpi = int(desired_file_size * 1024 / (plt.gcf().get_size_inches().prod() * 8))

    # Get the current working directory
    current_path = os.getcwd()

    # Set the file name and path to save the figure
    file_name = 'figure_batterySOC.png'
    save_path = os.path.join(current_path, file_name)

    # Save the figure with the desired file size and dpi
    plt.savefig(save_path, dpi=dpi)

    # Display a message indicating the successful saving of the figure
    print(f"Figure saved successfully with a file size of {desired_file_size}kb in the current directory.")

    # Display the plot
    plt.show()


def plot_ev_soc(prosumer, model, data_list, scenario, nd):
    period = range(24 * nd)
    soc_variation = [model.ev_soc[scenario, prosumer, t].value for t in period]
    ev_soc_min = data_list[prosumer][3]['ev_soc_min']
    ev_soc_max = data_list[prosumer][3]['ev_soc_max']

    # Create the line plot for SOC variation
    plt.plot(period, soc_variation, color='blue', label='SOC (kWh)')

    # Add dashed lines for minimum and maximum SOC allowed
    plt.axhline(y=ev_soc_min, color='black', linestyle='--', label='Min SOC Allowed')
    plt.axhline(y=ev_soc_max, color='red', linestyle='--', label='Max SOC Allowed')

    # Add green asterisks for departure times
    for i in range(nd):
        departure_hour = (24 * i) + 8
        if departure_hour < 24 * nd:
            if i == 0:
                plt.scatter(departure_hour, soc_variation[departure_hour], color='green', marker='*', label='Departure')
            else:
                plt.scatter(departure_hour, soc_variation[departure_hour], color='green', marker='*')

    # Add red asterisks for arrival times
    for i in range(nd + 1):
        arrival_hour = 17 + 24 * i
        if arrival_hour < 24 * nd:
            if i == 0:
                plt.scatter(arrival_hour, soc_variation[arrival_hour], color='red', marker='*', label='Arrival')
            else:
                plt.scatter(arrival_hour, soc_variation[arrival_hour], color='red', marker='*')

    # Add labels and title
    plt.xlabel('Hour')
    plt.ylabel('SOC (kWh)')
    plt.title(f'EV SOC Variation - Prosumer {prosumer} - Scenario {scenario}')

    # Displaying grid
    plt.grid(True)

    # Add legend
    plt.legend()

    # Set the desired file size in kilobytes (1000kb = 1MB)
    desired_file_size = 1000

    # Calculate the dpi value to achieve the desired file size
    dpi = int(desired_file_size * 1024 / (plt.gcf().get_size_inches().prod() * 8))

    # Get the current working directory
    current_path = os.getcwd()

    # Set the file name and path to save the figure
    file_name = f'figure_EV_SOC_scenario_{scenario}.png'
    save_path = os.path.join(current_path, file_name)

    # Save the figure with the desired file size and dpi
    plt.savefig(save_path, dpi=dpi)

    # Display a message indicating the successful saving of the figure
    print(f"Figure saved successfully with a file size of {desired_file_size}kb in the current directory.")

    # Display the plot
    plt.show()


def plot_temperature(prosumer, model, data_list, scenario, nd):
    period = range(24 * nd)
    temp_ru = [model.thermos_temp_ru[scenario, prosumer, t].value for t in period]
    temp_conf_min = data_list[prosumer][4]['TH_conf_min']
    temp_conf_max = data_list[prosumer][4]['TH_conf_max']

    # Create the line plots for temperature variation
    plt.plot(period, temp_ru, color='blue', label='Temperature (ºC)')

    # Add dashed lines for minimum and maximum temperature
    plt.plot(temp_conf_min, color='black', linestyle='--', label='Min Temperature (ºC)')
    plt.plot(temp_conf_max, color='red', linestyle='--', label='Max Temperature (ºC)')

    # Add labels and title
    plt.xlabel('Hour')
    plt.ylabel('Temperature (°C)')
    plt.title(f'Home Temperature Variation - Prosumer {prosumer} - Scenario {scenario}')

    # Add legend
    plt.legend()

    # Set the desired file size in kilobytes (1000kb = 1MB)
    desired_file_size = 1000

    # Calculate the dpi value to achieve the desired file size
    dpi = int(desired_file_size * 1024 / (plt.gcf().get_size_inches().prod() * 8))

    # Get the current working directory
    current_path = os.getcwd()

    # Set the file name and path to save the figure
    file_name = f'figure_temp_scenario_{scenario}.png'
    save_path = os.path.join(current_path, file_name)

    # Save the figure with the desired file size and dpi
    plt.savefig(save_path, dpi=dpi)

    # Display a message indicating the successful saving of the figure
    print(f"Figure saved successfully with a file size of {desired_file_size}kb in the current directory.")

    # Display the plot
    plt.show()


import pandas as pd


def calculate_day_ahead_settlements(model, forecasted_data):
    day_ahead = list(model.day_ahead.get_values().values())
    regup_da = list(model.regup_da .get_values().values())
    regdown_da = list(model.regdown_da.get_values().values())

    day_ahead_settlements = (day_ahead * forecasted_data['dam'] +
                             regup_da + regdown_da) * forecasted_data['band']

    # Create a DataFrame to store the table
    data = {
        'day_ahead': day_ahead,
        'regup_da': regup_da,
        'regdown_da': regdown_da,
        'dam': forecasted_data['dam'].flatten().tolist(),
        'band': forecasted_data['band'].flatten().tolist(),
    }
    df = pd.DataFrame(data)

    # Save the DataFrame as a CSV file
    df.to_csv('day_ahead_settlements.csv', index=False)

    # Print the day-ahead settlements
    print("Day-ahead settlements:")
    print(day_ahead_settlements)

    # Return the day-ahead settlements
    return day_ahead_settlements


def first_stage_to_excel(model, ndays, forecasted_data):
    # Create an empty DataFrame
    df = pd.DataFrame()
    # Loop through each decision variable
    for decision_var_name, decision_var in forecasted_data.items():
        # Extract decision variable values
        values = decision_var.flatten()
        # Create a column in the DataFrame with the decision variable name
        df[decision_var_name] = values

    # Add the decision variables from the model
    df['day_ahead'] = [model.day_ahead[t].value for t in model.day_ahead]
    df['regup_da'] = [model.regup_da[t].value for t in model.regup_da]
    df['regdown_da'] = [model.regdown_da[t].value for t in model.regdown_da]
    df['ev'] = [model.ev[t].value for t in model.ev]

    # Set the index of the DataFrame
    df.index = range(24 * ndays)
    # Save DataFrame to Excel file
    df.to_excel('first_stage_decision_variables.xlsx')


def cvar_objective(alpha, beta, model, nsc, forecasted_data, scenarios, period):
    # Define alpha (confidence level) and beta (penalty weight)
    # 95% confidence level, for example
    # Choose an appropriate value for beta based on risk aversion

    # Expected cost
    expected_cost_expr = sum(model.day_ahead[t] * forecasted_data['dam'][0, t]
                             - (model.regup_da[t] + model.regdown_da[t]) * forecasted_data['band'][0, t]
                             + sum((1 / nsc) * (model.imb_neg[s, t] * forecasted_data['imb_neg'][0, t]
                                                - model.imb_pos[s, t] * forecasted_data['imb_pos'][0, t]
                                                + model.regdown_rt[s, t] * forecasted_data['regdown'][0, t]
                                                - model.regup_rt[s, t] * forecasted_data['regup'][0, t]
                                                + (model.delta_regup[s, t] + model.delta_regdown[s, t]) *
                                                forecasted_data['bns'][0, t])
                                   for s in scenarios)
                             for t in period)

    # CVaR calculation
    num_scenarios = len(scenarios)
    CVaR_index = int(num_scenarios * alpha)
    sorted_costs = sorted((model.day_ahead[t] * forecasted_data['dam'][0, t]
                           - (model.regup_da[t] + model.regdown_da[t]) * forecasted_data['band'][0, t]
                           + sum((1 / nsc) * (model.imb_neg[s, t] * forecasted_data['imb_neg'][0, t]
                                              - model.imb_pos[s, t] * forecasted_data['imb_pos'][0, t]
                                              + model.regdown_rt[s, t] * forecasted_data['regdown'][0, t]
                                              - model.regup_rt[s, t] * forecasted_data['regup'][0, t]
                                              + (model.delta_regup[s, t] + model.delta_regdown[s, t]) *
                                              forecasted_data['bns'][0, t])
                                 for s in scenarios))
                          for t in period)

    CVaR_expr = sum(sorted_costs[i] for i in range(CVaR_index, num_scenarios)) / (num_scenarios * (1 - alpha))

    # Combine expected cost and CVaR with the penalty weight beta
    total_cost_expr = expected_cost_expr + beta * CVaR_expr

    # Set the objective function
    model.objective = pe.Objective(expr=total_cost_expr, sense=pe.minimize)

    return model.objective


def plot_dayahead_and_realtime(rt_res, da_res, ylabel):
    # Convertendo os valores em DataFrames
    df_rt = pd.DataFrame(rt_res, columns=["Real-time"])
    df_da = pd.DataFrame(da_res, columns=["Day-ahead"])

    barWidth = 0.3
    r1 = range(len(df_da))
    r2 = [x + barWidth for x in r1]

    plt.figure(figsize=(12, 7))

    # Criando as barras
    plt.bar(r1, df_da["Day-ahead"], color='b', width=barWidth, label='Day-ahead')
    plt.bar(r2, df_rt["Real-time"], color='y', width=barWidth, edgecolor='grey', label='Real-time', alpha=0.7)

    plt.xlabel('Hour', fontweight='bold')
    plt.xticks([r + barWidth for r in range(len(df_da))], range(1, 25))
    plt.ylabel(ylabel, fontweight='bold')  # Você pode alterar o rótulo para refletir a unidade de energia que está utilizando
    plt.legend()
    plt.title("Comparison between Day-ahead and Real-time energy")

    plt.show()

