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


def fill_short_gaps(df: pd.DataFrame, max_hours: int = 3) -> pd.DataFrame:
    out = df.copy()
    out["load_was_filled"] = out["load_mw"].isna()
    out = out.interpolate(method="time", limit=max_hours, limit_area="inside")
    return out
