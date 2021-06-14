from islander.model.consumption.consumption_full import TorchNN


class TorchNNWithoutTourist(TorchNN):
    def __init__(self,
                 train_dataset=None,
                 prev_days: int = 10,
                 next_days: int = 1,
                 prev_weeks: int = 1,
                 prev_months: int = 3,
                 prev_year: int = 1,
                 batch_size: int = 32,
                 scaler=None,
                 val_dataset=None):
        super().__init__(train_dataset=train_dataset,
                         prev_days=prev_days,
                         next_days=next_days,
                         prev_weeks=prev_weeks,
                         prev_months=0,
                         prev_years=prev_year,
                         batch_size=batch_size,
                         scaler=scaler,
                         val_dataset=val_dataset)
