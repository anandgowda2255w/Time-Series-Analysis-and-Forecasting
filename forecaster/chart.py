"""Positions for the forecast chart, so the page only has to draw it."""
import math

import pandas as pd

WIDTH, HEIGHT, LEFT, RIGHT, TOP, BOTTOM = 1000, 420, 10, 90, 20, 34
HISTORY = 60


def nice_step(span: float) -> float:
    size = 10 ** math.floor(math.log10(span / 4))
    return next(size * n for n in (1, 2, 2.5, 5, 10) if span / (size * n) <= 5)


def build(prices: pd.Series, forecast: pd.DataFrame) -> dict:
    past = prices[-HISTORY:]
    dates = past.index.append(forecast.index)
    low, high = min(past.min(), forecast.low.min()), max(past.max(), forecast.high.max())
    step = nice_step(high - low)
    bottom, top = math.floor(low / step) * step, math.ceil(high / step) * step

    def x(i: int) -> float:
        return round(LEFT + i * (WIDTH - LEFT - RIGHT) / (len(dates) - 1), 1)

    def y(value: float) -> float:
        return round(TOP + (top - value) / (top - bottom) * (HEIGHT - TOP - BOTTOM), 1)

    def path(values, start: int) -> str:
        return "M" + "L".join(f"{x(start + i)} {y(v)}" for i, v in enumerate(values))

    now, last = len(past) - 1, past.iloc[-1]
    lows, highs = [last, *forecast.low], [last, *forecast.high]
    back = "L".join(f"{x(now + i)} {y(v)}" for i, v in reversed(list(enumerate(lows))))
    points = [{"x": x(i), "y": y(v), "date": f"{d:%b %Y}", "price": v} for i, (d, v) in enumerate(past.items())]
    points += [{"x": x(now + i), "y": y(r.price), "date": f"{r.Index:%b %Y}", "price": r.price, "low": r.low, "high": r.high}
               for i, r in enumerate(forecast.itertuples(), 1)]
    count = round((top - bottom) / step)
    return {
        "width": WIDTH, "height": HEIGHT, "right": WIDTH - RIGHT, "now": x(now),
        "past": path(past, 0), "future": path([last, *forecast.price], now),
        "range": f"{path(highs, now)}L{back}Z",
        "lines": [{"y": y(bottom + i * step), "value": bottom + i * step} for i in range(count + 1)],
        "years": [{"x": x(i), "label": d.year} for i, d in enumerate(dates) if d.month == 1],
        "points": points,
    }
