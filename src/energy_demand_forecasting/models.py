from typing import Protocol

import numpy as np
import pandas as pd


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
