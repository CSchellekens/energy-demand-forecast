from .dataset import build_dataset
from .evaluate import evaluate, time_split
from .models import Forecaster, LGBMForecaster, SeasonalNaive

START, END = "2023-01-01", "2026-11-11"
TRAIN_END, TEST_END = "2025-01-01", "2026-01-01"


def main() -> None:
    df = build_dataset(START, END)
    train, test = time_split(df, TRAIN_END, TEST_END)
    train_fit = train.loc[~train["load_mw_was_missing"]]

    models: dict[str, Forecaster] = {
        "Seasonal naive, previous day": SeasonalNaive(24),
        "Seasonal naive, previous week": SeasonalNaive(168),
        "LightGBM": LGBMForecaster(),
    }

    for name, model in models.items():
        model.fit(train_fit, train_fit["load_mw"])
        y_pred = model.predict(test)
        print(f"{name}: {evaluate(test, y_pred)}")


if __name__ == "__main__":
    main()
