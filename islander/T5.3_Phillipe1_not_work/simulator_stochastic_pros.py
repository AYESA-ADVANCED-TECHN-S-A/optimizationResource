import random
import numpy as np
from scipy.stats import norm


def create_bat():
    battery_data = {'bat_soc_o_p': random.uniform(5, 6) / 10,
                    'bat_soc_max_p': 0.85,
                    'bat_soc_min_p': 0.25,
                    'bat_c_eff_p': 0.95,
                    'bat_d_eff_p': 0.97,
                    'bat_kw_max': random.uniform(8, 10) / 10,
                    }
    battery_input(battery_data)
    return battery_data


def battery_input(battery_data):
    battery_data['bat_soc_o'] = battery_data['bat_soc_o_p'] * battery_data['bat_kw_max']
    battery_data['bat_soc_f'] = battery_data['bat_soc_o']
    battery_data['bat_soc_max'] = battery_data['bat_soc_max_p'] * battery_data['bat_kw_max']
    battery_data['bat_soc_min'] = battery_data['bat_soc_min_p'] * battery_data['bat_kw_max']
    del battery_data['bat_soc_min_p'], battery_data['bat_soc_max_p'], battery_data['bat_soc_o_p']
    return battery_data


def solar_out(kw):
    out = np.zeros(24)
    out[range(6, 18)] = norm.pdf(range(6, 18), 12, 2.5)
    out = out.copy() * kw / max(out) * random.uniform(0.8, 1)
    return out


def create_pv():
    pv_data = {'pv_kw': solar_out(random.uniform(3, 6) / 10)}
    return pv_data


def create_load():
    load_data = {'il_kw': np.random.randint(2, 5, (1, 24)) / 10}
    return load_data


def create_price_forecast():
    forecasted_data = {'dam': np.random.randint(20, 50, (1, 24)),
                       'rtm': np.random.randint(20, 80, (1, 24)),
                       'p2p': np.random.randint(20, 30, (1, 24)),}

    forecasted_data['delta_pos'] = forecasted_data['dam'] - 10
    forecasted_data['delta_neg'] = forecasted_data['dam'] + 10
    return forecasted_data


def integration_data(dicts):
    new_dicts = {}
    for d in dicts:
        for key in d:
            if key in new_dicts:
                new_dicts[key].append(d[key])
            else:
                new_dicts[key] = [d[key]]
    return new_dicts


def create_prosumers_list(nuser, nscen):
    dicts = []
    for i in range(nuser):
        battery_data = create_bat()
        for s in range(nscen):
            load_data = create_load()
        pv_data = create_pv()

        input_data = {**pv_data, **load_data, **battery_data}
        dicts.append(input_data)
    forecasted_data = create_price_forecast()
    new_dicts = integration_data(dicts)
    return new_dicts, forecasted_data