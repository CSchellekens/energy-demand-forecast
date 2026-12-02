from typing import Protocol

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor

FEATURES = [
    "hour",
    "weekday",
    "month",
    "is_holiday",
    "temperature",
    "load_lag_24",
    "load_lag_168",
]


class Forecaster(Protocol):
    def fit(self, X: pd.DataFrame, y: pd.Series) -> "Forecaster": ...
    def predict(self, X: pd.DataFrame) -> np.ndarray: ...


class SeasonalNaive(Forecaster):
    def __init__(self, lag: int = 158) -> None:
        self.lag = lag

    def fit(self, X: pd.DataFrame, y: pd.Series) -> "SeasonalNaive":
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return X[f"load_lag_{self.lag}"].to_numpy()


class LGBMForecaster:
    def __init__(
        self,
        n_estimators: int = 500,
        learning_rate: float = 0.05,
        num_leaves: int = 31,
        random_state: int = 0,
        features: list[str] = FEATURES,
    ) -> None:
        self.features = list(features)
        self.model = LGBMRegressor(
            n_estimators=n_estimators,
            learning_rate=learning_rate,
            num_leaves=num_leaves,
            random_state=random_state,
            verbose=-1,
        )

    def fit(self, X: pd.DataFrame, y: pd.Series) -> "LGBMForecaster":
        self.model.fit(X[self.features], y)
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return np.asarray(self.model.predict(X[self.features]))
