"""A1 no-op check: do v0.1 predictions fall outside the training-fold min-max of their element?

For each results folder: reads predictions.csv and folds.csv, takes the true labels from train_gt.csv,
and counts per (model, inputs, element) the predictions below the training-fold minimum or above the
training-fold maximum. Writes clip_check.csv and clip_check.md into the run folder.

    python scripts/check_clip_noop.py --gt data/HYPERVIEW2/train_gt.csv --results runs/A/results runs/B/results
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import Run  # noqa: E402

TARGETS = ["B", "Cu", "Zn", "Fe", "S", "Mn"]


def check(results: Path, y: np.ndarray, models) -> pd.DataFrame:
    pred = pd.read_csv(results / "predictions.csv")
    folds = pd.read_csv(results / "folds.csv").sort_values("sample_index")
    if models:
        pred = pred[pred.model.isin(models)]
    rows = []
    for (m, inp, r, f), g in pred.groupby(["model", "inputs", "repeat", "fold"]):
        fid = folds[f"fold_r{r}"].values
        tr = fid != f
        lo, hi = y[tr].min(0), y[tr].max(0)
        P = g[TARGETS].values
        te = g.sample_index.values
        assert not tr[te].any(), "a test sample is in the training fold"
        for j, t in enumerate(TARGETS):
            below, above = P[:, j] < lo[j], P[:, j] > hi[j]
            rows.append(dict(results=str(results), model=m, inputs=inp, repeat=r, fold=f, target=t, n=len(P),
                             n_below=int(below.sum()), n_above=int(above.sum()),
                             max_excess=float(max((lo[j] - P[below, j]).max(initial=0), (P[above, j] - hi[j]).max(initial=0))),
                             train_min=float(lo[j]), train_max=float(hi[j])))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gt", required=True)
    ap.add_argument("--results", nargs="+", required=True)
    ap.add_argument("--models", nargs="*", default=None, help="restrict to these models (default: all)")
    a = ap.parse_args()
    with Run("clip_noop_check", config=vars(a), purpose="v0.2 A1: are v0.1 predictions inside the training-fold min-max?") as run:
        y = pd.read_csv(a.gt).sort_values("sample_index")[TARGETS].values.astype(float)
        d = pd.concat([check(Path(r), y, a.models) for r in a.results], ignore_index=True)
        d.to_csv(run.dir / "clip_check.csv", index=False)
        s = (d.groupby(["results", "model", "inputs"])
             .agg(n_pred=("n", "sum"), n_below=("n_below", "sum"), n_above=("n_above", "sum"), max_excess=("max_excess", "max"))
             .reset_index())
        s["results"] = s.results.map(lambda p: Path(p).parent.name)
        s["n_outside"] = s.n_below + s.n_above
        s["pct_outside"] = (100 * s.n_outside / s.n_pred).round(3)
        per_t = d.groupby(["model", "inputs", "target"])[["n_below", "n_above"]].sum()
        per_t = per_t[(per_t.n_below + per_t.n_above) > 0].reset_index()
        md = ["# A1 clip no-op check (v0.1 predictions)\n", "n_pred counts element-level predictions (plots x 6 elements x folds).\n",
              s.to_markdown(index=False), "\n## Elements with predictions outside the training range\n",
              per_t.to_markdown(index=False) if len(per_t) else "(none)"]
        (run.dir / "clip_check.md").write_text("\n".join(md), encoding="utf-8")
        print("\n".join(md))
        tot = int(s.n_outside.sum())
        run.summary = f"{tot} of {int(s.n_pred.sum())} element predictions outside the training-fold range"
        run.save_json("metrics.json", {"n_outside_total": tot, "by_config": s.to_dict("records")})


if __name__ == "__main__":
    main()
