import holidays
import pandas as pd

from .sources.cache import CachedSource
from .sources.entsoe import EntsoeData
from .sources.open_meteo import OpenMeteoTemperature


def load_raw(start: str, end: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    entsoe = CachedSource(EntsoeData()).fetch(start, end)
    openmeteo = CachedSource(OpenMeteoTemperature()).fetch(start, end)
    return (entsoe, openmeteo)


def to_hourly_grid(df: pd.DataFrame, start: str, end: str, min_count: int = 1) -> pd.DataFrame:
    hourly = df.resample("h")
    means = hourly.mean()
    counts = hourly.count()
    means = means.where(counts >= min_count)
    grid = pd.date_range(start, end, freq="h", tz="UTC", inclusive="left")
    return means.reindex(grid)


def missing_report(df: pd.DataFrame) -> pd.DataFrame:
    rows = {}
    for col in df.columns:
        isna = df[col].isna()
        # Check het verschil in is_na wnat dat geeft een sprogn aan
        run_id = (isna != isna.shift()).cumsum()
        gap_lengths = isna.groupby(run_id).sum()[isna.groupby(run_id).first()]
        rows[col] = {
            "missing": int(isna.sum()),
            "pct": round(100 * isna.mean(), 3),
            "longest_gap_h": int(gap_lengths.max()) if len(gap_lengths) else 0,
        }
    return pd.DataFrame.from_dict(rows, orient="index")


def flag_missing(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    out = df.copy()
    for col in cols:
        out[f"{col}_was_missing"] = out[col].isna()
    return out


def fill_short_gaps(df: pd.DataFrame, max_hours: int = 3) -> pd.DataFrame:
    return df.interpolate(method="time", limit=max_hours, limit_area="inside")


def add_calender_features(df: pd.DataFrame) -> pd.DataFrame:
    assert isinstance(df.index, pd.DatetimeIndex)
    out = df.copy()
    assert isinstance(out.index, pd.DatetimeIndex)
    local = out.index.tz_convert("Europe/Amsterdam")
    out["month"] = local.month
    out["hour"] = local.hour
    out["weekday"] = local.dayofweek
    return out


def add_holidays(df: pd.DataFrame) -> pd.DataFrame:
    assert isinstance(df.index, pd.DatetimeIndex)
    out = df.copy()
    assert isinstance(out.index, pd.DatetimeIndex)
    local = out.index.tz_convert("Europe/Amsterdam")
    nl_holidays = holidays.country_holidays(
        "NL", years=range(local.year.min(), local.year.max() + 1)
    )
    holiday_dates = pd.DatetimeIndex(list(nl_holidays.keys()))
    out["is_holiday"] = local.normalize().tz_localize(None).isin(holiday_dates)
    return out


def add_lagged_features(df: pd.DataFrame, lags: list[int]) -> pd.DataFrame:
    out = df.copy()
    for lag in lags:
        out[f"load_lag_{lag}"] = out["load_mw"].shift(lag)
    return out


def build_dataset(start: str, end: str) -> pd.DataFrame:
    load, temp = load_raw(start, end)
    df = to_hourly_grid(load, start, end, min_count=4).join(to_hourly_grid(temp, start, end))
    df = flag_missing(df, ["load_mw"])
    df = fill_short_gaps(df)
    df = add_calender_features(df)
    df = add_holidays(df)
    df = add_lagged_features(df, [24, 168])
    return df.dropna(subset=["load_mw", "load_lag_24", "load_lag_168"])
