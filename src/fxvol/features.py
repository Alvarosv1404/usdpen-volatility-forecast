from __future__ import annotations

import numpy as np
import pandas as pd

HORIZON = 5
ANNUALIZATION = np.sqrt(252)


def build_feature_matrix(data: pd.DataFrame) -> pd.DataFrame:
    data = data.sort_index().copy()
    pen = data["usd_pen"]
    log_return = np.log(pen).diff()
    data["pen_return"] = log_return
    data["pen_return_lag1"] = log_return.shift(1)
    data["pen_return_lag5"] = log_return.shift(5)
    data["pen_vol_5"] = log_return.rolling(5).std() * ANNUALIZATION
    data["pen_vol_21"] = log_return.rolling(21).std() * ANNUALIZATION
    data["pen_vol_63"] = log_return.rolling(63).std() * ANNUALIZATION
    data["pen_abs_return_lag1"] = log_return.abs().shift(1)
    data["pen_range_21"] = (pen / pen.shift(21) - 1).abs()
    data["pen_momentum_21"] = pen / pen.shift(21) - 1

    for name in ["vix", "dxy", "oil", "us10y"]:
        data[f"{name}_change_lag1"] = data[name].pct_change().shift(1)
        data[f"{name}_level_lag1"] = data[name].shift(1)

    feature_columns = [
        "pen_return_lag1", "pen_return_lag5", "pen_vol_5", "pen_vol_21",
        "pen_vol_63", "pen_abs_return_lag1", "pen_range_21", "pen_momentum_21",
        "vix_change_lag1", "vix_level_lag1", "dxy_change_lag1", "dxy_level_lag1",
        "oil_change_lag1", "oil_level_lag1", "us10y_change_lag1", "us10y_level_lag1",
    ]
    return data[feature_columns]


def build_features(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    data = data.sort_index().copy()
    log_return = np.log(data["usd_pen"]).diff()
    future = log_return.shift(-1).iloc[::-1].rolling(HORIZON).std().iloc[::-1] * ANNUALIZATION
    target = future.rename("target_volatility_5d")
    features = build_feature_matrix(data)
    combined = pd.concat([features, target], axis=1).dropna()
    return combined[features.columns], combined[target.name]


def time_split(X: pd.DataFrame, y: pd.Series) -> tuple:
    n = len(X)
    train_end = int(n * 0.70)
    val_end = int(n * 0.85)
    return (
        X.iloc[:train_end], X.iloc[train_end:val_end], X.iloc[val_end:],
        y.iloc[:train_end], y.iloc[train_end:val_end], y.iloc[val_end:],
    )
