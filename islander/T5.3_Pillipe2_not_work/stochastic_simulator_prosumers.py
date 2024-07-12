import random
import numpy as np


class ProsumersData:
    def __init__(self):
        self.battery_data = None
        self.pv_data = None
        self.load_data = None
        self.ev_data = None
        self.thermos_data = None
        self.forecasted_data = None

    def get_prosumers_data(self, nsc, ndays):
        self.create_battery()
        self.create_pv(nsc, ndays)
        self.create_load(nsc, ndays)
        self.create_ev(ndays)
        self.create_thermos(ndays)

        data_list = [self.battery_data, self.pv_data, self.load_data, self.ev_data,
                     self.thermos_data]
        return data_list

    def get_forecast(self, ndays):
        self.create_price_forecast(ndays)
        forecasted_data = self.forecasted_data
        return forecasted_data

    def create_battery(self):
        battery_data = {
            'bat_soc_o_p': random.uniform(5, 6) / 10,
            'bat_soc_max_p': 0.85,
            'bat_soc_min_p': 0.25,
            'bat_c_eff_p': 0.90,
            'bat_d_eff_p': 0.93,
            'bat_kw_max': random.uniform(3, 5)
        }
        self.battery_data = self.battery_input(battery_data)
        return self.battery_data

    def create_pv(self, nsc, ndays):
        pv_data_dict = {}
        mu = 12  # Mean value for the normal distribution
        sigma = 2  # Standard deviation for the normal distribution
        for i in range(1, nsc + 1):
            pv_period = []
            for j in range(ndays):
                output = np.zeros(24)
                for hour in range(6, 18):
                    # Calculate the probability density at the current hour
                    prob_density = np.exp(-((hour - mu) ** 2) / (2 * sigma ** 2))
                    # Generate a random number with uncertainty
                    uncertainty = random.uniform(0.25, 1)
                    # Calculate the solar output for the current hour
                    output[hour] = prob_density * uncertainty
                out = 5*output.copy() * (random.uniform(6, 8) / 10) / max(output) * random.uniform(0.8, 1)
                pv_period.extend(out)
            pv_data_dict[f'pv_data_{i}'] = pv_period
        self.pv_data = pv_data_dict
        return self.pv_data

    def create_load(self, nsc, ndays):
        mv = [0.35, 0.30, 0.28, 0.27, 0.28, 0.28, 0.31, 0.35, 0.37, 0.40, 0.38, 0.38, 0.38, 0.40, 0.38, 0.40, 0.43,
              0.45, 0.50, 0.45, 0.43, 0.40, 0.38, 0.35]
        load_data_dict = {}
        for i in range(1, nsc + 1):
            load_data = []
            for d in range(ndays):
                for j in range(24):
                    medium_value = mv[j % len(mv)]
                    load_data.extend([np.random.normal(medium_value, 0.04)])
            load_data_dict[f'load_data_{i}'] = load_data
        self.load_data = load_data_dict
        return self.load_data

    def create_ev(self, ndays):
        ev_data = {'ev_soc_o_p': random.uniform(2, 5) / 10,
                   'ev_soc_max_p': 0.8,
                   'ev_soc_min_p': 0.2,
                   'ev_eff': 0.97,
                   'ev_t_de': '09:00:00',
                   'ev_t_ar': '18:00:00',
                   'ev_kw_max': 4, }
        ev_data['ev_soc_usage'] = 0.30 * ev_data['ev_kw_max']
        ev_data['ev_soc_de'] = 0.30 * ev_data['ev_kw_max']
        self.ev_data = self.ev_input(ev_data)
        self.ev_data['ev_T'], self.ev_data['T_out'], self.ev_data['ev_t_de'] = self.hour_vector(self.ev_data, ndays)
        return self.ev_data

    def create_thermos(self, ndays):
        self.thermos_data = {'TH_kw_max': random.uniform(1, 2),
                             'TH_t_res': random.uniform(2, 4),
                             'TH_t_const': random.uniform(1, 3),
                             'TH_t_perf': random.uniform(3, 5),
                             'TH_t_tempo': 20}
        t_out_period = []
        conf_min_period = []
        conf_max_period = []
        for j in range(ndays):
            t_out = np.random.randint(4, 10, (1, 24))
            conf_min = np.random.randint(17, 18, (1, 24))
            conf_max = np.random.randint(23, 24, (1, 24))

            t_out_period.extend(t_out[0])
            conf_min_period.extend(conf_min[0])
            conf_max_period.extend(conf_max[0])

        self.thermos_data['TH_tout'] = t_out_period
        self.thermos_data['TH_conf_min'] = conf_min_period
        self.thermos_data['TH_conf_max'] = conf_max_period
        return self.thermos_data

    def create_price_forecast(self, ndays):
        self.forecasted_data = {'dam': np.random.randint(40, 60, (1, 24*ndays))/1000,
                                'rtm': np.random.randint(20, 80, (1, 24 * ndays)) / 1000,
                                'band': np.random.randint(15, 20, (1, 24*ndays))/1000,
                                'regup': random.uniform(0.25, 0.45) * np.random.randint(60, 80, (1, 24*ndays))/1000,
                                'regdown': random.uniform(0, 0.1) * np.random.randint(30, 40, (1, 24*ndays))/1000,
                                'bns': np.random.randint(35, 40, (1, 24*ndays))/1000}

        self.forecasted_data['imb_pos'] = self.forecasted_data['dam'] - 0.01
        self.forecasted_data['imb_neg'] = self.forecasted_data['dam'] + 0.01

        return self.forecasted_data

    @staticmethod
    def battery_input(battery_data):
        battery_data['bat_soc_o'] = battery_data['bat_soc_o_p'] * battery_data['bat_kw_max']
        battery_data['bat_soc_f'] = battery_data['bat_soc_o']
        battery_data['bat_soc_max'] = battery_data['bat_soc_max_p'] * battery_data['bat_kw_max']
        battery_data['bat_soc_min'] = battery_data['bat_soc_min_p'] * battery_data['bat_kw_max']
        del battery_data['bat_soc_min_p'], battery_data['bat_soc_max_p'], battery_data['bat_soc_o_p']
        return battery_data

    @staticmethod
    def ev_input(ev_data):
        ev_data['ev_soc_o'] = ev_data['ev_soc_o_p'] * ev_data['ev_kw_max']
        ev_data['ev_soc_min'] = ev_data['ev_soc_min_p'] * ev_data['ev_kw_max']
        ev_data['ev_soc_max'] = ev_data['ev_soc_max_p'] * ev_data['ev_kw_max']
        ev_data['ev_kw_max'] = ev_data['ev_kw_max'] * 0.2
        del ev_data['ev_soc_o_p'], ev_data['ev_soc_min_p'], ev_data['ev_soc_max_p']
        return ev_data

    @staticmethod
    def hour_vector(input_data, ndays):
        t = list(range(0, 24 * ndays))
        ho = int(input_data['ev_t_de'].split(':')[0])
        hf = int(input_data['ev_t_ar'].split(':')[0])
        t_work_1_day = list(range(ho, hf))
        t_work = []
        tout = hf-ho
        for day in range(ndays):
            offset = day * 24
            t_work += [val + offset for val in t_work_1_day]

        t_pos = [val for val in t if val not in t_work]

        ho_period = []
        for day in range(ndays):
            offset = day * 24
            aux = [val + offset for val in range(ho, hf)][0]
            ho_period.append(aux)

        return t_pos, tout, ho_period
