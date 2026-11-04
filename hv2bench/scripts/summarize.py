#!/usr/bin/env python
"""Tables and significance tests from one or more benchmark result folders.

    python scripts/summarize.py results/phase0 [results/phase0_deep ...] --ref hypespectral:prisma+s2

Writes summary.md, leaderboard.csv, stats.csv, visibility.csv, robustness_delta.csv to the first folder.

Tests (fold-level, blocks = repeat x fold):
  * Friedman test across all model/input configurations;
  * vs reference: Wilcoxon signed-rank and the Nadeau-Bengio corrected resampled t-test (repeated
    CV folds overlap, so the plain paired t-test is anti-conservative), Holm-adjusted.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS  # noqa: E402

KEY = ["model", "inputs"]
FOCUS = ["score", "Cu", "Zn"]


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def nadeau_bengio(d, n_train, n_test):
    k = len(d)
    var = np.var(d, ddof=1)
    if var == 0:
        return np.nan
    t = d.mean() / np.sqrt((1 / k + n_test / n_train) * var)
    return 2 * stats.t.sf(abs(t), df=k - 1)


def fmt(m, s):
    return f"{m:.3f} ± {s:.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--ref", default="hypespectral:prisma+s2", help="model:inputs used as the reference")
    a = ap.parse_args()
    out = Path(a.dirs[0])
    fm = pd.concat([pd.read_csv(Path(d) / "fold_metrics.csv") for d in a.dirs], ignore_index=True)
    cfg = json.loads((out / "config.json").read_text())
    n, k = cfg["n_plots"], cfg["folds"]
    n_test, n_train = n / k, n - n / k
    fm["config"] = fm["model"] + " / " + fm["inputs"]
    allf = fm[fm["subset"] == "all"]

    # ---------------- leaderboard
    piv = allf.pivot_table(index=["config", "repeat", "fold"], columns="target", values="nmse")
    agg = piv.groupby("config").agg(["mean", "std"])
    rows = []
    for c in agg.index:
        r = {"config": c}
        for t in ["score"] + TARGETS:
            r[t] = agg.loc[c, (t, "mean")]
            r[t + "_sd"] = agg.loc[c, (t, "std")]
        for t in ("Cu", "Zn"):
            sub = allf[(allf.config == c) & (allf.target == t)]
            r[f"{t}_rmse"], r[f"{t}_r2"], r[f"{t}_rpiq"] = sub.rmse.mean(), sub.r2.mean(), sub.rpiq.mean()
        rows.append(r)
    lb = pd.DataFrame(rows).sort_values("score")
    lb.to_csv(out / "leaderboard.csv", index=False)

    # ---------------- statistics
    ref = a.ref.replace(":", " / ")
    srows = []
    for t in FOCUS:
        wide = allf[allf.target == t].pivot_table(index=["repeat", "fold"], columns="config", values="nmse").dropna(axis=1)
        if wide.shape[1] >= 3:
            fr = stats.friedmanchisquare(*[wide[c].values for c in wide.columns])
            srows.append({"target": t, "comparison": "Friedman (all configs)", "stat": fr.statistic, "p": fr.pvalue})
        if ref in wide.columns:
            comps = [c for c in wide.columns if c != ref]
            pw, pnb, dm = [], [], []
            for c in comps:
                d = wide[c].values - wide[ref].values  # >0: worse than reference
                dm.append(d.mean())
                pw.append(stats.wilcoxon(d).pvalue if np.any(d != 0) else 1.0)
                pnb.append(nadeau_bengio(d, n_train, n_test))
            for c, m, p1, p2, h1, h2 in zip(comps, dm, pw, pnb, holm(pw), holm(np.nan_to_num(pnb, nan=1.0))):
                srows.append({"target": t, "comparison": f"{c} vs {ref}", "mean_diff_nmse": m,
                              "p_wilcoxon": p1, "p_wilcoxon_holm": h1, "p_nadeau_bengio": p2, "p_nb_holm": h2})
    st = pd.DataFrame(srows)
    st.to_csv(out / "stats.csv", index=False)

    # ---------------- visibility groups
    vis = fm[fm.subset != "all"].groupby(["config", "subset", "target"]).nmse.mean().unstack("target")
    vis = vis[[c for c in ["score", "Cu", "Zn"] if c in vis.columns]].reset_index()
    vis.to_csv(out / "visibility.csv", index=False)

    # ---------------- robustness
    rob_parts = [pd.read_csv(Path(d) / "robustness.csv") for d in a.dirs if (Path(d) / "robustness.csv").exists()]
    rob_md = ""
    if rob_parts:
        rb = pd.concat(rob_parts)
        rb["config"] = rb["model"] + " / " + rb["inputs"]
        clean = allf[allf.repeat == 0].groupby(["config", "target"]).nmse.mean()
        rb = rb[rb.target.isin(FOCUS)].groupby(["config", "perturbation", "level", "target"]).nmse.mean().reset_index()
        rb["delta"] = rb.apply(lambda r: r.nmse - clean.get((r.config, r.target), np.nan), axis=1)
        rb.to_csv(out / "robustness_delta.csv", index=False)
        tab = rb[rb.target == "score"].pivot_table(index="config", columns=["perturbation", "level"], values="delta")
        rob_md = "## Robustness (increase in six-element score vs clean, repeat 0)\n\n" + tab.round(3).to_markdown() + "\n"

    # ---------------- markdown
    md = [f"# Phase-0 benchmark summary\n",
          f"{n} plots, {cfg['folds']}-fold x {cfg['repeats']} repeats, CV={cfg['cv']}, PRISMA policy={cfg['prisma_policy']}. "
          "nMSE = MSE / MSE(training-fold mean); lower is better (1.0 = trivial baseline). Mean ± SD over folds.\n",
          "## Leaderboard\n",
          "| Config | Score | Cu nMSE | Zn nMSE | Cu RMSE | Zn RMSE | Cu R² | Zn R² | B | Fe | S | Mn |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in lb.iterrows():
        md.append(f"| {r.config} | {fmt(r.score, r.score_sd)} | {fmt(r.Cu, r.Cu_sd)} | {fmt(r.Zn, r.Zn_sd)} | "
                  f"{r.Cu_rmse:.3f} | {r.Zn_rmse:.3f} | {r.Cu_r2:.3f} | {r.Zn_r2:.3f} | "
                  f"{r.B:.3f} | {r.Fe:.3f} | {r.S:.3f} | {r.Mn:.3f} |")
    md.append("\n## Significance\n")
    md.append(st.round(4).to_markdown(index=False) if len(st) else "(not enough configurations)")
    md.append("\n## nMSE by plot visibility\n")
    md.append(vis.round(3).to_markdown(index=False))
    md.append("\n" + rob_md)
    (out / "summary.md").write_text("\n".join(md))
    print("\n".join(md[:len(lb) + 6]))
    print(f"\nwrote {out / 'summary.md'}")


if __name__ == "__main__":
    main()
