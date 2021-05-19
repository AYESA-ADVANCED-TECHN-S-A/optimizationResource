from . import feed_in_full, dataset_full
from .variants.feed_in import feed_in_without_consumption_week, feed_in_without_consumption_year, \
    feed_in_without_seasonality, feed_in_without_tourist, feed_in_without_tourist_prev
from .variants.datasets import dataset_without_consumption_week, dataset_without_consumption_year, \
    dataset_without_seasonality, dataset_without_tourist, dataset_without_tourist_prev
from .dataset_full import SeriesDataset


model_dict = {
        'full': {'dataset': dataset_full.OwnDf,
                 'predictor': feed_in_full.TorchNN},
        'without_consumption_week': {'dataset': dataset_without_consumption_week.OwnDfWithoutConsumptionWeek,
                                     'predictor': feed_in_without_consumption_week.TorchNNWithoutConsumptionWeek},
        'without_consumption_year': {'dataset': dataset_without_consumption_year.OwnDfWithoutConsumptionYear,
                                     'predictor': feed_in_without_consumption_year.TorchNNWithoutConsumptionYear},
        'without_seasonality': {'dataset': dataset_without_seasonality.OwnDfWithoutSeasonality,
                                'predictor': feed_in_without_seasonality.TorchNNWithoutSeasonality},
        'without_tourist_prev': {'dataset': dataset_without_tourist_prev.OwnDfWithoutTouristPrev,
                                 'predictor': feed_in_without_tourist_prev.TorchNNWithoutTouristPrev},
        'without_tourist': {'dataset': dataset_without_tourist.OwnDfWithoutTourist,
                            'predictor': feed_in_without_tourist.TorchNNWithoutTourist}
    }

