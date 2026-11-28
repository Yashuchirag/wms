import pytest

from forecasting.evaluate import mape, rmse, score, wape


def test_metrics_on_known_values():
    y_true, y_pred = [10, 20], [12, 15]

    assert mape(y_true, y_pred) == pytest.approx(22.5)  # (20% + 25%) / 2
    assert wape(y_true, y_pred) == pytest.approx(7 / 30 * 100)
    assert rmse(y_true, y_pred) == pytest.approx((14.5) ** 0.5)  # sqrt((4 + 25) / 2)


def test_perfect_forecast_scores_zero():
    assert score([5, 8], [5, 8]) == {"mape": 0.0, "wape": 0.0, "rmse": 0.0}


def test_mape_guards_against_zero_actuals():
    assert mape([0, 10], [1, 10]) == pytest.approx(1e6 / 2 * 100)
