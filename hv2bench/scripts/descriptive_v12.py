#!/usr/bin/env python
"""v0.12: post-hoc DESCRIPTIVE reporting of existing results (block of 21 Nov 2026). No refit, no new rule or threshold,
no pass/fail statement. Inference with saved models only (stage testpred). The analysis phase stays closed.

    python descriptive_v12.py --stage testpred|shift|metrics|condcov|tradeoff --out results/v0.12/<stage>

testpred  B's 15 saved outer "full" models (results/v0.8/a3/models/B__r{r}f{f}__full.joblib) predict the 1,888 unlabelled
          test plots: prediction (mg/kg) and sigma-hat (SD over trees, target space) per model, via
          conformal.base_outputs, the function that made the saved training units. Resumable (one file per model). Check:
          each model re-predicts 20 of its saved held-out plots; difference must be <= 1e-12, else STOP.
          Models are NOT averaged for the comparisons of stage shift (see there). A 15-model mean is saved for reference.
shift     Label-free covariate-shift description. Quantities: I_S2; sigma-hat (Cu, Zn); predicted Cu, Zn. Sets per S2 group:
          training as observed, test as observed, MARMIT copies m1-m7, K-M copies k1-k4, Lobell transfer copies (16).
          Model outputs are SINGLE-MODEL values on plots the model did not see (training: the held-out fold of each of the
          15 models, 3 values per plot; test: all 15 models), so an average of models never meets a single model.
          KS train vs test: per model on the same model's held-out and test plots; median, min and max over the 15.
          "Real range": 1-99% of train + test as observed, each plot with equal weight (training values repeated 5x).
metrics   R2, RMSE (mg/kg), RPIQ = IQR(observed)/RMSE, nMSE for the 16 rows of M-T1 from saved out-of-fold predictions,
          per repeat on pooled predictions, mean and min-max over the 3 repeats; all plots and per S2 group.
condcov   As-observed plots, 90%: coverage and median width of cvplus, ref, A7a, A7b by sigma-hat and predicted-value
          quintile within S2 group x element; Clopper-Pearson 95%.
tradeoff  A7a and A7b vs the reference on held-out-soil and K-M copies: coverage difference, width ratio, interval-score
          ratio with 95% plot-bootstrap intervals (A3 lobboot settings: 2,000 resamples, default_rng(130000), plots drawn
          within S2 group, percentiles 2.5 and 97.5). Data and figure for M-F4 (effect-size version).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
import analysis_v08_a3b as AB  # noqa: E402
from hv2bench import TARGETS  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from paper_v11 import MARKERS, SERIES, mpl, save_fig  # noqa: E402
from run_conformal import git_info, save_atomic  # noqa: E402

# ---------------------------------------------------------------- pinned sources
ROOT = A.ROOT
DATA = ROOT / "data/HYPERVIEW2"
CACHE = ROOT / "data/features/hv2bench"
A3 = ROOT / "results/v0.8/a3"
TEST_UNITS = ROOT / "results/v0.12/testpred/units"
A7_RULE = ROOT / "results/v0.10/a7/analysis/rule/20261119_103025"
A7_REPORT = ROOT / "results/v0.10/a7/analysis/report/20261119_103419"
PHASE0 = ROOT / "runs/20261031_150634_phase0_final/tables/table1_main_benchmark.csv"
B_ACC = ROOT / "results/v0.8/a3/analysis/tables/20261112_155401/accuracy_folds.csv"
MT1 = ROOT / "results/v0.11/paper/mt1/20261119_230050/table_mt1.csv"
V3 = ROOT / "results/v0.8/a3/analysis/lobfit/20261113_094438/v3_indices.csv"

EL = ("Cu", "Zn")
REPS, FOLDS = (0, 1, 2), (0, 1, 2, 3, 4)
GROUPS = ("s2_full", "s2_1px")
G_NAME = {"s2_full": "S2 full-mask", "s2_1px": "S2 one-pixel"}
TOL = 1e-12
QS = (1, 5, 25, 50, 75, 95, 99)
N_CHECK = 20
BOOT_N, BOOT_SEED, BOOT_PCT = AB.BOOT_N, AB.BOOT_SEED, (2.5, 97.5)
NOTE = ("Post-hoc descriptive analysis after the analysis phase closed (21 Nov 2026). No rule, threshold or claim of "
        "success; numbers are estimates.")


def rel(p):
    return Path(p).resolve().relative_to(ROOT).as_posix()


def stop(msg):
    raise SystemExit(f"STOP: {msg}")


def md(df, digits=3):
    d = df.copy()
    for c in d.columns:
        if pd.api.types.is_float_dtype(d[c]):
            d[c] = d[c].map(lambda x: f"{x:.{digits}f}")
    return A.md_table(d)


def groups_of(b):
    return np.where(b.s2_single_pixel(), "s2_1px", "s2_full")


def train_bundle():
    return load_bundle(DATA, "train", cache_dir=CACHE)


def test_bundle():
    b = load_bundle(DATA, "test", cache_dir=CACHE)
    if b.masked["prisma"].shape[0] != 1888:
        stop(f"{b.masked['prisma'].shape[0]} test plots, expected 1,888")
    return b


# ============================================================================ testpred
def stage_testpred(an):
    import joblib
    from joblib import parallel_config
    TEST_UNITS.mkdir(parents=True, exist_ok=True)
    bt, btr = test_bundle(), train_bundle()
    idx = np.arange(1888)
    for r in REPS:
        for f in FOLDS:
            path = TEST_UNITS / f"B__r{r}f{f}__test.npz"
            if path.exists():
                continue
            t0 = time.time()
            mp = A3 / "models" / f"B__r{r}f{f}__full.joblib"
            model = joblib.load(mp)
            saved = np.load(A3 / "units" / f"B__r{r}f{f}__full.npz", allow_pickle=False)
            with parallel_config(backend="threading"):
                chk = C.base_outputs(model, btr, saved["te"][:N_CHECK])
                worst = max(max(float(np.abs(chk[t]["raw"] - saved[f"{t}__raw_te"][:N_CHECK]).max()),
                                float(np.abs(chk[t]["sd"] - saved[f"{t}__sd_te"][:N_CHECK]).max())) for t in EL)
                if not worst <= TOL:
                    stop(f"{rel(mp)} re-predicts its saved held-out plots with difference {worst:.3e} (> {TOL})")
                o = C.base_outputs(model, bt, idx)
            arr = {"check_max_abs_diff": worst, "model": rel(mp)}
            for t in EL:
                arr[f"{t}__raw"], arr[f"{t}__mu"], arr[f"{t}__sd"] = o[t]["raw"], o[t]["mu"], o[t]["sd"]
            save_atomic(path, **arr)
            print(f"r{r}f{f}: {time.time() - t0:.0f}s, check {worst:.1e}", flush=True)
            del model
    U = {(r, f): np.load(TEST_UNITS / f"B__r{r}f{f}__test.npz", allow_pickle=False) for r in REPS for f in FOLDS}
    worst = max(float(u["check_max_abs_diff"]) for u in U.values())
    g = groups_of(bt)
    M = pd.DataFrame({"test_index": idx, "g_s2": g})
    for t in EL:
        M[f"{t}_pred_mean_of_15"] = np.mean([u[f"{t}__raw"] for u in U.values()], 0)
        M[f"{t}_sigma_mean_of_15"] = np.mean([u[f"{t}__sd"] for u in U.values()], 0)
    M.to_csv(an / "test_predictions_mean_of_15.csv", index=False)
    sizes = {k: int((g == k).sum()) for k in GROUPS}
    (an / "report.md").write_text(
        f"# Test plots: inference with B's 15 saved outer models\n\n{NOTE}\n\nModels: {rel(A3 / 'models')}/B__r{{0-2}}f{{0-4}}"
        f"__full.joblib; no refit. Units: {rel(TEST_UNITS)} (one per model). Group sizes: {sizes}. Largest re-prediction "
        f"difference on saved held-out plots: {worst:.1e}. The 15-model mean is saved for reference; the shift stage "
        "compares single-model values.\n", encoding="utf-8")
    return {"sources": [rel(A3 / "models")], "group_sizes": sizes, "check_max_abs_diff": worst,
            "summary": f"testpred: 15 saved B models on 1,888 test plots (no refit); {sizes}; re-prediction check {worst:.1e}"}


# ============================================================================ shift
def collect_train(ctx_levels):
    """{(set, level, element, 'pred'|'sigma'): (values, plot ids, unit key)}, single-model held-out values."""
    out = {}

    def add(key, v, idx, rf):
        out.setdefault(key, []).append((np.asarray(v), np.asarray(idx), rf))
    for r in REPS:
        for f in FOLDS:
            u = np.load(A3 / "units" / f"B__r{r}f{f}__full.npz", allow_pickle=False)
            lo = np.load(A3 / "lob_units" / f"B__r{r}f{f}__full.npz", allow_pickle=False)
            te = u["te"]
            if not np.array_equal(te, lo["te"]):
                stop(f"r{r}f{f}: units and lob_units differ in their test rows")
            for t in EL:
                conds = [("train_obs", "-", u, "")]
                conds += [("marmit", m, u, f"@moisture@{m}") for m in A.M_ALL]
                conds += [("km", k, u, f"@km@{k}") for k in A.K_ALL]
                conds += [("lobell", l, lo, f"@lob@{l}") for l in ctx_levels]
                for st, lvl, src, sfx in conds:
                    add((st, lvl, t, "pred"), src[f"{t}__raw_te{sfx}"], te, (r, f))
                    add((st, lvl, t, "sigma"), src[f"{t}__sd_te{sfx}"], te, (r, f))
    return out


def q_row(v):
    return {f"q{q}": x for q, x in zip(QS, np.percentile(v, QS))}


def stage_shift(an):
    b, bt = train_bundle(), test_bundle()
    g, gt = groups_of(b), groups_of(bt)
    Lb = AB.lob_setup(b)
    CI, o, pair = AB.lob_index(b, Lb)
    levels = list(Lb["factors"])
    tr_vals = collect_train(levels)
    TU = {(r, f): np.load(TEST_UNITS / f"B__r{r}f{f}__test.npz", allow_pickle=False) for r in REPS for f in FOLDS}
    if len(TU) != 15:
        stop("test units incomplete; run stage testpred")
    Is_te = A.idx_from(bt.patch["prisma"], bt.masked["s2"], pair)["I_S2"]
    rows, ks = [], []
    fig_data = {}

    def row(quantity, element, grp, st, level, v, lo=None, hi=None):
        n_all = len(v)
        vf = v[np.isfinite(v)]
        r = dict(quantity=quantity, element=element, g_s2=grp, set=st, level=level, n_values=n_all,
                 n_nonfinite=n_all - len(vf), **q_row(vf))
        r["frac_outside_real_1_99"] = float(((vf < lo) | (vf > hi)).mean()) if lo is not None else np.nan
        r["frac_below_real_q1"] = float((vf < lo).mean()) if lo is not None else np.nan
        r["frac_above_real_q99"] = float((vf > hi).mean()) if lo is not None else np.nan
        rows.append(r)

    # ---- I_S2 (one value per plot and copy)
    fam_levels = {"marmit": [("moisture", m) for m in A.M_ALL], "km": [("km", k) for k in A.K_ALL],
                  "lobell": [("lob", l) for l in levels]}
    for grp in GROUPS:
        m, mt = g == grp, gt == grp
        tr, te = CI[("obs", "-")]["I_S2"][m], Is_te[mt]
        real = np.concatenate([tr[np.isfinite(tr)], te[np.isfinite(te)]])
        lo, hi = np.percentile(real, [1, 99])
        row("I_S2", "-", grp, "train_obs", "-", tr)
        row("I_S2", "-", grp, "test_obs", "-", te)
        D = stats.ks_2samp(tr[np.isfinite(tr)], te[np.isfinite(te)])
        ks.append(dict(quantity="I_S2", element="-", g_s2=grp, n_train=int(np.isfinite(tr).sum()),
                       n_test=int(np.isfinite(te).sum()), D_median=D.statistic, D_min=D.statistic, D_max=D.statistic,
                       p_median=D.pvalue, n_comparisons=1))
        fig_data[("I_S2", "-", grp)] = {"Training, as observed": tr, "Test, as observed": te}
        for st, keys in fam_levels.items():
            pool = []
            for fam, l in keys:
                v = CI[(fam, l)]["I_S2"][m]
                row("I_S2", "-", grp, st, l, v, lo, hi)
                pool.append(v)
            pool = np.concatenate(pool)
            row("I_S2", "-", grp, st, "all", pool, lo, hi)
            fig_data[("I_S2", "-", grp)][st] = pool

    # ---- model outputs (single-model values)
    for t in EL:
        for what, name in (("sigma", "sigma_hat"), ("pred", "predicted_mgkg")):
            tkey = {"sigma": "sd", "pred": "raw"}[what]
            for grp in GROUPS:
                mt = gt == grp
                tr_parts = tr_vals[("train_obs", "-", t, what)]
                tr = np.concatenate([v[g[ix] == grp] for v, ix, _ in tr_parts])
                te = np.concatenate([u[f"{t}__{tkey}"][mt] for u in TU.values()])
                lo, hi = np.percentile(np.concatenate([np.tile(tr, 5), te]), [1, 99])   # equal weight per plot
                row(name, t, grp, "train_obs", "-", tr)
                row(name, t, grp, "test_obs", "-", te)
                Ds, ps = [], []
                for v, ix, rf in tr_parts:
                    res = stats.ks_2samp(v[g[ix] == grp], TU[rf][f"{t}__{tkey}"][mt])
                    Ds.append(res.statistic)
                    ps.append(res.pvalue)
                ks.append(dict(quantity=name, element=t, g_s2=grp, n_train=int(np.median([(g[ix] == grp).sum() for _, ix, _ in tr_parts])),
                               n_test=int(mt.sum()), D_median=float(np.median(Ds)), D_min=float(min(Ds)), D_max=float(max(Ds)),
                               p_median=float(np.median(ps)), n_comparisons=len(Ds)))
                if what == "sigma":
                    fig_data[(name, t, grp)] = {"Training, as observed": tr, "Test, as observed": te}
                for st, lvls in (("marmit", A.M_ALL), ("km", A.K_ALL), ("lobell", levels)):
                    pool = []
                    for l in lvls:
                        v = np.concatenate([x[g[ix] == grp] for x, ix, _ in tr_vals[(st, l, t, what)]])
                        row(name, t, grp, st, l, v, lo, hi)
                        pool.append(v)
                    pool = np.concatenate(pool)
                    row(name, t, grp, st, "all", pool, lo, hi)
                    if what == "sigma":
                        fig_data[(name, t, grp)][st] = pool
    Q, K = pd.DataFrame(rows), pd.DataFrame(ks)
    Q.to_csv(an / "shift_quantiles.csv", index=False)
    K.to_csv(an / "shift_ks.csv", index=False)
    summ = Q[Q.level.eq("all")][["quantity", "element", "g_s2", "set", "n_values", "frac_outside_real_1_99",
                                 "frac_below_real_q1", "frac_above_real_q99"]]
    summ.to_csv(an / "shift_outside_real_range.csv", index=False)

    # ---- caveat values read from the saved V3 table
    v3 = pd.read_csv(V3).set_index("Index").loc["I_S2"]
    within = [float(v3[f"ρ soil {s}"]) for s in (1, 2, 3, 4)]
    pooled = float(v3["ρ pooled (need |ρ| ≥ 0.5, sign o)"])
    caveat = (f"I_S2 mixes soil type with moisture across plots: in the Lobell spectra its Spearman correlation with "
              f"moisture is {pooled:+.2f} pooled over soils but {min(within):.2f} to {max(within):.2f} within each soil "
              f"({rel(V3)}). This comparison therefore shows whether simulated copies lie inside real spectral variation; "
              "it does not show that real plots are wet.")

    # ---- figure: ECDFs, I_S2 and sigma-hat by S2 group
    plt = mpl()
    cols = [("I_S2", "-", "I_S2"), ("sigma_hat", "Cu", "σ̂ Cu (log scale units)"), ("sigma_hat", "Zn", "σ̂ Zn (log scale units)")]
    style = {"Training, as observed": ("#1a1a19", "-", 1.5), "Test, as observed": (SERIES[0], "--", 1.5),
             "marmit": (SERIES[1], "-", 0.9), "km": (SERIES[2], "-.", 0.9), "lobell": (SERIES[4], ":", 1.2)}
    label = {"marmit": "MARMIT copies", "km": "K-M copies", "lobell": "Lobell transfer copies"}
    fig, axes = plt.subplots(2, 3, figsize=(7.16, 4.2), sharey=True)
    for i, grp in enumerate(GROUPS):
        for j, (qn, t, xl) in enumerate(cols):
            ax = axes[i, j]
            d = fig_data[(qn, t, grp)]
            real = np.concatenate([d["Training, as observed"], d["Test, as observed"]])
            real = real[np.isfinite(real)]
            for k, v in d.items():
                v = np.sort(v[np.isfinite(v)])
                c, ls, lw = style[k]
                ax.plot(v, np.arange(1, len(v) + 1) / len(v), color=c, ls=ls, lw=lw, label=label.get(k, k))
            allv = np.concatenate([x[np.isfinite(x)] for x in d.values()])
            ax.set_xlim(*np.percentile(allv, [0.2, 99.8]))
            ax.text(0.98, 0.04, f"({'abcdef'[3 * i + j]}) {G_NAME[grp]}", transform=ax.transAxes, ha="right", va="bottom", fontsize=7)
            if i == 1:
                ax.set_xlabel(xl)
            if j == 0:
                ax.set_ylabel("Cumulative share")
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.03), handlelength=2.2, columnspacing=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    files = save_fig(fig, an, "fig_supp_shift_is2_sigma")
    plt.close(fig)
    sizes = {"train": {k: int((g == k).sum()) for k in GROUPS}, "test": {k: int((gt == k).sum()) for k in GROUPS}}
    L = ["# Test-split covariate-shift check (descriptive, label-free)", "", NOTE, "", "**Caveat.** " + caveat, "",
         f"Group sizes: {sizes}. Model outputs are single-model values on unseen plots (see the script's docstring).", "",
         "## Two-sample KS, training vs test, as observed", "", md(K), "",
         "## Share of each wet-copy set outside the 1-99% range of real plots (train + test)", "", md(summ), "",
         "Quantiles per level: shift_quantiles.csv.", ""]
    (an / "report.md").write_text("\n".join(L), encoding="utf-8")
    return {"sources": [rel(TEST_UNITS), rel(A3 / "units"), rel(A3 / "lob_units"), rel(V3)], "group_sizes": sizes, "figure": files,
            "caveat": caveat, "summary": f"shift: test groups {sizes['test']}; KS and wet-copy ranges by S2 group (descriptive)"}


# ============================================================================ metrics
def scores(y, p, mu):
    e2 = (p - y) ** 2
    rmse = float(np.sqrt(e2.mean()))
    q75, q25 = np.percentile(y, [75, 25])
    return dict(nMSE=float(e2.sum() / ((y - mu) ** 2).sum()), R2=float(1 - e2.sum() / ((y - y.mean()) ** 2).sum()),
                RMSE_mgkg=rmse, RPIQ=float((q75 - q25) / rmse))


def row_predictions():
    """[(row name, DataFrame with repeat, fold, sample_index, Cu, Zn, recorded fold-mean nMSE {el: value})]"""
    T = pd.read_csv(PHASE0)
    A_ = pd.read_csv(B_ACC)
    B = A_[A_.model == "B"]
    fr = []
    for r in REPS:
        for f in FOLDS:
            u = np.load(A3 / "units" / f"B__r{r}f{f}__full.npz", allow_pickle=False)
            fr.append(pd.DataFrame(dict(repeat=r, fold=f, sample_index=u["te"], Cu=u["Cu__raw_te"], Zn=u["Zn__raw_te"])))
    out = [("Model B (used in all moisture analyses)", pd.concat(fr, ignore_index=True), {t: float(B[t].mean()) for t in EL},
            {(int(x["repeat"]), int(x["fold"]), t): float(x[t]) for _, x in B.iterrows() for t in EL})]
    cache = {}
    for i, x in T.iterrows():
        p = ROOT / "runs" / x.run / "results" / "predictions.csv"
        if p not in cache:
            cache[p] = pd.read_csv(p, usecols=["model", "inputs", "repeat", "fold", "sample_index", "Cu", "Zn"])
        d = cache[p]
        d = d[(d.model == x.model) & (d.inputs == "prisma+s2")]
        if len(d) != 3 * 1876:
            stop(f"{rel(p)}: {len(d)} rows for {x.model}, expected {3 * 1876}")
        name = "Best benchmark configuration (v0.2 in-fold run)" if i == 0 else x["name"]
        out.append((name, d[["repeat", "fold", "sample_index", "Cu", "Zn"]].copy(),
                    {"Cu": float(x["Cu nMSE mean"]), "Zn": float(x["Zn nMSE mean"])}, None))
    return out


def stage_metrics(an):
    b = train_bundle()
    g = groups_of(b)
    Y = {t: b.y[:, TARGETS.index(t)] for t in EL}
    mt1 = pd.read_csv(MT1)
    long, chk = [], []
    for name, d, rec, per_fold in row_predictions():
        d = d.sort_values(["repeat", "fold", "sample_index"])
        for t in EL:
            y, p, ix = Y[t][d.sample_index.values], d[t].values, d.sample_index.values
            mu = np.zeros(len(d))
            fold_nmse = []
            for (r, f), q in d.groupby(["repeat", "fold"]):
                te = q.sample_index.values
                others = d[(d.repeat == r) & (d.fold != f)].sample_index.values
                m = float(Y[t][others].mean())
                mu[(d.repeat.values == r) & (d.fold.values == f)] = m
                v = A.nmse(Y[t][te], q[t].values, m)
                fold_nmse.append(v)
                if per_fold is not None and abs(v - per_fold[(int(r), int(f), t)]) > TOL:
                    stop(f"{name} {t} r{r}f{f}: nMSE {v!r} vs saved {per_fold[(int(r), int(f), t)]!r} in {rel(B_ACC)}")
            mean_nmse = float(np.mean(fold_nmse))
            shown = mt1[mt1.Model == name]
            if len(shown) != 1:
                stop(f"row '{name}' not found once in {rel(MT1)}")
            mt1_v = float(shown[f"_{t.lower()}"].iloc[0])
            diff = max(abs(mean_nmse - rec[t]), abs(mean_nmse - mt1_v))
            chk.append(dict(row=name, element=t, nmse_recomputed=mean_nmse, nmse_mt1=mt1_v, abs_diff=diff))
            if diff > TOL:
                stop(f"{name} {t}: recomputed nMSE {mean_nmse!r}, M-T1 {mt1_v!r} ({rel(MT1)}), difference {diff:.3e} > {TOL}")
            for r in REPS:
                mr = d.repeat.values == r
                for sub in ("all",) + GROUPS:
                    ms = mr & ((g[ix] == sub) if sub != "all" else True)
                    long.append(dict(row=name, element=t, subset=sub, repeat=r, n=int(ms.sum()),
                                     **scores(y[ms], p[ms], mu[ms])))
    Lg = pd.DataFrame(long)
    Lg.to_csv(an / "metrics_per_repeat.csv", index=False)
    Chk = pd.DataFrame(chk)
    Chk.to_csv(an / "check_nmse_vs_mt1.csv", index=False)
    M = ["nMSE", "R2", "RMSE_mgkg", "RPIQ"]
    S = Lg.groupby(["row", "element", "subset"], sort=False).agg(
        n=("n", "first"), **{f"{m}_{s}": (m, s) for m in M for s in ("mean", "min", "max")}).reset_index()
    S.to_csv(an / "metrics_summary.csv", index=False)
    show = S.copy()
    for m in M:
        show[m] = [f"{a:.3f} ({b:.3f}–{c:.3f})" for a, b, c in zip(show[f"{m}_mean"], show[f"{m}_min"], show[f"{m}_max"])]
    show = show[["row", "element", "subset", "n"] + M]
    worst = float(Chk.abs_diff.max())
    (an / "report.md").write_text(
        "# Extra accuracy metrics for the M-T1 rows\n\n" + NOTE + "\n\nPredictions are saved in mg/kg (original scale), so "
        "no back-transform is applied. Per repeat, on the pooled out-of-fold predictions of its 5 folds; cells show the mean "
        "over the 3 repeats (min–max). nMSE here = sum of squared errors / sum of squared differences from each plot's "
        "training-fold mean. RPIQ = IQR(observed) / RMSE, IQR of the plots in the row's subset. "
        f"Check: the 15-fold mean nMSE recomputed from the predictions equals M-T1, largest difference {worst:.1e} "
        f"(limit {TOL}).\n\n" + A.md_table(show) + "\n", encoding="utf-8")
    return {"sources": [rel(PHASE0), rel(B_ACC), rel(MT1), rel(A3 / "units")], "nmse_check_max_abs_diff": worst,
            "summary": f"metrics: 16 M-T1 rows x Cu, Zn x (all, 2 S2 groups); nMSE check vs M-T1 max diff {worst:.1e}"}


# ============================================================================ conditional coverage
def stage_condcov(an):
    iv = pd.read_parquet(A7_RULE / "intervals.parquet", filters=[("family", "==", "obs"),
                                                                ("method", "in", ["cvplus", "ref", "A7a", "A7b"])],
                         columns=["repeat", "element", "heldout", "method", "sample_index", "g_s2", "cov", "w"])
    n_plots = 1876
    X = {}
    for r in REPS:
        for f in FOLDS:
            u = np.load(A3 / "units" / f"B__r{r}f{f}__full.npz", allow_pickle=False)
            for t in EL:
                for k, name in (("sd", "sigma_hat"), ("raw", "predicted")):
                    X.setdefault((r, t, name), np.full(n_plots, np.nan))[u["te"]] = u[f"{t}__{k}_te"]
    edges, frames = {}, []
    for t in EL:
        for name in ("sigma_hat", "predicted"):
            allv = np.concatenate([X[(r, t, name)] for r in REPS])
            if not np.isfinite(allv).all():
                stop(f"{t} {name}: non-finite or missing values")
            e = np.quantile(allv, [0.2, 0.4, 0.6, 0.8])
            edges[f"{t}_{name}"] = e.tolist()
            d = iv[iv.element == t]
            for r, q in d.groupby("repeat"):
                v = X[(int(r), t, name)][q.sample_index.values]
                frames.append(q.assign(by=name, quintile=(v[:, None] > e[None, :]).sum(1) + 1))
    D = pd.concat(frames, ignore_index=True)
    keys = ["by", "element", "g_s2", "method", "quintile"]
    g = D.groupby(keys + ["repeat", "heldout"], observed=True).agg(n=("cov", "size"), k=("cov", "sum"), med_w=("w", "median")).reset_index()
    k, n = g.k.to_numpy(float), g.n.to_numpy(float)
    g["coverage"] = k / n
    g["cp_lo"] = np.where(k == 0, 0.0, stats.beta.ppf(0.025, k, n - k + 1))
    g["cp_hi"] = np.where(k == n, 1.0, stats.beta.ppf(0.975, k + 1, n - k))
    g.to_csv(an / "condcov_per_repeat_fold.csv", index=False)
    S = g.groupby(keys, observed=True).agg(n_plots_mean=("n", "mean"), n_min=("n", "min"), n_max=("n", "max"), coverage=("coverage", "mean"),
                                           cp95_lo=("cp_lo", "mean"), cp95_hi=("cp_hi", "mean"), median_width_mgkg=("med_w", "mean")).reset_index()
    S.to_csv(an / "condcov_summary.csv", index=False)
    (an / "quintile_edges.json").write_text(json.dumps(edges, indent=1), encoding="utf-8")
    (an / "report.md").write_text(
        "# Conditional coverage, as-observed plots, 90% (descriptive)\n\n" + NOTE + "\n\nMethods: plain CV+, reference, A7a, A7b "
        f"from {rel(A7_RULE)} (same folds). Quintile edges per element over all as-observed plot values (3 repeats x 1,876), "
        "from the saved outer-model sigma-hat (log-scale SD over trees) and prediction (mg/kg). Bin = number of edges strictly "
        "below the value, plus 1. Coverage and Clopper-Pearson 95% bounds are computed per repeat and held-out-soil fold, then "
        "averaged; n = plots in the bin per repeat. Edges are global per element, so bin sizes differ between S2 groups.\n\n"
        + md(S) + "\n", encoding="utf-8")
    return {"sources": [rel(A7_RULE / "intervals.parquet"), rel(A3 / "units")],
            "summary": f"condcov: 4 methods x 2 elements x 2 S2 groups x 2 binning variables x 5 quintiles = {len(S)} bins"}


# ============================================================================ trade-off
def fold_mats(d, value):
    """Per held-out soil: (n_plots, rows per plot) array, rows ordered by repeat and level."""
    out = {}
    for s, q in d.groupby("heldout"):
        q = q.sort_values(["sample_index", "repeat", "level"])
        n = q.sample_index.nunique()
        out[int(s)] = q[value].to_numpy(float).reshape(n, -1)
    return out


def stage_tradeoff(an):
    cols = ["repeat", "element", "heldout", "method", "family", "level", "sample_index", "g_s2", "cov", "w", "iscore"]
    iv = pd.read_parquet(A7_RULE / "intervals.parquet", filters=[("family", "in", ["lob", "km"]),
                                                                ("method", "in", ["ref", "A7a", "A7b"])], columns=cols)
    if not np.isfinite(iv.w).all() or not np.isfinite(iv.iscore).all():
        stop("non-finite widths or interval scores in the saved intervals")
    report = pd.read_csv(A7_REPORT / "cell_summary.csv").set_index(["method", "element", "g_s2"])
    fold_cov = pd.read_csv(A7_RULE / "fold_coverage.csv")
    b = train_bundle()
    g = groups_of(b)
    rng = np.random.default_rng(BOOT_SEED)
    sizes = {k: int((g == k).sum()) for k in GROUPS}
    draws = {k: rng.integers(0, sizes[k], size=(BOOT_N, sizes[k])) for k in GROUPS}   # shared by all cells (paired)
    rows, fig_rows, checks = [], [], []
    SET = {"lob": "heldout", "km": "km"}
    PRE = {"lob": "ho", "km": "km"}
    for t in EL:
        for grp in GROUPS:
            for fam in ("lob", "km"):
                q = iv[(iv.element == t) & (iv.g_s2 == grp) & (iv.family == fam)]
                W, IS, COV = {}, {}, {}
                for m, dm in q.groupby("method"):
                    W[m], IS[m], COV[m] = fold_mats(dm, "w"), fold_mats(dm, "iscore"), fold_mats(dm, "cov")
                soils = sorted(W["ref"])
                n = W["ref"][soils[0]].shape[0]
                if n != sizes[grp]:
                    stop(f"{t} {grp} {fam}: {n} plots, expected {sizes[grp]}")
                pv_cov = {m: {s: COV[m][s].mean(1) for s in soils} for m in W}
                pv_is = {m: {s: IS[m][s].mean(1) for s in soils} for m in W}

                def point(m):
                    cov = float(np.mean([pv_cov[m][s].mean() for s in soils]))
                    wr = float(np.median([np.median(W[m][s]) / np.median(W["ref"][s]) for s in soils]))
                    ir = float(np.median([pv_is[m][s].mean() / pv_is["ref"][s].mean() for s in soils]))
                    return cov, wr, ir
                dr = draws[grp]
                med_b = {m: np.array([[np.median(W[m][s][row].ravel()) for s in soils] for row in dr]) for m in W}
                cov_b = {m: np.mean([pv_cov[m][s][dr].mean(1) for s in soils], 0) for m in W}
                is_b = {m: np.stack([pv_is[m][s][dr].mean(1) for s in soils], 1) for m in W}
                pct = lambda x: tuple(float(v) for v in np.percentile(x, BOOT_PCT))   # noqa: E731
                c_ref, _, _ = point("ref")
                c_lo, c_hi = pct(cov_b["ref"])
                fig_rows.append(dict(element=t, g_s2=grp, set=SET[fam], method="ref", coverage=c_ref, coverage_lo=c_lo, coverage_hi=c_hi,
                                     width_ratio=1.0, width_ratio_lo=1.0, width_ratio_hi=1.0))
                for m in ("A7a", "A7b"):
                    c, wr, ir = point(m)
                    wb = np.median(med_b[m] / med_b["ref"], 1)
                    ib = np.median(is_b[m] / is_b["ref"], 1)
                    db = cov_b[m] - cov_b["ref"]
                    (dlo, dhi), (wlo, whi), (ilo, ihi), (clo, chi) = pct(db), pct(wb), pct(ib), pct(cov_b[m])
                    rows.append(dict(element=t, g_s2=grp, set=SET[fam], method=m, n_plots=n, coverage=c, coverage_lo=clo, coverage_hi=chi,
                                     coverage_ref=c_ref, coverage_diff=c - c_ref, coverage_diff_lo=dlo, coverage_diff_hi=dhi,
                                     width_ratio=wr, width_ratio_lo=wlo, width_ratio_hi=whi,
                                     interval_score_ratio=ir, interval_score_ratio_lo=ilo, interval_score_ratio_hi=ihi))
                    fig_rows.append(dict(element=t, g_s2=grp, set=SET[fam], method=m, coverage=c, coverage_lo=clo, coverage_hi=chi,
                                         width_ratio=wr, width_ratio_lo=wlo, width_ratio_hi=whi))
                    rep = report.loc[(m, t, grp)]
                    fc = fold_cov[(fold_cov.method == m) & (fold_cov.element == t) & (fold_cov.g_s2 == grp) & (fold_cov.set == SET[fam])]
                    checks.append(dict(element=t, g_s2=grp, set=SET[fam], method=m,
                                       width_diff=abs(wr - rep[f"{PRE[fam]}_w_ref"]), is_diff=abs(ir - rep[f"{PRE[fam]}_is_ratio"]),
                                       coverage_diff=abs(c - float(fc.coverage.mean()))))
                print(f"{t} {grp} {fam} done", flush=True)
    E, F, Ck = pd.DataFrame(rows), pd.DataFrame(fig_rows), pd.DataFrame(checks)
    worst = float(Ck[["width_diff", "is_diff", "coverage_diff"]].max().max())
    Ck.to_csv(an / "check_vs_a7_report.csv", index=False)
    if worst > TOL:
        stop(f"point estimates differ from the saved A7 report by {worst:.3e} (> {TOL}); see {rel(an / 'check_vs_a7_report.csv')}")
    E.to_csv(an / "tradeoff_effect_sizes.csv", index=False)
    F.to_csv(an / "mf4_effect_data.csv", index=False)

    plt = mpl()
    style = {"ref": (SERIES[1], MARKERS[1], "Reference"), "A7a": (SERIES[4], MARKERS[4], "A7a"), "A7b": (SERIES[5], MARKERS[5], "A7b")}
    fig, axes = plt.subplots(2, 2, figsize=(7.16, 5.0), sharex=True, sharey=True)
    for i, st in enumerate(("heldout", "km")):
        for j, t in enumerate(EL):
            ax = axes[i, j]
            ax.axhline(0.90, color="#8a8984", lw=0.7, ls="--", zorder=1)
            ax.axvline(1.25, color="#8a8984", lw=0.7, ls=":", zorder=1)
            for m, (c, mk, _) in style.items():
                for grp in GROUPS:
                    r = F[(F.set == st) & (F.element == t) & (F.method == m) & (F.g_s2 == grp)].iloc[0]
                    ax.errorbar(r.width_ratio, r.coverage, xerr=[[r.width_ratio - r.width_ratio_lo], [r.width_ratio_hi - r.width_ratio]],
                                yerr=[[r.coverage - r.coverage_lo], [r.coverage_hi - r.coverage]], color=c, marker=mk, ms=5.5,
                                mfc=c if grp == "s2_full" else "white", mew=1.0, lw=0.8, capsize=1.5, zorder=3)
            ax.set_ylim(0.74, 1.01)
            ax.text(0.02, 0.03, f"({'abcd'[2 * i + j]}) {t}, {'held-out-soil copies' if st == 'heldout' else 'K-M copies'}",
                    transform=ax.transAxes, fontsize=7.5)
            if i == 1:
                ax.set_xlabel("Median width relative to the reference")
            if j == 0:
                ax.set_ylabel("Coverage of the 90% interval")
    h = [plt.Line2D([], [], color=c, marker=mk, ls="", ms=5.5, label=l) for c, mk, l in style.values()]
    h += [plt.Line2D([], [], color="#52514e", marker="o", ls="", ms=5.5, label="S2 full-mask (filled)"),
          plt.Line2D([], [], color="#52514e", marker="o", mfc="white", ls="", ms=5.5, label="S2 one-pixel (open)"),
          plt.Line2D([], [], color="#8a8984", ls="--", lw=0.7, label="0.90 (reference line)"),
          plt.Line2D([], [], color="#8a8984", ls=":", lw=0.7, label="1.25 × reference (reference line)")]
    fig.legend(handles=h, frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.06), columnspacing=1.0)
    fig.tight_layout()
    files = save_fig(fig, an, "fig_mf4_effect_sizes")
    plt.close(fig)
    show = E.copy()
    for a, lab in (("coverage_diff", "Coverage diff vs ref"), ("width_ratio", "Width ratio"), ("interval_score_ratio", "Interval-score ratio")):
        show[lab] = [f"{x:+.3f} [{l:+.3f}, {h_:+.3f}]" if a == "coverage_diff" else f"{x:.3f} [{l:.3f}, {h_:.3f}]"
                     for x, l, h_ in zip(E[a], E[a + "_lo"], E[a + "_hi"])]
    show = show[["element", "g_s2", "set", "method", "Coverage diff vs ref", "Width ratio", "Interval-score ratio"]]
    (an / "report.md").write_text(
        "# Trade-off effect sizes: A7a and A7b vs the reference\n\n" + NOTE + "\n\n95% plot-bootstrap intervals (2,000 resamples, "
        "default_rng(130000), plots drawn within S2 group, one draw shared by all methods, percentiles 2.5 and 97.5). Coverage: "
        "mean over the 4 folds. Width and interval-score ratios: median over the 4 folds of the per-fold ratio to the reference "
        f"on the same copies (the definitions of the A7 report). Point estimates equal the A7 report, largest difference {worst:.1e}. "
        "The 0.90 and 1.25 lines in the figure are reference lines only.\n\n" + A.md_table(show) + "\n", encoding="utf-8")
    return {"sources": [rel(A7_RULE / "intervals.parquet"), rel(A7_REPORT / "cell_summary.csv"), rel(A7_RULE / "fold_coverage.csv")],
            "figure": files, "check_vs_report_max_abs_diff": worst, "bootstrap": [BOOT_N, BOOT_SEED, BOOT_PCT],
            "summary": f"tradeoff: A7a, A7b vs ref, 4 cells x 2 sets, 95% plot-bootstrap CIs; point estimates vs A7 report max diff {worst:.1e}"}


STAGES = {"testpred": stage_testpred, "shift": stage_shift, "metrics": stage_metrics, "condcov": stage_condcov,
          "tradeoff": stage_tradeoff}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=list(STAGES), required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    t0 = time.time()
    an = Path(args.out) / time.strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)
    res = STAGES[args.stage](an)
    meta = {"stage": args.stage, "args": vars(args), **git_info(ROOT), "note": NOTE, "seconds": round(time.time() - t0, 1), **res}
    (an / "meta.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    (Path(args.out) / "run_summary.txt").write_text(res["summary"] + f" | {rel(an)}", encoding="utf-8")
    print(res["summary"], "|", rel(an), f"| {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
