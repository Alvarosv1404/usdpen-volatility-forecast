from __future__ import annotations

import numpy as np
import pandas as pd


def feature_drift(current: pd.DataFrame, reference_stats: dict, window: int = 60):
    current = current.tail(window)
    rows = []
    for column, stats in reference_stats.items():
        std = max(float(stats["std"]), 1e-8)
        z = (float(current[column].mean()) - float(stats["mean"])) / std
        rows.append({"feature": column, "z_score": float(z), "absolute_z": float(abs(z))})
    result = pd.DataFrame(rows).sort_values("absolute_z", ascending=False)
    result["drifted"] = result["absolute_z"] >= 2.0
    return result
