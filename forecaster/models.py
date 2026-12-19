"""ARIMA and SARIMA forecasts of month-end prices, and how well they would have done."""
import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA

MONTHS_AHEAD = 12
CONFIDENCE = 0.8
TEST_MONTHS, TEST_AHEAD = 24, 3

NOT_SEASONAL = (0, 0, 0, 0)
# (order, seasonal order, trend). All are differenced once, so their AIC scores can be compared.
CANDIDATES = [
    ((0, 1, 0), NOT_SEASONAL, "n"),
    ((0, 1, 0), NOT_SEASONAL, "t"),
    ((1, 1, 0), NOT_SEASONAL, "t"),
    ((0, 1, 1), NOT_SEASONAL, "t"),
    ((1, 1, 1), NOT_SEASONAL, "t"),
    ((1, 1, 0), (1, 0, 0, 12), "t"),
    ((0, 1, 1), (0, 0, 1, 12), "t"),
]


@dataclass
class Forecast:
    table: pd.DataFrame  # price, low and high for each coming month
    model: str
    error: float  # average miss in percent, three months ahead
    naive_error: float  # the same for "the price stays where it is"


def fit(prices: pd.Series, spec):
    order, seasonal, trend = spec
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # weak candidates warn, and lose on AIC anyway
        return ARIMA(np.log(prices), order=order, seasonal_order=seasonal, trend=trend).fit()


class ForecastUnavailable(ValueError):
    """No candidate produced a usable forecast model."""


def choose(prices: pd.Series):
    best, best_aic = None, np.inf
    for spec in CANDIDATES:
        try:
            result = fit(prices, spec)
            aic = result.aic
        except (ValueError, ArithmeticError, np.linalg.LinAlgError):
            continue
        if result.mle_retvals.get("converged") and np.isfinite(aic) and aic < best_aic:
            best, best_aic = spec, aic
    if best is None:
        raise ForecastUnavailable("No candidate converged with a finite AIC.")
    return best


def backtest(prices: pd.Series) -> tuple[float, float]:
    """Forecast each recent month using only the prices known three months earlier."""
    spec = choose(prices[:-TEST_MONTHS - TEST_AHEAD])
    misses = []
    for end in range(len(prices) - TEST_MONTHS - TEST_AHEAD, len(prices) - TEST_AHEAD):
        known, actual = prices[:end + 1], prices.iloc[end + TEST_AHEAD]
        guess = np.exp(fit(known, spec).forecast(TEST_AHEAD).iloc[-1])
        misses.append((abs(guess / actual - 1), abs(known.iloc[-1] / actual - 1)))
    model, naive = np.mean(misses, axis=0) * 100
    return float(model), float(naive)


def describe(spec) -> str:
    order, seasonal, _ = spec
    name = f"ARIMA{order}"
    return name if seasonal == NOT_SEASONAL else f"S{name}{seasonal}"


def forecast(prices: pd.Series) -> Forecast:
    spec = choose(prices)
    result = fit(prices, spec).get_forecast(MONTHS_AHEAD)
    bounds = result.conf_int(alpha=1 - CONFIDENCE)
    table = np.exp(pd.DataFrame({"price": result.predicted_mean, "low": bounds.iloc[:, 0], "high": bounds.iloc[:, 1]}))
    return Forecast(table, describe(spec), *backtest(prices))


def seasonality(prices: pd.Series) -> list[float]:
    """The typical change in each calendar month, in percent."""
    change = prices.pct_change().dropna() * 100
    return change.groupby(change.index.month).median().reindex(range(1, 13)).round(1).add(0.0).tolist()
