import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go

def first_stage_to_excel(model, ndays):
    # Create an empty DataFrame
    df = pd.DataFrame()
    # Loop through each decision variable
    for decision_var in [model.day_ahead, model.regdown_da, model.regup_da]:
        # Extract decision variable values
        values = [decision_var[key].value for key in decision_var]
        # Create a column in the DataFrame with the decision variable name
        col_name = decision_var.name
        df[col_name] = values
    # Set the index of the DataFrame
    df.index = range(24 * ndays)
    # Save DataFrame to Excel file
    df.to_excel('first_stage_decision_variables.xlsx')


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


def plot_price_forecast(forecasted_data, ndays):
    hours_per_day = 24

    fig, ax = plt.subplots()

    # Plotting the prices
    for key, values in forecasted_data.items():
        if key not in ['imb_pos', 'imb_neg']:
            prices = values.squeeze()
            ax.plot(prices, label=key)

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
    x = np.arange(1, 24*ndays+1).tolist()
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

    # Show the plot
    fig.show()


def plot_imbalances(model, forecasted_data, ndays, scenario):
    x = np.arange(1, 24*ndays+1).tolist()

    y1_neg = {}
    for key, value in model.imb_neg.get_values().items():
        if key[0] == scenario:
            y1_neg[key[1]] = value * (-1)
    y1_neg = list(y1_neg.values())
    y1_pos = {}
    for key, value in model.imb_pos.get_values().items():
        if key[0] == scenario:
            y1_pos[key[1]] = value
    y1_pos = list(y1_pos.values())


    # Create the bar chart trace for Positive Imbalances
    bar_pos_im = go.Bar(x=x, y=y1_pos, marker=dict(color='lightgreen'), name='Positive Imbalances',
                          yaxis='y1')

    # Create the bar chart trace for Negative Imbalance
    bar_neg_im = go.Bar(x=x, y=y1_neg, marker=dict(color='lightpink'), name='Negative Imbalance',
                            yaxis='y1')

    # Create the line chart trace for Positive Imbalance
    y2_pos = forecasted_data['imb_pos'][0]
    line_pos_im = go.Scatter(x=x, y=y2_pos, marker=dict(color='lightgreen'), name='Positive Imbalances Price',
                            yaxis='y2')

    # Create the line chart trace for Negative Imbalance
    y2_neg = forecasted_data['imb_neg'][0]
    line_neg_im = go.Scatter(x=x, y=y2_neg, marker=dict(color='lightpink'), name='Negative Imbalances Price',
                             yaxis='y2')

    # Create the layout
    layout = go.Layout(
        title='Imbalances',
        xaxis=dict(title='Hours', tickmode='linear', tick0=1, dtick=1),
        yaxis=dict(title='kW', side='left', position=0),
        yaxis2=dict(title='$/kW', overlaying='y', side='right', position=1)
    )

    # Create the figure
    fig = go.Figure(data=[bar_neg_im, bar_pos_im, line_pos_im, line_neg_im], layout=layout)

    # Show the plot
    fig.show()

def plot_total_imbalances(model, forecasted_data, ndays, scenario):
    x = np.arange(1, 24 * ndays + 1).tolist()

    y1 = {}
    for (key_neg, value_neg), (k, value_pos) in\
            zip(model.imb_neg.get_values().items(), model.imb_pos.get_values().items()):
        if key_neg[0] == scenario:
            y1[key_neg[1]] = value_pos - value_neg
    y1 = list(y1.values())

    # Create the bar chart trace for total Imbalances
    bar_im = go.Bar(x=x, y=y1, marker=dict(color='lightblue'), name='Total Imbalances',
                        yaxis='y1')

    # Create the line chart trace for Positive Imbalance
    y2 = forecasted_data['bns'][0]
    line_bns = go.Scatter(x=x, y=y2, marker=dict(color='blue'), name='bns',
                             yaxis='y2')

    # Create the layout
    layout = go.Layout(
        title='Total Imbalances',
        xaxis=dict(title='Hours', tickmode='linear', tick0=1, dtick=1),
        yaxis=dict(title='kW', side='left', position=0),
        yaxis2=dict(title='$/kW', overlaying='y', side='right', position=1)
    )

    # Create the figure
    fig = go.Figure(data=[bar_im, line_bns], layout=layout)

    # Show the plot
    fig.show()


def plot_real_time_bids(model, forecasted_data, ndays):
    x = np.arange(1, 24*ndays+1).tolist()
    y1 = list(model.real_time.get_values().values())
    y1_up = list(model.regup_rt.get_values().values())
    for key in range(len(y1_up)):
        y1_up[key] *= -1
    y1_down = list(model.regdown_rt.get_values().values())

    # Create the bar chart trace for day-ahead bids
    bar_trace_rt = go.Bar(x=x, y=y1, marker=dict(color='lightblue'), name='Real Time Bids',
                          yaxis='y1')

    # Create the bar chart trace for day-ahead regup
    bar_regup_rt = go.Bar(x=x, y=y1_up, marker=dict(color='lightgreen'), name='Real Time Regulation Up',
                          yaxis='y1')

    # Create the bar chart trace for day-ahead regdown
    bar_regdown_rt = go.Bar(x=x, y=y1_down, marker=dict(color='lightpink'), name='real Time Regulation Down',
                            yaxis='y1')

    # Create the layout
    layout = go.Layout(
        title='Real Time Bids',
        xaxis=dict(title='Hours', tickmode='linear', tick0=1, dtick=1),
        yaxis=dict(title='kW', side='left', position=0),
    )

    # Create the figure
    fig = go.Figure(data=[bar_trace_rt, bar_regup_rt, bar_regdown_rt], layout=layout)

    # Show the plot
    fig.show()


def plot_real_time_regdown(model, forecasted_data, ndays, scenario):
    x = np.arange(1, 24 * ndays + 1).tolist()
    y1 = {}
    for (key, value) in model.regdown_rt.get_values().items():
        if key[0] == scenario:
            y1[key[1]] = value

    y1_ev = {}
    for (key, value) in model.ev_regdown.get_values().items():
        if key[0] == scenario:
            if key[2] in y1_ev:
                y1_ev[key[2]] += value
            else:
                y1_ev[key[2]] = value

    y1_bat = {}
    for (key, value) in model.battery_regdown.get_values().items():
        if key[0] == scenario:
            if key[2] in y1_bat:
                y1_bat[key[2]] += value
            else:
                y1_bat[key[2]] = value

    y1_pv = {}
    for (key, value) in model.pv_regdown.get_values().items():
        if key[0] == scenario:
            if key[2] in y1_pv:
                y1_pv[key[2]] += value
            else:
                y1_pv[key[2]] = value

    y1_th = {}
    for (key, value) in model.thermos_regdown.get_values().items():
        if key[0] == scenario:
            if key[2] in y1_th:
                y1_th[key[2]] += value
            else:
                y1_th[key[2]] = value

    # Create the line chart trace for Real Time regulation down
    line_regdown = go.Scatter(x=x, y=list(y1.values()), marker=dict(color='gold'), name='Regulation Down')

    # Create the bar chart trace for ev_regdown
    bar_ev_rt = go.Bar(x=x, y=list(y1_ev.values()), marker=dict(color='red'), name='EV Regulation Down')

    # Create the bar chart trace for battery regdown
    bar_bat_rt = go.Bar(x=x, y=list(y1_bat.values()), marker=dict(color='blue'), name='Battery Regulation Down')

    # Create the bar chart trace for pv regdown
    bar_pv_rt = go.Bar(x=x, y=list(y1_pv.values()), marker=dict(color='yellow'), name='PV Regulation Down')

    # Create the bar chart trace for pv regdown
    bar_th_rt = go.Bar(x=x, y=list(y1_th.values()), marker=dict(color='cyan'), name='Thermos Regulation Down')

    # Create the layout
    layout = go.Layout(
        title='Real Time Regulation Down',
        xaxis=dict(title='Hours', tickmode='linear', tick0=1, dtick=1),
        yaxis=dict(title='kW', side='left', position=0)
    )

    # Create the figure
    fig = go.Figure(data=[line_regdown, bar_ev_rt, bar_bat_rt, bar_pv_rt, bar_th_rt], layout=layout)
    fig.update_layout(barmode='stack')

    # Show the plot
    fig.show()



def plot_real_time_regup(model, forecasted_data, ndays, scenario):
    x = np.arange(1, 24 * ndays + 1).tolist()
    y1 = {}
    for (key, value) in model.regup_rt.get_values().items():
        if key[0] == scenario:
            y1[key[1]] = value

    y1_ev = {}
    for (key, value) in model.ev_regup.get_values().items():
        if key[0] == scenario:
            if key[2] in y1_ev:
                y1_ev[key[2]] += value
            else:
                y1_ev[key[2]] = value

    y1_bat = {}
    for (key, value) in model.battery_regup.get_values().items():
        if key[0] == scenario:
            if key[2] in y1_bat:
                y1_bat[key[2]] += value
            else:
                y1_bat[key[2]] = value

    y1_pv = {}
    for (key, value) in model.pv_regup.get_values().items():
        if key[0] == scenario:
            if key[2] in y1_pv:
                y1_pv[key[2]] += value
            else:
                y1_pv[key[2]] = value

    y1_th = {}
    for (key, value) in model.thermos_regup.get_values().items():
        if key[0] == scenario:
            if key[2] in y1_th:
                y1_th[key[2]] += value
            else:
                y1_th[key[2]] = value

    # Create the line chart trace for Real Time regulation down
    line_regup = go.Scatter(x=x, y=list(y1.values()), marker=dict(color='gold'), name='Regulation Down')

    # Create the bar chart trace for ev_regdown
    bar_ev_rt = go.Bar(x=x, y=list(y1_ev.values()), marker=dict(color='red'), name='EV Regulation Down')

    # Create the bar chart trace for battery regdown
    bar_bat_rt = go.Bar(x=x, y=list(y1_bat.values()), marker=dict(color='blue'), name='Battery Regulation Down')

    # Create the bar chart trace for pv regdown
    bar_pv_rt = go.Bar(x=x, y=list(y1_pv.values()), marker=dict(color='yellow'), name='PV Regulation Down')

    # Create the bar chart trace for pv regdown
    bar_th_rt = go.Bar(x=x, y=list(y1_th.values()), marker=dict(color='cyan'), name='Thermos Regulation Down')

    # Create the layout
    layout = go.Layout(
        title='Real Time Regulation Up',
        xaxis=dict(title='Hours', tickmode='linear', tick0=1, dtick=1),
        yaxis=dict(title='kW', side='left', position=0)
    )

    # Create the figure
    fig = go.Figure(data=[line_regup, bar_ev_rt, bar_bat_rt, bar_pv_rt, bar_th_rt], layout=layout)
    fig.update_layout(barmode='stack')

    # Show the plot
    fig.show()


def settlements(model, forecasted_data, data_list, nn, user, time):
    #values = [model.net_energy[key].value for key in model.net_energy]
    ev = model.ev.get_values()
    th = model.thermos.get_values()
    pv = model.pv.get_values()
    b_charg = model.battery_charging.get_values()
    b_discharg = model.battery_discharging.get_values()

    list_values = list()
    for u in range(nn):
        values = [ev[0, user, h] + th[0, user, h] - data_list[user][2]['load_data_1'][h] +
                  (b_charg[0, user, h] * data_list[user][0]['bat_c_eff_p']) -
                  (b_discharg[0, user, h] * data_list[user][0]['bat_d_eff_p']) - pv[0, user, h]
                  for h in range(time)]
        list_values.append(values)

    matrix = np.transpose(np.array(list_values))
    net_energy = matrix[:, user]
    awards = [model.day_ahead[key].value for key in model.day_ahead]
    settlements_data = []

    for t in range(time):
        neg_node = sum(matrix[t, :][matrix[t, :] < 0])
        pos_node = sum(matrix[t, :][matrix[t, :] > 0])
        if awards[t] < 0:
            if net_energy[t] < 0:
                share_da = net_energy[t] / neg_node
                p_da = share_da * forecasted_data['dam'][0][t] * awards[t]
                #p2p = -share_da * pos_node * forecasted_data['p2p'][0][t]
            elif net_energy[t] > 0:
                share_da = 0
                p_da = 0
                #p2p = net_energy[t] * forecasted_data['p2p'][0][t]
            else:
                share_da = 0
                p_da = 0
                #p2p = 0
        elif awards[t] > 0:
            if net_energy[t] > 0:
                share_da = net_energy[t] / pos_node
                p_da = share_da * forecasted_data['dam'][0][t] * awards[t]
                #p2p = -1 * share_da * neg_node * forecasted_data['p2p'][0][t]
            elif net_energy[t] < 0:
                share_da = 0
                p_da = 0
                #p2p = net_energy[t] * forecasted_data['p2p'][0][t]
            else:
                share_da = 0
                p_da = 0
               #p2p = 0
        else:
            if net_energy[t] == 0:
                share_da = 0
                p_da = 0
                #p2p = 0
            else:
                share_da = 0
                p_da = 0
                #p2p = net_energy[t] * forecasted_data['p2p'][0][t]

        settlement = {
            'Hour': t,
            'Day-Ahead award (kWh)': awards[t],
            'DA price ($/kWh)': forecasted_data['dam'][0][t],
            'Total DA ($)': awards[t] * forecasted_data['dam'][0][t],
            'Net energy (kW)': net_energy[t],
            'Share DA (%)': share_da,
            #'p2p price ($/kWh)': forecasted_data['p2p'][0][t],
            'DA ($) settlement': p_da,
            #'P2P ($) settlement': p2p,
            'Buying vol (kWh)': neg_node,
            'Selling vol (kWh)': pos_node,
            'DA vol (kWh)': abs(share_da * abs(awards[t])),
            'DA (kWh)': share_da * awards[t],
            #'p2p vol (kWh)': abs(p2p) / forecasted_data['p2p'][0][t],
            'Total Vol (kWh)': abs(share_da * abs(awards[t])), #+ abs(p2p) / forecasted_data['p2p'][0][t]
            'Final Payment($)': share_da * awards[t] * forecasted_data['dam'][0][t]
        }

        settlements_data.append(settlement)

        # Create DataFrame from settlements data
        settlements_df = pd.DataFrame(settlements_data)
    return settlements_df


def structure_gain_da(forecasted_data, nt, nn, new_dicts, model1):
    hours = range(nt * 24)
    nodes = range(nn)
    # impact of flexible appliances in DA
    pay_da = sum(forecasted_data['dam'][0, h] * new_dicts[n][2]["load_data_1"][h] for h in hours for n in nodes)
    print("Expected payment for the aggregator without PV and battery:", round(pay_da, 2))
    print("expected payment for the aggregator with PV, battery and smart system", round(model1.objective(), 2))

    # Net values for commitments in DA and AS
    net_da = sum(list(model1.day_ahead.get_values().values()) * forecasted_data['dam'][0])
    regup = list(model1.regup_da.get_values().values())
    regdown = list(model1.regdown_da.get_values().values())
    net_as = (-1) * sum((regup[t] + regdown[t]) * forecasted_data['band'][0, t] for t in hours)
    print("Payments due DA commitments", round(net_da, 2))
    print("Payments due AS realizations", round(net_as, 2))
    print()


def prosumer_comparison_settlements(model, forecasted_data, data_list, nn, user, time):
    settlement = settlements(model, forecasted_data, data_list, nn, user, time)
    pay_da = sum(forecasted_data['dam'][0, h] * data_list[user][2]["load_data_1"][h] for h in range(time))
    print("Expected payment for the prosumer {} without PV and battery:".format(user), round(pay_da, 2))
    print("Expected payment for the prosumer {} with PV, battery and smart system".format(user), round(sum(settlement['Final Payment($)']), 2))

    print()




