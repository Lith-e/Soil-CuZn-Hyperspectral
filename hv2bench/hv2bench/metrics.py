"""HYPERVIEW score and per-element regression metrics."""
from __future__ import annotations

import numpy as np

from . import TARGETS


def element_metrics(y_true, y_pred, train_mean) -> dict:
    """All arrays (n, 6). train_mean: (6,) mean of the TRAINING fold (challenge definition)."""
    out = {}
    err = y_pred - y_true
    mse = (err ** 2).mean(0)
    mse_base = ((y_true - train_mean) ** 2).mean(0)
    for j, t in enumerate(TARGETS):
        yt = y_true[:, j]
        rmse = float(np.sqrt(mse[j]))
        iqr = float(np.subtract(*np.percentile(yt, [75, 25]))) if len(yt) > 3 else np.nan
        ss_tot = float(((yt - yt.mean()) ** 2).sum())
        out[t] = {
            "nmse": float(mse[j] / mse_base[j]) if mse_base[j] > 0 else np.nan,
            "rmse": rmse,
            "mae": float(np.abs(err[:, j]).mean()),
            "r2": float(1 - (err[:, j] ** 2).sum() / ss_tot) if ss_tot > 0 else np.nan,
            "rpiq": iqr / rmse if rmse > 0 else np.nan,
            "n": int(len(yt)),
        }
    out["score"] = float(np.nanmean([out[t]["nmse"] for t in TARGETS]))
    return out


def flatten(m: dict, **keys) -> list[dict]:
    rows = []
    for t in TARGETS:
        rows.append({**keys, "target": t, **m[t]})
    rows.append({**keys, "target": "score", "nmse": m["score"], "n": m[TARGETS[0]]["n"]})
    return rows


def cu_rounding_floor(y_cu: np.ndarray, step=0.1) -> float:
    """nMSE contributed by 0.1 mg/kg reporting steps alone (uniform rounding noise)."""
    return (step ** 2 / 12) / float(np.var(y_cu))
