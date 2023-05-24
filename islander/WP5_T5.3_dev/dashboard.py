import plotly.graph_objects as go
import numpy as np
import os
import pandas as pd


def count_nonzero_charging_discharging(model, nt, nn):
    count = 0
    count2 = 0
    count3 = 0
    hours = range(nt)
    nodes = range(nn)
    for node in nodes:
        for hour in hours:
            if (round(model.battery_discharging[node, hour].value, 2) != 0) & \
                    (round(model.battery_charging[node, hour].value, 2) != 0):
                print("Discharging in hour", hour, "node", node, ":",
                      round(model.battery_discharging[node, hour].value, 2))
                print("Charging in hour", hour, "node", node, ":",
                      round(model.battery_charging[node, hour].value, 2))
                count += 1
            if round(model.battery_discharging[node, hour].value, 2) < 0:
                print(model.battery_discharging[node, hour].value)
                count2 += 1
            if round(model.battery_charging[node, hour].value, 2) < 0:
                print(model.battery_charging[node, hour].value)
                count3 += 1
    print("Number of charging and discharging happening at the same time:", count)
    print("Number of discharging negatives:", count2)
    print("Number of charging negatives:", count3)


def open_net_energy(model, nn):
    values = [model.net_energy[key].value for key in model.net_energy]
    matrix = np.array(values).reshape((24, nn), order='F')
    nodes = range(nn)

    # Create a DataFrame from the matrix data
    net_energy_df = pd.DataFrame(matrix, columns=nodes)

    # Save DataFrame to an Excel file
    net_energy_df.to_excel('net_energy.xlsx', index=False)

    # Open the Excel file
    import os
    os.startfile('net_energy.xlsx')


def print_net_energy(model, nn):
    values = [model.net_energy[key].value for key in model.net_energy]
    matrix = np.array(values).reshape((24, nn), order='F')
    nodes = range(nn)

    # Create a DataFrame from the matrix data
    net_energy_df = pd.DataFrame(matrix, columns=nodes)
    net_per_hour = net_energy_df.sum(axis=1)
    print(net_per_hour)


def settlements(model, forecasted_data, nn, user):
    values = [model.net_energy[key].value for key in model.net_energy]
    matrix = np.array(values).reshape((24, nn), order='F')
    net_energy = matrix[:, user]
    awards = [model.day_ahead[key].value for key in model.day_ahead]
    settlements_data = []

    for t in range(24):
        neg_node = sum(matrix[:, t][matrix[:, t] < 0])
        pos_node = sum(matrix[:, t][matrix[:, t] > 0])
        if awards[t] < 0:
            if net_energy[t] < 0:
                share_da = net_energy[t] / neg_node
                p_da = share_da * forecasted_data['dam'][0][t] * awards[t]
                p2p = -share_da * pos_node * forecasted_data['p2p'][0][t]
            elif net_energy[t] > 0:
                share_da = 0
                p_da = 0
                p2p = net_energy[t] * forecasted_data['p2p'][0][t]
            else:
                share_da = 0
                p_da = 0
                p2p = 0
        elif awards[t] > 0:
            if net_energy[t] > 0:
                share_da = net_energy[t] / pos_node
                p_da = share_da * forecasted_data['dam'][0][t] * awards[t]
                p2p = -1 * share_da * neg_node * forecasted_data['p2p'][0][t]
            elif net_energy[t] < 0:
                share_da = 0
                p_da = 0
                p2p = net_energy[t] * forecasted_data['p2p'][0][t]
            else:
                share_da = 0
                p_da = 0
                p2p = 0
        else:
            if net_energy[t] == 0:
                share_da = 0
                p_da = 0
                p2p = 0
            else:
                share_da = 0
                p_da = 0
                p2p = net_energy[t] * forecasted_data['p2p'][0][t]

        settlement = {
            'Hour': t,
            'Day-Ahead award (kWh)': awards[t],
            'DA price ($/kWh)': forecasted_data['dam'][0][t],
            'Total DA ($)': awards[t] * forecasted_data['dam'][0][t],
            'Net energy (kW)': net_energy[t],
            'Share DA (%)': share_da,
            'p2p price ($/kWh)': forecasted_data['p2p'][0][t],
            'DA ($) settlement': p_da,
            'P2P ($) settlement': p2p,
            'Buying vol (kWh)': neg_node,
            'Selling vol (kWh)': pos_node,
            'DA vol (kWh)': abs(share_da * abs(awards[t])),
            'p2p vol (kWh)': abs(p2p) / forecasted_data['p2p'][0][t],
            'Total Vol (kWh)': abs(share_da * abs(awards[t])) + abs(p2p) / forecasted_data['p2p'][0][t]
        }

        settlements_data.append(settlement)

        # Create DataFrame from settlements data
        settlements_df = pd.DataFrame(settlements_data)
    return settlements_df


def open_settlements(model, forecasted_data, nn, user):
    settlements_df = settlements(model, forecasted_data, nn, user)
    # Save DataFrame to an Excel file
    settlements_df.to_excel('settlements.xlsx', index=False)

    # Open the Excel file
    os.startfile('settlements.xlsx')


def settlements_vol(model, forecasted_data, nn):
    da_vol_list = []
    p2p_vol_list = []

    for user in range(nn):
        settlements_df = settlements(model, forecasted_data, nn, user)
        da_vol = settlements_df['DA vol (kWh)'].sum()
        p2p_vol = settlements_df['p2p vol (kWh)'].sum()
        da_vol_list.append(da_vol)
        p2p_vol_list.append(p2p_vol)

    volume_data = {
        'User': list(range(nn)),
        'DA Volume (kWh)': da_vol_list,
        'P2P Volume (kWh)': p2p_vol_list
    }

    volume_df = pd.DataFrame(volume_data)
    print(volume_df)
    print("Total DA (kWh)", volume_df['DA Volume (kWh)'].sum())
    print("Total p2p (kWh)", volume_df['P2P Volume (kWh)'].sum())


def plot_bids_and_prices(model, forecasted_data):
    x = list(range(1, 25))
    y1 = list(model.day_ahead.get_values().values())
    y2_da = forecasted_data['dam'][0]
    y2_p2p = forecasted_data['p2p'][0]
    y2_net = y2_da - y2_p2p

    # Create the bar chart trace for day-ahead bids
    bar_trace_da = go.Bar(x=x, y=y1, marker=dict(color='lightblue'), name='Day-Ahead Bids', yaxis='y1')

    # Create the line chart trace for day-ahead prices
    line_trace_da = go.Scatter(x=x, y=y2_da, mode='lines', line=dict(color='red'), name='Day-Ahead Prices', yaxis='y2')

    # Create the line chart trace for peer-to-peer prices
    line_trace_p2p = go.Scatter(x=x, y=y2_p2p, mode='lines', line=dict(color='lightgreen'), name='P2P Prices',
                                yaxis='y2')

    # Create the line chart trace for net market prices
    line_trace_net = go.Scatter(x=x, y=y2_net, mode='lines', line=dict(color='black', dash='dash'),
                                name='Net Market Prices', yaxis='y2')

    # Create the layout
    layout = go.Layout(
        title='Bids and Prices',
        xaxis=dict(title='Hours', tickmode='linear', tick0=1, dtick=1),
        yaxis=dict(title='kW', side='left', position=0),
        yaxis2=dict(title='$/kW', overlaying='y', side='right', position=1)
    )

    # Create the figure
    fig = go.Figure(data=[bar_trace_da, line_trace_da, line_trace_p2p, line_trace_net], layout=layout)

    # Show the plot
    fig.show()


def plot_bids_and_prices_rt(model, forecasted_data, day_ahead):
    x = list(range(1, 25))

    y1_rt = list(model.real_time.get_values().values())
    y1_da = day_ahead

    y2_da = forecasted_data['dam'][0]
    y2_rt = forecasted_data['rtm'][0]

    # Create the bar chart trace for real time bids
    bar_trace_rt = go.Bar(x=x, y=y1_rt, marker=dict(color='lightblue'), name='RealTime Bids', yaxis='y1')

    # Create the bar chart trace for day-ahead bids
    bar_trace_da = go.Bar(x=x, y=y1_da, marker=dict(color='lightpink'), name='Day-ahead Bids', yaxis='y1')

    # Create the line chart trace for net market prices in DA
    line_trace_net_da = go.Scatter(x=x, y=y2_da, mode='lines', line=dict(color='red', dash='dash'),
                                   name='Net Market Prices DA', yaxis='y2')

    line_trace_net_rt = go.Scatter(x=x, y=y2_rt, mode='lines', line=dict(color='blue', dash='dash'),
                                   name='Net Market Prices RT', yaxis='y2')

    # Create the layout
    layout = go.Layout(
        title='Bids and Prices',
        xaxis=dict(title='Hours', tickmode='linear', tick0=1, dtick=1),
        yaxis=dict(title='kW', side='left', position=0),
        yaxis2=dict(title='$/kW', overlaying='y', side='right', position=1)
    )

    # Create the figure
    fig = go.Figure(data=[bar_trace_rt, bar_trace_da, line_trace_net_da, line_trace_net_rt], layout=layout)

    # Show the plot
    fig.show()


def structure_gain(forecasted_data, nt, nn, new_dicts, model1, model2):
    hours = range(nt)
    nodes = range(nn)
    # impact of flexible appliances in DA
    pay_da = sum(forecasted_data['dam'][0, h] * new_dicts['il_kw'][n][0][h] for h in hours for n in nodes)
    print("Expected payments for the aggregator operating in DA without PV and battery:", round(pay_da, 2))
    print("Expected payments for the aggregator operating in DA with PV and battery:", round(model1.objective(), 2))

    # Net values for commitments in DA
    net_da = -1 * sum(list(model1.day_ahead.get_values().values()) * forecasted_data['dam'][0])
    net_rt = {}
    den = {}
    for h in hours:
        den[h] = (list(model2.real_time.get_values().values())[h] -
                     list(model1.day_ahead.get_values().values())[h])
        net_rt[h] = den[h] * forecasted_data['rtm'][0][h]
    tot_rt = -1*sum(net_rt)
    print("Payments due DA commitments", round(net_da, 2))
    print("Payments due RT realizations", round(tot_rt, 2))
    print("diferença horária:", den, "preço RT:", forecasted_data['rtm'][0])


def plot_soc_hourly(model, new_dicts, nn, user):
    values = [model.battery_operation[key].value for key in model.battery_operation]
    matrix = np.array(values).reshape((24, nn), order='F')
    vector = matrix[:, user]
    soco = new_dicts['bat_soc_o'][user]
    soc = [0] * 24
    soc[0] = soco - vector[0]
    for i in range(1, 24):
        soc[i] = soc[i - 1] - vector[i]
    result = [100 * value / new_dicts['bat_kw_max'][user] for value in soc]
    x = np.linspace(1, 24, 24)

    # Create the figure
    fig = go.Figure()

    # Add the line trace for State of Charge (%)
    fig.add_trace(go.Scatter(x=x, y=result, mode='lines+markers', name='Operation', marker=dict(size=8)))

    # Add horizontal lines for Maximum SOC and Minimum SOC
    pmax = 100 * new_dicts['bat_soc_max'][user] / new_dicts['bat_kw_max'][user]
    pmin = 100 * new_dicts['bat_soc_min'][user] / new_dicts['bat_kw_max'][user]
    fig.add_shape(type='line', x0=1, x1=24, y0=pmax, y1=pmax, line=dict(color='red', dash='dash'), name='SOC Max')
    fig.add_shape(type='line', x0=1, x1=24, y0=pmin, y1=pmin, line=dict(color='red', dash='dash'), name='SOC Min')

    # Set x-axis tick locations and labels
    fig.update_xaxes(tickvals=x)

    # Set y-axis tick locations and labels
    fig.update_yaxes(tickvals=np.arange(0, 110, 10), range=[0, 100])

    # Set axis labels and title
    fig.update_layout(
        xaxis=dict(title='Hour'),
        yaxis=dict(title='Battery SOC (%)'),
        title=f'Battery Operation Profile (Node {user})'
    )

    # Add grid lines
    fig.update_layout(xaxis=dict(showgrid=True, gridwidth=0.5, gridcolor='lightgray'),
                      yaxis=dict(showgrid=True, gridwidth=0.5, gridcolor='lightgray'))

    # Show the legend with the three curves
    fig.update_layout(legend=dict(title='Curves', orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
                      showlegend=True)

    # Show the plot
    fig.show()


def plot_node_resources(node, new_dicts, model, nn):
    hours = 24  # Number of hours
    x = np.linspace(1, 24, 24)
    # Get the resource values for the specified node
    load_values = new_dicts['il_kw'][node][0]
    pv_generation_values = new_dicts['pv_kw'][node]
    values = [model.battery_operation[key].value for key in model.battery_operation]
    matrix = np.array(values).reshape((24, nn), order='F')
    battery_operation_values = matrix[node]

    # Create x-axis labels for hours
    x_labels = np.arange(1, hours + 1)

    # Set the width of each bar
    bar_width = 0.2

    # Calculate the offset for the node's bars
    offset = np.linspace(-0.4, 0.4, hours)

    # Set color palette for the bars
    colors = ['rgb(31, 119, 180)', 'rgb(255, 127, 14)', 'rgb(44, 160, 44)']

    # Create figure and axis objects
    fig = go.Figure()

    # Plotting the stacked bars
    for hour in range(hours):
        # Calculate the position for the current hour's bars
        position = x_labels[hour] + offset[hour]

        # Plot the load bar as a negative value
        if hour == 0:
            fig.add_trace(
                go.Bar(x=[position], y=[-load_values[hour]], width=bar_width, marker_color=colors[0], name='Load'))
        else:
            fig.add_trace(
                go.Bar(x=[position], y=[-load_values[hour]], width=bar_width, marker_color=colors[0], showlegend=False))

        # Plot the photovoltaic generation bar
        if hour == 0:
            fig.add_trace(go.Bar(x=[position], y=[pv_generation_values[hour]], width=bar_width, marker_color=colors[1],
                                 name='PV Generation'))
        else:
            fig.add_trace(go.Bar(x=[position], y=[pv_generation_values[hour]], width=bar_width, marker_color=colors[1],
                                 showlegend=False))

        # Plot the battery operation bar
        if battery_operation_values[hour] >= 0:
            if hour == 0:
                fig.add_trace(go.Bar(x=[position], y=[battery_operation_values[hour]], width=bar_width,
                                     base=pv_generation_values[hour], marker_color=colors[2], name='Battery Operation'))
            else:
                fig.add_trace(go.Bar(x=[position], y=[battery_operation_values[hour]], width=bar_width,
                                     base=pv_generation_values[hour], marker_color=colors[2], showlegend=False))
        else:
            if hour == 0:
                fig.add_trace(
                    go.Bar(x=[position], y=[battery_operation_values[hour]], width=bar_width, marker_color=colors[2],
                           name='Battery Operation'))
            else:
                fig.add_trace(
                    go.Bar(x=[position], y=[battery_operation_values[hour]], width=bar_width, marker_color=colors[2],
                           showlegend=False))

    # Set y-axis limits
    fig.update_yaxes(range=[-max(load_values), max(pv_generation_values)])

    # Set x-axis label, y-axis label and title
    fig.update_layout(
        xaxis=dict(title='Hour', tickmode='array', tickvals=x),
        yaxis=dict(title='kW'), title=f'Energy Sources in Node {node}')

    # Set legend
    fig.update_layout(
        legend=dict(
            x=1.02,
            y=1,
            traceorder='normal',
            bgcolor='rgba(0,0,0,0)',
            itemsizing='constant'
        )
    )

    # Show the plot in the browser
    fig.show(renderer='browser')


def plot_battery_operation(model, user, nn):
    hours = range(24)
    values1 = [model.battery_operation[key].value for key in model.battery_operation]
    matrix1 = np.array(values1).reshape((24, nn), order='F')
    battery_operation = matrix1[:, user]

    values2 = [model.battery_charging[key].value for key in model.battery_charging]
    matrix2 = np.array(values2).reshape((24, nn), order='F')
    battery_charging = matrix2[:, user]

    values3 = [model.battery_discharging[key].value for key in model.battery_discharging]
    matrix3 = np.array(values3).reshape((24, nn), order='F')
    battery_discharging = matrix3[:, user]

    # Create the figure
    fig = go.Figure()

    # Create the x-axis labels
    x_labels = np.arange(1, 25)

    # Plot the battery discharging and charging bars
    charging_color = 'lightcoral'
    discharging_color = 'lightskyblue'

    fig.add_trace(go.Bar(x=x_labels, y=-battery_charging, name='Charging', marker_color=charging_color))
    fig.add_trace(go.Bar(x=x_labels, y=battery_discharging, name='Discharging', marker_color=discharging_color))

    # Plot the total battery operation line
    fig.add_trace(
        go.Scatter(x=x_labels, y=battery_operation, mode='lines+markers', name='Total Operation', line_color='blue'))

    # Set x-axis tick locations and labels
    fig.update_xaxes(tickvals=x_labels, title='Hour')

    # Set y-axis label
    fig.update_yaxes(title='Battery Operation (kW)')

    # Add a title
    fig.update_layout(title=f'Battery Operation of node {user}')

    # Add gridlines
    fig.update_xaxes(showgrid=True, gridwidth=0.5, gridcolor='lightgray')
    fig.update_yaxes(showgrid=True, gridwidth=0.5, gridcolor='lightgray')

    # Show the plot in the browser
    fig.show()


def plot_average_soc_hourly(model, new_dicts, nn):
    values = [model.battery_operation[key].value for key in model.battery_operation]
    matrix = np.array(values).reshape((24, nn), order='F')
    result = []
    # Calculate the average SOC for each hour across all users
    for user in range(nn):
        vector = matrix[:, user]
        soco = new_dicts['bat_soc_o'][user]
        soc = [0] * 24
        soc[0] = soco - vector[0]
        for i in range(1, 24):
            soc[i] = soc[i - 1] - vector[i]
        result.append([100 * value / new_dicts['bat_kw_max'][user] for value in soc])
    average_soc = np.mean(result, axis=0)

    x = np.linspace(1, 24, 24)

    # Create the figure
    fig = go.Figure()

    # Add the line trace for Average State of Charge (%)
    fig.add_trace(go.Scatter(x=x, y=average_soc, mode='lines+markers', name='Average SOC', marker=dict(size=8)))

    # Set x-axis tick locations and labels
    fig.update_xaxes(tickvals=x)

    # Set y-axis tick locations and labels
    fig.update_yaxes(tickvals=np.arange(0, 110, 10), range=[0, 100])

    # Set axis labels and title
    fig.update_layout(
        xaxis=dict(title='Hour'),
        yaxis=dict(title='Average SOC (%)'),
        title='Average Battery Operation Profile'
    )

    # Add grid lines
    fig.update_layout(xaxis=dict(showgrid=True, gridwidth=0.5, gridcolor='lightgray'),
                      yaxis=dict(showgrid=True, gridwidth=0.5, gridcolor='lightgray'))

    # Show the legend
    fig.update_layout(legend=dict(title='Curves', orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
                      showlegend=True)

    # Show the plot
    fig.show()
