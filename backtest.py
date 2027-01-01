from __future__ import annotations

import json
from pathlib import Path

from src.fxvol.backtesting import walk_forward_backtest
from src.fxvol.data import download_market_data
from src.fxvol.features import build_features

ROOT = Path(__file__).resolve().parent


def main():
    X, y = build_features(download_market_data())
    result = walk_forward_backtest(X, y)
    output = ROOT / "reports" / "backtest.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({
        "pair": "USD/PEN",
        "horizon_days": 5,
        "folds": result.to_dict("records"),
        "mean_rmse": float(result["rmse"].mean()),
        "mean_mae": float(result["mae"].mean()),
    }, indent=2), encoding="utf-8")
    print(result.to_string(index=False))
    print(f"\nSaved: {output}")


if __name__ == "__main__":
    main()
