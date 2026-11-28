import pandas as pd

from forecasting.train import get_feature_matrix

LEAKY_COLS = ["units_ordered", "inventory_level", "weather_condition"]


def test_feature_matrix_excludes_same_day_leaks():
    df = pd.DataFrame(
        {
            "date": pd.to_datetime(["2023-01-01"]),
            "product_id": ["A"],
            "store_id": ["S1"],
            "units_sold": [5],
            "units_ordered": [7],
            "inventory_level": [100],
            "weather_condition": ["Rainy"],
            "price": [9.99],
            "demand": [6],
        }
    )

    X, y = get_feature_matrix(df)

    assert not any(c.startswith(tuple(LEAKY_COLS)) for c in X.columns)
    assert list(X.columns) == ["price"]
    assert y.tolist() == [6]
