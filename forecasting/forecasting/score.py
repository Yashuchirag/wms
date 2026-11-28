"""Batch scoring: train on all history and forecast the next day per SKU and store.

Usage:
    python -m forecasting.score

Writes the model to output/xgboost_model.json and the forecasts to
output/next_day_forecast.csv.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from forecasting.data import load_sales_data
from forecasting.features import GROUP_KEYS, build_features
from forecasting.models import xgboost_model
from forecasting.train import TARGET, get_feature_matrix

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"


def add_next_day_rows(df: pd.DataFrame, date_col: str = "date") -> pd.DataFrame:
    """Append one row per SKU and store for the day after its last date.

    Every input is carried forward from that last day and the target is left
    empty, so lag and rolling features on the new row see only history.
    """
    future = df.sort_values(date_col).groupby(GROUP_KEYS, observed=True).tail(1).copy()
    future[date_col] = future[date_col] + pd.Timedelta(days=1)
    future[TARGET] = float("nan")
    out = pd.concat([df, future], ignore_index=True)
    return out.sort_values([*GROUP_KEYS, date_col]).reset_index(drop=True)


def main() -> None:
    raw = load_sales_data()
    last_date = raw["date"].max()
    featured = build_features(add_next_day_rows(raw), target_col=TARGET)

    # Date order, because TimeSeriesSplit folds by row position.
    history = featured[featured["date"] <= last_date].dropna().sort_values("date", kind="stable")
    future = featured[featured["date"] > last_date]

    X_train, y_train = get_feature_matrix(history)
    model = xgboost_model.fit(X_train, y_train)
    X_future, _ = get_feature_matrix(future)

    OUTPUT_DIR.mkdir(exist_ok=True)
    model.save_model(OUTPUT_DIR / "xgboost_model.json")

    forecast = future[["date", *GROUP_KEYS]].assign(
        forecast_demand=model.predict(X_future[X_train.columns]).clip(min=0)
    )
    forecast.to_csv(OUTPUT_DIR / "next_day_forecast.csv", index=False)
    print(f"Wrote {len(forecast)} forecasts for {(last_date + pd.Timedelta(days=1)).date()}")


if __name__ == "__main__":
    main()
