#!/usr/bin/env python
"""hv2bench v0.5.3 Part A checks (no refits; saved predictions only).

    python scripts/checks_v053.py --check A1 --out results/v0.5.3/A1_group_mean_baseline/<timestamp>
    python scripts/checks_v053.py --check summary --root results/v0.5.3

A1  group-mean baseline: each test plot predicted by the training-fold mean of its S2 group (full-mask /
    one-pixel; Bundle.s2_single_pixel), grouped 5x3 folds (cv.repeated_folds(groups, 5, 3, 0)).
A2  between- and within-group skill of the v0.4.1 in-fold winner (results/v0.4/conformal/units/
    winner__r{r}f{f}__full.npz, `{t}__raw_te`, mg/kg) and of tuned ExtraTrees (v0.2 B1, runs/
    20261029_194006_hv2v2_B1_tuned/results/predictions.csv, model "et"): per fold, MSE = between-group part
    (squared mean error per group, weighted) + within-group part; variance explained by group means vs by the
    model; within-group nMSE relative to the group's own training-fold mean.
A3  Cu + Zn error bars for the C6 figure: fold-level nMSE recomputed from the Task 7 units (same computation as
    run_robustness_v05.analyse; checked against the published robustness_folds.csv), then figure_v2 with
    mean +- SD over the 5 folds.
Every run writes to a NEW folder (an existing non-empty --out is refused).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hv2bench import FOCUS, TARGETS, __version__  # noqa: E402
from diagnostics_v051 import md_table  # noqa: E402

DATA, CACHE = ROOT / "data/HYPERVIEW2", ROOT / "data/features/hv2bench"
ET_RUN = ROOT / "runs/20261029_194006_hv2v2_B1_tuned/results"
GN = {False: "full-mask", True: "one-pixel"}


def git_info():
    from run_conformal import git_info as gi
    return gi(ROOT)


def setup():
    from hv2bench.cv import make_groups, repeated_folds
    from hv2bench.data import load_bundle
    b = load_bundle(DATA, "train", cache_dir=CACHE)
    groups = make_groups(b.y, b.patch["prisma"])
    return b, repeated_folds(groups, 5, 3, 0), b.s2_single_pixel()


def nmse_vec(y, p, base):
    return ((p - y) ** 2).mean(0) / ((y - base) ** 2).mean(0)


def ms(v):
    v = np.asarray(v, float)
    return f"{np.nanmean(v):.3f} ± {np.nanstd(v, ddof=1):.3f}"


# ============================================================================ A1
def check_a1(args, out):
    b, folds, one = setup()
    Y = b.y
    win = pd.read_csv(ROOT / "results/v0.4/conformal/accuracy.csv")
    win = win[(win.base == "winner") & (win.subset == "all")]
    rows = []
    for r in range(3):
        for f in range(5):
            te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
            P = np.empty((len(te), 6))
            for g in (False, True):
                P[one[te] == g] = Y[tr][one[tr] == g].mean(0)
            nm = nmse_vec(Y[te], P, Y[tr].mean(0))
            rec = dict(repeat=r, fold=f, **{t: nm[j] for j, t in enumerate(TARGETS)})
            rec["score"], rec["CuZn"] = float(nm.mean()), float(nm[[TARGETS.index(t) for t in FOCUS]].mean())
            w = win[(win.repeat == r) & (win.fold == f)].set_index("target").nmse
            for t in TARGETS:
                rec[f"winner_{t}"] = float(w[t])
            rec["winner_score"] = float(np.mean([w[t] for t in TARGETS]))
            rec["winner_CuZn"] = float(np.mean([w[t] for t in FOCUS]))
            rows.append(rec)
    R = pd.DataFrame(rows)
    R.to_csv(out / "a1_folds.csv", index=False)
    cols = TARGETS + ["score", "CuZn"]
    T = pd.DataFrame([{"model": "Group-mean baseline (S2 group of the plot)", **{c: ms(R[c]) for c in cols}},
                      {"model": "v0.4.1 in-fold winner (for reference)", **{c: ms(R[f"winner_{c}"]) for c in cols}},
                      {"model": "Training-fold mean (definition)", **{c: "1" for c in cols}}]).rename(
        columns={"score": "six-element score", "CuZn": "Cu+Zn score"})
    L = ["## A1. Group-mean baseline", "",
         "Each test plot is predicted by the training-fold mean (mg/kg) of its S2 group (full-mask or one-pixel; "
         "group known from the inputs, Bundle.s2_single_pixel). Grouped 5×3 folds (cv.repeated_folds(groups, 5, 3, "
         "0), the benchmark folds). nMSE relative to the training-fold mean (challenge definition, metrics.py:9-21); "
         "mean ± SD over 15 folds. Winner values from results/v0.4/conformal/accuracy.csv.", "", md_table(T), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {c: float(R[c].mean()) for c in cols}


# ============================================================================ A2
def winner_preds(folds):
    P = {}
    for r in range(3):
        for f in range(5):
            with np.load(ROOT / f"results/v0.4/conformal/units/winner__r{r}f{f}__full.npz") as z:
                te = z["te"]
                assert np.array_equal(te, np.where(folds[r] == f)[0])
                P[(r, f)] = np.stack([z[f"{t}__raw_te"] for t in TARGETS], 1)
    return P


def et_preds(folds):
    fd = pd.read_csv(ET_RUN / "folds.csv")
    d = pd.read_csv(ET_RUN / "predictions.csv")
    d = d[(d.model == "et") & (d.inputs == "prisma+s2")]
    P = {}
    for r in range(3):
        for f in range(5):
            te = np.where(folds[r] == f)[0]
            q = d[(d.repeat == r) & (d.fold == f)].set_index("sample_index")
            assert set(q.index) == set(te), (r, f)
            q = q.loc[te]
            P[(r, f)] = q[TARGETS].to_numpy(float)
    return P, fd


def decompose(y, p, one_te, base_all, base_g):
    """y, p: (n,) one element. base_g: {False/True: training-fold group mean}."""
    e = p - y
    n = len(y)
    between = within = 0.0
    out = {}
    for g in (False, True):
        k = one_te == g
        w = k.sum() / n
        between += w * e[k].mean() ** 2
        within += w * e[k].var()
        out[f"nmse_within_{GN[g]}"] = float((e[k] ** 2).mean() / ((y[k] - base_g[g]) ** 2).mean())
        out[f"n_{GN[g]}"] = int(k.sum())
    mse = float((e ** 2).mean())
    mse0 = float(((y - base_all) ** 2).mean())
    pg = np.where(one_te, base_g[True], base_g[False])
    mse_g = float(((y - pg) ** 2).mean())
    out |= dict(nmse=mse / mse0, mse=mse, between=float(between), within=float(within),
                between_share=float(between / mse), r2_group_means=1 - mse_g / mse0, r2_model=1 - mse / mse0)
    return out


def check_a2(args, out):
    b, folds, one = setup()
    Y = b.y
    preds = {"v0.4.1 in-fold winner": winner_preds(folds)}
    etp, fd = et_preds(folds)
    fd = fd.sort_values("sample_index")
    assert np.array_equal(fd.sample_index.to_numpy(), np.arange(len(folds[0])))
    for r in range(3):  # the v0.2 B1 folds must be the benchmark folds
        assert np.array_equal(fd[f"fold_r{r}"].to_numpy(), folds[r]), f"ExtraTrees folds differ (repeat {r})"
    preds["tuned ExtraTrees (v0.2 B1, RS-20)"] = etp
    acc = pd.read_csv(ROOT / "results/v0.4/conformal/accuracy.csv")
    acc = acc[(acc.base == "winner") & (acc.subset == "all")]
    etfm = pd.read_csv(ET_RUN / "fold_metrics.csv")
    rows = []
    for name, P in preds.items():
        for (r, f), p in P.items():
            te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
            base_all = Y[tr].mean(0)
            for j, t in enumerate(TARGETS):
                bg = {g: Y[tr][one[tr] == g, j].mean() for g in (False, True)}
                d = decompose(Y[te, j], p[:, j], one[te], base_all[j], bg)
                rows.append(dict(model=name, repeat=r, fold=f, element=t, **d))
    R = pd.DataFrame(rows)
    # checks against the published per-fold nMSE
    w = R[R.model.str.startswith("v0.4.1")].merge(acc.rename(columns={"target": "element", "nmse": "pub"}),
                                                  on=["repeat", "fold", "element"])
    assert np.allclose(w.nmse, w.pub, rtol=1e-9), "winner nMSE differs from accuracy.csv"
    chk_et = None
    if {"model", "repeat", "fold", "target", "nmse"} <= set(etfm.columns):
        e = etfm[(etfm.model == "et") & (etfm.subset == "all") & etfm.target.isin(TARGETS)] if "subset" in etfm else etfm
        m = R[R.model.str.startswith("tuned")].merge(e.rename(columns={"target": "element", "nmse": "pub"})
                                                     [["repeat", "fold", "element", "pub"]], on=["repeat", "fold", "element"])
        chk_et = float(np.max(np.abs(m.nmse - m.pub)))
    R.to_csv(out / "a2_folds.csv", index=False)
    T = []
    for (name, t), d in R.groupby(["model", "element"], sort=False):
        T.append({"model": name, "element": t, "nMSE (all)": ms(d.nmse), "R² group means": ms(d.r2_group_means),
                  "R² model": ms(d.r2_model), "between-group share of model MSE": ms(d.between_share),
                  "within-group nMSE, full-mask": ms(d["nmse_within_full-mask"]),
                  "within-group nMSE, one-pixel": ms(d["nmse_within_one-pixel"])})
    T = pd.DataFrame(T)
    order = {t: i for i, t in enumerate(FOCUS + [t for t in TARGETS if t not in FOCUS])}
    T = T.sort_values(["model", "element"], key=lambda s: s.map(order) if s.name == "element" else s,
                      ascending=[False, True], kind="stable")
    L = ["## A2. Between- and within-group skill", "",
         "Saved test predictions (mg/kg), grouped 5×3 folds, mean ± SD over 15 folds. Per fold and element: "
         "R² group means = 1 − MSE(training-fold group means) / MSE(training-fold mean), i.e. the share of the "
         "baseline error removed by knowing the S2 group alone; R² model = 1 − nMSE. Model MSE = between-group "
         "part (Σ_g w_g · mean error in g²) + within-group part (Σ_g w_g · error variance in g); the table gives "
         "the between-group share. Within-group nMSE = MSE in group g / MSE of g's own training-fold mean. "
         f"Winner nMSE equal to results/v0.4/conformal/accuracy.csv (rtol 1e-9). ExtraTrees: "
         f"{ET_RUN.relative_to(ROOT).as_posix()}/predictions.csv, model et, prisma+s2"
         + (f"; max |nMSE − fold_metrics.csv| = {chk_et:.1e}" if chk_et is not None else "") + ".", "",
         md_table(T), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"et_check_max_abs": chk_et}


# ============================================================================ A3
def check_a3(args, out):
    from hv2bench.fig_v05 import figure_v2
    from hv2bench.metrics import element_metrics
    from run_robustness_v05 import WINNERS, perturbations
    b, folds, _ = setup()
    src = ROOT / "results/v0.5/robustness"
    kap = json.loads(sorted(src.glob("config_analyse_*.json"))[-1].read_text())["kappas"]
    lam = pd.read_csv(ROOT / "results/v0.5/bottleneck/accuracy.csv")
    lam = lam[(lam.variant == "a") & (lam.repeat == 0)]
    rows = []
    for f in range(5):
        te, tr = np.where(folds[0] == f)[0], np.where(folds[0] != f)[0]
        mean_tr = b.y[tr].mean(0)
        U = {}
        for m in WINNERS + ["bottleneck"]:
            with np.load(src / "units" / f"{m}__f{f}.npz") as z:
                U[m] = {k: z[k] for k in z.files}
        for fam, lvl, _ in perturbations():
            key = f"{fam}@{lvl}"
            preds = {m: U[m][f"P@{key}"] for m in WINNERS}
            if preds["winner_raw"].ndim != 2 or preds["winner_raw"].shape[1] != 6:
                raise SystemExit("Task 7 winner units do not hold per-element predictions")
            for k in kap:
                P = preds["winner_raw"].copy()
                for t in FOCUS:
                    lv = float(lam[(lam.fold == f) & np.isclose(lam.kappa, k) & (lam.element == t)].lam.iloc[0])
                    fg = U["bottleneck"][f"P@{key}@{t}"]
                    P[:, TARGETS.index(t)] = np.exp(fg[0] + lv * fg[1])
                preds[f"bottleneck_k{k:g}"] = P
            for m, P in preds.items():
                em = element_metrics(b.y[te], P, mean_tr)
                rows.append(dict(model=m, fold=f, family=fam, level=str(lvl), Cu=em["Cu"]["nmse"], Zn=em["Zn"]["nmse"],
                                 score=em["score"]))
    R = pd.DataFrame(rows)
    pub = pd.read_csv(src / "robustness_folds.csv", dtype={"level": str})
    chk = R.merge(pub[["model", "fold", "family", "level", "Cu", "Zn", "score"]], on=["model", "fold", "family", "level"],
                  suffixes=("", "_pub"))
    assert len(chk) == len(R)
    dmax = float(max(np.abs(chk[c] - chk[f"{c}_pub"]).max() for c in ("Cu", "Zn", "score")))
    assert dmax < 1e-9, dmax
    R["CuZn"] = (R.Cu + R.Zn) / 2
    clean = R[R.family == "clean"].set_index(["model", "fold"])
    for c in ("Cu", "Zn", "score", "CuZn"):
        R[f"d_{c}"] = R[c].values - clean.loc[list(zip(R.model, R.fold)), c].values
    agg = (R[R.family != "clean"].groupby(["model", "family", "level"])
           [["d_Cu", "d_Zn", "d_score", "d_CuZn"]].agg(["mean", "std"]).reset_index())
    agg.columns = ["_".join(c).strip("_") for c in agg.columns]
    agg = agg.rename(columns={"d_CuZn_mean": "d_cuzn_mean", "d_CuZn_std": "d_cuzn_std"})
    R.to_csv(out / "a3_folds.csv", index=False)
    agg.to_csv(out / "robustness_cuzn.csv", index=False)
    models = [f"bottleneck_k{k:g}" for k in kap] + WINNERS
    figure_v2(agg, models, out / "fig_robustness_v05_cuzn.png", "cuzn")
    mo = agg[agg.family == "moisture"]
    T = mo.pivot(index="level", columns="model", values="d_cuzn_mean").round(3).astype(str) + " ± " + \
        mo.pivot(index="level", columns="model", values="d_cuzn_std").round(3).astype(str)
    from hv2bench.fig_v05 import PAPER_NAMES
    T = T[models].rename(columns=PAPER_NAMES).reset_index()
    L = ["## A3. Cu + Zn error bars for the robustness figure", "",
         "Fold-level Cu and Zn nMSE recomputed from the saved Task 7 units (winner units: per-element mg/kg "
         "predictions; bottleneck units: f and g per element), as in run_robustness_v05.analyse; equal to the "
         f"published robustness_folds.csv (max |diff| {dmax:.1e}). Δ Cu+Zn = mean of the Cu and Zn nMSE "
         "changes vs clean, per fold; mean ± SD over the 5 folds of repeat 0. Figure: fig_robustness_v05_cuzn.png. "
         "Moisture rows:", "", md_table(T), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"max_abs_diff_vs_published": dmax}


# ============================================================================ summary
CHECKS = {"A1": "A1_group_mean_baseline", "A2": "A2_between_within", "A3": "A3_cuzn_error_bars"}


def summary(args):
    root = Path(args.root)
    L = ["# hv2bench v0.5.3 checks (Part A)", "",
         f"hv2bench {__version__}, git {git_info()['git_hash']}. No model refitted; saved predictions only. "
         "Each check folder holds one sub-folder per run; the newest is used.", ""]
    for c, folder in CHECKS.items():
        runs = sorted(p for p in (root / folder).glob("*") if (p / "table.md").exists())
        L += ([(runs[-1] / "table.md").read_text(encoding="utf-8").rstrip(), "", f"Output: {folder}/{runs[-1].name}/.", ""]
              if runs else [f"## {c}: no run found", ""])
    (root / "checks_summary.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {root / 'checks_summary.md'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", choices=list(CHECKS) + ["summary"], required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--root", default=str(ROOT / "results/v0.5.3"))
    args = ap.parse_args()
    if args.check == "summary":
        return summary(args)
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} exists and is not empty: every run needs a new folder")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    git = git_info()
    res = {"A1": check_a1, "A2": check_a2, "A3": check_a3}[args.check](args, out)
    (out / "meta.json").write_text(json.dumps({"args": vars(args), "version": __version__, **git,
                                               "seconds": round(time.time() - t0, 1), "result": res}, indent=2, default=str))
    (out / "run_summary.txt").write_text(f"{args.check}: " + json.dumps(res, default=str)[:400], encoding="utf-8")
    print((out / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
