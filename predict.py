from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from src.fxvol.data import download_market_data
from src.fxvol.features import build_feature_matrix
from src.fxvol.drift import feature_drift

ROOT = Path(__file__).resolve().parent
MODEL_PATH = Path(os.environ.get("MODEL_PATH", str(ROOT / "models" / "usd_pen_volatility.joblib")))
app = FastAPI(
    title="Pronóstico de volatilidad USD/PEN",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)


class PredictionRequest(BaseModel):
    horizonte_dias: int = Field(default=5, ge=5, le=5)


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Modelo no encontrado en {MODEL_PATH}")
    return joblib.load(MODEL_PATH)


@app.get("/health")
@app.get("/api/health")
def health():
    try:
        load_model()
    except Exception as exc:
        raise HTTPException(503, "Modelo no disponible") from exc
    return {"estado": "ok", "par": "USD/PEN"}


@app.get("/")
def home():
    return FileResponse(ROOT / "index.html", media_type="text/html")


@app.get("/features")
@app.get("/api/features")
def features():
    return {
        "par": "USD/PEN",
        "objetivo": "volatilidad realizada anualizada durante los próximos 5 días de trading",
        "fuente": "Yahoo Finance",
        "variables_externas": ["VIX", "DXY", "WTI petróleo", "rendimiento Treasury estadounidense a 10 años"],
        "solicitud": {"horizonte_dias": 5},
    }


@app.get("/history")
@app.get("/api/history")
def history():
    try:
        data = download_market_data()
        recent = data["usd_pen"].dropna().tail(120)
    except Exception as exc:
        raise HTTPException(503, f"Historial no disponible: {exc}") from exc
    return {
        "par": "USD/PEN",
        "unidad": "soles por dólar",
        "periodo_dias": int(len(recent)),
        "datos": [
            {"fecha": str(index.date()), "valor": round(float(value), 4)}
            for index, value in recent.items()
        ],
    }


@app.post("/predict")
@app.post("/api/predict")
def predict(request: PredictionRequest):
    try:
        current_data = download_market_data()
        artifact = load_model()
        model = artifact["model"] if isinstance(artifact, dict) else artifact
        prediction = float(model.predict(build_feature_matrix(current_data).iloc[[-1]])[0])
    except Exception as exc:
        raise HTTPException(503, f"Predicción no disponible: {exc}") from exc
    artifact = load_model()
    quantile = artifact.get("interval_quantile_90", 0.0) if isinstance(artifact, dict) else 0.0
    return {
        "par": "USD/PEN",
        "horizonte_dias": 5,
        "volatilidad_anualizada_prevista": round(prediction, 4),
        "volatilidad_anualizada_prevista_pct": round(prediction * 100, 2),
        "intervalo_90_inferior_pct": round(max(0.0, prediction - quantile) * 100, 2),
        "intervalo_90_superior_pct": round((prediction + quantile) * 100, 2),
        "interpretacion": "Volatilidad realizada anualizada esperada de los retornos logarítmicos USD/PEN durante los próximos 5 días hábiles.",
    }


@app.get("/drift")
@app.get("/api/drift")
def drift():
    try:
        artifact = load_model()
        reference_stats = artifact.get("reference_stats", {}) if isinstance(artifact, dict) else {}
        current_features = build_feature_matrix(download_market_data())
        drift_table = feature_drift(current_features, reference_stats)
        drifted = drift_table[drift_table["drifted"]]
    except Exception as exc:
        raise HTTPException(503, f"Monitoreo de drift no disponible: {exc}") from exc
    principales = []
    for row in drift_table.head(5).to_dict("records"):
        principales.append({
            "variable": row["feature"],
            "z_score": row["z_score"],
            "z_absoluto": row["absolute_z"],
            "drift": row["drifted"],
        })
    return {
        "ventana_dias": 60,
        "umbral_z_absoluto": 2.0,
        "cantidad_variables_con_drift": int(len(drifted)),
        "variables_con_drift": drifted["feature"].tolist(),
        "variables_principales": principales,
    }
