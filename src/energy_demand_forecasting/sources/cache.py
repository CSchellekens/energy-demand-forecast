"""Opslaan van een data source door het te dependency te injecten in een cached source class."""

import hashlib
import inspect
from pathlib import Path

import pandas as pd

from .base import DataSource, validate


def code_fingerprint(source: DataSource) -> str:
    code = (
        inspect.getsource(type(source))
        + inspect.getsource(validate)
        + inspect.getsource(DataSource)
    )
    return hashlib.sha256(code.encode()).hexdigest()[:8]


class CachedSource:
    def __init__(self, source: DataSource, cache_dir: Path = Path("data/raw")) -> None:
        self.source = source
        self.cache_dir = cache_dir

    @property
    def name(self) -> str:
        return self.source.name

    def fetch(self, start: str, end: str) -> pd.DataFrame:
        fingerprint = code_fingerprint(self.source)
        path = self.cache_dir / f"{self.name}_{fingerprint}_{start}_{end}.parquet"
        if path.exists():
            return pd.read_parquet(path)
        df = self.source.fetch(start, end)
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(path)
        return df
