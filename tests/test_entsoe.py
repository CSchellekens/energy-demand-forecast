from pathlib import Path

import pandas as pd
import pytest

from energy_demand_forecasting.sources.entsoe import DataValidationError, EntsoeData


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


def test_only_nl_rows(source: EntsoeData, tmp_path: Path) -> None:
    write_month(
        tmp_path,
        "2024_01",
        [
            row("2024-01-01 00:00:00", 11000, "NL"),
            row("2024-01-01 00:00:00", 9000, "BE"),
            row("2024-01-01 00:15:00", 11500, "NL"),
            row("2024-01-01 00:15:00", 9100, "DE"),
        ],
    )

    df = source.fetch("2024-01-01", "2024-01-02")
    assert list(df["TotalLoad[MW]"]) == [11000, 11500]


def test_same_timezones(source: EntsoeData, tmp_path: Path) -> None:
    write_month(
        tmp_path,
        "2024_01",
        [
            row("2024-01-01 00:00:00", 11000, "NL"),
            row("2024-01-01 00:15:00", 11500, "NL"),
        ],
    )

    df = source.fetch("2024-01-01", "2024-01-02")
    assert df.index[0] == pd.Timestamp("2024-01-01 00:00", tz="UTC")


def test_right_month(source: EntsoeData, tmp_path: Path) -> None:
    write_month(
        tmp_path,
        "2024_01",
        [
            row("2024-01-15 12:00:00", 2222, "NL"),
        ],
    )

    write_month(tmp_path, "2023_12", [row("2023-12-15 12:00:00", 1111)])

    write_month(tmp_path, "2024_02", [row("2024-02-15 12:00:00", 3333)])

    df = source.fetch("2024-01-01", "2024-02-01")

    assert list(df["TotalLoad[MW]"]) == [2222]


def test_only_non_dutch(source: EntsoeData, tmp_path: Path) -> None:
    write_month(
        tmp_path,
        "2024_01",
        [
            row("2024-01-15 12:00:00", 2222, "BE"),
            row("2024-01-15 12:15:00", 3333, "BE"),
        ],
    )

    with pytest.raises(ValueError, match="geen data"):
        source.fetch("2024-01-01", "2024-02-01")


def test_missing_column(source: EntsoeData, tmp_path: Path) -> None:
    write_month(
        tmp_path,
        "2024-01",
        [
            {"DateTime(UTC)": "2024-01-01 00:00:00", "AreaMapCode": "NL"},
        ],
    )

    with pytest.raises(DataValidationError, match="TotalLoad"):
        source.fetch("2024-01-01", "2024-02-01")
