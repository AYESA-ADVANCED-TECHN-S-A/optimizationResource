import numpy as np

__TOL__ = 10**(-10)


class Scaler:
    """
    Scaler for data and target, similar to others
    from sklearn but avoiding shape restrictions.
    The intention of this object is to be inherit.
    """
    def get_params(self):
        return self.__dict__

    def fit(self, values):
        pass

    def transform(self, values):
        return values

    def fit_transform(self, values):
        self.fit(values)
        return self.transform(values)

    def inverse_transform(self, values):
        return values


class StandardScaler(Scaler):
    """
    Scaler for data, similar to StandardScaler from
    sklearn but avoiding shape restrictions.
    """
    def __init__(self):
        self.mean_: np.float
        self.std_: np.float

    def get_params(self):
        return {'mean_': self.mean_, 'std_': self.std_}

    def fit(self, values):
        self.mean_ = np.mean(values, axis=0)
        self.std_ = np.std(values, axis=0) + __TOL__

    def transform(self, values):
        return (values - self.mean_) / self.std_

    def fit_transform(self, values):
        self.fit(values)
        return self.transform(values)

    def inverse_transform(self, values):
        return values * self.std_ + self.mean_