import pandas as pd
import pytest

from energy_demand_forecasting.sources.base import DataSource, validate


class FakeSource(DataSource):
    name = "fake"

    def __init__(self, df: pd.DataFrame) -> None:
        self.df = df

    def _download(self, start: str, end: str) -> pd.DataFrame:
        return self.df

    def _to_frame(self, raw: pd.DataFrame) -> pd.DataFrame:
        return raw


def test_validate_rejects_naive_timestamps() -> None:
    df = pd.DataFrame({"x": [1, 2]}, index=pd.date_range("2024-01-01", periods=2, freq="h"))
    with pytest.raises(ValueError, match="UTC"):
        validate(df, "test")


def test_validate_rejects_duplicates() -> None:
    index = pd.DatetimeIndex(["2024-01-01", "2024-01-01"], tz="UTC")
    df = pd.DataFrame({"x": [1, 2]}, index=index)
    with pytest.raises(ValueError, match="dubbele"):
        validate(df, "test")


def test_timedate_trimming() -> None:
    dt_idx = pd.DatetimeIndex(
        ["2023-12-31 23:45", "2024-01-01 00:00", "2024-01-01 12:00", "2024-01-02 00:00"], tz="UTC"
    )

    df = pd.DataFrame({"x": [0, 1, 2, 3]}, index=dt_idx)
    result = FakeSource(df).fetch("2024-01-01", "2024-01-02")

    assert list(
        result.index
        == [pd.Timestamp("2024-01-01 00:00", tz="UTC"), pd.Timestamp("2024-01-01 12:00", tz="UTC")]
    )


def test_duplicate_timestamps() -> None:
    dt_idx = pd.DatetimeIndex(
        ["2023-12-31 23:45", "2024-01-01 00:00", "2024-01-01 00:00", "2024-01-02 00:00"], tz="UTC"
    )

    df = pd.DataFrame({"x": [0, 1, 2, 3]}, index=dt_idx)
    with pytest.raises(ValueError, match="dubbele"):
        FakeSource(df).fetch("2024-01-01", "2024-01-02")
