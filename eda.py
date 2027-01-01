from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.fxvol.data import download_market_data
from src.fxvol.features import build_features

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "reports" / "eda"


def savefig(name: str) -> None:
    plt.tight_layout()
    plt.savefig(OUTPUT / name, dpi=140, bbox_inches="tight")
    plt.close()


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    data = download_market_data()
    X, y = build_features(data)
    returns = np.log(data["usd_pen"]).diff()

    plt.figure(figsize=(12, 4))
    plt.plot(data.index, data["usd_pen"], color="#1f77b4")
    plt.title("USD/PEN exchange rate")
    plt.ylabel("PEN per USD")
    savefig("usd_pen_price.png")

    plt.figure(figsize=(12, 4))
    plt.plot(returns.index, returns, color="#444444", linewidth=0.7)
    plt.axhline(0, color="black", linewidth=0.8)
    plt.title("Daily USD/PEN log returns")
    plt.ylabel("Log return")
    savefig("usd_pen_returns.png")

    plt.figure(figsize=(12, 4))
    plt.plot(y.index, y, color="#d62728")
    plt.title("5-day future realized volatility target")
    plt.ylabel("Annualized volatility")
    savefig("target_volatility.png")

    external = data[["vix", "dxy", "oil", "us10y"]].dropna()
    external_pct = external.pct_change().dropna()
    plt.figure(figsize=(12, 6))
    for column in external_pct.columns:
        plt.plot(external_pct.index, external_pct[column], label=column, linewidth=0.7)
    plt.legend()
    plt.title("External-market daily percentage changes")
    plt.ylabel("Percentage change")
    savefig("external_changes.png")

    corr = pd.concat([X, y], axis=1).corr()
    plt.figure(figsize=(11, 9))
    plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    plt.xticks(range(len(corr)), corr.columns, rotation=90)
    plt.yticks(range(len(corr)), corr.columns)
    plt.colorbar()
    plt.title("Feature and target correlations")
    savefig("correlation.png")

    summary = {
        "observations": len(X),
        "start": str(X.index.min().date()),
        "end": str(X.index.max().date()),
        "target_mean": float(y.mean()),
        "target_median": float(y.median()),
        "target_std": float(y.std()),
        "target_min": float(y.min()),
        "target_max": float(y.max()),
        "missing_feature_count": int(X.isna().sum().sum()),
    }
    (OUTPUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Saved plots to {OUTPUT}")


if __name__ == "__main__":
    main()
