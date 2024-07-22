import pandas as pd
import numpy as np


def prevent_simultaneous_charging_discharging(model):
    t_range = getattr(model, "period_range")
    p_range = getattr(model, "prosumers_range")
    s_range = getattr(model, "scenarios_range")

    cont = 0
    for s in s_range:
        for p in p_range:
            for t in t_range:
                if getattr(model, "battery_charging")[s, p, t].value > 0.000001 and \
                        getattr(model, "battery_discharging")[
                            s, p, t].value > 0.0000001:
                    cont += 1
                    print(f" Simultaneous Charging Discharging Scenario {s} Prosumer {p} Time{t}")

    if cont == 0:
        print(f"No Simultaneous Charging and Discharging")



def analysing_dessagregation(model, data_dict):

    """
    This method is designed to create DataFrame pandas and **debug** to compare the results.
    """

    t_range = getattr(model, "period_range")
    p_range = getattr(model, "prosumers_range")
    s_range = getattr(model, "scenarios_range")

    da_b = [[getattr(model, "da_building")[s, t].value for t in t_range] for s in p_range]
    p2p_b = [[getattr(model, "p2p_building")[s, t].value for t in t_range] for s in p_range]

    affr_u_b = [[[getattr(model, "affr_up_building")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]
    affr_d_b= [[[getattr(model, "affr_down_building")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]
    fcr_b = [[[getattr(model, "fcr_building")[s, p, t].value for t in t_range] for p in p_range] for s in s_range]

    eps_p_b = [[getattr(model, "eps_positive_building")[p, t].value for t in t_range] for p in p_range]
    eps_n_b = [[getattr(model, "eps_negative_building")[p, t].value for t in t_range] for p in p_range]

    df_da = pd.DataFrame(list(zip(*da_b)))
    df_da['Suma'] = df_da.abs().sum(axis=1)
    df_da["DA market"] = data_dict["da"]

    df_p2p = pd.DataFrame(list(zip(*p2p_b)))
    df_p2p['Suma'] = df_p2p.sum(axis=1)

    df_ep = pd.DataFrame(list(zip(*eps_p_b)))
    df_ep['Suma'] = df_ep.abs().sum(axis=1)

    df_en = pd.DataFrame(list(zip(*eps_n_b)))
    df_en['Suma'] = df_en.abs().sum(axis=1)

    df_u = []
    df_d = []
    df_f = []

    for s in s_range:
        df_u.append(pd.DataFrame(list(zip(*affr_u_b[s]))))
        df_u[s]['Suma'] = df_u[s].abs().sum(axis=1)
        df_u[s]["aFFR_up market"] = np.array(data_dict["affr_up"]) * model.market_probability_scenarios[s]["aFRR-u"]

        df_d.append(pd.DataFrame(list(zip(*affr_d_b[s]))))
        df_d[s]['Suma'] = df_d[s].abs().sum(axis=1)
        df_d[s]["aFFR_down market"] = np.array(data_dict["affr_down"]) * model.market_probability_scenarios[s]["aFRR-d"]

        df_f.append(pd.DataFrame(list(zip(*fcr_b[s]))))
        df_f[s]['Suma'] = df_f[s].abs().sum(axis=1)
        df_f[s]["fcr market"] = np.array(data_dict["fcr"]) * model.market_probability_scenarios[s]["FCR"]


    print()

