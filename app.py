"""Start it with: flask run"""
import time
from functools import lru_cache

import requests
from flask import Flask, abort, redirect, render_template, url_for

from forecaster import chart, data, models
from forecaster.markets import MARKETS

app = Flask(__name__)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


@lru_cache(maxsize=len(MARKETS))
def analyse(key: str, day: int) -> dict:
    """One market's page. The day is part of the cache key, so prices refresh daily."""
    prices = data.load(MARKETS[key].series)
    result = models.forecast(prices)
    seasons = models.seasonality(prices)
    return {"result": result, "end": result.table.iloc[-1], "chart": chart.build(prices, result.table), "last": prices.iloc[-1],
            "seasons": list(zip(MONTHS, seasons)), "tallest": max(map(abs, seasons)), "since": prices.index[0].year}


@app.template_filter()
def price(value: float) -> str:
    return f"{value:,.0f}"


@app.get("/")
def home():
    return redirect(url_for("market", key="sp500"))


@app.get("/<key>")
def market(key: str):
    if key not in MARKETS:
        abort(404)
    try:
        page = analyse(key, int(time.time() // 86400))
    except models.ForecastUnavailable as exc:
        return render_template("index.html", markets=MARKETS, key=key, market=MARKETS[key], page=None,
                               model_error=str(exc)), 503
    except requests.RequestException:
        return render_template("index.html", markets=MARKETS, key=key, market=MARKETS[key], page=None), 503
    return render_template("index.html", markets=MARKETS, key=key, market=MARKETS[key], page=page)
