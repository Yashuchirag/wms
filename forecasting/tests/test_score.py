import numpy as np
import pandas as pd

from forecasting.features import add_lag_features
from forecasting.score import add_next_day_rows


def _history() -> pd.DataFrame:
    dates = pd.date_range("2023-01-01", periods=3, freq="D")
    return pd.DataFrame(
        {
            "date": list(dates) * 2,
            "product_id": ["A"] * 3 + ["B"] * 3,
            "store_id": ["S1"] * 6,
            "price": [1.0, 2.0, 3.0, 10.0, 20.0, 30.0],
            "demand": [5, 6, 7, 50, 60, 70],
        }
    )


def test_next_day_rows_one_per_group_with_inputs_carried_forward():
    out = add_next_day_rows(_history())

    future = out[out["date"] == "2023-01-04"].set_index("product_id")
    assert len(out) == 8
    assert list(future.index) == ["A", "B"]
    assert future["demand"].isna().all()
    assert future.loc["A", "price"] == 3.0
    assert future.loc["B", "price"] == 30.0


def test_next_day_row_lag_is_last_observed_demand():
    out = add_lag_features(add_next_day_rows(_history()))

    future = out[out["date"] == "2023-01-04"].set_index("product_id")
    assert future.loc["A", "demand_lag_1"] == 7
    assert future.loc["B", "demand_lag_1"] == 70
    assert np.isnan(future.loc["A", "demand_lag_7"])
