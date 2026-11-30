from pathlib import Path
from typing import Any

import pandas as pd

from .base import DataSource

FOLDER_NAME = Path("data/raw/entsoe")


class EntsoeData(DataSource):
    def __init__(self, path: Path = FOLDER_NAME) -> None:
        self.name = "ActualTotalLoad"
        self.path = path

    def _download(self, start: str, end: str) -> Any:
        first = pd.Timestamp(start).to_period("M") - 1
        last = pd.Timestamp(end).to_period("M") + 1

        dfs = []
        for file in sorted(self.path.glob("*_ActualTotalLoad_*.csv")):
            try:
                month = pd.Period(file.name[:7].replace("_", "-"), freq="M")
            except ValueError as e:
                raise ValueError(f"{self.name}: geen maand in bestandsnaam {file.name}") from e
            if first <= month <= last:
                df = pd.read_csv(file, sep="\t")
                dfs.append(df[df["AreaMapCode"] == "NL"])
        if len(dfs) == 0:
            raise FileNotFoundError(
                f"Geen ENTSOE bestanden gevonden voor {start} tot {end} in {self.path}"
            )
        return pd.concat(dfs, ignore_index=True)

    def _to_frame(self, raw: Any) -> pd.DataFrame:
        df = pd.DataFrame(
            {
                "timestamp": pd.to_datetime(raw["DateTime(UTC)"], utc=True),
                "TotalLoad[MW]": raw["TotalLoad[MW]"],
            }
        )
        return df.set_index("timestamp")
