# Energy demand forecasting
![CI](https://github.com/CSchellekens/energy-demand-forecast/actions/workflows/ci.yml/badge.svg)

Forecasting Dutch national electricity demand from open data.

The project builds a pipeline turning raw public data into hourly forecasts based on the ENTSO-E load data combined with weather data from Open-Meteo. Models are compared against a simple seasonal baseline.

## Status
- [x] Data layer: validated and automatic caching of the source ENTSO-E and Open-Meteo.
- [x] Dataset: Cleaning the data from generating hourly grid data to filtering outliers to gap handling and adding seasonal features.
- [x] Baselines: Seasonal naive forward predictions using previous day/week data.
- [x] Gradient-boosted models and comparison.
- [ ] Results and analysis

## Results
|Model | MAE(MW) | MAPE(%) |
|---|---|---|
|Seasonal naive, previous day | 680 | 5.0 |
|Seasonal naive, previous week| 540 | 4.0 |
|LightGBM (Calender, temperature, lags) | 327 | 2.4 |

## Data
| Source | Variable | Resolution |
|---|---|---|
| [ENTSO-E Transparency Platform](https://transparency.entsoe.eu/) | Actual total load, Netherlands | 15 min |
| [Open-Meteo](https://open-meteo.com/) archive API | 2 m temperature, De Bilt (52.10 N, 5.18 E) | 1 hour |

All timestamps are in UTC.

ENTSO-E is read from the monthly *Actual Total Load* files in the ENTSO-E file library. Place them in `data/raw/entsoe/`, named (`YYYY_MM_ActualTotalLoad_6.1.A.csv`). Open-Meteo data is downloaded automatically.

## Usage
Requires [uv](https://docs.astral.sh/uv/)
```bash
uv sync
uv run python -m energy_demand_forecasting.fetch
uv run pytest
```