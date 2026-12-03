"""Month-end prices, downloaded from FRED."""
import io

import pandas as pd
import requests

URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"


def monthly(daily: pd.Series) -> pd.Series:
    """The last price of each finished month."""
    months = daily.dropna().resample("ME").last()
    return months[months.index <= daily.dropna().index[-1] + pd.offsets.BDay(1)].asfreq("ME").ffill()


def load(series: str) -> pd.Series:
    reply = requests.get(URL, {"id": series, "cosd": "2005-01-01"}, timeout=30)
    reply.raise_for_status()
    table = pd.read_csv(io.StringIO(reply.text), index_col=0, parse_dates=True, na_values=".")
    return monthly(table.iloc[:, 0].rename("price"))
