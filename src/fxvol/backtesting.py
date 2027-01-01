from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


def walk_forward_backtest(X: pd.DataFrame, y: pd.Series, step: int = 120, initial: int = 3000):
    rows = []
    params = {"learning_rate": 0.03, "max_depth": 2, "n_estimators": 100, "random_state": 42}
    for start in range(initial, len(X) - step + 1, step):
        model = GradientBoostingRegressor(**params)
        model.fit(X.iloc[:start], y.iloc[:start])
        pred = model.predict(X.iloc[start:start + step])
        actual = y.iloc[start:start + step]
        rows.append({
            "start": str(X.index[start].date()),
            "end": str(X.index[start + len(actual) - 1].date()),
            "n": len(actual),
            "rmse": float(mean_squared_error(actual, pred) ** 0.5),
            "mae": float(mean_absolute_error(actual, pred)),
        })
    return pd.DataFrame(rows)
