import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error


def time_split(
    df: pd.DataFrame, train_end: str, test_end: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    train_end_idx = pd.Timestamp(train_end, tz="UTC")
    test_end_idx = pd.Timestamp(test_end, tz="UTC")

    train = df.loc[df.index < train_end_idx]
    test = df.loc[(df.index >= train_end_idx) & (df.index < test_end_idx)]
    return train, test


def evaluate(test: pd.DataFrame, y_pred: np.ndarray) -> dict[str, float]:
    mask = ~test["load_mw_was_missing"].to_numpy()
    y_true = test["load_mw"].to_numpy()[mask]
    y_pred = y_pred[mask]
    return {
        "mae_mw": mean_absolute_error(y_true, y_pred),
        "mape_pctl": 100 * mean_absolute_percentage_error(y_true, y_pred),
    }
