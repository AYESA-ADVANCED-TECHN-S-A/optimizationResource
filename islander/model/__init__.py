from .consumption import consumption_full, consumption_predict_tourism, consumption_without_tourism
from .consumption.dataset import dataset_without_tourist, dataset_predict_tourism, dataset_full

model_dict = {
        'full': {'dataset': dataset_full.DfWrapper,
                 'predictor': consumption_full.TorchNN},
        'predict_tourism': {'dataset': dataset_predict_tourism.DfWrapperPredictTourism,
                            'predictor': consumption_predict_tourism.TorchNNPredictTourism},
        'without_tourism': {'dataset': dataset_without_tourist.DfWrapperWithoutTourist,
                            'predictor': consumption_without_tourism.TorchNNWithoutTourist},
    }
