# Time Series Analysis and Forecasting

時系列データ分析および予測モデル

One-year forecasts for the S&P 500, Nasdaq, Nikkei 225, Bitcoin and Ethereum, with the range the price is likely to stay in.

![S&P 500 forecast with its likely range](docs/forecast.png)

## Run it

You need Python 3.12 or newer.

```bash
pip install -r requirements.txt
flask run
```

Then open http://localhost:5000. The first visit to each market takes a few seconds while the models are fitted.

## How it works

1. Month-end prices are downloaded from [FRED](https://fred.stlouisfed.org).
2. Seven ARIMA and SARIMA models are fitted to the log prices, and the one with the lowest AIC is used.
3. A backtest repeats the forecast for each of the last 24 months, using only the prices known three months earlier. The page compares it with assuming the price doesn't change.

## Where things are

| File | Contents |
| --- | --- |
| `forecaster/markets.py` | The list of markets |
| `forecaster/data.py` | Download and month-end prices |
| `forecaster/models.py` | Models, backtest and seasonality |
| `forecaster/chart.py` | Layout of the chart |
| `app.py`, `templates/`, `static/` | The Flask site |

Run the tests with `pytest`. This project is for learning and isn't investment advice.
