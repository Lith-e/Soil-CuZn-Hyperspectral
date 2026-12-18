#!/usr/bin/env python
"""A10 (tag prereg-v1-a10): unit tests of the v0.16 code. Nothing is fitted; no A10 coverage, width, score or detection
number is computed (test (a) recomputes the saved A7 numbers only).

    python hv2bench/tests/test_a10.py --out <folder>     (needs data/HYPERVIEW2 and B's saved A3 / A7 outputs)

 (a) R1: the A7 intervals recomputed by the new code (analysis_v16_a10.r1_intervals = analysis_v10_a7.fold_frames) equal
     the saved A7 intervals.parquet, and reference and A7a coverage (min, max over folds), width ratio and interval-score
     ratio (analysis_v16_a10.a7_cell_summary) equal the saved A7 cell_summary.csv. All <= 1e-12.
 (b) label-only interval: on synthetic exchangeable labels it covers 0.90 +/- 0.01; label_only_table holds one interval
     per (repeat, plot), equal to the order statistics of the plot's training fold and S2 group; attach_label_only gives
     every copy row of a plot (as observed, Lobell, K-M) the same interval.
 (c) R3: r3_cal_levels never selects the test soil (part a) or another level (parts a, b), for all 16 Lobell and all
     Hick test levels; r3_interval with the as-observed plots as the only state equals analysis_v10_a7.ref_interval
     (fold r0f0, Cu and Zn, as-observed and K-M k1 test inputs; <= 1e-12).
 (d) R2: swir_km_bundle leaves every input below 1273 nm unchanged (both stores, both sensors; exactly) and changes the
     inputs at >= 1273 nm; with the threshold at 0 nm it equals the full-spectrum K-M copy (analysis_v08_a3.cond_bundle)
     and the saved inner model B__r0f0__inner0 predicts it as the saved K-M units (raw, mu, sd; k1-k4). All <= 1e-12.
 (e) detector: fold_detector uses only training plots of its S2 group (fold r0f0), and its fit and threshold do not
     change when the test plots' inputs are replaced; on synthetic Gaussian data the false-alarm rate is about 5%
     (0.04-0.06).
 (f) R7: band_rule on all 1,876 plots gives PRISMA_DROP_AUDIT (30 bands) with band 1 flagged and kept.
 (g) R5: the as-observed curves of the new code (r5_err_sigma + budget_curves; sigma, random, oracle; 3 repeats; Cu, Zn)
     equal the saved budget.csv (<= 1e-12).
"""
import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))
import analysis_v08_a3 as A  # noqa: E402
import analysis_v08_a3b as AB  # noqa: E402
import analysis_v10_a7 as AV  # noqa: E402
import analysis_v16_a10 as X  # noqa: E402
import run_v16_a10 as R2  # noqa: E402
from hv2bench import TARGETS  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench.data import PRISMA_DROP_AUDIT  # noqa: E402
from run_conformal import load_unit  # noqa: E402

TOL = 1e-12
A3 = ROOT / "results/v0.8/a3"
ROWS = []


def rec(test, check, value, tol=TOL, ok=None):
    ok = bool(value <= tol) if ok is None else bool(ok)
    ROWS.append(dict(test=test, check=check, value=value, tol=tol if tol is not None else "", passed=ok))
    print(f"  [{'pass' if ok else 'FAIL'}] {test}: {check} = {value}", flush=True)
    return ok


def maxdiff(x, y):
    return float(np.abs(np.asarray(x, float) - np.asarray(y, float)).max())


def test_a(ctx):
    iv = X.r1_intervals(ctx)
    rec("a", f"A7 intervals recomputed ({len(iv)} rows) vs saved intervals.parquet, max |diff| (target space)",
        X.check_a7_intervals(ctx, iv))
    S = X.a7_cell_summary(iv)
    d, n, cols = X.compare_cell_summary(S)
    rec("a", f"ref and A7a: {', '.join(cols)} ({n} cells) vs saved cell_summary.csv, max |diff|", d)


def test_b(ctx):
    rng = np.random.default_rng(1)
    cov = []
    for n in (150, 300, 1500):
        hits = []
        for _ in range(400):
            y = rng.lognormal(3.0, 0.8, size=n + 500)
            lo, hi = X.label_only(y[:n])
            hits.append(((y[n:] >= lo) & (y[n:] <= hi)).mean())
        cov.append(float(np.mean(hits)))
        rec("b", f"synthetic coverage, n_train = {n} (400 x 500 test labels), |coverage - 0.90|", abs(cov[-1] - 0.90), tol=0.01)
    reps = [0, 1, 2]
    ym = {t: ctx["Y"][:, TARGETS.index(t)] for t in A.EL}
    LO = X.label_only_table(ym, ctx["g_s2"], ctx["folds"], reps)
    worst = 0.0
    for (ri, r), f, t in itertools.product(enumerate(reps), range(5), A.EL):
        te, tr = np.where(ctx["folds"][r] == f)[0], np.where(ctx["folds"][r] != f)[0]
        for g in X.GROUPS:
            s = np.sort(ym[t][tr][ctx["g_s2"][tr] == g])
            n = len(s)
            k_lo, k_hi = int(np.floor(0.05 * (n + 1))), int(np.ceil(0.95 * (n + 1)))
            m = te[ctx["g_s2"][te] == g]
            worst = max(worst, maxdiff(LO[t]["lo"][ri, m], s[k_lo - 1]), maxdiff(LO[t]["hi"][ri, m], s[k_hi - 1]))
    rec("b", "label_only_table = order statistics of the plot's training fold and S2 group (15 folds, Cu, Zn), max |diff|", worst)
    rec("b", "label_only_table complete (no missing (repeat, plot))", 0.0,
        ok=all(np.isfinite(LO[t][k]).all() for t in A.EL for k in LO[t]))
    te = np.where(ctx["folds"][0] == 0)[0]
    rows = pd.DataFrame(dict(repeat=0, sample_index=np.tile(te, 3), element="Cu",
                             family=np.repeat(["obs", "lob", "km"], len(te))))
    a = X.attach_label_only(rows, LO, reps)
    spread = a.groupby("sample_index").lo_isc.agg(lambda s: s.max() - s.min()).max()
    rec("b", "attach_label_only: max spread of the label-only interval score over the copies of a plot", float(spread))


def test_c(ctx):
    lob = ctx["levels"]
    hick = json.loads(str(np.load(ROOT / "results/v0.15/a9/hick_units/B__r0f0__inner0.npz")["levels"]))
    bad = 0
    for l in lob:
        W = X.r3_cal_levels(l, lob, "a")
        bad += sum(AB.lv(c)[0] == AB.lv(l)[0] or AB.lv(c)[1] != AB.lv(l)[1] for c in W) + (len(W) != 3)
    for l in hick:
        W = X.r3_cal_levels(l, lob, "b")
        bad += sum(AB.lv(c)[1] != AB.lv(l)[1] for c in W) + (len(W) != 4)
    rec("c", f"calibration states with the test soil or another level ({len(lob)} Lobell + {len(hick)} Hick test levels); "
             "wrong counts", float(bad), tol=0)
    full, inner, te, cal, k_of = A.fold_units(A3 / "units", 0, 0, "B")
    g = ctx["g_s2"]
    mp = C.merge_groups(g[cal], A.S2_ORDER)
    cg, tg = np.array([mp[x] for x in g[cal]]), np.array([mp[x] for x in g[te]])
    worst = 0.0
    for t in A.EL:
        z, mu0, sd0 = A.obs_cal(inner, ctx["Y"], cal, t)
        for fam, lvl in (("obs", "-"), ("km", "k1")):
            mu_k, sd_k = A.te_k(inner, t, fam, lvl)
            a = X.r3_interval(z, mu0[None], sd0[None], g[cal], k_of, mu_k, sd_k, g[te])
            b = AV.ref_interval(z, mu0, sd0, k_of, cg, tg, mu_k, sd_k)
            worst = max(worst, maxdiff(a[0], b[0]), maxdiff(a[1], b[1]))
    rec("c", "r3_interval with the as-observed state only vs reference (r0f0, Cu, Zn, obs + K-M k1), max |diff|", worst)


def test_d(ctx):
    b = ctx["b"]
    below, above_changed = 0.0, True
    for k in A.K_ALL:
        nb = R2.swir_km_bundle(b, k)
        for store, nstore in ((b.masked, nb.masked), (b.patch, nb.patch)):
            for s in ("prisma", "s2"):
                m = np.asarray(b.wl[s], float) < R2.SWIR_NM
                below = max(below, maxdiff(nstore[s][:, m], store[s][:, m]))
                if not np.array_equal(np.isnan(nstore[s][:, m]), np.isnan(store[s][:, m])):
                    below = np.inf
                above_changed &= bool((np.abs(nstore[s][:, ~m] - np.clip(store[s][:, ~m], 0, None)) > 0).any())
    rec("d", "inputs below 1273 nm unchanged (k1-k4, masked + patch, PRISMA + S2), max |diff|", below, tol=0.0)
    rec("d", "inputs at >= 1273 nm changed by the copy (k1-k4, every store and sensor)", 0.0, ok=above_changed)
    nwl = {s: int((np.asarray(b.wl[s], float) >= R2.SWIR_NM).sum()) for s in ("prisma", "s2")}
    s2_names = [n for n, w in json.load(open(ROOT / "data/HYPERVIEW2/wavelengths.json"))["msi_satellite_wavelengths"].items()
                if w >= R2.SWIR_NM]
    rec("d", f"inputs >= 1273 nm: PRISMA {nwl['prisma']} bands (92-229), S2 {s2_names}", 0.0,
        ok=nwl["prisma"] == 138 and s2_names == ["B11", "B12"])
    worst = 0.0
    for k in A.K_ALL:
        a, c = R2.swir_km_bundle(b, k, threshold_nm=0.0), A.cond_bundle(b, "km", k)
        worst = max(worst, max(maxdiff(x[s], y[s]) for x, y in ((a.masked, c.masked), (a.patch, c.patch))
                               for s in ("prisma", "s2")))
    rec("d", "threshold 0 nm: copy = full-spectrum K-M copy (cond_bundle), k1-k4, max |diff|", worst)
    U = load_unit(A3 / "units/B__r0f0__inner0.npz")
    te = U["te"]
    worst = 0.0
    for k in A.K_ALL:
        o = R2.outputs(ctx["model"], R2.swir_km_bundle(b, k, threshold_nm=0.0), te, "threading")
        worst = max(worst, max(maxdiff(o[t][q], U[f"{t}__{q}_te@km@{k}"]) for t in A.EL for q in R2.KEYS))
    rec("d", "threshold 0 nm: B__r0f0__inner0 predictions (raw, mu, sd; Cu, Zn; k1-k4) vs saved K-M units, max |diff|", worst)


def test_e(ctx):
    b, g = ctx["b"], ctx["g_s2"]
    full, inner, te, cal, k_of = A.fold_units(A3 / "units", 0, 0, "B")
    keep = AB.b_input_bands()
    X0 = np.hstack([b.patch["prisma"][:, keep], b.masked["s2"]])
    X1 = X0.copy()
    X1[te] = np.random.default_rng(3).normal(size=X1[te].shape) * 10
    worst, leak = 0.0, 0
    for grp in X.GROUPS:
        d0, t0, rows = X.fold_detector(X0, cal, k_of, g, grp)
        d1, t1, rows1 = X.fold_detector(X1, cal, k_of, g, grp)
        leak += int(np.isin(rows, te).sum()) + int((g[rows] != grp).sum()) + int(not np.array_equal(np.sort(rows), np.sort(cal[g[cal] == grp])))
        worst = max(worst, abs(t0 - t1), maxdiff(d0.m, d1.m), maxdiff(d0.lw.precision_, d1.lw.precision_))
    rec("e", "fold_detector rows: test plots, other-group plots or missing training plots (r0f0, both groups)", float(leak), tol=0)
    rec("e", "fit and threshold unchanged when the test plots' inputs are replaced, max |diff|", worst)
    rng = np.random.default_rng(5)
    p = 192
    Lc = rng.normal(size=(p, p)) / np.sqrt(p)
    cov = Lc @ Lc.T + 0.1 * np.eye(p)
    ch = np.linalg.cholesky(cov)
    for n in (300, 1500):          # one generating process for training and held-out rows; inputs on mixed scales
        sc, sh = rng.uniform(0.01, 5, p), rng.normal(size=p)
        gen = lambda m: (rng.normal(size=(m, p)) @ ch.T) * sc + sh   # noqa: E731
        Xtr = gen(n)
        thr, _ = X.oof_threshold(Xtr, rng.permutation(np.arange(n) % 5))
        fa = float((X.Detector().fit(Xtr).dist(gen(20000)) > thr).mean())
        rec("e", f"synthetic Gaussian (p = 192, n_train = {n}): false-alarm rate in [0.04, 0.06]", fa, ok=0.04 <= fa <= 0.06)


def test_f(ctx):
    rem, flg = X.band_rule(ctx["b"].patch["prisma"])
    fixed = sorted(int(v) for v in PRISMA_DROP_AUDIT)
    rec("f", f"rule on all {len(ctx['b'].patch['prisma'])} plots: removed = PRISMA_DROP_AUDIT ({len(rem)} bands), "
             "band 1 flagged and kept", 0.0, ok=(rem == fixed and len(rem) == 30 and 1 in flg and 1 not in rem
                                                 and len(ctx["b"].patch["prisma"]) == 1876))


def test_g(ctx):
    saved = pd.read_csv(X.BUDGET)
    F = {}
    for r, f in itertools.product(range(3), range(5)):
        full, inner, te, cal, k_of = A.fold_units(A3 / "units", r, f, "B")
        F[(r, f)] = dict(full=full, te=te)
    c = dict(n=len(ctx["Y"]), y_mgkg={t: ctx["Y"][:, TARGETS.index(t)] for t in A.EL}, F=F)
    worst, n = 0.0, 0
    for r, t in itertools.product(range(3), A.EL):
        err, sig = X.r5_err_sigma(c, r, t, "obs", "-")
        for name, cur in X.budget_curves(err, sig, r).items():
            s = saved[(saved.element == t) & (saved.repeat.astype(str) == str(r)) & (saved.ranking == name)].sort_values("k")
            assert np.allclose(s.k.values, X.RB.KS)
            worst = max(worst, maxdiff(s.remaining.values, cur))
            n += len(s)
    rec("g", f"as-observed budget curves (sigma, random, oracle; 3 repeats; Cu, Zn; {n} values) vs saved budget.csv, max |diff|",
        worst)


if __name__ == "__main__":
    import joblib
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="abcdefg")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    ctx = AV.setup(argparse.Namespace(smoke=False, out=str(X.A7_DIR)))
    if "d" in a.only:
        ctx["model"] = joblib.load(A3 / "models/B__r0f0__inner0.joblib")
    for fn in (test_a, test_b, test_c, test_d, test_e, test_f, test_g):
        if fn.__name__[-1] in a.only:
            print(fn.__name__, flush=True)
            t1 = time.time()
            fn(ctx)
            print(f"  {fn.__name__}: {time.time() - t1:.0f}s", flush=True)
    T = pd.DataFrame(ROWS)
    T.to_csv(out / "unit_tests.csv", index=False)
    n_ok = int(T.passed.sum())
    s = f"A10 unit tests: {n_ok}/{len(T)} checks passed ((a)-(g) as briefed); {time.time() - t0:.0f}s"
    (out / "run_summary.txt").write_text(s + "\n", encoding="utf-8")
    print(s)
    if n_ok != len(T):
        raise SystemExit(1)
