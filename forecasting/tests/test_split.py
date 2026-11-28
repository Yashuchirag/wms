import pandas as pd

from forecasting.split import walk_forward_split


def test_walk_forward_split_no_temporal_overlap():
    dates = pd.date_range("2023-01-01", periods=100, freq="D")
    df = pd.DataFrame({"date": dates, "value": range(100)})

    train, test = walk_forward_split(df, date_col="date", test_weeks=2)

    assert train["date"].max() < test["date"].min()
    assert len(train) + len(test) == len(df)
    assert (test["date"].max() - test["date"].min()).days == 13


def test_walk_forward_split_orders_train_by_date():
    # Rows arrive grouped by SKU; TimeSeriesSplit folds by position, so train must be date-ordered.
    dates = pd.date_range("2023-01-01", periods=30, freq="D")
    df = pd.DataFrame(
        {"date": list(dates) * 2, "product_id": ["A"] * 30 + ["B"] * 30, "value": range(60)}
    )

    train, _ = walk_forward_split(df, date_col="date", test_weeks=1)

    assert train["date"].is_monotonic_increasing
