#!/usr/bin/env python
"""Reproduce the HYPERVIEW2 winner (Hype-Spectral) under ITS OWN protocol.

The winner's notebook fits PCA, RFE and the hyperparameter search on all 1,876 plots and then runs
20-fold KFold (shuffle, random_state=1). Its reported CV result is:
    score 0.3959 | Fe 0.3479  Zn 0.3433  B 0.2857  Cu 0.5057  S 0.5205  Mn 0.3723
That protocol lets preprocessing see the test folds, so this script reports it only to confirm the
reproduction. The leakage-free number comes from run_benchmark.py --models hypespectral.

    python scripts/reproduce_hypespectral.py --data-dir data/HYPERVIEW2 --out results/repro
Use --trees 500 --rfe-trees 200 for a quick check (expect small deviations from 0.3959).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import KFold

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from hv2bench.models_classical import HS_BEST, HS_ORDER, HypeSpectral  # noqa: E402

REPORTED = {"score": 0.3959, "Fe": 0.3479, "Zn": 0.3433, "B": 0.2857, "Cu": 0.5057, "S": 0.5205, "Mn": 0.3723}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache-dir", default=None)
    ap.add_argument("--trees", type=int, default=5000)
    ap.add_argument("--rfe-trees", type=int, default=1000)
    ap.add_argument("--n-splits", type=int, default=20)
    ap.add_argument("--n-jobs", type=int, default=-1)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    cache = a.cache_dir or str(Path(a.data_dir).resolve().parent / "features_cache")
    b = load_bundle(a.data_dir, "train", cache_dir=cache)
    N = b.n if not a.limit else a.limit
    hsi, msi, Y = b.patch["prisma"][:N], b.masked["s2"][:N], b.y[:N]

    # 1) transformers + RFE on ALL plots (as in the notebook)
    hs = HypeSpectral(n_estimators=a.trees, rfe_trees=a.rfe_trees, n_jobs=a.n_jobs)
    hs.fit_transformers(hsi, msi)
    X = {wi: hs.design(hsi, msi, wi) for wi in range(6)}
    from sklearn.feature_selection import RFE
    from hv2bench.models_classical import HS_N_SELECT
    sel = {}
    for wi, t in enumerate(HS_ORDER):
        est = ExtraTreesRegressor(n_estimators=a.rfe_trees, random_state=1, n_jobs=a.n_jobs, max_features=0.8)
        sel[wi] = np.where(RFE(est, n_features_to_select=HS_N_SELECT[wi], step=1)
                           .fit(X[wi], Y[:, TARGETS.index(t)]).support_)[0]
        print(f"RFE {t}: {len(sel[wi])} features", flush=True)

    # 2) 20-fold KFold, per-fold score averaged (notebook cell 15)
    kf = KFold(n_splits=a.n_splits, shuffle=True, random_state=1)
    per_fold, per_target = [], np.zeros(6)
    for k, (tr, va) in enumerate(kf.split(np.zeros(N))):
        P = np.zeros((len(va), 6))
        for wi, t in enumerate(HS_ORDER):
            j = TARGETS.index(t)
            et = ExtraTreesRegressor(n_estimators=a.trees, bootstrap=False, min_samples_split=2, ccp_alpha=0.0,
                                     random_state=1, n_jobs=a.n_jobs, **HS_BEST[wi])
            et.fit(X[wi][tr][:, sel[wi]], Y[tr, j])
            P[:, j] = et.predict(X[wi][va][:, sel[wi]])
        mse = ((Y[va] - P) ** 2).mean(0)
        base = ((Y[va] - Y[tr].mean(0)) ** 2).mean(0)
        s = mse / base
        per_target += s
        per_fold.append(s.mean())
        print(f"fold {k + 1}/{a.n_splits}: {s.mean():.4f}", flush=True)
    per_target /= a.n_splits
    res = {"score": float(np.mean(per_fold))} | {t: float(per_target[j]) for j, t in enumerate(TARGETS)}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    report = {"protocol": "winner (preprocessing+RFE on all plots, KFold 20, rs=1)", "trees": a.trees,
              "rfe_trees": a.rfe_trees, "n_plots": int(N), "ours": res, "reported": REPORTED,
              "abs_diff": {k: round(res[k] - REPORTED[k], 4) for k in REPORTED}}
    (out / "hypespectral_reproduction.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
