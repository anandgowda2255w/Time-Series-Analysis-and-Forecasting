import numpy as np
import pandas as pd
import pytest
import requests

import app as site
from forecaster import chart, data, models


@pytest.fixture(scope="module")
def prices():
    rng = np.random.default_rng(1)
    months = pd.date_range("2015-01-31", periods=110, freq="ME")
    return pd.Series(100 * np.exp(np.cumsum(rng.normal(0.01, 0.04, 110))), months)


@pytest.fixture(scope="module")
def forecast(prices):
    return models.forecast(prices)


def test_unfinished_month_is_left_out():
    daily = pd.Series(range(1, 49), pd.date_range("2026-01-01", periods=48), dtype=float)
    assert data.monthly(daily).tolist() == [31]


def test_month_ending_on_a_weekend_counts():
    daily = pd.Series(1.0, pd.bdate_range("2026-01-01", "2026-02-27"))  # 28 February is a Saturday
    assert len(data.monthly(daily)) == 2


def test_forecast_stays_inside_its_range(forecast):
    table = forecast.table
    assert len(table) == 12
    assert (table.low < table.price).all() and (table.price < table.high).all()
    assert (table.high - table.low).is_monotonic_increasing


def test_backtest_reports_both_errors(forecast):
    assert 0 < forecast.error < 30 and 0 < forecast.naive_error < 30


def test_chart_fits_its_box(prices, forecast):
    drawn = chart.build(prices, forecast.table)
    assert len(drawn["points"]) == 72
    assert all(0 <= p["y"] <= drawn["height"] for p in drawn["points"])


def test_pages(prices, monkeypatch):
    client = site.app.test_client()
    site.analyse.cache_clear()
    monkeypatch.setattr(data, "load", lambda series: prices)
    assert b"will probably be between" in client.get("/sp500").data
    assert client.get("/nothing").status_code == 404

    def offline(series):
        raise requests.ConnectionError

    monkeypatch.setattr(data, "load", offline)
    assert client.get("/nikkei").status_code == 503
    site.analyse.cache_clear()


def test_selection_survives_failed_unconverged_and_nonfinite_candidates(monkeypatch, prices):
    from types import SimpleNamespace
    def trial(_, spec):
        i = models.CANDIDATES.index(spec)
        if i == 0:
            raise np.linalg.LinAlgError("singular")
        return SimpleNamespace(aic=np.nan if i == 2 else i, mle_retvals={"converged": i != 1})
    monkeypatch.setattr(models, "fit", trial)
    assert models.choose(prices) == models.CANDIDATES[3]
    monkeypatch.setattr(models, "CANDIDATES", [])
    with pytest.raises(models.ForecastUnavailable):
        models.choose(prices)
