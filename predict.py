from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.fxvol.data import download_market_data
from src.fxvol.features import build_feature_matrix
from src.fxvol.drift import feature_drift

ROOT = Path(__file__).resolve().parent
MODEL_PATH = Path(os.environ.get("MODEL_PATH", str(ROOT / "models" / "usd_pen_volatility.joblib")))
app = FastAPI(title="USD/PEN Volatility Forecast", version="1.0.0")


class PredictionRequest(BaseModel):
    horizon_days: int = Field(default=5, ge=5, le=5)


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found at {MODEL_PATH}")
    return joblib.load(MODEL_PATH)


@app.get("/health")
def health():
    try:
        load_model()
    except Exception as exc:
        raise HTTPException(503, "Model unavailable") from exc
    return {"status": "ok", "pair": "USD/PEN"}


@app.get("/features")
def features():
    return {
        "pair": "USD/PEN",
        "target": "annualized realized volatility over the next 5 trading days",
        "source": "Yahoo Finance",
        "external_inputs": ["VIX", "DXY", "WTI crude oil", "US 10-year Treasury yield"],
        "request": {"horizon_days": 5},
    }


@app.post("/predict")
def predict(request: PredictionRequest):
    try:
        current_data = download_market_data()
        artifact = load_model()
        model = artifact["model"] if isinstance(artifact, dict) else artifact
        prediction = float(model.predict(build_feature_matrix(current_data).iloc[[-1]])[0])
    except Exception as exc:
        raise HTTPException(503, f"Prediction unavailable: {exc}") from exc
    artifact = load_model()
    quantile = artifact.get("interval_quantile_90", 0.0) if isinstance(artifact, dict) else 0.0
    return {
        "pair": "USD/PEN",
        "horizon_days": 5,
        "predicted_annualized_volatility": round(prediction, 4),
        "predicted_annualized_volatility_pct": round(prediction * 100, 2),
        "interval_90_lower_pct": round(max(0.0, prediction - quantile) * 100, 2),
        "interval_90_upper_pct": round((prediction + quantile) * 100, 2),
        "interpretation": "Expected annualized realized volatility of USD/PEN log returns over the next 5 trading days.",
    }


@app.get("/drift")
def drift():
    try:
        artifact = load_model()
        reference_stats = artifact.get("reference_stats", {}) if isinstance(artifact, dict) else {}
        current_features = build_feature_matrix(download_market_data())
        drift_table = feature_drift(current_features, reference_stats)
        drifted = drift_table[drift_table["drifted"]]
    except Exception as exc:
        raise HTTPException(503, f"Drift unavailable: {exc}") from exc
    return {
        "window_days": 60,
        "threshold_absolute_z": 2.0,
        "drifted_feature_count": int(len(drifted)),
        "drifted_features": drifted["feature"].tolist(),
        "top_features": drift_table.head(5).to_dict("records"),
    }
