from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd
import numpy as np

TICKERS = {
    "usd_pen": "PEN=X",
    "vix": "^VIX",
    "dxy": "DX-Y.NYB",
    "oil": "CL=F",
    "us10y": "^TNX",
}


def download_yahoo(ticker: str, start: str = "2000-01-01") -> pd.Series:
    start_ts = int(pd.Timestamp(start, tz="UTC").timestamp())
    end_ts = int(pd.Timestamp("now", tz="UTC").timestamp()) + 86400
    query = urlencode({"period1": start_ts, "period2": end_ts, "interval": "1d", "events": "history"})
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?{query}"
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=30) as response:
        payload = json.loads(response.read())
    result = payload["chart"]["result"][0]
    timestamps = result.get("timestamp", [])
    closes = result["indicators"]["quote"][0]["close"]
    series = pd.Series(closes, index=pd.to_datetime(timestamps, unit="s", utc=True), dtype="float64")
    series.index = series.index.tz_convert(None).normalize()
    return series.rename(ticker).dropna()


def download_market_data(start: str = "2000-01-01") -> pd.DataFrame:
    frames = []
    for name, ticker in TICKERS.items():
        frames.append(download_yahoo(ticker, start).rename(name))
    data = pd.concat(frames, axis=1).sort_index().ffill().dropna()
    data = clean_market_data(data)
    if len(data) < 500:
        raise ValueError("Not enough market observations downloaded")
    return data


def clean_market_data(data: pd.DataFrame, max_daily_log_return: float = 0.10) -> pd.DataFrame:
    cleaned = data.copy()
    pen = cleaned["usd_pen"]
    bad = pen.pct_change().abs() > max_daily_log_return
    bad |= np.log(pen).diff().abs() > max_daily_log_return
    cleaned.loc[bad, "usd_pen"] = np.nan
    cleaned["usd_pen"] = cleaned["usd_pen"].ffill()
    return cleaned


def save_market_data(data: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(path)
