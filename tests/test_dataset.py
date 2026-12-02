from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from energy_demand_forecasting.dataset import (
    add_holidays,
    add_lagged_features,
    fill_short_gaps,
    flag_missing,
    to_hourly_grid,
)
from energy_demand_forecasting.sources.entsoe import EntsoeData


def write_month(folder: Path, month: str, rows: list[dict]) -> Path:
    path = folder / f"{month}_ActualTotalLoad_6.1.A.csv"
    pd.DataFrame(rows).to_csv(path, sep="\t", index=False)
    return path


def row(
    ts: str,
    load: float = 12000.0,
    area: str = "NL",
    area_type: str = "CTY",
    resolution: str = "PT15M",
) -> dict:
    return {
        "DateTime(UTC)": ts,
        "AreaMapCode": area,
        "AreaTypeCode": area_type,
        "ResolutionCode": resolution,
        "TotalLoad[MW]": load,
    }


@pytest.fixture
def source(tmp_path: Path) -> EntsoeData:
    return EntsoeData(path=tmp_path)


def test_to_hourly_grid() -> None:
    idx = pd.date_range("2024-01-01 00:00", periods=8, freq="15min", tz="UTC")
    df = pd.DataFrame({"load_mw": [100, 110, 120, 130, 200, 210, 220, 230.0]}, index=idx).drop(
        idx[5]
    )

    result = to_hourly_grid(df, "2024-01-01", "2024-01-01 03:00", min_count=4)

    expected = pd.Series(
        [115.0, np.nan, np.nan],
        index=pd.date_range("2024-01-01", periods=3, freq="h", tz="UTC"),
        name="load_mw",
    )
    pd.testing.assert_series_equal(result["load_mw"], expected, check_freq=False)


def test_add_holidays() -> None:
    idx = pd.date_range("2023-12-24 21:00", periods=4, freq="h", tz="UTC")
    df = pd.DataFrame({"load_mw": [1.0, 2.0, 3.0, 4.0]}, index=idx)
    result = add_holidays(df)
    expected = pd.Series([False, False, True, True], index=idx, name="is_holiday")
    pd.testing.assert_series_equal(result["is_holiday"], expected)


def test_flag_then_fill_short_gaps() -> None:
    idx = pd.date_range("2024-01-01", periods=6, freq="h", tz="UTC")
    df = pd.DataFrame({"load_mw": [1, np.nan, 3, np.nan, np.nan, 6.0]}, index=idx)

    result = fill_short_gaps(flag_missing(df, ["load_mw"]), max_hours=1)

    expected_load = pd.Series([1, 2, 3, 4, np.nan, 6.0], index=idx, name="load_mw")
    expected_flag = pd.Series(
        [False, True, False, True, True, False], index=idx, name="load_mw_was_missing"
    )
    pd.testing.assert_series_equal(result["load_mw"], expected_load)
    pd.testing.assert_series_equal(result["load_mw_was_missing"], expected_flag)


def test_add_lagged_features() -> None:
    idx = pd.date_range("2024-01-01", periods=30, freq="h", tz="UTC")
    df = pd.DataFrame({"load_mw": np.arange(30.0)}, index=idx)

    result = add_lagged_features(df, [24])

    lag = result["load_lag_24"]
    # first 24 hours: nothing 24 hours earlier
    assert lag.iloc[:24].isna().all()
    # from hour 24: value from exactly 24 hours earlier, so 0, 1, 2, ...
    expected = pd.Series(np.arange(6.0), index=idx[24:], name="load_lag_24")
    pd.testing.assert_series_equal(lag.iloc[24:], expected, check_freq=False)
    # the input is not modified
    assert "load_lag_24" not in df.columns
