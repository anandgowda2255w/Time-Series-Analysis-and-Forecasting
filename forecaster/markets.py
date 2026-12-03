"""The markets to choose from, by their FRED series id."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Market:
    series: str
    name: str
    unit: str = ""


MARKETS = {
    "sp500": Market("SP500", "S&P 500"),
    "nasdaq": Market("NASDAQCOM", "Nasdaq"),
    "nikkei": Market("NIKKEI225", "Nikkei 225"),
    "bitcoin": Market("CBBTCUSD", "Bitcoin", "$"),
    "ethereum": Market("CBETHUSD", "Ethereum", "$"),
}
