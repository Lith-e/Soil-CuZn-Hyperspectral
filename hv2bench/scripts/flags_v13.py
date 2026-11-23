#!/usr/bin/env python
"""v0.13: post-hoc DESCRIPTIVE warning-flag analysis and list of under-covered bins (block of 23 Nov 2026).
No refit, no new prediction, no new registered method, no pass/fail statement. The rule was chosen after seeing v0.12;
only this one rule is evaluated and no threshold is tuned.

    python flags_v13.py --stage flags|bins --out results/v0.13/<stage> [--smoke]

flags  RULE (post hoc): flag a plot if I_S2 > P99 OR sigma-hat(element) > P99. P99 = 99th percentile of the REAL as-observed
       plots, train + test pooled, per S2 group (and per element for sigma-hat).
bins   Reads the saved conditional-coverage tables of run 20261121_140944_v12_condcov; nothing is recomputed.

Readings of details the brief leaves open (fixed here before the real run):
  P99 and real range  as stage shift of descriptive_v12.py: np.percentile (linear); I_S2 has one value per plot; sigma-hat uses
                      single-model values on unseen plots (train: 3 held-out values per plot, tiled 5x; test: 15 values), so
                      each plot has equal weight. Test plots are about half of this pool, so the test false-flag rate is NOT an
                      out-of-sample estimate. The saved v0.12 fractions outside the range are reproduced as a check (STOP if not).
  I_S2 of wet copies  not saved anywhere: re-derived by the same deterministic functions as v0.12 (analysis_v08_a3b.lob_index);
                      the check above shows they are the v0.12 values. sigma-hat is read from the saved outer-model units.
  flag rates          one rate per model (train wet copies: 3 repeats; test: 15 models), Clopper-Pearson 95% per model, then the
                      mean of rates and of bounds (the convention of analysis_v08_a3.pool). The copies of one plot are not
                      independent, so pooled intervals are too narrow where levels are pooled.
  coverage (2b)       A7 intervals (saved, 90%, same folds and calibration). Coverage, CP bounds and median width per repeat x
                      held-out-soil cell, then the mean over cells (convention of descriptive_v12.stage_condcov). n = copies in
                      a cell; n_min and n_max show its range. Cells are not merged.
  MARMIT in 2b        the saved A7 intervals hold Lobell, K-M and as-observed inputs only. Plain CV+, reference and A7a on the
                      MARMIT test copies are assembled here from saved predictions with the A7 functions (checked against the
                      saved K-M k1 intervals, limit 1e-12). A7b needs s_wet of each MARMIT test input, which was never predicted:
                      it is reported as not available. MARMIT copies are also in the A7a/A7b calibration set, so MARMIT is not
                      a held-out moisture model here.
  --smoke             permuted labels (default_rng(12345), as analysis_v10_a7), repeat 0: code check only, no real result.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
import analysis_v10_a7 as AV  # noqa: E402
import descriptive_v12 as D  # noqa: E402
from hv2bench import TARGETS  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from paper_v11 import MARKERS, SERIES, mpl, save_fig  # noqa: E402
from run_conformal import git_info  # noqa: E402

ROOT = A.ROOT
A3 = ROOT / "results/v0.8/a3"
A7_DIR = ROOT / "results/v0.10/a7"
A7_RULE = D.A7_RULE
TEST_UNITS = D.TEST_UNITS
SHIFT = ROOT / "results/v0.12/shift/20261121_141427/shift_quantiles.csv"
CONDCOV = ROOT / "results/v0.12/condcov/20261121_140946"
EL, REPS, FOLDS, GROUPS, G_NAME = D.EL, D.REPS, D.FOLDS, D.GROUPS, D.G_NAME
METHODS = ("cvplus", "ref", "A7a", "A7b")
M_NAME = {"cvplus": "plain CV+", "ref": "reference", "A7a": "A7a", "A7b": "A7b"}
COPY = {"moisture": "marmit", "km": "km", "lob": "lobell"}
T_NAME = {"marmit": "MARMIT", "km": "K-M", "lobell": "Lobell transfer"}
VOLS = (5, 9, 16, 23)
TOL = 1e-12
NOTE = ("POST HOC, DESCRIPTIVE. The flag rule was chosen after seeing v0.12; only this one rule was evaluated and no threshold "
        "was tuned. Estimates with intervals; no pass/fail claim.")


def stop(msg):
    raise SystemExit(f"STOP: {msg}")


def rel(p):
    return Path(p).resolve().relative_to(ROOT).as_posix()


def need(paths):
    missing = [rel(p) for p in paths if not Path(p).exists()]
    if missing:
        stop(f"{len(missing)} input files are missing, first: {missing[:5]}")


def cp(k, n):
    k, n = np.asarray(k, float), np.asarray(n, float)
    with np.errstate(invalid="ignore", divide="ignore"):
        lo = np.where(k == 0, 0.0, stats.beta.ppf(0.025, k, n - k + 1))
        hi = np.where(k == n, 1.0, stats.beta.ppf(0.975, k + 1, n - k))
    return np.where(n == 0, np.nan, lo), np.where(n == 0, np.nan, hi)


def rate(a):
    """a: bool (units, values). Mean over units of the rate and of its Clopper-Pearson 95% bounds."""
    k, n = a.sum(1), np.full(a.shape[0], a.shape[1])
    lo, hi = cp(k, n)
    return float((k / n).mean()), float(lo.mean()), float(hi.mean())


def parts(fi, fs):
    """fi: (values,), fs: (units, values) -> columns for the whole rule and for each part alone."""
    out = {}
    fi2 = np.broadcast_to(fi, fs.shape)
    for name, a in (("flag", fi2 | fs), ("is2_only_rule", fi2), ("sigma_only_rule", fs)):
        out[f"{name}_rate"], out[f"{name}_ci_lo"], out[f"{name}_ci_hi"] = rate(a)
    return out


# ============================================================================ inputs
def load_sd(levels, n):
    SD = {}
    for r, f in itertools.product(REPS, FOLDS):
        u = np.load(A3 / "units" / f"B__r{r}f{f}__full.npz", allow_pickle=False)
        lo = np.load(A3 / "lob_units" / f"B__r{r}f{f}__full.npz", allow_pickle=False)
        te = u["te"]
        if not np.array_equal(te, lo["te"]):
            stop(f"r{r}f{f}: units and lob_units differ in their test rows")
        for t in EL:
            conds = [("obs", "-", u, "")] + [("moisture", m, u, f"@moisture@{m}") for m in A.M_ALL] + \
                    [("km", k, u, f"@km@{k}") for k in A.K_ALL] + [("lob", l, lo, f"@lob@{l}") for l in levels]
            for fam, l, src, sfx in conds:
                SD.setdefault((fam, l, t), np.full((len(REPS), n), np.nan))[r, te] = src[f"{t}__sd_te{sfx}"]
    if any(not np.isfinite(v).all() for v in SD.values()):
        stop("non-finite or missing sigma-hat in the saved units")
    return SD


def thresholds(CI, Is_te, SD, g, gt, TU):
    P = []
    for grp in GROUPS:
        tr, te = CI[("obs", "-")]["I_S2"][g == grp], Is_te[gt == grp]
        if not (np.isfinite(tr).all() and np.isfinite(te).all()):
            stop(f"{grp}: non-finite I_S2 on real plots")
        q1, q99 = np.percentile(np.concatenate([tr, te]), [1, 99])
        P.append(dict(quantity="I_S2", element="-", g_s2=grp, n_train_plots=len(tr), n_test_plots=len(te), P1=q1, P99=q99))
        for t in EL:
            a = SD[("obs", "-", t)][:, g == grp].ravel()
            b = np.concatenate([u[f"{t}__sd"][gt == grp] for u in TU.values()])
            q1, q99 = np.percentile(np.concatenate([np.tile(a, 5), b]), [1, 99])
            P.append(dict(quantity="sigma_hat", element=t, g_s2=grp, n_train_plots=len(tr), n_test_plots=len(te), P1=q1, P99=q99))
    return pd.DataFrame(P)


def check_v12(P, CI, SD, g):
    """Every saved v0.12 fraction outside / above the real range must be reproduced."""
    Q = pd.read_csv(SHIFT, keep_default_na=False, na_values=[""])
    Q = Q[Q.set.isin(["marmit", "km", "lobell"]) & (Q.level != "all") & Q.quantity.isin(["I_S2", "sigma_hat"])]
    fam = {v: k for k, v in COPY.items()}
    worst = 0.0
    for x in Q.itertuples():
        p = P[(P.quantity == x.quantity) & (P.element == x.element) & (P.g_s2 == x.g_s2)].iloc[0]
        m = g == x.g_s2
        v = CI[(fam[x.set], x.level)]["I_S2"][m] if x.quantity == "I_S2" else SD[(fam[x.set], x.level, x.element)][:, m].ravel()
        worst = max(worst, abs(float(((v < p.P1) | (v > p.P99)).mean()) - x.frac_outside_real_1_99),
                    abs(float((v > p.P99).mean()) - x.frac_above_real_q99))
    if worst > TOL:
        stop(f"the saved v0.12 range fractions are not reproduced (largest difference {worst:.2e})")
    return len(Q), worst


# ============================================================================ MARMIT intervals (no new prediction)
def marmit_frames(ctx, r, f, chk):
    F = AV.fold_data(ctx, r, f)
    g_s2, levels = ctx["g_s2"], ctx["levels"]
    te, cal, k_of, copies = F["te"], F["cal"], F["k_of"], F["copies"]
    mp = C.merge_groups(g_s2[cal], AV.S2_ORDER)
    cg, tg = np.array([mp[x] for x in g_s2[cal]]), np.array([mp[x] for x in g_s2[te]])
    cat = lambda key, src: np.concatenate([u[key] for u in src])          # noqa: E731
    frames, worst = [], 0.0
    for t in EL:
        z = C.to_target(ctx["Y"][cal, TARGETS.index(t)], t)
        zt = C.to_target(ctx["Y"][te, TARGETS.index(t)], t)
        mu0, sd0 = cat(f"{t}__mu_cal", F["U"]), cat(f"{t}__sd_cal", F["U"])
        R0 = np.abs(z - mu0)
        muC = np.stack([cat(f"{t}__mu_c{c}", F["CU"]) for c in range(AV.N_MC)] + [cat(f"{t}__mu_cal@lob@{l}", F["P1"]) for l in levels])
        sdC = np.stack([cat(f"{t}__sd_c{c}", F["CU"]) for c in range(AV.N_MC)] + [cat(f"{t}__sd_cal@lob@{l}", F["P1"]) for l in levels])

        def intervals(mu_k, sd_k, s):
            W = AV.copy_set(copies, s)
            st = np.concatenate([[mu0], muC[W]]), np.concatenate([[sd0], sdC[W]])
            return {"cvplus": C.cvplus_interval(mu_k, k_of, R0, AV.ALPHA),
                    "ref": AV.ref_interval(z, mu0, sd0, k_of, cg, tg, mu_k, sd_k),
                    "A7a": AV.a7a_interval(z, *st, k_of, cg, tg, mu_k, sd_k)}

        for s in ctx["soils"]:
            if chk is not None:     # the same code on K-M k1 must return the saved A7 intervals
                mu_k = np.stack([u[f"{t}__mu_te@km@k1"] for u in F["U"]])
                sd_k = np.stack([u[f"{t}__sd_te@km@k1"] for u in F["U"]])
                for meth, (lo, hi) in intervals(mu_k, sd_k, s).items():
                    q = chk[(r, f, t, s, meth)]
                    if not np.array_equal(q["sample_index"], te):
                        stop(f"r{r}f{f} {t} s{s} {meth}: saved K-M rows are in another order")
                    worst = max(worst, float(np.abs(q["lo_z"] - lo).max()), float(np.abs(q["hi_z"] - hi).max()))
            for m in A.M_ALL:
                mu_k = np.stack([u[f"{t}__mu_te@moisture@{m}"] for u in F["U"]])
                sd_k = np.stack([u[f"{t}__sd_te@moisture@{m}"] for u in F["U"]])
                for meth, (lo, hi) in intervals(mu_k, sd_k, s).items():
                    frames.append(pd.DataFrame(dict(repeat=r, fold=f, element=t, heldout=s, method=meth, family="moisture", level=m,
                                                    sample_index=te, g_s2=g_s2[te], cov=(lo <= zt) & (zt <= hi),
                                                    w=C.from_target(hi, t) - C.from_target(lo, t))))
    return frames, worst


def interval_table(ctx):
    reps = ctx["reps"]
    cols = ["repeat", "fold", "element", "heldout", "method", "family", "level", "sample_index", "g_s2", "lo_z", "hi_z", "cov", "w"]
    iv = pd.read_parquet(A7_RULE / "intervals.parquet", columns=cols,
                         filters=[("family", "in", ["lob", "km"]), ("method", "in", list(METHODS)), ("repeat", "in", reps)])
    worst_cov = 0
    for t in EL:
        zy = C.to_target(ctx["Y"][:, TARGETS.index(t)], t)
        m = (iv.element == t).to_numpy()
        z = zy[iv.sample_index.to_numpy()[m]]
        cov = (iv.lo_z.to_numpy()[m] <= z) & (z <= iv.hi_z.to_numpy()[m])
        if not ctx["smoke"]:
            worst_cov += int((cov != iv["cov"].to_numpy()[m]).sum())
        iv.loc[m, "cov"] = cov
    if worst_cov:
        stop(f"{worst_cov} saved coverage values differ from lo_z <= z <= hi_z")
    chk = None
    if not ctx["smoke"]:
        q = iv[(iv.family == "km") & (iv.level == "k1") & iv.method.isin(["cvplus", "ref", "A7a"])]
        chk = {k: {c: x[c].to_numpy() for c in ("sample_index", "lo_z", "hi_z")}
               for k, x in q.groupby(["repeat", "fold", "element", "heldout", "method"], sort=False)}
    frames, worst = [], 0.0
    for r, f in itertools.product(reps, FOLDS):
        fr, w = marmit_frames(ctx, r, f, chk)
        frames += fr
        worst = max(worst, w)
        print(f"MARMIT intervals r{r}f{f} done", flush=True)
    if worst > TOL:
        stop(f"K-M k1 intervals differ from the saved A7 intervals by {worst:.2e}")
    out = pd.concat([iv.drop(columns=["lo_z", "hi_z"]), *frames], ignore_index=True)
    return out, worst


def summarise(df, split, labels, reps):
    keys = ["element", "g_s2", "copy_type", "method", split]
    g = (df.groupby(keys + ["repeat", "heldout"], observed=True, sort=False)
         .agg(n=("cov", "size"), k=("cov", "sum"), med_w=("w", "median"), plots=("sample_index", "nunique")).reset_index())
    g["cp_lo"], g["cp_hi"] = cp(g.k, g.n)
    g["coverage"] = g.k / g.n
    S = g.groupby(keys, observed=True).agg(cells=("n", "size"), n_mean=("n", "mean"), n_min=("n", "min"), n_max=("n", "max"),
                                           plots_mean=("plots", "mean"), coverage=("coverage", "mean"), ci_lo=("cp_lo", "mean"),
                                           ci_hi=("cp_hi", "mean"), median_width_mgkg=("med_w", "mean"))
    idx = pd.MultiIndex.from_product([EL, GROUPS, list(T_NAME), METHODS, [True, False]], names=keys)
    S = S.reindex(idx).reset_index()
    expected = len(reps) * 4
    S["cells"] = S.cells.fillna(0).astype(int)
    S.loc[S.cells < expected, "n_min"] = 0
    for c in ("n_mean", "n_max", "plots_mean", "n_min"):
        S[c] = S[c].fillna(0)
    S["status"] = np.where(S.cells == 0, "empty", np.where(S.cells < expected, "some cells empty", "ok"))
    na = (S.copy_type == "marmit") & (S.method == "A7b")
    S.loc[na, "status"] = "not available (no predictions for MARMIT test inputs)"
    S.insert(4, "split", S[split].map(labels))
    S["n_below_20"] = (~na) & (S.n_min < 20)
    return S.drop(columns=[split])


# ============================================================================ flags
def stage_flags(an, args):
    need([A7_RULE / "intervals.parquet", SHIFT] + [TEST_UNITS / f"B__r{r}f{f}__test.npz" for r, f in itertools.product(REPS, FOLDS)]
         + [A3 / d / f"B__r{r}f{f}__full.npz" for d in ("units", "lob_units") for r, f in itertools.product(REPS, FOLDS)]
         + [A3 / "units" / f"B__r{r}f{f}__inner{k}.npz" for r, f, k in itertools.product(REPS, FOLDS, range(A.INNER_K))]
         + [A3 / "calib_units" / f"B__r{r}f{f}__inner{k}__calcopies.npz" for r, f, k in itertools.product(REPS, FOLDS, range(A.INNER_K))]
         + [A7_DIR / "lob_cal_units" / f"B__r{r}f{f}__inner{k}__lobcal.npz" for r, f, k in itertools.product(REPS, FOLDS, range(A.INNER_K))]
         + [A7_DIR / "test_copy_units" / f"B__r{r}f{f}__inner{k}__compound.npz" for r, f, k in itertools.product(REPS, FOLDS, range(A.INNER_K))])
    ctx = AV.setup(argparse.Namespace(smoke=args.smoke, out=str(A7_DIR)))
    ctx["smoke"] = args.smoke
    CI, g, levels = ctx["CI"], ctx["g_s2"], ctx["levels"]
    n = len(g)
    bt = D.test_bundle()
    gt = D.groups_of(bt)
    Is_te = A.idx_from(bt.patch["prisma"], bt.masked["s2"], ctx["pair"])["I_S2"]
    TU = {(r, f): np.load(TEST_UNITS / f"B__r{r}f{f}__test.npz", allow_pickle=False) for r, f in itertools.product(REPS, FOLDS)}
    SD = load_sd(levels, n)
    P = thresholds(CI, Is_te, SD, g, gt, TU)
    P.to_csv(an / "p99_thresholds.csv", index=False)
    n_chk, worst_v12 = check_v12(P, CI, SD, g)

    def th(q, t, grp):
        return P[(P.quantity == q) & (P.element == t) & (P.g_s2 == grp)].iloc[0]
    pI, rng_lo, rng_hi = np.empty(n), np.empty(n), np.empty(n)
    pS = {t: np.empty(n) for t in EL}
    for grp in GROUPS:
        m = g == grp
        x = th("I_S2", "-", grp)
        pI[m], rng_lo[m], rng_hi[m] = x.P99, x.P1, x.P99
        for t in EL:
            pS[t][m] = th("sigma_hat", t, grp).P99
    conds = [("moisture", l) for l in A.M_ALL] + [("km", l) for l in A.K_ALL] + [("lob", l) for l in levels]
    FI = {c: CI[c]["I_S2"] > pI for c in conds}
    FS = {(fam, l, t): SD[(fam, l, t)] > pS[t] for (fam, l), t in itertools.product(conds, EL)}

    # ---- 2a: flag rates per moisture level
    rows = []

    def add(ctype, level, grp, t, keys):
        m = g == grp
        fi = np.concatenate([FI[k][m] for k in keys])
        fs = np.concatenate([FS[(k[0], k[1], t)][:, m] for k in keys], axis=1)
        v = np.concatenate([CI[k]["I_S2"][m] for k in keys])
        x = th("I_S2", "-", grp)
        inside = (v >= x.P1) & (v <= x.P99)
        med = float(np.median(v))
        pos = "inside" if x.P1 <= med <= x.P99 else ("above" if med > x.P99 else "below")
        rows.append(dict(copy_type=ctype, level=level, g_s2=grp, element=t, n_plots=int(m.sum()), n_copies=len(v),
                         **parts(fi, fs), median_I_S2=med, share_inside_real_1_99=float(inside.mean()), median_copy_vs_real_range=pos))
    for grp, t in itertools.product(GROUPS, EL):
        for l in A.M_ALL:
            add("marmit", l, grp, t, [("moisture", l)])
        for l in A.K_ALL:
            add("km", l, grp, t, [("km", l)])
        for l in levels:
            add("lobell", l, grp, t, [("lob", l)])
        for v in VOLS:
            add("lobell_pooled_soils", f"v{v}", grp, t, [("lob", f"s{s}v{v}") for s in ctx["soils"]])
    R = pd.DataFrame(rows)
    R.to_csv(an / "flag_rates_by_level.csv", index=False)

    # ---- false-flag rate on real as-observed plots
    ff = []
    for grp, t in itertools.product(GROUPS, EL):
        m, mt = g == grp, gt == grp
        ff.append(dict(set="train", g_s2=grp, element=t, n_plots=int(m.sum()), n_model_values=len(REPS),
                       **parts(CI[("obs", "-")]["I_S2"][m] > pI[m], SD[("obs", "-", t)][:, m] > pS[t][m])))
        p_i, p_s = th("I_S2", "-", grp).P99, th("sigma_hat", t, grp).P99
        ff.append(dict(set="test", g_s2=grp, element=t, n_plots=int(mt.sum()), n_model_values=len(TU),
                       **parts(Is_te[mt] > p_i, np.stack([u[f"{t}__sd"][mt] for u in TU.values()]) > p_s)))
    FF = pd.DataFrame(ff)
    FF.to_csv(an / "false_flag_real_plots.csv", index=False)

    # ---- 2b: coverage inside / outside and flagged / unflagged
    iv, worst_km = interval_table(ctx)
    iv["copy_type"] = iv.family.map(COPY)
    iv["inside"], iv["flagged"] = False, False
    smp, rep = iv.sample_index.to_numpy(), iv.repeat.to_numpy()
    ins, flg = np.zeros(len(iv), bool), np.zeros(len(iv), bool)
    for (fam, l, t), ix in iv.groupby(["family", "level", "element"], sort=False).indices.items():
        v = CI[(fam, l)]["I_S2"][smp[ix]]
        ins[ix] = (v >= rng_lo[smp[ix]]) & (v <= rng_hi[smp[ix]])
        flg[ix] = FI[(fam, l)][smp[ix]] | FS[(fam, l, t)][rep[ix], smp[ix]]
    iv["inside"], iv["flagged"] = ins, flg
    S_in = summarise(iv, "inside", {True: "inside real 1-99%", False: "outside real 1-99%"}, ctx["reps"])
    S_fl = summarise(iv, "flagged", {True: "flagged", False: "unflagged"}, ctx["reps"])
    S_in.to_csv(an / "coverage_inside_outside.csv", index=False)
    S_fl.to_csv(an / "coverage_flagged_unflagged.csv", index=False)
    small = pd.concat([S_in, S_fl], ignore_index=True)
    small = small[small.n_below_20]
    small.to_csv(an / "cells_n_below_20.csv", index=False)

    # ---- figure
    F = R[R.copy_type.isin(["marmit", "km", "lobell_pooled_soils"])].copy()
    F["x"] = F.groupby(["copy_type", "g_s2", "element"]).cumcount() + 1
    F.to_csv(an / "fig_flag_rate_data.csv", index=False)
    FF.to_csv(an / "fig_flag_rate_reference_lines.csv", index=False)
    plt = mpl()
    style = {"marmit": (SERIES[1], MARKERS[0], "MARMIT (m1-m7)"), "km": (SERIES[2], MARKERS[1], "K-M (k1-k4)"),
             "lobell_pooled_soils": (SERIES[4], MARKERS[2], "Lobell transfer (5, 9, 16, 23 vol%; 4 soils pooled)")}
    fig, axes = plt.subplots(2, 2, figsize=(7.16, 4.6), sharex=True, sharey=True)
    for i, t in enumerate(EL):
        for j, grp in enumerate(GROUPS):
            ax = axes[i, j]
            for ct, (c, mk, lab) in style.items():
                q = F[(F.copy_type == ct) & (F.g_s2 == grp) & (F.element == t)]
                ax.fill_between(q.x, q.flag_ci_lo, q.flag_ci_hi, color=c, alpha=0.18, lw=0)
                ax.plot(q.x, q.flag_rate, color=c, marker=mk, ms=4, lw=1.4, label=lab)
            te = FF[(FF.set == "test") & (FF.g_s2 == grp) & (FF.element == t)].flag_rate.iloc[0]
            ax.axhline(te, color="#1a1a19", ls="--", lw=1, label="Real test plots (as observed)")
            ax.set_ylim(-0.03, 1.03)
            ax.grid(axis="y", color="#d9d9d6", lw=0.5)
            ax.text(0.98, 0.05, f"({'abcd'[2 * i + j]}) {t}, {G_NAME[grp]}", transform=ax.transAxes, ha="right", va="bottom", fontsize=7)
            if i == 1:
                ax.set_xlabel("Moisture level within copy type (1 = driest)")
            if j == 0:
                ax.set_ylabel("Share of plots flagged")
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    files = save_fig(fig, an, "fig_supp_flag_rate_vs_moisture")
    plt.close(fig)

    # ---- text (numbers only, no verdict)
    a = R[R.copy_type.isin(["marmit", "km", "lobell"])]
    span = {ct: (a[a.copy_type == ct].flag_rate.min(), a[a.copy_type == ct].flag_rate.max()) for ct in T_NAME}
    pos = a.drop_duplicates(["copy_type", "level", "g_s2"])
    n_in = {ct: (int((pos[pos.copy_type == ct].median_copy_vs_real_range == "inside").sum()), int((pos.copy_type == ct).sum())) for ct in T_NAME}
    fr = {s: (FF[FF.set == s].flag_rate.min(), FF[FF.set == s].flag_rate.max()) for s in ("train", "test")}
    r_ok = S_in[(S_in.method == "ref") & S_in.coverage.notna()]
    cv = {s: (r_ok[r_ok.split == s].coverage.min(), r_ok[r_ok.split == s].coverage.max()) for s in r_ok.split.unique()}
    sentences = [
        f"On real as-observed plots the rule flagged {fr['train'][0]:.1%} to {fr['train'][1]:.1%} of training plots and "
        f"{fr['test'][0]:.1%} to {fr['test'][1]:.1%} of test plots per S2 group and element; test plots are about half of the pool "
        "that defines P99, so these rates describe the rule on its own reference data.",
        "Across moisture levels, S2 groups and elements the flag rate ranged from "
        + "; ".join(f"{span[c][0]:.1%} to {span[c][1]:.1%} on {T_NAME[c]} copies" for c in T_NAME) + ".",
        "The median copy lay inside the real 1-99% I_S2 range at "
        + ", ".join(f"{n_in[c][0]} of {n_in[c][1]} {T_NAME[c]} level-by-group cells" for c in T_NAME) + ".",
        "Reference-method coverage at 90% ranged from "
        + " and from ".join(f"{cv[s][0]:.3f} to {cv[s][1]:.3f} for copies {s}" for s in sorted(cv))
        + " across S2 group, element and copy type; these copies are simulated, and I_S2 also varies with soil type.",
    ]
    if args.smoke:
        sentences = ["PERMUTED LABELS: code check only; coverage values here are not results."]
    def show(d):
        keep = ["element", "g_s2", "copy_type", "method", "split", "n_mean", "n_min", "n_max", "coverage", "ci_lo", "ci_hi",
                "median_width_mgkg", "status"]
        return D.md(d[keep])
    L = ["# Warning-flag analysis (v0.13)" + (" - PERMUTED LABELS, NOT A RESULT" if args.smoke else ""), "", NOTE, "",
         "**Rule (post hoc):** flag a plot if I_S2 > P99 OR sigma-hat(element) > P99; P99 of real as-observed plots, train + test "
         "pooled, per S2 group and, for sigma-hat, per element.", "",
         "**Limits.** Test plots are about half of the P99 pool, so the test false-flag rate is not out of sample. Copies of one plot "
         "are not independent, so intervals over pooled copies are too narrow. MARMIT copies are part of the A7a/A7b calibration set; "
         "A7b on MARMIT test copies is not available (never predicted).", "",
         "## What the results show", "", " ".join(sentences), "", "## P99 values", "", D.md(P, 4), "",
         "## False-flag rate on real plots", "", D.md(FF), "",
         "## Coverage inside vs outside the real 1-99% I_S2 range", "", show(S_in), "",
         "## Coverage flagged vs unflagged", "", show(S_fl), "",
         f"## Cells with n < 20 ({len(small)}; not merged)", "", show(small) if len(small) else "None.", "",
         "Flag rates per level: flag_rates_by_level.csv. Figure data: fig_flag_rate_data.csv, fig_flag_rate_reference_lines.csv.", ""]
    (an / "report.md").write_text("\n".join(L), encoding="utf-8")
    return {"sources": [rel(TEST_UNITS), rel(A3 / "units"), rel(A3 / "lob_units"), rel(A7_RULE / "intervals.parquet"), rel(SHIFT)],
            "permuted_labels": bool(args.smoke), "p99": P.to_dict("records"), "figure": files, "sentences": sentences,
            "check_v12_rows": n_chk, "check_v12_max_diff": worst_v12, "check_km_k1_max_diff": worst_km,
            "n_cells_below_20": int(len(small)),
            "summary": f"flags{' (PERMUTED LABELS)' if args.smoke else ''}: v0.12 range check {n_chk} rows, max diff {worst_v12:.1e}; "
                       f"K-M interval check {worst_km:.1e}; {len(small)} cells with n < 20"}


# ============================================================================ bins
def stage_bins(an, args):
    need([CONDCOV / "condcov_summary.csv", CONDCOV / "condcov_per_repeat_fold.csv", CONDCOV / "quintile_edges.json"])
    S = pd.read_csv(CONDCOV / "condcov_summary.csv")
    Pf = pd.read_csv(CONDCOV / "condcov_per_repeat_fold.csv")
    E = json.loads((CONDCOV / "quintile_edges.json").read_text(encoding="utf-8"))

    def edges(x):
        e = E[f"{x.element}_{x.by}"]
        return pd.Series({"edge_low": -np.inf if x.quintile == 1 else e[x.quintile - 2], "edge_high": np.inf if x.quintile == 5 else e[x.quintile - 1]})
    S = pd.concat([S, S.apply(edges, axis=1)], axis=1)
    S = S.rename(columns={"by": "binning", "g_s2": "S2_group", "n_plots_mean": "n_mean", "cp95_lo": "ci_lo", "cp95_hi": "ci_hi"})
    S["binning"] = S.binning.map({"sigma_hat": "sigma-hat", "predicted": "predicted value"})
    cols = ["method", "element", "S2_group", "binning", "quintile", "edge_low", "edge_high", "n_mean", "n_min", "n_max", "coverage",
            "ci_lo", "ci_hi", "median_width_mgkg"]
    order = ["method", "element", "S2_group", "binning", "quintile"]
    TA = S[S.ci_hi < 0.90][cols].sort_values(order)
    TB = S[(S.coverage < 0.90) & (S.ci_hi >= 0.90)][cols].sort_values(order)
    MN = S.loc[S.groupby("method").coverage.idxmin(), cols].sort_values("method")
    N20 = S[S.n_mean < 20][cols].sort_values(order)
    N20min = S[(S.n_min < 20) & (S.n_mean >= 20)][cols].sort_values(order)
    grid = set(itertools.product(("predicted", "sigma_hat"), EL, GROUPS, METHODS, range(1, 6)))
    have = set(zip(pd.read_csv(CONDCOV / "condcov_summary.csv").by, S.element, S.S2_group, S.method, S.quintile))
    empty = sorted(grid - have)
    in_detail = Pf[(Pf.by == "predicted") & (Pf.element == "Zn") & (Pf.g_s2 == "s2_1px") & (Pf.quintile == 1)]
    b = D.train_bundle()
    g = D.groups_of(b)
    e1 = E["Zn_predicted"][0]
    vals = []
    for r, f in itertools.product(REPS, FOLDS):
        u = np.load(A3 / "units" / f"B__r{r}f{f}__full.npz", allow_pickle=False)
        vals.append(u["Zn__raw_te"][g[u["te"]] == "s2_1px"])
    vals = np.concatenate(vals)
    expected = {("predicted", "Zn", "s2_1px", m, 1) for m in METHODS}
    ok = set(empty) == expected and len(in_detail) == 0 and int((vals <= e1).sum()) == 0
    why = (f"The Zn lowest predicted-value quintile has upper edge {e1:.4f} mg/kg, set over all plots. The lowest out-of-fold Zn prediction "
           f"of any one-pixel plot is {vals.min():.4f} mg/kg ({len(vals)} plot-repeats), so {int((vals <= e1).sum())} one-pixel plots fall in it.")
    for name, d in (("table_A_ci_below_090", TA), ("table_B_point_below_ci_includes_090", TB), ("minimum_coverage_per_method", MN),
                    ("bins_n_mean_below_20", N20), ("bins_n_min_below_20_mean_at_least_20", N20min)):
        d.to_csv(an / f"{name}.csv", index=False)
    pd.DataFrame(empty, columns=["binning", "element", "S2_group", "method", "quintile"]).to_csv(an / "empty_bins.csv", index=False)
    L = ["# Under-covered conditional-coverage bins (v0.13)", "", "POST HOC, DESCRIPTIVE. Read from the saved tables of run "
         f"20261121_140944_v12_condcov ({rel(CONDCOV)}); nothing is recomputed. Coverage and CI are means over 3 repeats x 4 held-out-soil "
         "cells of the per-cell value and Clopper-Pearson 95% bounds. n_mean = plots per cell; n_min, n_max = its range. 'Test plots' are "
         "the held-out cross-validation plots.", "",
         f"## Table A: CI entirely below 0.90 ({len(TA)} of {len(S)} bins)", "", D.md(TA), "",
         f"## Table B: point coverage below 0.90, CI includes 0.90 ({len(TB)} bins)", "", D.md(TB), "",
         "## Minimum-coverage bin per method", "", D.md(MN), "",
         f"## Bins with mean n < 20 ({len(N20)})", "", D.md(N20), "",
         f"Another {len(N20min)} bins have mean n >= 20 but at least one cell with n < 20 (bins_n_min_below_20_mean_at_least_20.csv).", "",
         f"## Empty bin ({len(empty)} rows: one bin x 4 methods)", "", ("Confirmed empty. " if ok else "NOT confirmed as described in the brief. ") + why, ""]
    (an / "report.md").write_text("\n".join(L), encoding="utf-8")
    return {"sources": [rel(CONDCOV), rel(A3 / "units")], "n_bins": len(S), "n_table_A": len(TA), "n_table_B": len(TB), "n_mean_below_20": len(N20),
            "n_min_below_20_extra": len(N20min), "empty_confirmed": bool(ok), "empty_reason": why, "minimum": MN.to_dict("records"),
            "summary": f"bins: {len(TA)} in Table A, {len(TB)} in Table B, {len(N20)} with mean n < 20, empty confirmed {ok}"}


STAGES = {"flags": stage_flags, "bins": stage_bins}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=list(STAGES), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    an = Path(args.out) / time.strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)
    res = STAGES[args.stage](an, args)
    meta = {"stage": args.stage, "args": vars(args), **git_info(ROOT), "note": NOTE, "seconds": round(time.time() - t0, 1), **res}
    (an / "meta.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    (Path(args.out) / "run_summary.txt").write_text(res["summary"] + f" | {rel(an)}", encoding="utf-8")
    print(res["summary"], "|", rel(an), f"| {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
