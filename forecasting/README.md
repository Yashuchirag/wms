# Demand Forecasting

SKU-level demand forecasting pipeline for the WMS. Predicts item-level demand using
historical order volume, seasonality, and promotional signals. Baseline Linear Regression
model followed by an XGBoost model.

Decoupled from the Java application: reads from the same schema conceptually, writes
predictions out for the app to consume, and is not built or deployed as part of the
Spring Boot service.

## Setup

```bash
cd forecasting
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Data

See `data/README.md` for the dataset source and column mapping to the WMS schema.

## Structure

- `forecasting/` — feature engineering, training, evaluation, batch scoring
- `notebooks/` — EDA only, never imported by pipeline code
- `tests/` — unit tests for feature engineering and evaluation logic

## Running the pipeline

```bash
cd forecasting
python -m forecasting.train
```

This loads the raw data, builds lag/rolling/calendar features, does a walk-forward
temporal split (last 8 weeks held out), trains both models, and logs params/metrics
to MLflow (`mlflow.db`, gitignored). View runs with:

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

## Batch scoring

```bash
cd forecasting
python -m forecasting.score
```

This trains the tuned XGBoost model on all history and forecasts demand for the day
after the data ends, one row per SKU and store. It writes the model to
`output/xgboost_model.json` and the forecasts (`date, product_id, store_id, forecast_demand`) to `output/next_day_forecast.csv`. Inputs for that day (price,
discount, promotion, competitor pricing) are carried forward from the last observed
day. `output/` is gitignored.

## Features

Lags (1, 7, 14, 28 days) and rolling mean and standard deviation (7 and 28 days) of
demand, calendar features, category, region, seasonality, and the planned inputs price,
discount, promotion, competitor pricing and epidemic. Same-day values that are not
known before the forecast day are excluded as leaks: `units_sold`, `units_ordered`,
`inventory_level` and `weather_condition`.

## Results

On the held-out 8-week window, scored one day ahead (each test day uses the actual
demand of the days before it as lag features):

| Model | MAPE | WAPE | RMSE |
| --- | --- | --- | --- |
| Linear Regression (baseline) | 41.57% | 26.80% | 34.99 |
| XGBoost (tuned) | 33.22% | 21.81% | 29.62 |

**MAPE improvement: 20.08%** over the linear baseline.

XGBoost was tuned with `RandomizedSearchCV` (15 iterations) over `TimeSeriesSplit`
(3 folds, with training rows in date order so each fold validates on later dates); see `forecasting/models/xgboost_model.py` for the search space.
