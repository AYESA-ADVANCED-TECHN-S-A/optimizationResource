import torch
from islander.model.consumption.dataset.dataset_full import DfWrapper


class DfWrapperWithoutTourist(DfWrapper):
    """
    Custom Dataframe.
    It serves as input to Dataset to extract data from
    dataframes.
    """
    def get_x(self, now):
        # month, year = now.month, now.year
        consumption_prev, consumption_week, consumption_year = self.get_consumption(now=now)
        x = {'consumption': {'previous': torch.tensor(consumption_prev.values[:, 0]).float(),
                             'week': torch.tensor(consumption_week.values[:, 0]).float(),
                             'year': torch.tensor(consumption_year.values[:, 0]).float()}}
        return x
