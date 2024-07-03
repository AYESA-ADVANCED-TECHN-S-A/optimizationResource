import pandas as pd
import numpy as np


import utils.data_simulator


def get_solar_forecast(days, num_prosumers, num_offers_hour, real_data, all_zero):
    """
    Create pv data for each prosumer
    Args:
        days: Number of days
        num_prosumers: Number of prosummers
        num_offers_hour: Granularity
        real_data: Creates randorized data if the value is False
        all_zero: All values are 0

    Returns:
    Returns pv values
    """

    if all_zero:
        pv = [[0] * 24 * days] * num_prosumers

    elif real_data:
        pv = [[
                  0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.1, 0.4, 0.75, 1.25, 1.6, 1.9,
                  2.0, 1.9, 1.6, 1.25, 0.75, 0.4, 0.1, 0.0, 0.0, 0.0, 0.0, 0.0
              ] * days] * num_prosumers
    else:
        pv = utils.data_simulator.generate_solar_generation(days=days, mean_max_power=2,
                                                            num_prosumers=num_prosumers,
                                                            num_data_hour=num_offers_hour)

    return pv


def get_consumption_forecast(days, num_prosumers, num_offers_hour, real_data, all_zero):
    """
    Create consumption data for each prosumer
    Args:
        days: Number of days
        num_prosumers: Number of prosummers
        num_offers_hour: Granularity
        real_data: Creates randorized data if the value is False
        all_zero: All values are 0

    Returns:
    Returns consumption values
    """

    if all_zero:
        cons = [[0] * 24 * days] * num_prosumers

    elif real_data:
        cons = [[0.8, 0.8, 0.8, 0.8, 0.8, 0.8, 2.0, 2.0, 2.0, 0.5, 0.5, 0.5,
                 0.5, 0.5, 0.5, 0.5, 0.5, 2.5, 2.5, 2.5, 2.5, 2.5, 0.8, 0.8
                 ] * days] * num_prosumers
    else:
        cons = utils.data_simulator.generate_consumption(days=days, mean_consumption=1.5, variability=1,
                                                         num_prosumers=num_prosumers, num_data_hour=num_offers_hour)

    return cons


def get_market_prices(days, num_data_hour, real):
    """

    Args:
        days: Number of days
        num_data_hour: Granularity
        real: Creates randorized data if the value is False

    Returns:

    """

    aux_dict = {}

    # Data from 7/4/23 https://transparency.entsoe.eu/

    if real:
        aux_dict["affr_up"] = create_prices_every_x_hours(prices=[0.6, 1.13, 2.15, 0.5, 2.22, 1.54] * days, hours=4,
                                                          num_data_hour=num_data_hour)
        aux_dict["affr_down"] = create_prices_every_x_hours(prices=[0.86, 0.62, 0.72, 2.02, 0.54, 0.23] * days,
                                                            hours=4,
                                                            num_data_hour=num_data_hour)
        aux_dict["fcr"] = create_prices_every_x_hours(prices=[1.4, 1.5, 2.21, 1.86, 2.0, 1.21] * days, hours=4,
                                                      num_data_hour=num_data_hour)

        # Data from 1/10/23 https://transparency.entsoe.eu/

        aux_dict["da"] = create_prices_every_x_hours(
            prices=[370.66, 339.85, 288.97, 287.88, 282.86, 288.00, 342.56, 368.00, 368.86, 290.75, 238.46, 157.66,
                    92.80, 55.52, 67.78, 134.46, 219.80, 322.99, 530.12, 629.82, 596.72, 505.33, 491.90, 409.30] * days,
            hours=1, num_data_hour=num_data_hour)

        aux_dict["affr_up_activation"] = create_prices_every_x_hours(prices=[145, 150, 146, 0.5, 150, 150] * days,
                                                                     hours=4,
                                                                     num_data_hour=num_data_hour)
        aux_dict["affr_down_activation"] = create_prices_every_x_hours(prices=[-43, 0, -30, 60, 0, -22] * days,
                                                                       hours=4,
                                                                       num_data_hour=num_data_hour)
        aux_dict["fcr_activation"] = create_prices_every_x_hours(prices=[1.4, 1.5, 2.21, 1.86, 2.0, 1.21] * days,
                                                                 hours=4,
                                                                 num_data_hour=num_data_hour)
    else:
        aux_dict["affr_up"] = create_prices_every_x_hours(
            utils.data_simulator.generate_random_prices(num_values=6 * days,
                                                        normal_limit=2.0),
            hours=4, num_data_hour=num_data_hour)
        aux_dict["affr_down"] = create_prices_every_x_hours(
            utils.data_simulator.generate_random_prices(num_values=6 * days,
                                                        normal_limit=2.0),
            hours=4,
            num_data_hour=num_data_hour)
        aux_dict["fcr"] = create_prices_every_x_hours(utils.data_simulator.generate_random_prices(num_values=6 * days,
                                                                                                  normal_limit=2.0),
                                                      hours=4,
                                                      num_data_hour=num_data_hour)

        aux_dict["da"] = create_prices_every_x_hours(
            prices=utils.data_simulator.generate_random_prices(num_values=24 * days,
                                                               normal_limit=500.0, center_value=50, rare_limit=-10,
                                                               rare_probability=0.01),
            hours=1, num_data_hour=num_data_hour)

        aux_dict["affr_up_activation"] = create_prices_every_x_hours(
            utils.data_simulator.generate_random_prices(num_values=6 * days,
                                                        normal_limit=200.0, center_value=0, rare_limit=-10,
                                                        rare_probability=0.1),
            hours=4,
            num_data_hour=num_data_hour)
        aux_dict["affr_down_activation"] = create_prices_every_x_hours(
            utils.data_simulator.generate_random_prices(num_values=6 * days,
                                                        normal_limit=-50.0, center_value=0, rare_limit=10,
                                                        rare_probability=0.1),
            hours=4,
            num_data_hour=num_data_hour)
        aux_dict["fcr_activation"] = create_prices_every_x_hours(
            prices=utils.data_simulator.generate_random_prices(num_values=6 * days,
                                                               normal_limit=50.0, center_value=-50),
            hours=4,
            num_data_hour=num_data_hour)

    aux_dict["da"] = [125] * 24 * days

    return aux_dict


def create_prices_every_x_hours(prices, hours, num_data_hour):
    """
    It takes each price and enters it as many times as there are hours in a list.
    Each hour can have several values
    """
    final_list = []
    for p in prices:
        final_list = final_list + ([p] * hours * num_data_hour)

    return final_list


def calculate_percentage_columns(df, nom_colum_div):
    """
    Divide each column of the df by the selected column.
    Returns a df with the result
    """

    per_df = pd.DataFrame()
    col_name = df.columns
    for c in col_name:
        per_df[f"{c}_per"] = df[c]/df[nom_colum_div]*100

    per_df = per_df.drop(f"{nom_colum_div}_per", axis=1)

    return per_df.fillna(0)


def build_percentage_market(model, data_dict):
    """
    For each market the value provided by each building is taken by calculating the percentage share.
    """

    t_range = getattr(model, "period_range")
    p_range = getattr(model, "prosumers_range")
    s_range = getattr(model, "scenarios_range")

    da_b = [[getattr(model, "da_building")[p, t].value for t in t_range] for p in p_range]

    affr_u_b = [[[getattr(model, "affr_up_building")[s, p, t].value for t in t_range] for p in p_range] for s in
                s_range]
    affr_d_b = [[[getattr(model, "affr_down_building")[s, p, t].value for t in t_range] for p in p_range] for s in
                s_range]
    fcr_b = [[[getattr(model, "fcr_building")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]

    df_da = pd.DataFrame(list(zip(*da_b)))
    df_da["DA market"] = data_dict["da"]
    df_da_p = calculate_percentage_columns(df_da, "DA market")

    df_u = []
    df_d = []
    df_f = []

    for s in s_range:
        df_u.append(pd.DataFrame(list(zip(*affr_u_b[s]))))
        df_u[s]["aFFR_up market"] = np.array(data_dict["affr_up"]) * model.market_probability_scenarios[s]["aFRR-u"]
        if model.market_probability_scenarios[s]["aFRR-u"] > 0:
            df_u_p = calculate_percentage_columns(df_u[s], "aFFR_up market")

        df_d.append(pd.DataFrame(list(zip(*affr_d_b[s]))))
        df_d[s]["aFFR_down market"] = np.array(data_dict["affr_down"]) * model.market_probability_scenarios[s]["aFRR-d"]
        if model.market_probability_scenarios[s]["aFRR-d"] > 0:
            df_d_p = calculate_percentage_columns(df_d[s], "aFFR_down market")

        df_f.append(pd.DataFrame(list(zip(*fcr_b[s]))))
        df_f[s]["fcr market"] = np.array(data_dict["fcr"]) * model.market_probability_scenarios[s]["FCR"]

        if model.market_probability_scenarios[s]["FCR"] < 0:
            df_f_u_p = calculate_percentage_columns(df_f[s], "fcr market")
        if model.market_probability_scenarios[s]["FCR"] > 0:
            df_f_d_p = calculate_percentage_columns(df_f[s], "fcr market")

    building_percentage_market = {
        "da": df_da_p.values.T.tolist(),
        "affr_up": df_u_p.values.T.tolist(),
        "affr_down": df_d_p.values.T.tolist(),
        "fcr_down": df_f_d_p.values.T.tolist(),
        "fcr_up": df_f_u_p.values.T.tolist(),
    }

    return building_percentage_market


def build_percentage_market_intraday(model, data_dict):
    """
    For each market the value provided by each building is taken by calculating the percentage share.
    """

    t_range = getattr(model, "period_range")
    p_range = getattr(model, "prosumers_range")
    s_range = getattr(model, "scenarios_range")

    da_b = [[getattr(model, "da_building")[p, t].value for t in t_range] for p in p_range]

    affr_u_b = [[[getattr(model, "affr_up_building")[s, p, t].value for t in t_range] for p in p_range] for s in
                s_range]
    affr_d_b = [[[getattr(model, "affr_down_building")[s, p, t].value for t in t_range] for p in p_range] for s in
                s_range]
    fcr_b = [[[getattr(model, "fcr_building")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]

    id_u = [[getattr(model, "intra_day_building_up")[p, t].value for t in t_range] for p in p_range]
    id_d = [[getattr(model, "intra_day_building_down")[p, t].value for t in t_range] for p in p_range]
    id = [[id_d[p][t] - id_u[p][t] for t in range(len(t_range))] for p in range(len(p_range))]

    df_da = pd.DataFrame(list(zip(*da_b)))
    df_da["DA market"] = data_dict["da"]
    df_da_p = calculate_percentage_columns(df_da, "DA market")

    df_id = pd.DataFrame(list(zip(*id)))
    df_id["IntraDay"] = df_id.sum(axis=1)
    df_id_p = calculate_percentage_columns(df_id, "IntraDay")

    df_u = []
    df_d = []
    df_f = []

    for s in s_range:
        df_u.append(pd.DataFrame(list(zip(*affr_u_b[s]))))
        df_u[s]["aFFR_up market"] = np.array(data_dict["affr_up"]) * model.market_probability_scenarios[s]["aFRR-u"]
        if model.market_probability_scenarios[s]["aFRR-u"] > 0:
            df_u_p = calculate_percentage_columns(df_u[s], "aFFR_up market")

        df_d.append(pd.DataFrame(list(zip(*affr_d_b[s]))))
        df_d[s]["aFFR_down market"] = np.array(data_dict["affr_down"]) * model.market_probability_scenarios[s]["aFRR-d"]
        if model.market_probability_scenarios[s]["aFRR-d"] > 0:
            df_d_p = calculate_percentage_columns(df_d[s], "aFFR_down market")

        df_f.append(pd.DataFrame(list(zip(*fcr_b[s]))))
        df_f[s]["fcr market"] = np.array(data_dict["fcr"]) * model.market_probability_scenarios[s]["FCR"]

        if model.market_probability_scenarios[s]["FCR"] < 0:
            df_f_u_p = calculate_percentage_columns(df_f[s], "fcr market")
        if model.market_probability_scenarios[s]["FCR"] > 0:
            df_f_d_p = calculate_percentage_columns(df_f[s], "fcr market")

    building_percentage_market = {
        "da": df_da_p.values.T.tolist(),
        "intraDay": df_id_p.values.T.tolist(),
        "affr_up": df_u_p.values.T.tolist(),
        "affr_down": df_d_p.values.T.tolist(),
        "fcr_down": df_f_d_p.values.T.tolist(),
        "fcr_up": df_f_u_p.values.T.tolist(),
    }

    return building_percentage_market

