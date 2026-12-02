from .dataset import build_dataset
from .evaluate import evaluate, time_split
from .models import SeasonalNaive

START, END = "2023-01-01", "2026-11-11"
TRAIN_END, TEST_END = "2025-01-01", "2026-01-01"


def main() -> None:
    df = build_dataset(START, END)
    train, test = time_split(df, TRAIN_END, TEST_END)
    for lag in [24, 168]:
        model = SeasonalNaive(lag).fit(train, train["load_mw"])
        scores = evaluate(test, model.predict(test))
        print(f"SeasonalNaive({lag}): {scores}")


if __name__ == "__main__":
    main()
