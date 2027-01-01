from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd

from src.fxvol.data import download_market_data
from src.fxvol.features import build_features, time_split
from src.fxvol.modeling import baseline_metrics, metrics, tune_models

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "usd_pen_volatility.joblib"
METRIC_PATH = ROOT / "reports" / "metrics.json"


def main() -> None:
    data = download_market_data()
    X, y = build_features(data)
    X_train, X_val, X_test, y_train, y_val, y_test = time_split(X, y)
    searches = tune_models(X_train, y_train)
    validation = {name: metrics(search.best_estimator_, X_val, y_val) for name, search in searches.items()}
    winner = min(validation, key=lambda name: validation[name]["rmse"])
    selected = searches[winner].best_estimator_
    validation_residuals = (y_val - selected.predict(X_val)).abs()
    interval_quantile = float(validation_residuals.quantile(0.90))
    selected.fit(pd.concat([X_train, X_val]), pd.concat([y_train, y_val]))
    test_metrics = metrics(selected, X_test, y_test)
    reference_stats = {
        column: {"mean": float(X_train[column].mean()), "std": float(X_train[column].std())}
        for column in X_train.columns
    }
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({
        "model": selected,
        "interval_quantile_90": interval_quantile,
        "reference_stats": reference_stats,
        "feature_columns": list(X.columns),
    }, MODEL_PATH)
    report = {
        "pair": "USD/PEN",
        "horizon_days": 5,
        "target": "annualized realized volatility",
        "observations": len(X),
        "validation": validation,
        "winner": winner,
        "best_params": searches[winner].best_params_,
        "test": test_metrics,
        "baseline_21d_validation": baseline_metrics(X_val, y_val),
        "baseline_21d_test": baseline_metrics(X_test, y_test),
        "interval_quantile_90": interval_quantile,
    }
    METRIC_PATH.parent.mkdir(parents=True, exist_ok=True)
    METRIC_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
