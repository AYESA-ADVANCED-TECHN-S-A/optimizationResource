import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pyomo.environ as pe


def plot_pyomo_market(model):

    index_set = getattr(model, "period_range")

    da_market = [getattr(model, "da_market")[t].value for t in index_set]
    afrr_d_market = [getattr(model, "afrr_down")[t].value for t in index_set]
    afrr_u_market = [getattr(model, "afrr_up")[t].value for t in index_set]
    da_market_price = [getattr(model, "da_market_price")[t] for t in index_set]
    afrr_market_price = [getattr(model, "afrr_market_price")[t] for t in index_set]

    # Crear un DataFrame para Plotly
    df = pd.DataFrame({
        'Tiempo': list(index_set),
        'DA': da_market,
        'aFRR_down': afrr_d_market,
        'aFRR_up': afrr_u_market,
        'Price DA': da_market_price,
        'Price aFRR': afrr_market_price
    })

    fig = go.Figure()
    fig.add_trace(go.Bar(x=df['Tiempo'], y=df['DA'], name='DA'))
    fig.add_trace(go.Bar(x=df['Tiempo'], y=df['aFRR_down'], name='aFRR_down'))
    fig.add_trace(go.Bar(x=df['Tiempo'], y=df['aFRR_up'], name='aFRR_up'))
    fig.add_trace(go.Scatter(x=df['Tiempo'], y=df['Price DA'], mode='lines', name='Price DA'))
    fig.add_trace(go.Scatter(x=df['Tiempo'], y=df['Price aFRR'], mode='lines', name='Price aFRR'))

    # Market and Price
    fig.update_layout(
        title='Energy sold DA Market',
        xaxis_title='Time',
        legend=dict(title='Variables'),
    )

    fig.show()


def plot_battery_SoC(model):
    """
    Paint the battery socket of each Prosumer. Paint in N columns and M rows
    """

    time = getattr(model, "period_range")
    prosumer = getattr(model, "prosumers_range")
    scenarios = getattr(model, "scenarios_range")

    soc = [[[getattr(model, "battery_soc")[s, p, t].value for t in time] for p in prosumer] for s in scenarios]
    soc_max = [getattr(model, "bat_max_soc")[p] for p in prosumer]
    soc_min = [getattr(model, "bat_min_soc")[p] for p in prosumer]

    num_prosumers = len(prosumer)
    num_cols = 3
    num_rows = (num_prosumers + num_cols - 1) // num_cols
    fig = make_subplots(rows=num_rows, cols=num_cols, shared_xaxes=True)

    for i in prosumer:
        row = (i // num_cols) + 1
        col = (i % num_cols) + 1

        soc_trace = []
        # SoC
        for s in scenarios:
            soc_trace.append(go.Scatter(
                x=list(time),
                y=soc[s][i],
                mode='lines+markers',
                name=f'SOC Prosumer {i} - s{s}'
            ))

        #  Max SoC
        soc_max_trace = go.Scatter(
            x=list(time),
            y=[soc_max[i]] * len(time),
            mode='lines',
            line=dict(dash='dash', color='red'),
            showlegend=False
        )

        # Min SoC
        soc_min_trace = go.Scatter(
            x=list(time),
            y=[soc_min[i]] * len(time),
            mode='lines',
            line=dict(dash='dash', color='blue'),
            showlegend=False
        )

        for s in scenarios:
            fig.add_trace(soc_trace[s], row=row, col=col)
        fig.add_trace(soc_max_trace, row=row, col=col)
        fig.add_trace(soc_min_trace, row=row, col=col)

        fig.update_yaxes(title_text=f'P {i}', row=row, col=col)

    for c in range(1, num_cols + 1):
        fig.update_xaxes(title_text='Time', row=num_rows, col=c)

    fig.update_layout(title_text='Prosumer SoC Evolution', height=500*num_prosumers)

    fig.show()


def plot_battery_SoC_aggregated(model):
    """
    Paint the battery mean SoC aggregated for each scenario
    """

    time = getattr(model, "period_range")
    prosumer = getattr(model, "prosumers_range")
    scenarios = getattr(model, "scenarios_range")


    soc_mean = [[np.mean([getattr(model, "battery_soc")[s, p, t].value for p in prosumer]) for t in time] for s in scenarios]
    soc_max = np.mean([getattr(model, "bat_max_soc")[p] for p in prosumer])
    soc_min = np.mean([getattr(model, "bat_min_soc")[p] for p in prosumer])

    num_prosumers = len(prosumer)
    fig = make_subplots(rows=1, cols=1, shared_xaxes=True)


    soc_trace = []
    # SoC
    for s in scenarios:
        soc_trace.append(go.Scatter(
            x=list(time),
            y=soc_mean[s],
            mode='lines+markers',
            name=f'SOC s{s}'
        ))

        #  Max SoC
        soc_max_trace = go.Scatter(
            x=list(time),
            y=[soc_max] * len(time),
            mode='lines',
            line=dict(dash='dash', color='red'),
            showlegend=False
        )

        # Min SoC
        soc_min_trace = go.Scatter(
            x=list(time),
            y=[soc_min] * len(time),
            mode='lines',
            line=dict(dash='dash', color='blue'),
            showlegend=False
        )

    for s in scenarios:
        fig.add_trace(soc_trace[s])
    fig.add_trace(soc_max_trace)
    fig.add_trace(soc_min_trace)

    fig.update_yaxes(title_text=f'Mean SoC')


    fig.update_xaxes(title_text='Time')

    fig.update_layout(title_text='Prosumer SoC Evolution')

    fig.show()


def plot_generation_consumption_aggregated(model):
    """
    Paint the battery mean generation and consumption aggregated for each scenario
    """

    time = getattr(model, "period_range")
    prosumer = getattr(model, "prosumers_range")
    scenarios = getattr(model, "scenarios_range")


    pv_mean = [[np.mean([getattr(model, "pv")[s, p, t].value for p in prosumer]) for t in time] for s in scenarios]
    consumption_mean = [np.mean([getattr(model, "consumption")[p] [t] for p in prosumer]) for t in time]
    battery_mean = [[np.mean([getattr(model, "battery_operation")[s, p, t].value for p in prosumer]) for t in time] for s in scenarios]

    fig = make_subplots(rows=1, cols=1, shared_xaxes=True)


    pv_trace = []
    battery_trace = []
    consumption_trace = []

    # SoC
    for s in scenarios:
        pv_trace.append(go.Scatter(
            x=list(time),
            y=pv_mean[s],
            mode='lines+markers',
            name=f'PV s{s}'
        ))
        battery_trace.append(go.Scatter(
            x=list(time),
            y=battery_mean[s],
            mode='lines+markers',
            name=f'Battery s{s}'
        ))
    consumption_trace.append(go.Scatter(
        x=list(time),
        y=consumption_mean,
        mode='lines+markers',
        name=f'Consumption'
    ))

    for s in scenarios:
        fig.add_trace(battery_trace[s])
        fig.add_trace(pv_trace[s])
    fig.add_trace(consumption_trace[0])

    fig.update_yaxes(title_text=f'Power')
    fig.update_xaxes(title_text='Time')

    fig.update_layout(title_text='Generation and Consumption Aggregated')

    fig.show()


def plot_battery_charge_discharge(model):
    """
    Paint charge and discharge of every building
    """

    time = getattr(model, "period_range")
    prosumer = getattr(model, "prosumers_range")
    scenarios = getattr(model, "scenarios_range")

    charge = [[[getattr(model, "battery_charging")[s, p, t].value for t in time] for p in prosumer] for s in scenarios]
    discharge = [[[getattr(model, "battery_discharging")[s, p, t].value * -1 for t in time] for p in prosumer] for s in scenarios]
    soc = [[[getattr(model, "battery_soc")[s, p, t].value for t in time] for p in prosumer] for s in scenarios]


    num_prosumers = len(prosumer)
    num_cols = 3
    num_rows = (num_prosumers + num_cols - 1) // num_cols
    fig = make_subplots(rows=num_rows, cols=num_cols, shared_xaxes=True)

    charge_color = ['#8B0000', '#CD5C5C', '#FFA07A', '#FFC0CB']

    discharge_color = ['#000080', '#0000FF', '#5F9EA0', '#87CEEB']

    for i in prosumer:
        row = (i // num_cols) + 1
        col = (i % num_cols) + 1

        charge_trace = []
        soc_trace = []
        discharge_trace = []

        for s in scenarios:
            # Charge
            charge_trace.append(go.Bar(
                x=list(time),
                y=charge[s][i],
                name=f'Charge P{i} - s{s}',
                marker=dict(color=charge_color[s])
            ))

            # Discharge
            discharge_trace.append(go.Bar(
                x=list(time),
                y=discharge[s][i],
                name=f'Discharge P{i} - s{s}',
                marker=dict(color=discharge_color[s])
            ))

            # SoC
            soc_trace.append(go.Scatter(
                x=list(time),
                y=soc[s][i],
                mode='lines+markers',
                name=f'SOC Prosumer {i} - s{s}'
            ))


        for s in scenarios:
            fig.add_trace(charge_trace[s], row=row, col=col)
            fig.add_trace(discharge_trace[s], row=row, col=col)
            fig.add_trace(soc_trace[s], row=row, col=col)

        fig.update_yaxes(title_text=f'P {i}', row=row, col=col)

    for c in range(1, num_cols + 1):
        fig.update_xaxes(title_text='Time', row=num_rows, col=c)

    fig.update_layout(title_text='Prosumer Charge/Discharge Evolution', height=500*num_prosumers)

    fig.show()


def plot_buildings_energy(model):
    """
    Paint the battery, pv generation and external energy of building. Paint in N columns and M rows
    """

    time = getattr(model, "period_range")
    prosumer = getattr(model, "prosumers_range")

    soc = [[getattr(model, "battery_soc")[p, t].value for t in time] for p in prosumer]
    pv = [[getattr(model, "pv")[p, t].value for t in time] for p in prosumer]
    net = [[pe.value(model.building_energy[p, t])for t in time] for p in prosumer]
    bat_char = [[getattr(model, "battery_charging")[p, t].value for t in time] for p in prosumer]
    bat_disch = [[getattr(model, "battery_discharging")[p, t].value for t in time] for p in prosumer]

    num_prosumers = len(prosumer)
    num_cols = 1
    num_rows = (num_prosumers + num_cols - 1) // num_cols
    fig = make_subplots(rows=num_rows, cols=num_cols, shared_xaxes=True)

    for i in prosumer:
        row = (i // num_cols) + 1
        col = (i % num_cols) + 1

        if i == 0:
            sl = True
        else:
            sl = False

        # SoC
        soc_trace = go.Scatter(
            x=list(time),
            y=soc[i],
            mode='lines+markers',
            name=f'SOC Prosumer',
            showlegend=sl
        )

        #  External energy
        net_trace = go.Scatter(
            x=list(time),
            y=net[i],
            mode='lines',
            line=dict(dash='dash', color='red'),
            name=f'Aggegation Energy',
            showlegend=sl
        )

        # pv
        pv_trace = go.Scatter(
            x=list(time),
            y=pv[i],
            mode='lines',
            line=dict(dash='dash', color='yellow'),
            name=f'PV',
            showlegend=sl
        )

        # Battery Charging
        bat_char_trace = go.Bar(
            x=list(time),
            y=bat_char[i],
            name=f'Charging',
            marker=dict(
                color='red'
            ),
            showlegend=sl
        )

        # Battery Discharging
        bat_disch_trace = go.Bar(
            x=list(time),
            y=bat_disch[i],
            name=f'Discharging',
            marker=dict(
                color='green'
            ),
            showlegend=sl
        )

        fig.add_trace(soc_trace, row=row, col=col)
        fig.add_trace(pv_trace, row=row, col=col)
        fig.add_trace(net_trace, row=row, col=col)
        fig.add_trace(bat_disch_trace, row=row, col=col)
        fig.add_trace(bat_char_trace, row=row, col=col)

        fig.update_yaxes(title_text=f'P {i}', row=row, col=col)

    for c in range(1, num_cols + 1):
        fig.update_xaxes(title_text='Time', row=num_rows, col=c)

    fig.update_layout(title_text='Building evolution', height=500*num_prosumers)

    fig.show()