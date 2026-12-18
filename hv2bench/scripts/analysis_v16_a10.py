#!/usr/bin/env python
"""v0.16: Amendment A10 analysis, R1-R7 (PREREGISTRATION.md, Amendment A10; tag prereg-v1-a10). No fit of a Cu or Zn
model and no new Cu/Zn prediction: B's saved units (results/v0.8/a3), the A7 pre-step units (results/v0.10/a7), the
Hick units (results/v0.15/a9) and the R2 units of run_v16_a10.py (results/v0.16/a10/kmswir_units) are read.
The R4 detectors (Ledoit-Wolf Mahalanobis; secondary: a histogram gradient boosting classifier) use spectra only.

    python analysis_v16_a10.py --out <empty folder> [--parts r1,r2,r3,r4,r5,r6,r7] [--smoke]

--smoke permutes the labels (default_rng(12345), as analysis_v08_a3 / analysis_v10_a7) and uses repeat 0 only: the
permuted-label code check (no real result). If the R2 units are missing in a smoke run, the saved full-spectrum K-M
predictions stand in for them (the R2 code path runs; the output says so). A real run needs all 75 R2 units.

Code reused (imported, unchanged): analysis_v10_a7 (setup, fold_frames, fold_data, plot_values, ref_interval,
a7a_interval, m1_interval, S2_ORDER), report_v10_a7.fold_extras, analysis_v15_a9 (load_hick, boot_median, cell_label),
flags_v13 (load_sd, thresholds, check_v12; the v0.13 flag rule), descriptive_v12 (test_bundle, groups_of), run_budget
(remaining, N_RANDOM, KS), analysis_v08_a3 (fold_units, obs_cal, cond_bundle, idx_from, cal_copies, pool),
analysis_v08_a3b (transfer_bundle, b_input_bands), hick_v15 (hick_setup), run_v16_a10 (swir_km_bundle).

Readings of details A10 leaves open (fixed here, before any A10 output):
  common        90% (alpha 0.1). "reference" = Mondrian sigma-hat-normalised CV+ by S2 group, beta = 0.1 x median
                as-observed calibration sigma-hat (analysis_v10_a7.ref_interval = analysis_v08_a3.REF). Widths and interval
                scores in mg/kg (conformal.winkler). Coverage of a set = mean over its rows; every plot has the same number
                of rows in a set, so this equals the mean of per-plot coverage (the A7 statistic). Plot bootstrap: plots
                drawn with replacement within the S2 group, 2,000 resamples, ONE generator default_rng(200000) whose draws
                (one matrix per S2 group, groups in analysis_v08_a3.S2_ORDER) are shared by every cell, as
                analysis_v10_a7.summarise; statistics are recomputed from per-plot sums; 95% = percentiles [2.5, 97.5]
                (numpy linear). Ratios (interval score of X / of Y) = sum over the rows of X / sum over the same rows of Y.
                A bound within 1e-12 of 1 (or 0.90) counts as equal (analysis_v15_a9.TIE).
  label-only    per outer fold (r, f) and S2 group (no merge): the floor(0.05 (n+1))-th and ceil(0.95 (n+1))-th smallest
                training label in mg/kg (conformal.k_lower / k_upper at alpha/2 = 0.05; outside 1..n -> infinite bound).
                Every copy of a test plot gets its plot's interval.
  R1            the A7 intervals are recomputed with analysis_v10_a7.fold_frames (real run: checked against the saved A7
                intervals.parquet, <= 1e-12) and the A7 cell summary with report_v10_a7.fold_extras (checked against the
                saved cell_summary.csv, <= 1e-12). Sets: obs, heldout (Lobell copies of the held-out soil), km (k1-k4); rows
                pooled over repeats, held-out-soil folds, levels and plots. "no better than label-only": upper 95% bound of
                the ratio >= 1. Label range per element x S2 group over all 1,876 plots: max - min and P99 - P1 (numpy).
  R2            reference intervals of the SWIR-only K-M copies (run_v16_a10 units) per cell and level; next to the saved
                full-spectrum K-M copies on the same plots.
  R3            calibration points = the copies at level v of the other laboratory soils, each a separate calibration
                point of its plot (k_of tiled); scores |z - mu_c| / (sd_c + beta), beta = 0.1 x median sd over all
                calibration copies; Mondrian by S2 group with the item-4 merge rule over the calibration copies. (a) test
                copies: Lobell soil s at level v (lob_units), calibration Lobell soils != s at v (lob_cal_units); (b) test
                copies: Hick soil h at level v (hick_units), calibration all 4 Lobell soils at v. Hick soil numbers are a
                separate namespace (key "h<n>v<v>"). Read-out pooled over plots, repeats and soils; plus a per-soil table.
  R4 (a)        strata = element x S2 group x copy condition (copy type, soil, level). inside = the copy's I_S2 within
                [P1, P99] of the real plots (flags_v13.thresholds, train + test as observed); flagged = the v0.13 rule
                (I_S2 > P99 or outer-model sigma-hat > P99). The rule needs outer-model sigma-hat of the copy, which exists
                for MARMIT, K-M and Lobell copies only (flags_v13.load_sd): flagged / unflagged is NOT AVAILABLE for Hick
                and SWIR-only K-M copies (no outer-model prediction; no new prediction is made here). Rows = repeats x
                plots; compared if >= 100 rows on both sides; primary = number of compared strata with lower coverage
                inside (unflagged for the flag split).
  R4 (b)        inputs = B's 180 PRISMA bands (patch mean, analysis_v08_a3b.b_input_bands) + 12 S2 bands (masked mean).
                "standardised": each input z-scored with the mean and SD (ddof 0) of the plots the detector is fitted on
                (a step of the detector; B itself scales only S2). Ledoit-Wolf covariance (sklearn) of the z-scores;
                distance = sqrt of the Mahalanobis form. One detector per outer fold and S2 group, fitted on the real
                training plots of the group. Threshold = np.percentile(95) of the training plots' distances, each from a
                detector fitted without that plot's inner fold (the 5 inner folds of B's units). detected = distance >
                threshold. Copies of the held-out plots: MARMIT m1-m7, K-M k1-k4, SWIR-only K-M k1-k4, Lobell (16) and
                Hick (107) copies. Share detected pooled over plots and repeats; false-alarm rate = share of held-out real
                plots detected; reference coverage of the undetected copies. Summary (full-mask, 5 vol%): per laboratory
                soil (4 Lobell + 28 Hick) the share detected, median over the 32; "detected" >= 0.80, "partly detected"
                0.20 to < 0.80, "not detected" < 0.20.
  R4 (c)        one generator default_rng(200001); per S2 group 2,000 scenes, each = one outer fold drawn uniformly from
                the reps x 5 folds and 50 of its held-out plots of the group drawn without replacement; the same scenes for
                every condition (paired). Real scenes: the as-observed plots; threshold = np.percentile(95) of the number
                of detected plots over the 2,000 real scenes; a copy scene is flagged if its number > the threshold.
  R4 (d)        exploratory. Per outer fold: HistGradientBoostingClassifier(random_state=0, defaults) on the 192 raw inputs;
                class 0 = real training plots (weight 3), class 1 = their 3 MARMIT copies of A3.3 (analysis_v08_a3.cal_copies,
                weight 1); detected = P(copy) > 0.5. Tested on the held-out real plots and their Lobell and Hick copies.
  R5            per repeat, each plot once (outer full model of its fold): err = (z - mu)^2 in log, ranking sigma-hat of the
                same input; run_budget.remaining; random = mean of 200 orders of default_rng(0 + 1000 r) (fresh for each
                condition and subset), oracle = err. Removed at 20% = 1 - share left at k = 0.2. Mean and SD over repeats.
                All plots and per S2 group.
  R6            A7a and M1 (I_S2) calibrated on the as-observed plots + the 3 MARMIT copies (A3.3) + the 16 Lobell copies
                (all four soils): analysis_v10_a7.a7a_interval / m1_interval with all 19 states. Test: the Hick copies
                (inner models, hick_units); I_S2 of a Hick copy from its transfer bundle. Per soil and level: coverage
                (analysis_v08_a3.pool), median width / reference median width (same rows), interval-score ratios to the
                reference and to the label-only interval. Cells (element x group x level): median over soils;
                analysis_v15_a9.boot_median with seed 200002 (fresh generator per cell, as A9) and cell_label.
  R7            per outer fold, on the training plots' patch-mean PRISMA spectra: m = median per band; flagged m < 0.05;
                band 1 kept; compared with hv2bench.data.PRISMA_DROP_AUDIT.
"""
from __future__ import annotations

import argparse
import itertools
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
import analysis_v08_a3b as AB  # noqa: E402
import analysis_v10_a7 as AV  # noqa: E402
import analysis_v15_a9 as A9  # noqa: E402
import descriptive_v12 as D  # noqa: E402
import flags_v13 as FL  # noqa: E402
import hick_v15 as H  # noqa: E402
import report_v10_a7 as RP  # noqa: E402
import run_budget as RB  # noqa: E402
import run_v16_a10 as R2  # noqa: E402
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench.data import PRISMA_DROP_AUDIT  # noqa: E402
from run_conformal import git_info, load_unit  # noqa: E402

ROOT = A.ROOT
A3 = ROOT / "results/v0.8/a3"
A7_DIR = ROOT / "results/v0.10/a7"
A7_RULE = A7_DIR / "analysis/rule/20261119_103025"
A7_REPORT = A7_DIR / "analysis/report/20261119_103419"
A9_DIR = ROOT / "results/v0.15/a9"
A9_RUN = A9_DIR / "20261207_154407"
BUDGET = A3 / "analysis/budget/20261113_094430/budget.csv"
R2_DIR = ROOT / "results/v0.16/a10"
EL = A.EL
ALPHA, NOM = 0.1, 0.90
GROUPS = ("s2_full", "s2_1px")
N_BOOT, SEED_PLOT, SEED_SCENE, SEED_SOIL, PCT = 2000, 200_000, 200_001, 200_002, (2.5, 97.5)
TIE = A9.TIE
BAND_THR, BAND_KEEP = 0.05, (1,)
DET_Q, MIN_STRATUM = 95, 100
DET_HI, DET_LO = 0.80, 0.20
N_SCENES, SCENE_N = 2000, 50
K_REMOVE = 0.2
PARTS = ("r1", "r2", "r3", "r4", "r5", "r6", "r7")


# ============================================================================ pure functions (unit-tested)
def label_only(y_tr, alpha=ALPHA):
    """(lo, hi): the floor(alpha/2 (n+1))-th and ceil((1 - alpha/2)(n+1))-th smallest of y_tr."""
    s = np.sort(np.asarray(y_tr, float))
    n = len(s)
    kl, kh = C.k_lower(n, alpha / 2), C.k_upper(n, alpha / 2)
    return (s[kl - 1] if kl >= 1 else -np.inf), (s[kh - 1] if kh <= n else np.inf)


def label_only_fold(y, g_s2, tr, te, alpha=ALPHA):
    """Label-only interval (mg/kg) of every test plot: from the training labels of its own S2 group."""
    lo, hi = np.empty(len(te)), np.empty(len(te))
    for g in np.unique(g_s2[te]):
        a, b = label_only(y[tr][g_s2[tr] == g], alpha)
        m = g_s2[te] == g
        lo[m], hi[m] = a, b
    return lo, hi


def label_only_table(y_mgkg, g_s2, folds, reps, alpha=ALPHA):
    """{t: dict(lo, hi, cov, w, isc) arrays (reps, n)}: the label-only interval of every (repeat, plot). It is indexed by
    repeat and plot only, so every copy of a plot gets the same interval."""
    n = len(g_s2)
    LO = {t: {k: np.full((len(reps), n), np.nan) for k in ("lo", "hi", "cov", "w", "isc")} for t in y_mgkg}
    for ri, r in enumerate(reps):
        for f in range(5):
            te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
            for t, y in y_mgkg.items():
                lo, hi = label_only_fold(y, g_s2, tr, te, alpha)
                d = LO[t]
                d["lo"][ri, te], d["hi"][ri, te] = lo, hi
                d["cov"][ri, te] = (lo <= y[te]) & (y[te] <= hi)
                d["w"][ri, te], d["isc"][ri, te] = hi - lo, C.winkler(lo, hi, y[te], alpha)
    return LO


def attach_label_only(iv, LO, reps):
    """Columns lo_isc, lo_w on interval rows (repeat, sample_index, element): the plot's label-only interval."""
    ri = {r: i for i, r in enumerate(reps)}
    rix, si = iv.repeat.map(ri).values, iv.sample_index.values
    isc, w = np.empty(len(iv)), np.empty(len(iv))
    for t in LO:
        m = (iv.element == t).values
        isc[m], w[m] = LO[t]["isc"][rix[m], si[m]], LO[t]["w"][rix[m], si[m]]
    return iv.assign(lo_isc=isc, lo_w=w)


def r3_cal_levels(test_level, lob_levels, part):
    """A10.3 calibration states of a test copy: Lobell copies at the same level; part 'a' (test = Lobell soil) also
    excludes the test soil; part 'b' (test = Hick soil) uses all four Lobell soils."""
    s, v = AB.lv(test_level)
    return [c for c in lob_levels if AB.lv(c)[1] == v and (part == "b" or AB.lv(c)[0] != s)]


def fold_detector(X0, cal, k_of, g_s2, g):
    """Detector of one outer fold and S2 group: fitted on the real training plots of the group (rows cal[g_s2[cal] == g]);
    threshold from the out-of-inner-fold distances. Returns (detector, threshold, rows used)."""
    m = g_s2[cal] == g
    rows = cal[m]
    thr, _ = oof_threshold(X0[rows], k_of[m])
    return Detector().fit(X0[rows]), thr, rows


def r3_interval(z, mu_states, sd_states, g_cal, k_of, mu_k, sd_k, g_te):
    """Reference scores on the given calibration states only (rows of mu_states, each a calibration point of its plot);
    beta = 0.1 x median sd over all states; Mondrian by S2 group with the item-4 merge rule."""
    ns = mu_states.shape[0]
    g4, k4, z4 = np.tile(g_cal, ns), np.tile(k_of, ns), np.tile(z, ns)
    mu4, sd4 = mu_states.ravel(), sd_states.ravel()
    beta = 0.1 * float(np.median(sd4))
    mp = C.merge_groups(g4, A.S2_ORDER)
    cg, tg = np.array([mp[x] for x in g4]), np.array([mp[x] for x in g_te])
    return C.mondrian_cvplus(mu_k, k4, np.abs(z4 - mu4) / (sd4 + beta), ALPHA, cg, tg, sd_k + beta)


def band_rule(P, thr=BAND_THR, keep=BAND_KEEP):
    """A3.0 (a): bands whose median patch-mean reflectance over the given plots is < thr, except the kept bands.
    Returns (removed, flagged) as sorted lists."""
    m = np.median(np.asarray(P, float), axis=0)
    flagged = [int(j) for j in np.where(m < thr)[0]]
    return [j for j in flagged if j not in keep], flagged


class Detector:
    """Mahalanobis distance with the Ledoit-Wolf covariance of z-scored inputs (mean and SD of the fitted rows)."""

    def fit(self, X):
        from sklearn.covariance import LedoitWolf
        X = np.asarray(X, float)
        self.m = X.mean(0)
        s = X.std(0)
        self.s = np.where(s > 0, s, 1.0)
        self.lw = LedoitWolf().fit((X - self.m) / self.s)
        self.n_fit = len(X)
        return self

    def dist(self, X):
        return np.sqrt(self.lw.mahalanobis((np.asarray(X, float) - self.m) / self.s))


def oof_threshold(X, k_of, q=DET_Q):
    """q-th percentile of the distances of the rows of X, each scored by a detector fitted without its inner fold."""
    d = np.empty(len(X))
    for k in np.unique(k_of):
        d[k_of == k] = Detector().fit(X[k_of != k]).dist(X[k_of == k])
    return float(np.percentile(d, q)), d


def det_label(share):
    return "detected" if share >= DET_HI - TIE else ("partly detected" if share >= DET_LO - TIE else "not detected")


def plot_draws(g_s2, seed=SEED_PLOT, n_boot=N_BOOT):
    """One draw matrix per S2 group (positions into that group's plots), groups in S2_ORDER (analysis_v10_a7.summarise)."""
    rng = np.random.default_rng(seed)
    grp = {g: np.where(g_s2 == g)[0] for g in A.S2_ORDER}
    return grp, {g: rng.integers(0, len(v), size=(n_boot, len(v))) for g, v in grp.items()}


def per_plot(sample_index, values, n):
    """Per-plot sums and counts of `values` (rows of one set)."""
    cnt = np.bincount(sample_index, minlength=n).astype(float)
    return np.bincount(sample_index, weights=np.asarray(values, float), minlength=n), cnt


def boot_mean(sum_, cnt, plots, draws):
    """Mean over the rows of the plots (point) and its percentile interval over plot resamples."""
    s, c = sum_[plots], cnt[plots]
    bs = s[draws].sum(1) / c[draws].sum(1)
    lo, hi = np.percentile(bs, PCT)
    return float(s.sum() / c.sum()), float(lo), float(hi)


def boot_ratio(num, den, plots, draws):
    a, b = num[plots], den[plots]
    bs = a[draws].sum(1) / b[draws].sum(1)
    lo, hi = np.percentile(bs, PCT)
    return float(a.sum() / b.sum()), float(lo), float(hi)


def budget_curves(err, u, r, ks=RB.KS, seed=0):
    """Share of the squared error left (run_budget.remaining) for the rankings sigma (u), random, oracle."""
    n = len(err)
    rng = np.random.default_rng(seed + 1000 * r)
    rand = np.mean([RB.remaining(rng.permutation(n).astype(float), err, ks) for _ in range(RB.N_RANDOM)], 0)
    return {"sigma": RB.remaining(u, err, ks), "random": rand, "oracle": RB.remaining(err, err, ks)}


# ============================================================================ context and inputs
def stop(msg):
    raise SystemExit(f"STOP: {msg}")


def setup(args):
    ctx = AV.setup(argparse.Namespace(smoke=args.smoke, out=str(A7_DIR)))
    b = ctx["b"]
    ctx["n"] = len(b.y)
    ctx["y_mgkg"] = {t: ctx["Y"][:, TARGETS.index(t)] for t in EL}
    ctx["keep180"] = AB.b_input_bands()
    ctx["units"] = A3 / "units"
    ctx["smoke"] = args.smoke
    ctx["F"] = {}
    for r in ctx["reps"]:
        for f in range(5):
            full, inner, te, cal, k_of = A.fold_units(ctx["units"], r, f, "B")
            assert np.array_equal(te, np.where(ctx["folds"][r] == f)[0])
            assert np.array_equal(np.sort(cal), np.where(ctx["folds"][r] != f)[0])
            mp = C.merge_groups(ctx["g_s2"][cal], A.S2_ORDER)
            ctx["F"][(r, f)] = dict(full=full, inner=inner, te=te, cal=cal, k_of=k_of,
                                    cg=np.array([mp[x] for x in ctx["g_s2"][cal]]),
                                    tg=np.array([mp[x] for x in ctx["g_s2"][te]]),
                                    LU=[load_unit(A3 / "lob_units" / f"B__r{r}f{f}__inner{k}.npz") for k in range(A.INNER_K)],
                                    P1=[load_unit(A7_DIR / "lob_cal_units" / f"B__r{r}f{f}__inner{k}__lobcal.npz")
                                        for k in range(A.INNER_K)])
    # Hick units and transfer factors (A9; signature checked by analysis_v15_a9.load_hick)
    HU, hlev, fits = A9.load_hick(argparse.Namespace(units_dir=str(A9_DIR)), ctx)
    Hk = H.hick_setup(b)
    if Hk["signature"] != fits["signature"]:
        stop("hick_setup signature differs from the A9 fits.json")
    assert set(hlev) <= set(Hk["factors"])
    ctx.update(HU=HU, hick_levels=hlev, Hk=Hk)
    # R2 units
    ctx["r2_standin"] = False
    R2U = {}
    for r, f, k in itertools.product(ctx["reps"], range(5), range(A.INNER_K)):
        p = R2.opath(args.r2_dir, (r, f, k))
        if p.exists():
            R2U[(r, f, k)] = load_unit(p)
    need = len(ctx["reps"]) * 5 * A.INNER_K
    if len(R2U) < need:
        if not args.smoke and "r2" in args.parts:
            stop(f"R2 units: {len(R2U)} of {need} present in {args.r2_dir}")
        ctx["r2_standin"] = True
    ctx["R2U"] = R2U
    return ctx


def conditions(ctx):
    """[(family, level, copy_type, soil, smc)]: every test condition read in A10."""
    out = [("obs", "-", "real", "-", 0)]
    out += [("moisture", m, "marmit", "-", np.nan) for m in A.M_ALL]
    out += [("km", k, "km", "-", np.nan) for k in A.K_ALL]
    out += [("kmswir", k, "kmswir", "-", np.nan) for k in A.K_ALL]
    out += [("lob", l, "lobell", f"L{AB.lv(l)[0]}", AB.lv(l)[1]) for l in ctx["levels"]]
    out += [("hick", l, "hick", f"H{AB.lv(l)[0]}", AB.lv(l)[1]) for l in ctx["hick_levels"]]
    return out


def te_pred(ctx, r, f, t, fam, lvl):
    """(mu_k, sd_k) of the 5 inner models of fold (r, f) on the test plots under condition (fam, lvl)."""
    F = ctx["F"][(r, f)]
    if fam in ("obs", "moisture", "km"):
        return A.te_k(F["inner"], t, fam, lvl)
    if fam == "lob":
        src, key = F["LU"], f"@lob@{lvl}"
    elif fam == "hick":
        src, key = [ctx["HU"][f"B__r{r}f{f}__inner{k}"] for k in range(A.INNER_K)], f"@lob@{lvl}"
    elif fam == "kmswir":
        if ctx["r2_standin"]:          # smoke only: the saved full-spectrum K-M predictions stand in
            return A.te_k(F["inner"], t, "km", lvl)
        src, key = [ctx["R2U"][(r, f, k)] for k in range(A.INNER_K)], f"@kmswir@{lvl}"
    else:
        raise ValueError(fam)
    return np.stack([u[f"{t}__mu_te{key}"] for u in src]), np.stack([u[f"{t}__sd_te{key}"] for u in src])


def cond_bundle(ctx, fam, lvl):
    b = ctx["b"]
    if fam == "obs":
        return b
    if fam in ("moisture", "km"):
        return A.cond_bundle(b, fam, lvl)
    if fam == "kmswir":
        return R2.swir_km_bundle(b, lvl)
    if fam == "lob":
        return AB.transfer_bundle(b, *ctx["Lb"]["factors"][lvl])
    if fam == "hick":
        return AB.transfer_bundle(b, *ctx["Hk"]["factors"][lvl])
    raise ValueError(fam)


def inputs192(ctx, nb):
    return np.hstack([nb.patch["prisma"][:, ctx["keep180"]], nb.masked["s2"]])


def reference_table(ctx, conds):
    """Reference intervals of every condition: {(fam, lvl): {t: dict(cov, w, isc) arrays (reps, n)}} + label-only."""
    n, reps = ctx["n"], ctx["reps"]
    REF = {}
    LO = label_only_table(ctx["y_mgkg"], ctx["g_s2"], ctx["folds"], reps)
    for (fam, lvl, *_rest) in conds:
        REF[(fam, lvl)] = {t: {k: np.full((len(reps), n), np.nan) for k in ("cov", "w", "isc")} for t in EL}
    for ri, r in enumerate(reps):
        for f in range(5):
            F = ctx["F"][(r, f)]
            te, cal, k_of = F["te"], F["cal"], F["k_of"]
            for t in EL:
                y = ctx["y_mgkg"][t]
                z_cal, mu_cal, sd_cal = A.obs_cal(F["inner"], ctx["Y"], cal, t)
                zt = C.to_target(y[te], t)
                for (fam, lvl, *_rest) in conds:
                    mu_k, sd_k = te_pred(ctx, r, f, t, fam, lvl)
                    lo_z, hi_z = AV.ref_interval(z_cal, mu_cal, sd_cal, k_of, F["cg"], F["tg"], mu_k, sd_k)
                    ly, hy = C.from_target(lo_z, t), C.from_target(hi_z, t)
                    d = REF[(fam, lvl)][t]
                    d["cov"][ri, te] = (lo_z <= zt) & (zt <= hi_z)
                    d["w"][ri, te], d["isc"][ri, te] = hy - ly, C.winkler(ly, hy, y[te], ALPHA)
                    if fam == "hick":
                        d.setdefault("lo_z", np.full((len(reps), n), np.nan))[ri, te] = lo_z
                        d.setdefault("hi_z", np.full((len(reps), n), np.nan))[ri, te] = hi_z
            print(f"reference r{r}f{f} done", flush=True)
    for v in list(REF.values()) + [LO]:
        for t in EL:
            assert all(np.isfinite(a).all() for k, a in v[t].items() if k in ("cov", "w", "isc")), "rows missing"
    return REF, LO


def flat(a, reps):
    """(reps, n) array -> rows (repeat-major) and their sample indices."""
    n = a.shape[1]
    return a.ravel(), np.tile(np.arange(n), len(reps))


# ============================================================================ R1
def a7_cell_summary(iv):
    """A7 cell summary of report_v10_a7 (coverage min/max over folds, median width ratio and interval-score ratio over
    folds) from intervals in the analysis_v10_a7.fold_frames layout."""
    n = int(iv.sample_index.max()) + 1
    X = RP.fold_extras(iv)
    rows = []
    for (t, meth, s, st, g), d in iv.assign(set=iv.family.map({"lob": "heldout", "km": "km", "obs": "obs"})).groupby(
            ["element", "method", "heldout", "set", "g_s2"], sort=False):
        pv, cnt = AV.plot_values(d, n)
        ref = iv[(iv.element == t) & (iv.method == "ref") & (iv.heldout == s) & (iv.family == d.family.iloc[0])
                 & (iv.g_s2 == g)]
        rows.append(dict(element=t, method=meth, heldout=s, set=st, g_s2=g, coverage=float(np.nanmean(pv[cnt > 0])),
                         width_ratio=float(d.w.median() / ref.w.median())))
    T = pd.DataFrame(rows).merge(X, on=["element", "method", "heldout", "set", "g_s2"], validate="one_to_one")
    out = []
    for (meth, t, g), d in T.groupby(["method", "element", "g_s2"], sort=False):
        r = dict(method=meth, element=t, g_s2=g)
        for st, pre in (("heldout", "ho"), ("km", "km"), ("obs", "obs")):
            q = d[d.set == st]
            r.update({f"{pre}_cov_min": q.coverage.min(), f"{pre}_cov_max": q.coverage.max(),
                      f"{pre}_w_ref": q.width_ratio.median(), f"{pre}_is_ratio": q.is_ratio.median(),
                      f"{pre}_iscore": q.iscore.median()})
        out.append(r)
    return pd.DataFrame(out)


def compare_cell_summary(S, path=A7_REPORT / "cell_summary.csv", methods=("ref", "A7a")):
    saved = pd.read_csv(path)
    cols = [f"{p}_{c}" for p in ("ho", "km", "obs") for c in ("cov_min", "cov_max", "w_ref", "is_ratio")]
    m = S[S.method.isin(methods)].merge(saved[saved.method.isin(methods)], on=["method", "element", "g_s2"],
                                        suffixes=("", "_saved"), validate="one_to_one")
    assert len(m) == 2 * len(EL) * len(methods)
    return float(max(np.abs(m[c] - m[f"{c}_saved"]).max() for c in cols)), len(m), cols


def r1_intervals(ctx):
    return pd.concat([AV.fold_frames(ctx, r, f) for r in ctx["reps"] for f in range(5)], ignore_index=True)


def check_a7_intervals(ctx, iv):
    sv = pd.read_parquet(A7_RULE / "intervals.parquet", columns=["repeat", "fold", "element", "heldout", "method", "family",
                                                                 "level", "sample_index", "lo_z", "hi_z"])
    key = ["repeat", "fold", "element", "heldout", "method", "family", "level", "sample_index"]
    mm = iv[key + ["lo_z", "hi_z"]].merge(sv, on=key, suffixes=("", "_saved"), validate="one_to_one")
    assert len(mm) == len(iv) == len(sv), (len(mm), len(iv), len(sv))
    lo, hi = mm.lo_z.values, mm.hi_z.values
    fin = np.isfinite(lo) & np.isfinite(hi)
    assert np.array_equal(fin, np.isfinite(mm.lo_z_saved.values) & np.isfinite(mm.hi_z_saved.values))
    return float(max(np.abs(lo[fin] - mm.lo_z_saved.values[fin]).max(), np.abs(hi[fin] - mm.hi_z_saved.values[fin]).max()))


def part_r1(ctx, an, checks, LO):
    iv = r1_intervals(ctx)
    if not ctx["smoke"]:
        d = check_a7_intervals(ctx, iv)
        checks.append(dict(check="R1: A7 intervals recomputed vs saved intervals.parquet, max |diff| (target space)", value=d))
        if d > 1e-12:
            stop(f"A7 intervals differ from the saved run by {d:.3e}")
        S = a7_cell_summary(iv)
        d2, nrow, _ = compare_cell_summary(S)
        checks.append(dict(check=f"R1: A7 cell summary (ref, A7a; {nrow} rows) vs saved cell_summary.csv, max |diff|", value=d2))
        if d2 > 1e-12:
            stop(f"A7 cell summary differs from the saved one by {d2:.3e}")
    n, reps = ctx["n"], ctx["reps"]
    iv["set"] = iv.family.map({"lob": "heldout", "km": "km", "obs": "obs"})
    iv = attach_label_only(iv, LO, reps)
    grp, draws = plot_draws(ctx["g_s2"])
    rows = []
    for (t, st, meth), d in iv.groupby(["element", "set", "method"], sort=False):
        y = ctx["y_mgkg"][t]
        for g in GROUPS:
            q = d[d.g_s2 == g]
            si = q.sample_index.values
            yg = y[ctx["g_s2"] == g]
            rng_all, rng_99 = float(yg.max() - yg.min()), float(np.diff(np.percentile(yg, [1, 99]))[0])
            num, cnt = per_plot(si, q.iscore.values, n)
            den, _ = per_plot(si, q.lo_isc.values, n)
            cov_s, _ = per_plot(si, q["cov"].values, n)
            assert (cnt[grp[g]] == cnt[grp[g]][0]).all() and cnt[grp[g]][0] > 0
            ratio, lo, hi = boot_ratio(num, den, grp[g], draws[g])
            cv, cl, ch = boot_mean(cov_s, cnt, grp[g], draws[g])
            mw = float(q.w.median())
            rows.append(dict(element=t, g_s2=g, set=st, method=meth, rows=len(q), coverage=cv, cov_lo=cl, cov_hi=ch,
                             median_width_mgkg=mw, mean_iscore_mgkg=float(q.iscore.mean()),
                             label_only_median_width_mgkg=float(q.lo_w.median()), label_only_mean_iscore_mgkg=float(q.lo_isc.mean()),
                             is_ratio_label_only=ratio, ratio_lo=lo, ratio_hi=hi,
                             no_better_than_label_only=bool(hi >= 1 - TIE),
                             width_share_label_range_minmax=mw / rng_all, width_share_label_range_p1_p99=mw / rng_99))
    T = pd.DataFrame(rows)
    # the label-only interval itself, per cell (as-observed rows; the same for every copy)
    lo_rows = []
    for t, g in itertools.product(EL, GROUPS):
        m = ctx["g_s2"] == g
        cov_s, cnt = per_plot(*flat(LO[t]["cov"], reps)[::-1], n)
        yg = ctx["y_mgkg"][t][m]
        cv, cl, ch = boot_mean(cov_s, cnt, grp[g], draws[g])
        w = LO[t]["w"][:, m].ravel()
        lo_rows.append(dict(element=t, g_s2=g, coverage=cv, cov_lo=cl, cov_hi=ch, median_width_mgkg=float(np.median(w)),
                            mean_iscore_mgkg=float(LO[t]["isc"][:, m].mean()),
                            width_share_label_range_minmax=float(np.median(w) / (yg.max() - yg.min())),
                            width_share_label_range_p1_p99=float(np.median(w) / np.diff(np.percentile(yg, [1, 99]))[0])))
    return {"r1_methods_vs_label_only": T, "r1_label_only_interval": pd.DataFrame(lo_rows)}


# ============================================================================ R2
def coverage_rows(ctx, arrs, plots_sel=None):
    """arrs: list of (reps, n) dicts with cov, w, isc -> (cov sums, counts, isc sums, all w)."""
    n = ctx["n"]
    cs, cn, isum, ws = np.zeros(n), np.zeros(n), np.zeros(n), []
    for d in arrs:
        v, si = flat(d["cov"], ctx["reps"])
        a, c = per_plot(si, v, n)
        cs += a
        cn += c
        isum += per_plot(si, d["isc"].ravel(), n)[0]
        ws.append(d["w"].ravel())
    return cs, cn, isum, np.concatenate(ws)


def part_r2(ctx, REF):
    grp, draws = plot_draws(ctx["g_s2"])
    rows = []
    for t, g, k in itertools.product(EL, GROUPS, A.K_ALL):
        m = ctx["g_s2"] == g
        rec = dict(element=t, g_s2=g, level=k)
        for fam, name in (("kmswir", "swir_only"), ("km", "full_spectrum")):
            d = REF[(fam, k)][t]
            cs, cn, _, _ = coverage_rows(ctx, [d])
            cv, cl, ch = boot_mean(cs, cn, grp[g], draws[g])
            rec.update({f"{name}_coverage": cv, f"{name}_cov_lo": cl, f"{name}_cov_hi": ch,
                        f"{name}_median_width_mgkg": float(np.median(d["w"][:, m]))})
        rows.append(rec)
    T = pd.DataFrame(rows)
    if ctx["r2_standin"]:
        T.insert(0, "note", "SMOKE STAND-IN: full-spectrum K-M predictions used for the SWIR-only rows")
    return {"r2_km_swir_only": T}


# ============================================================================ R3
def part_r3(ctx, REF, LO):
    n, reps = ctx["n"], ctx["reps"]
    g_s2 = ctx["g_s2"]
    lob_levels = ctx["levels"]
    R3 = {}         # (part, test level name, t) -> dict(cov, w, isc) (reps, n)
    for ri, r in enumerate(reps):
        for f in range(5):
            F = ctx["F"][(r, f)]
            te, cal, k_of = F["te"], F["cal"], F["k_of"]
            for t in EL:
                y = ctx["y_mgkg"][t]
                z = C.to_target(ctx["Y"][cal, TARGETS.index(t)], t)
                zt = C.to_target(y[te], t)
                muC = {l: np.concatenate([u[f"{t}__mu_cal@lob@{l}"] for u in F["P1"]]) for l in lob_levels}
                sdC = {l: np.concatenate([u[f"{t}__sd_cal@lob@{l}"] for u in F["P1"]]) for l in lob_levels}
                tests = [("a", l, r3_cal_levels(l, lob_levels, "a"), "lob") for l in lob_levels]
                tests += [("b", l, r3_cal_levels(l, lob_levels, "b"), "hick") for l in ctx["hick_levels"]]
                for part, l, W, fam in tests:
                    assert W and all(AB.lv(c)[1] == AB.lv(l)[1] for c in W)
                    if part == "a":
                        assert all(AB.lv(c)[0] != AB.lv(l)[0] for c in W)
                    mu_k, sd_k = te_pred(ctx, r, f, t, fam, l)
                    lo, hi = r3_interval(z, np.stack([muC[c] for c in W]), np.stack([sdC[c] for c in W]), g_s2[cal], k_of,
                                         mu_k, sd_k, g_s2[te])
                    ly, hy = C.from_target(lo, t), C.from_target(hi, t)
                    d = R3.setdefault((part, l, t), {k: np.full((len(reps), n), np.nan) for k in ("cov", "w", "isc")})
                    d["cov"][ri, te] = (lo <= zt) & (zt <= hi)
                    d["w"][ri, te], d["isc"][ri, te] = hy - ly, C.winkler(ly, hy, y[te], ALPHA)
        print(f"R3 repeat {r} done", flush=True)
    grp, draws = plot_draws(g_s2)
    rows, soil_rows = [], []
    for part, fam in (("a", "lob"), ("b", "hick")):
        lv_names = lob_levels if part == "a" else ctx["hick_levels"]
        for t, g, v in itertools.product(EL, GROUPS, AB.SMC_LEVELS):
            ls = [l for l in lv_names if AB.lv(l)[1] == v]
            if not ls:
                continue
            m = g_s2 == g
            cs, cn, isum, ws = coverage_rows(ctx, [R3[(part, l, t)] for l in ls])
            _, _, isr, wr = coverage_rows(ctx, [REF[(fam, l)][t] for l in ls])
            lo_sum = sum(per_plot(*flat(LO[t]["isc"], reps)[::-1], n)[0] for _ in ls)
            cv, cl, ch = boot_mean(cs, cn, grp[g], draws[g])
            rr, rl, rh = boot_ratio(isum, isr, grp[g], draws[g])
            lr, ll, lh = boot_ratio(isum, lo_sum, grp[g], draws[g])
            rcs, rcn, _, _ = coverage_rows(ctx, [REF[(fam, l)][t] for l in ls])
            rows.append(dict(part=part, element=t, g_s2=g, smc=v, n_soils=len(ls), coverage=cv, cov_lo=cl, cov_hi=ch,
                             reference_coverage=float(rcs[grp[g]].sum() / rcn[grp[g]].sum()),
                             median_width_mgkg=float(np.median(np.concatenate([R3[(part, l, t)]["w"][:, m].ravel() for l in ls]))),
                             reference_median_width_mgkg=float(np.median(np.concatenate([REF[(fam, l)][t]["w"][:, m].ravel() for l in ls]))),
                             is_ratio_reference=rr, is_ratio_reference_lo=rl, is_ratio_reference_hi=rh,
                             is_ratio_label_only=lr, is_ratio_label_only_lo=ll, is_ratio_label_only_hi=lh))
            for l in ls:
                q = R3[(part, l, t)]
                soil_rows.append(dict(part=part, element=t, g_s2=g, smc=v, soil=AB.lv(l)[0],
                                      coverage=float(np.nanmean(q["cov"][:, m])),
                                      reference_coverage=float(np.nanmean(REF[(fam, l)][t]["cov"][:, m])),
                                      median_width_mgkg=float(np.median(q["w"][:, m]))))
    return {"r3_known_level": pd.DataFrame(rows), "r3_known_level_per_soil": pd.DataFrame(soil_rows)}


# ============================================================================ R4
def part_r4(ctx, REF, conds):
    from sklearn.ensemble import HistGradientBoostingClassifier
    b, g_s2, n, reps = ctx["b"], ctx["g_s2"], ctx["n"], ctx["reps"]
    pair = ctx["pair"]
    # ---- detectors per outer fold and S2 group (real training plots only)
    X0 = inputs192(ctx, b)
    DET, det_info = {}, []
    for r, f in itertools.product(reps, range(5)):
        F = ctx["F"][(r, f)]
        for g in GROUPS:
            dt, thr, rows_tr = fold_detector(X0, F["cal"], F["k_of"], g_s2, g)
            assert not np.isin(rows_tr, F["te"]).any()
            DET[(r, f, g)] = (dt, thr)
            det_info.append(dict(repeat=r, fold=f, g_s2=g, n_fit=len(rows_tr), threshold=thr))
    # ---- per condition: I_S2, detection of the held-out plots, HGB detection (lab copies and real)
    HGB = {}
    for r, f in itertools.product(reps, range(5)):
        tr = np.where(ctx["folds"][r] != f)[0]
        w = A.cal_copies(b, tr, r, f)
        Xc = np.hstack([w["Hw"][:, ctx["keep180"]], w["Mw"]])
        Xr = X0[tr]
        X = np.vstack([Xr, Xc])
        yy = np.r_[np.zeros(len(Xr)), np.ones(len(Xc))]
        sw = np.r_[np.full(len(Xr), len(Xc) / len(Xr)), np.ones(len(Xc))]
        HGB[(r, f)] = HistGradientBoostingClassifier(random_state=0).fit(X, yy, sample_weight=sw)
    DETC, HGBC, IS2 = {}, {}, {}
    for (fam, lvl, *_rest) in conds:
        nb = cond_bundle(ctx, fam, lvl)
        X = inputs192(ctx, nb)
        IS2[(fam, lvl)] = A.idx_from(nb.patch["prisma"], nb.masked["s2"], pair)["I_S2"]
        det = np.zeros((len(reps), n), bool)
        hg = np.full((len(reps), n), np.nan)
        for ri, r in enumerate(reps):
            for f in range(5):
                te = ctx["F"][(r, f)]["te"]
                for g in GROUPS:
                    rows = te[g_s2[te] == g]
                    dt, thr = DET[(r, f, g)]
                    det[ri, rows] = dt.dist(X[rows]) > thr
                if fam in ("obs", "lob", "hick"):
                    hg[ri, te] = HGB[(r, f)].predict_proba(X[te])[:, 1] > 0.5
        DETC[(fam, lvl)] = det
        if fam in ("obs", "lob", "hick"):
            HGBC[(fam, lvl)] = hg
    # check: I_S2 of the saved conditions equals analysis_v08_a3b.lob_index (CI)
    worst_is2 = 0.0
    for c in IS2:
        if c in ctx["CI"]:
            a, s = IS2[c], ctx["CI"][c]["I_S2"]
            if not np.array_equal(np.isnan(a), np.isnan(s)):
                stop(f"I_S2 of {c}: NaN pattern differs from analysis_v08_a3b.lob_index")
            worst_is2 = max(worst_is2, float(np.nanmax(np.abs(a - s))))
    out = {"r4b_detector_thresholds": pd.DataFrame(det_info)}
    # ---- (b) read-out per copy condition and S2 group
    rows = []
    fa = {g: float(DETC[("obs", "-")][:, g_s2 == g].mean()) for g in GROUPS}
    for (fam, lvl, ctype, soil, smc) in conds:
        for g in GROUPS:
            m = g_s2 == g
            det = DETC[(fam, lvl)][:, m]
            rec = dict(copy_type=ctype, family=fam, level=lvl, soil=soil, smc=smc, g_s2=g, rows=int(det.size),
                       share_detected=float(det.mean()), false_alarm_real=fa[g])
            for t in EL:
                cov = REF[(fam, lvl)][t]["cov"][:, m]
                und = ~det
                rec[f"{t}_coverage_undetected"] = float(cov[und].mean()) if und.any() else np.nan
                rec[f"{t}_coverage_all"] = float(cov.mean())
            rec["n_undetected"] = int((~det).sum())
            rows.append(rec)
    Rb = pd.DataFrame(rows)
    out["r4b_detection"] = Rb
    lab = Rb[(Rb.g_s2 == "s2_full") & Rb.family.isin(["lob", "hick"]) & (Rb.smc == 5)]
    assert len(lab) == 32, len(lab)
    med = float(np.median(lab.share_detected))
    out["r4b_summary_fullmask_5vol"] = pd.DataFrame([dict(n_soils=len(lab), median_share_detected=med,
                                                          min_share=float(lab.share_detected.min()),
                                                          max_share=float(lab.share_detected.max()),
                                                          label=det_label(med))])
    # ---- (c) scenes
    rng = np.random.default_rng(SEED_SCENE)
    folds_list = [(r, f) for r in reps for f in range(5)]
    sc_rows = []
    for g in GROUPS:
        scenes = []
        for _ in range(N_SCENES):
            ri_f = int(rng.integers(0, len(folds_list)))
            r, f = folds_list[ri_f]
            te = ctx["F"][(r, f)]["te"]
            pool = te[g_s2[te] == g]
            scenes.append((reps.index(r), rng.choice(pool, size=SCENE_N, replace=False)))
        real = np.array([DETC[("obs", "-")][ri, p].sum() for ri, p in scenes])
        thr = float(np.percentile(real, 95))
        for (fam, lvl, ctype, soil, smc) in conds:
            cnt = np.array([DETC[(fam, lvl)][ri, p].sum() for ri, p in scenes])
            sc_rows.append(dict(copy_type=ctype, family=fam, level=lvl, soil=soil, smc=smc, g_s2=g, scene_threshold=thr,
                                share_scenes_flagged=float((cnt > thr).mean()), mean_detected_per_scene=float(cnt.mean())))
    out["r4c_scenes"] = pd.DataFrame(sc_rows)
    # ---- (d) exploratory classifier
    hrows = []
    for (fam, lvl, ctype, soil, smc) in conds:
        if (fam, lvl) not in HGBC:
            continue
        for g in GROUPS:
            hg = HGBC[(fam, lvl)][:, g_s2 == g]
            hrows.append(dict(copy_type=ctype, family=fam, level=lvl, soil=soil, smc=smc, g_s2=g,
                              share_detected=float(np.nanmean(hg)),
                              false_alarm_real=float(np.nanmean(HGBC[("obs", "-")][:, g_s2 == g]))))
    out["r4d_classifier_exploratory"] = pd.DataFrame(hrows)
    # ---- (a) inside / outside the real 1-99% I_S2 range and the v0.13 flag
    bt = D.test_bundle()
    gt = D.groups_of(bt)
    Is_te = A.idx_from(bt.patch["prisma"], bt.masked["s2"], pair)["I_S2"]
    TU = {(r, f): np.load(FL.TEST_UNITS / f"B__r{r}f{f}__test.npz", allow_pickle=False)
          for r, f in itertools.product(FL.REPS, FL.FOLDS)}
    SD = FL.load_sd(ctx["levels"], n)
    P = FL.thresholds(ctx["CI"], Is_te, SD, g_s2, gt, TU)
    n_chk, worst_v12 = FL.check_v12(P, ctx["CI"], SD, g_s2)
    th = lambda q, t, grp: P[(P.quantity == q) & (P.element == t) & (P.g_s2 == grp)].iloc[0]   # noqa: E731
    arows = []
    rsel = [FL.REPS.index(r) for r in reps]
    for (fam, lvl, ctype, soil, smc) in conds:
        if fam == "obs":
            continue
        v = IS2[(fam, lvl)]
        for t, g in itertools.product(EL, GROUPS):
            m = g_s2 == g
            x = th("I_S2", "-", g)
            inside = np.broadcast_to((v >= x.P1) & (v <= x.P99), (len(reps), n))[:, m]
            cov = REF[(fam, lvl)][t]["cov"][:, m].astype(bool)
            splits = {"inside_vs_outside": inside}
            if fam in ("moisture", "km", "lob"):
                fi = v > x.P99
                fs = SD[(fam, lvl, t)][rsel] > th("sigma_hat", t, g).P99
                splits["unflagged_vs_flagged"] = ~(fi[None, :] | fs)[:, m]
            for split, a in splits.items():
                n_in, n_out = int(a.sum()), int((~a).sum())
                c_in = float(cov[a].mean()) if n_in else np.nan
                c_out = float(cov[~a].mean()) if n_out else np.nan
                comp = n_in >= MIN_STRATUM and n_out >= MIN_STRATUM
                arows.append(dict(split=split, copy_type=ctype, family=fam, level=lvl, soil=soil, smc=smc, element=t, g_s2=g,
                                  rows_in=n_in, rows_out=n_out, coverage_in=c_in, coverage_out=c_out, compared=comp,
                                  lower_coverage_in=bool(comp and c_in < c_out)))
            if fam not in ("moisture", "km", "lob"):
                arows.append(dict(split="unflagged_vs_flagged", copy_type=ctype, family=fam, level=lvl, soil=soil, smc=smc,
                                  element=t, g_s2=g, rows_in=0, rows_out=0, coverage_in=np.nan, coverage_out=np.nan,
                                  compared=False, lower_coverage_in=False,
                                  note="not available: no outer-model sigma-hat on these copies"))
    Ra = pd.DataFrame(arows)
    out["r4a_strata"] = Ra
    out["r4a_summary"] = (Ra.groupby(["split", "copy_type"]).agg(strata=("compared", "size"), compared=("compared", "sum"),
                                                                  lower_coverage_in=("lower_coverage_in", "sum")).reset_index())
    return out, dict(worst_is2=worst_is2, v12_rows=n_chk, worst_v12=worst_v12), IS2


# ============================================================================ R5
def r5_err_sigma(ctx, r, t, fam, lvl):
    """Per plot (index order): squared log error and sigma-hat of the outer full model of the plot's fold."""
    n = ctx["n"]
    err, sig = np.full(n, np.nan), np.full(n, np.nan)
    z = C.to_target(ctx["y_mgkg"][t], t)
    for f in range(5):
        F = ctx["F"][(r, f)]
        te = F["te"]
        if fam == "lob":
            src, key = load_unit(A3 / "lob_units" / f"B__r{r}f{f}__full.npz"), f"@lob@{lvl}"
            assert np.array_equal(src["te"], te)
        else:
            src, key = F["full"], A.sfx(fam, lvl)
        err[te] = (z[te] - src[f"{t}__mu_te{key}"]) ** 2
        sig[te] = src[f"{t}__sd_te{key}"]
    assert np.isfinite(err).all() and np.isfinite(sig).all()
    return err, sig


def part_r5(ctx, conds):
    rows, chk = [], 0.0
    saved = None if ctx["smoke"] else pd.read_csv(BUDGET)
    k20 = int(np.where(np.isclose(RB.KS, K_REMOVE))[0][0])
    for (fam, lvl, ctype, soil, smc) in conds:
        if fam not in ("obs", "moisture", "km", "lob"):
            continue
        for t in EL:
            per = {}
            for r in ctx["reps"]:
                err, sig = r5_err_sigma(ctx, r, t, fam, lvl)
                for sub in ("all",) + GROUPS:
                    m = np.ones(ctx["n"], bool) if sub == "all" else ctx["g_s2"] == sub
                    cur = budget_curves(err[m], sig[m], r)
                    if fam == "obs" and sub == "all" and saved is not None:
                        for name, c in cur.items():
                            s = saved[(saved.element == t) & (saved.repeat.astype(str) == str(r)) & (saved.ranking == name)]
                            s = s.sort_values("k")
                            assert np.allclose(s.k.values, RB.KS)
                            chk = max(chk, float(np.abs(s.remaining.values - c).max()))
                    for name, c in cur.items():
                        per.setdefault((sub, name), []).append(1 - c[k20])
            for (sub, name), v in per.items():
                rows.append(dict(copy_type=ctype, family=fam, level=lvl, soil=soil, smc=smc, element=t, subset=sub,
                                 ranking=name, removed_at_20_mean=float(np.mean(v)),
                                 removed_at_20_sd=float(np.std(v, ddof=1)) if len(v) > 1 else np.nan, repeats=len(v)))
    return {"r5_budget_wet": pd.DataFrame(rows)}, chk


# ============================================================================ R6
def part_r6(ctx, REF, LO, IS2):
    n, reps, g_s2, o = ctx["n"], ctx["reps"], ctx["g_s2"], ctx["o"]
    M6 = {}
    for ri, r in enumerate(reps):
        for f in range(5):
            Dd = AV.fold_data(ctx, r, f)
            F = ctx["F"][(r, f)]
            te, cal, k_of = Dd["te"], Dd["cal"], Dd["k_of"]
            assert np.array_equal(cal, F["cal"]) and np.array_equal(te, F["te"])
            cg, tg = F["cg"], F["tg"]
            cat = lambda key, src: np.concatenate([u[key] for u in src])     # noqa: E731
            for t in EL:
                y = ctx["y_mgkg"][t]
                z = C.to_target(ctx["Y"][cal, TARGETS.index(t)], t)
                zt = C.to_target(y[te], t)
                mu0, sd0 = cat(f"{t}__mu_cal", Dd["U"]), cat(f"{t}__sd_cal", Dd["U"])
                muS = np.stack([mu0] + [cat(f"{t}__mu_c{c}", Dd["CU"]) for c in range(AV.N_MC)]
                               + [cat(f"{t}__mu_cal@lob@{l}", Dd["P1"]) for l in ctx["levels"]])
                sdS = np.stack([sd0] + [cat(f"{t}__sd_c{c}", Dd["CU"]) for c in range(AV.N_MC)]
                               + [cat(f"{t}__sd_cal@lob@{l}", Dd["P1"]) for l in ctx["levels"]])
                vS = np.stack([o["I_S2"] * ctx["CI"][("obs", "-")]["I_S2"][cal]] + [o["I_S2"] * v for v in Dd["iw"]["I_S2"]]
                              + [o["I_S2"] * ctx["CI"][("lob", l)]["I_S2"][cal] for l in ctx["levels"]])
                for l in ctx["hick_levels"]:
                    mu_k, sd_k = te_pred(ctx, r, f, t, "hick", l)
                    iv = {"A7a_all": AV.a7a_interval(z, muS, sdS, k_of, cg, tg, mu_k, sd_k),
                          "M1_IS2_all": AV.m1_interval(z, muS, sdS, vS, g_s2[cal], k_of, mu_k, sd_k,
                                                       o["I_S2"] * IS2[("hick", l)][te], g_s2[te])}
                    for meth, (lo, hi) in iv.items():
                        ly, hy = C.from_target(lo, t), C.from_target(hi, t)
                        d = M6.setdefault((meth, l, t), {k: np.full((len(reps), n), np.nan) for k in ("cov", "w", "isc")})
                        d["cov"][ri, te] = (lo <= zt) & (zt <= hi)
                        d["w"][ri, te], d["isc"][ri, te] = hy - ly, C.winkler(ly, hy, y[te], ALPHA)
            print(f"R6 r{r}f{f} done", flush=True)
    per = []
    for (meth, l, t), d in M6.items():
        s, v = AB.lv(l)
        ref = REF[("hick", l)][t]
        for g in GROUPS:
            m = g_s2 == g
            per.append(dict(method=meth, element=t, group=g, soil=s, smc=v,
                            coverage=float(np.mean([d["cov"][ri][m].mean() for ri in range(len(reps))])),
                            reference_coverage=float(np.mean([ref["cov"][ri][m].mean() for ri in range(len(reps))])),
                            width_rel_reference=float(np.median(d["w"][:, m]) / np.median(ref["w"][:, m])),
                            is_ratio_reference=float(d["isc"][:, m].sum() / ref["isc"][:, m].sum()),
                            is_ratio_label_only=float(d["isc"][:, m].sum() / LO[t]["isc"][:, m].sum())))
    PS = pd.DataFrame(per)
    rows = []
    for meth, t, g, v in itertools.product(("A7a_all", "M1_IS2_all"), EL, GROUPS, AB.SMC_LEVELS):
        q = PS[(PS.method == meth) & (PS.element == t) & (PS.group == g) & (PS.smc == v)]
        med, lo, hi = A9.boot_median(q.coverage.values, seed=SEED_SOIL)
        rmed, _, _ = A9.boot_median(q.reference_coverage.values, seed=SEED_SOIL)
        rows.append(dict(method=meth, element=t, group=g, smc=v, n_soils=len(q), median_coverage=med, boot_lo=lo, boot_hi=hi,
                         label=A9.cell_label(lo, hi), reference_median_coverage=rmed,
                         median_width_rel_reference=float(q.width_rel_reference.median()),
                         median_is_ratio_reference=float(q.is_ratio_reference.median()),
                         median_is_ratio_label_only=float(q.is_ratio_label_only.median())))
    return {"r6_cells": pd.DataFrame(rows), "r6_per_soil_level": PS}


def check_hick_reference(ctx, REF):
    """The reference intervals of the Hick copies equal the saved A9 run (lo_z, hi_z; <= 1e-12)."""
    sv = pd.read_parquet(A9_RUN / "intervals.parquet")
    sv = sv[(sv.family == "lob") & (sv.method == A.REF)]
    worst = 0.0
    ri = {r: i for i, r in enumerate(ctx["reps"])}
    for (t, l), q in sv.groupby(["element", "level"]):
        d = REF[("hick", l)][t]
        rr = q.repeat.map(ri).values
        worst = max(worst, float(np.abs(d["lo_z"][rr, q.sample_index.values] - q.lo_z.values).max()),
                    float(np.abs(d["hi_z"][rr, q.sample_index.values] - q.hi_z.values).max()))
    return worst, len(sv)


# ============================================================================ R7
def part_r7(ctx):
    P = ctx["b"].patch["prisma"]
    fixed = sorted(int(v) for v in PRISMA_DROP_AUDIT)
    rem_all, flg_all = band_rule(P)
    rows = [dict(repeat="all", fold="all", n_plots=len(P), n_removed=len(rem_all),
                 added=",".join(str(j) for j in sorted(set(rem_all) - set(fixed))) or "-",
                 missing=",".join(str(j) for j in sorted(set(fixed) - set(rem_all))) or "-",
                 band1_flagged=1 in flg_all, band1_kept=1 not in rem_all)]
    m_all = np.median(P, axis=0)
    for r, f in itertools.product((0, 1, 2), range(5)):
        tr = np.where(ctx["folds"][r] != f)[0]
        rem, flg = band_rule(P[tr])
        m = np.median(P[tr], axis=0)
        near = [int(j) for j in np.argsort(np.abs(m - BAND_THR))[:3]]
        rows.append(dict(repeat=r, fold=f, n_plots=len(tr), n_removed=len(rem),
                         added=",".join(str(j) for j in sorted(set(rem) - set(fixed))) or "-",
                         missing=",".join(str(j) for j in sorted(set(fixed) - set(rem))) or "-",
                         band1_flagged=1 in flg, band1_kept=1 not in rem,
                         closest_bands_to_threshold=",".join(f"{j}:{m[j]:.4f}" for j in near)))
    return {"r7_band_rule_per_fold": pd.DataFrame(rows)}, (rem_all == fixed), m_all


# ============================================================================ main
def md(df, digits=3):
    d = df.copy()
    for c in d.columns:
        if pd.api.types.is_float_dtype(d[c]):
            d[c] = d[c].map(lambda x: f"{x:.{digits}f}")
    return A.md_table(d)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--parts", default=",".join(PARTS))
    ap.add_argument("--r2-dir", default=str(R2_DIR))
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    args.parts = [p.strip() for p in args.parts.split(",") if p.strip()]
    assert set(args.parts) <= set(PARTS), args.parts
    an = Path(args.out)
    an.mkdir(parents=True, exist_ok=True)
    if any(an.iterdir()):
        stop(f"{an} is not empty; never overwritten")
    t0 = time.time()
    ctx = setup(args)
    conds = conditions(ctx)
    checks, tables, timing = [], {}, {}
    REF = LO = IS2 = None
    if set(args.parts) & {"r1", "r2", "r3", "r4", "r6"}:
        t1 = time.time()
        REF, LO = reference_table(ctx, conds)
        timing["reference"] = time.time() - t1
        if not args.smoke:
            w, nrow = check_hick_reference(ctx, REF)
            checks.append(dict(check=f"Hick reference intervals vs saved A9 intervals.parquet ({nrow} rows), max |diff|", value=w))
            if w > 1e-12:
                stop(f"Hick reference intervals differ from the A9 run by {w:.3e}")
    for p in args.parts:
        t1 = time.time()
        if p == "r1":
            tables.update(part_r1(ctx, an, checks, LO))
        elif p == "r2":
            tables.update(part_r2(ctx, REF))
        elif p == "r3":
            tables.update(part_r3(ctx, REF, LO))
        elif p == "r4":
            out, info, IS2 = part_r4(ctx, REF, conds)
            tables.update(out)
            checks.append(dict(check="R4: I_S2 of MARMIT, K-M, Lobell copies vs analysis_v08_a3b.lob_index, max |diff|",
                               value=info["worst_is2"]))
            checks.append(dict(check=f"R4: v0.12 range fractions reproduced by flags_v13 thresholds ({info['v12_rows']} rows), max |diff|",
                               value=info["worst_v12"]))
        elif p == "r5":
            out, chk = part_r5(ctx, conds)
            tables.update(out)
            if not args.smoke:
                checks.append(dict(check="R5: as-observed curves (sigma, random, oracle; 3 repeats) vs saved budget.csv, max |diff|",
                                   value=chk))
        elif p == "r6":
            if IS2 is None:
                IS2 = {}
                for l in ctx["hick_levels"]:
                    nb = cond_bundle(ctx, "hick", l)
                    IS2[("hick", l)] = A.idx_from(nb.patch["prisma"], nb.masked["s2"], ctx["pair"])["I_S2"]
            tables.update(part_r6(ctx, REF, LO, IS2))
        elif p == "r7":
            out, ok, _ = part_r7(ctx)
            tables.update(out)
            checks.append(dict(check="R7: rule on all 1,876 plots gives PRISMA_DROP_AUDIT (30 bands, band 1 kept)",
                               value=0.0 if ok else 1.0))
        timing[p] = time.time() - t1
        print(f"{p} done in {timing[p]:.0f}s", flush=True)
    for c in checks:
        c["passed"] = bool(c["value"] <= 1e-12)
    CK = pd.DataFrame(checks)
    CK.to_csv(an / "checks.csv", index=False)
    smoke = " **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""
    L = [f"# Amendment A10 analysis{smoke}", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}, tag prereg-v1-a10; repeats {ctx['reps']}; parts {args.parts};"
         f" R2 stand-in: {ctx['r2_standin']}.", "", "## Checks", "", md(CK, 3) if len(CK) else "(none)", ""]
    for name, df in tables.items():
        df.to_csv(an / f"{name}.csv", index=False)
        (an / f"{name}.md").write_text(f"## {name}{smoke}\n\n{md(df)}\n", encoding="utf-8")   # v0.16-a10run: one .md per table
        L += [f"## {name}{smoke}", "", md(df), ""]
    (an / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    meta = dict(version=__version__, git=git_info(ROOT), args=vars(args), smoke=args.smoke, reps=ctx["reps"],
                r2_standin=ctx["r2_standin"], seeds=dict(plot=SEED_PLOT, scene=SEED_SCENE, soil=SEED_SOIL, n_boot=N_BOOT),
                checks=checks, timing_s=timing, python=sys.version, platform=platform.platform(),
                seconds=round(time.time() - t0, 1))
    (an / "meta.json").write_text(json.dumps(meta, indent=1, default=str), encoding="utf-8")
    ok = all(c["passed"] for c in checks)
    s = (("SMOKE (labels permuted): " if args.smoke else "") + f"A10 analysis parts {','.join(args.parts)}: "
         f"{len(tables)} tables, checks {sum(c['passed'] for c in checks)}/{len(checks)} passed; {time.time() - t0:.0f}s")
    (an / "run_summary.txt").write_text(s + "\n", encoding="utf-8")
    print(s)
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
