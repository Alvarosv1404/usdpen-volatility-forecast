from __future__ import annotations

import numpy as np
import pandas as pd

from src.fxvol.features import build_features
from src.fxvol.data import clean_market_data


def test_build_features_returns_future_volatility_target():
    dates = pd.date_range("2024-01-01", periods=100, freq="B")
    rng = np.random.default_rng(42)
    base = pd.DataFrame(index=dates)
    base["usd_pen"] = 3.7 + np.cumsum(rng.normal(0, 0.002, len(dates)))
    for name in ["vix", "dxy", "oil", "us10y"]:
        base[name] = 10 + np.cumsum(rng.normal(0, 0.1, len(dates)))
    X, y = build_features(base)
    assert len(X) == len(y)
    assert len(X) > 0
    assert "pen_vol_21" in X.columns
    assert "target_volatility_5d" == y.name


def test_target_uses_next_five_returns():
    dates = pd.date_range("2024-01-01", periods=100, freq="B")
    rng = np.random.default_rng(7)
    base = pd.DataFrame(index=dates)
    base["usd_pen"] = 3.7 + np.cumsum(rng.normal(0, 0.002, len(dates)))
    for name in ["vix", "dxy", "oil", "us10y"]:
        base[name] = 10 + np.cumsum(rng.normal(0, 0.1, len(dates)))
    _, y = build_features(base)
    returns = np.log(base["usd_pen"]).diff()
    index = y.index[5]
    position = base.index.get_loc(index)
    expected = returns.shift(-1).iloc[position:position + 5].std() * np.sqrt(252)
    assert np.isclose(y.loc[index], expected)


def test_clean_market_data_replaces_large_fx_jump():
    data = pd.DataFrame({"usd_pen": [3.7, 3.71, 0.8, 3.72]})
    cleaned = clean_market_data(data)
    assert cleaned.loc[2, "usd_pen"] == 3.71
