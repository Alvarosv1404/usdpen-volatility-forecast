# USD/PEN Volatility Forecast

End-to-end ML project for forecasting the annualized realized volatility of the **USD/PEN** exchange rate over the next five trading days.

## Problem

USD/PEN volatility matters for treasury management, import/export risk, FX hedging and market-risk monitoring. The project estimates expected 5-day realized volatility using recent USD/PEN returns, rolling volatility, VIX, DXY, WTI crude oil and US 10-year Treasury yield.

The output is an estimate of future realized volatility, not a guaranteed range or a VaR number.

## Method

- Download daily market data from Yahoo Finance.
- Convert USD/PEN prices to log returns.
- Create the target as annualized realized volatility over the next five trading days.
- Create lagged returns, rolling volatility, momentum, range and external-market features.
- Use chronological train/validation/test splits.
- Tune Ridge, Random Forest, Gradient Boosting and XGBoost with `TimeSeriesSplit`.
- Select the model with the lowest validation RMSE.
- Refit the winner on train + validation and evaluate it on the test period.
- Save the final model to `models/usd_pen_volatility.joblib`.

## Run

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe train.py
.\.venv\Scripts\python.exe eda.py
.\.venv\Scripts\python.exe backtest.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn predict:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs`.

Example request:

```json
{"horizon_days": 5}
```

The API downloads the latest available Yahoo Finance data, builds the current feature row and returns the predicted annualized volatility.

The `/predict` response includes a 90% conformal interval. `/drift` compares the latest 60-day feature means against training reference means using absolute z-scores.

## Docker

```powershell
docker build -t usdpen-volatility .
docker run --rm -p 8000:8000 usdpen-volatility
```

## Cloud deployment

`render.yaml` contains a Render Blueprint for the Docker service. Create a Render Web Service from this Blueprint, use the Free plan, and enable the `/health` health check. The actual cloud URL and deployment commit must be recorded after a real deployment. A Render account and repository URL are required for the actual deployment.

## Data

Yahoo Finance tickers:

- `PEN=X`: USD/PEN.
- `^VIX`: CBOE Volatility Index.
- `DX-Y.NYB`: U.S. Dollar Index.
- `CL=F`: WTI crude oil futures.
- `^TNX`: US 10-year Treasury yield.

The project downloads data at runtime. Internet access is required for training and prediction.

## Limitations

- Yahoo Finance data can contain revisions and missing observations.
- FX markets and external markets have different calendars; the merge uses available dates and forward-fills.
- The model uses point forecasts without calibrated uncertainty intervals.
- The 5-day target is a proxy for realized volatility and is not a trading strategy.
- The API cannot verify that the latest market data is free from revisions.
- A production system should add retraining schedules, data-quality checks, monitoring and a model registry.
