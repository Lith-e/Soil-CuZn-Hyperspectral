#!/usr/bin/env python
"""v0.16-a10run step 3: independent re-check of every number of the A10 analysis (Amendment A10, tag prereg-v1-a10).

    python recheck_v16_a10.py --an results/v0.16/a10/<ts> --out <empty folder> [--parts r1,...]

Every table of the analysis folder (one CSV per table) is recomputed here and compared value by value
(numbers: max |difference| <= 1e-12, NaN = NaN; text and booleans: equal). Exit 1 if any check fails.

What is shared with analysis_v16_a10.py: only the INPUTS, read with the project's loaders -- the bundle, folds and labels
(analysis_v10_a7.setup), the saved prediction units (run_conformal.load_unit), the Lobell / Hick transfer factors
(analysis_v08_a3b.lob_setup, hick_v15.hick_setup), the simulated copies (analysis_v08_a3.cond_bundle / cal_copies,
run_v16_a10.swir_km_bundle, analysis_v08_a3b.transfer_bundle), B's 180 input bands (analysis_v08_a3b.b_input_bands),
the MARMIT calibration-copy index values (analysis_v10_a7.fold_data), the test bundle (descriptive_v12) and the saved
A7 intervals (results/v0.10/a7/analysis/rule/20261119_103025/intervals.parquet).
Written again here, without importing analysis_v16_a10, analysis_v10_a7's interval functions or hv2bench.conformal:
order statistics, label-only interval, CV+ and its Mondrian version, the item-4 merge rule, M1 tercile groups, the
interval score, I_S2, the Ledoit-Wolf covariance (formula of Ledoit & Wolf 2004, as sklearn.covariance.ledoit_wolf),
the Mahalanobis detector and its threshold, scenes, plot and soil bootstraps, the budget curve, the band rule, and
every table. The R4 (d) classifier is refitted (sklearn HistGradientBoostingClassifier, random_state 0).
"""
from __future__ import annotations

import argparse
import io
import itertools
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import pinvh

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402  (inputs only: cond_bundle, cal_copies, constants)
import analysis_v08_a3b as AB  # noqa: E402  (inputs only: transfer_bundle, b_input_bands)
import analysis_v10_a7 as AV  # noqa: E402  (inputs only: setup, fold_data)
import analysis_v15_a9 as A9  # noqa: E402  (inputs only: load_hick)
import descriptive_v12 as D  # noqa: E402  (inputs only: test bundle)
import hick_v15 as H  # noqa: E402  (inputs only: hick_setup)
import run_v16_a10 as R2  # noqa: E402  (inputs only: swir_km_bundle)
from hv2bench import TARGETS  # noqa: E402
from hv2bench.data import PRISMA_DROP_AUDIT  # noqa: E402
from hv2bench.models_classical import LOG_TARGETS  # noqa: E402
from run_conformal import load_unit  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
A3 = ROOT / "results/v0.8/a3"
A7_DIR = ROOT / "results/v0.10/a7"
A7_IV = A7_DIR / "analysis/rule/20261119_103025/intervals.parquet"
A9_DIR = ROOT / "results/v0.15/a9"
A9_IV = A9_DIR / "20261207_154407/intervals.parquet"
R2_DIR = ROOT / "results/v0.16/a10/kmswir_units"
TOL, TIE = 1e-12, 1e-12
EL, GROUPS, ORDER = ("Cu", "Zn"), ("s2_full", "s2_1px"), ["s2_1px", "s2_full"]
MIN_CAL, NB, K = 150, 2000, 5
M_ALL, K_ALL = [f"m{i}" for i in range(1, 8)], ["k1", "k2", "k3", "k4"]
PARTS = ("r1", "r2", "r3", "r4", "r5", "r6", "r7")

ap = argparse.ArgumentParser()
ap.add_argument("--an", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--parts", default=",".join(PARTS))
a = ap.parse_args()
AN, OUT = Path(a.an), Path(a.out)
OUT.mkdir(parents=True, exist_ok=True)
if any(OUT.iterdir()):
    raise SystemExit(f"{OUT} is not empty; never overwritten")
DO = [p for p in a.parts.split(",") if p]
CH = []
T0 = time.time()


# ============================================================================ own primitives
def zt(y, t):
    return np.log(y) if t in LOG_TARGETS else np.asarray(y, float)


def yt(z, t):
    if t not in LOG_TARGETS:
        return z
    with np.errstate(over="ignore"):
        return np.exp(z)


def kth(v, k):
    """k-th smallest along axis 0 (1-based); -inf / +inf outside 1..n."""
    n = v.shape[0]
    if k < 1:
        return np.full(v.shape[1:], -np.inf)
    if k > n:
        return np.full(v.shape[1:], np.inf)
    return np.partition(v, k - 1, axis=0)[k - 1]


def k_floor(n, num, den):          # floor(num/den (n+1))
    return (num * (n + 1)) // den


def k_ceil(n, num, den):           # ceil(num/den (n+1))
    return -((-num * (n + 1)) // den)


def label_only(ytr):
    s = np.sort(ytr)
    n = len(s)
    kl, kh = k_floor(n, 1, 20), k_ceil(n, 19, 20)
    return (s[kl - 1] if kl >= 1 else -np.inf), (s[kh - 1] if kh <= n else np.inf)


def merge(labels, order, min_size=MIN_CAL):
    """Item-4 rule: the smallest block (first in order on ties) below min_size joins its previous neighbour (the next one
    if it is first); repeat."""
    blocks = [[g] for g in order]
    while len(blocks) > 1:
        sz = [sum(int((labels == g).sum()) for g in bl) for bl in blocks]
        i = min(range(len(sz)), key=lambda j: (sz[j], j))
        if sz[i] >= min_size:
            break
        j = i - 1 if i else 1
        lo_, hi_ = min(i, j), max(i, j)
        blocks = blocks[:lo_] + [blocks[lo_] + blocks[hi_]] + blocks[lo_ + 1:hi_] + blocks[hi_ + 1:]
    return {g: "+".join(bl) for bl in blocks for g in bl}


def cvplus(mu_k, k_of, R, cal_g, te_g, scale_k):
    """Mondrian normalised CV+, alpha 0.1: lower = floor(0.1(n+1))-th smallest of mu - s R, upper = ceil(0.9(n+1))-th
    smallest of mu + s R, over the calibration points of the test point's group."""
    lo, hi = np.full(mu_k.shape[1], np.nan), np.full(mu_k.shape[1], np.nan)
    for g in sorted(set(te_g)):
        ci, ti = np.where(cal_g == g)[0], np.where(te_g == g)[0]
        M = mu_k[k_of[ci]][:, ti]
        Dd = R[ci][:, None] * scale_k[k_of[ci]][:, ti]
        n = len(ci)
        lo[ti], hi[ti] = kth(M - Dd, k_floor(n, 1, 10)), kth(M + Dd, k_ceil(n, 9, 10))
    return lo, hi


def iscore(lo, hi, y):
    return (hi - lo) + (2 / 0.1) * np.maximum(lo - y, 0) + (2 / 0.1) * np.maximum(y - hi, 0)


def is2(M, pair):
    with np.errstate(invalid="ignore", divide="ignore"):
        return (M[:, pair[0]] - M[:, pair[1]]) / (M[:, pair[0]] + M[:, pair[1]])


def lw_cov(X):
    """Ledoit-Wolf shrunk covariance of X (rows = observations), centred at the mean."""
    n, p = X.shape
    Xc = X - X.mean(0)
    S = Xc.T @ Xc / n
    mu = np.trace(S) / p
    d2 = ((S - mu * np.eye(p)) ** 2).sum() / p
    X2 = Xc ** 2
    b2 = ((X2.T @ X2) / n - S ** 2).sum() / (p * n)
    b2 = min(b2, d2)
    sh = 0.0 if b2 == 0 else b2 / d2
    return (1 - sh) * S + sh * mu * np.eye(p)


class Det:
    def fit(self, X):
        self.m = X.mean(0)
        s = X.std(0)
        self.s = np.where(s > 0, s, 1.0)
        Z = (X - self.m) / self.s
        self.c = Z.mean(0)
        self.P = pinvh(lw_cov(Z))
        return self

    def dist(self, X):
        d = (X - self.m) / self.s - self.c
        return np.sqrt(((d @ self.P) * d).sum(1))


def removed_share(u, err, frac=0.2):
    """Share of the total squared error in the floor(frac n) plots with the highest u (ties shared in proportion)."""
    n = len(err)
    r = int(np.floor(frac * n))
    order = np.argsort(-u, kind="stable")
    us, es = u[order], err[order]
    if r == 0:
        return 0.0
    tval = us[r - 1]
    above = us > tval
    tie = us == tval
    rem = es[above].sum() + (r - above.sum()) * es[tie].sum() / tie.sum()
    return float(rem / err.sum())


def boot_counts(n_g, seed_draws):
    """Count matrix (B, n_g) of each plot in each bootstrap resample."""
    Cn = np.zeros((seed_draws.shape[0], n_g))
    for b_ in range(seed_draws.shape[0]):
        Cn[b_] = np.bincount(seed_draws[b_], minlength=n_g)
    return Cn


def lv(name):
    m = re.fullmatch(r"s(\d+)v(\d+)", name)
    return int(m.group(1)), int(m.group(2))


# ============================================================================ compare
def rcsv(p):
    return pd.read_csv(p, float_precision="round_trip", keep_default_na=False, na_values=[""])


def roundtrip(df):
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    return pd.read_csv(buf, float_precision="round_trip", keep_default_na=False, na_values=[""])


def compare(name, mine, keys):
    saved = rcsv(AN / f"{name}.csv")
    mine = roundtrip(mine)
    for k in keys:
        saved[k], mine[k] = saved[k].astype(str), mine[k].astype(str)
    assert set(mine.columns) == set(saved.columns), (name, set(mine.columns) ^ set(saved.columns))
    m = saved.merge(mine, on=keys, how="outer", suffixes=("", "__re"), indicator=True)
    unmatched = int((m["_merge"] != "both").sum())
    m = m[m["_merge"] == "both"]
    worst, bad, nval = 0.0, unmatched, 0
    for c in saved.columns:
        if c in keys:
            continue
        x, y = m[c], m[f"{c}__re"]
        nval += len(m)
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y) and not pd.api.types.is_bool_dtype(x):
            x, y = x.values.astype(float), y.values.astype(float)
            nan_x, nan_y = np.isnan(x), np.isnan(y)
            bad += int((nan_x != nan_y).sum())
            ok = ~nan_x & ~nan_y
            inf = ok & (np.isinf(x) | np.isinf(y))
            bad += int((x[inf] != y[inf]).sum())
            fin = ok & ~inf
            if fin.any():
                worst = max(worst, float(np.abs(x[fin] - y[fin]).max()))
        else:   # text / booleans: equal, or missing on both sides (a missing text cell is NaN even after astype(str))
            both_na = x.isna().values & y.isna().values
            bad += int(((x.astype(str).values != y.astype(str).values) & ~both_na).sum())
    passed = worst <= TOL and bad == 0 and len(m) == len(saved)
    CH.append(dict(table=name, rows=len(saved), values=nval, max_abs_diff=worst, mismatched=bad, passed=passed))
    print(f"[{'pass' if passed else 'FAIL'}] {name}: {len(saved)} rows, {nval} values, max |diff| {worst:.2e}, "
          f"mismatched {bad}", flush=True)


def extra(name, diff, n):
    CH.append(dict(table=name, rows=n, values=n, max_abs_diff=diff, mismatched=0, passed=diff <= TOL))
    print(f"[{'pass' if diff <= TOL else 'FAIL'}] {name}: {n} values, max |diff| {diff:.2e}", flush=True)


# ============================================================================ inputs
ctx = AV.setup(argparse.Namespace(smoke=False, out=str(A7_DIR)))
b, folds, Y, g_s2, Lb, CI, o, pair, LEV = (ctx[k] for k in ("b", "folds", "Y", "g_s2", "Lb", "CI", "o", "pair", "levels"))
N, REPS = len(Y), [0, 1, 2]
ymg = {t: Y[:, TARGETS.index(t)] for t in EL}
keep180 = AB.b_input_bands()
FU = {}
for r, f in itertools.product(REPS, range(5)):
    full = load_unit(A3 / "units" / f"B__r{r}f{f}__full.npz")
    inner = [load_unit(A3 / "units" / f"B__r{r}f{f}__inner{k}.npz") for k in range(K)]
    te = full["te"]
    cal = np.concatenate([u["cal"] for u in inner])
    k_of = np.concatenate([np.full(len(u["cal"]), k) for k, u in enumerate(inner)])
    assert np.array_equal(te, np.where(folds[r] == f)[0]) and np.array_equal(np.sort(cal), np.where(folds[r] != f)[0])
    mp = merge(g_s2[cal], ORDER)
    FU[(r, f)] = dict(full=full, inner=inner, te=te, cal=cal, k_of=k_of, cg=np.array([mp[x] for x in g_s2[cal]]),
                      tg=np.array([mp[x] for x in g_s2[te]]),
                      LU=[load_unit(A3 / "lob_units" / f"B__r{r}f{f}__inner{k}.npz") for k in range(K)],
                      LF=load_unit(A3 / "lob_units" / f"B__r{r}f{f}__full.npz"),
                      P1=[load_unit(A7_DIR / "lob_cal_units" / f"B__r{r}f{f}__inner{k}__lobcal.npz") for k in range(K)])
HU, HLEV, fits = A9.load_hick(argparse.Namespace(units_dir=str(A9_DIR)), ctx)
Hk = H.hick_setup(b)
assert Hk["signature"] == fits["signature"]
R2U = {(r, f, k): load_unit(R2_DIR / f"B__r{r}f{f}__inner{k}__kmswir.npz") for r, f, k in itertools.product(REPS, range(5), range(K))}
CONDS = ([("obs", "-", "real", "-", 0)] + [("moisture", m, "marmit", "-", np.nan) for m in M_ALL]
         + [("km", k, "km", "-", np.nan) for k in K_ALL] + [("kmswir", k, "kmswir", "-", np.nan) for k in K_ALL]
         + [("lob", l, "lobell", f"L{lv(l)[0]}", lv(l)[1]) for l in LEV]
         + [("hick", l, "hick", f"H{lv(l)[0]}", lv(l)[1]) for l in HLEV])
print(f"inputs read: {len(CONDS)} conditions, {time.time() - T0:.0f}s", flush=True)


def te_pred(r, f, t, fam, lvl):
    U = FU[(r, f)]
    if fam == "obs":
        src, key = U["inner"], ""
    elif fam in ("moisture", "km"):
        src, key = U["inner"], f"@{fam}@{lvl}"
    elif fam == "lob":
        src, key = U["LU"], f"@lob@{lvl}"
    elif fam == "hick":
        src, key = [HU[f"B__r{r}f{f}__inner{k}"] for k in range(K)], f"@lob@{lvl}"
    else:
        src, key = [R2U[(r, f, k)] for k in range(K)], f"@kmswir@{lvl}"
    return np.stack([u[f"{t}__mu_te{key}"] for u in src]), np.stack([u[f"{t}__sd_te{key}"] for u in src])


def bundle(fam, lvl):
    if fam == "obs":
        return b
    if fam in ("moisture", "km"):
        return A.cond_bundle(b, fam, lvl)
    if fam == "kmswir":
        return R2.swir_km_bundle(b, lvl)
    return AB.transfer_bundle(b, *(Lb if fam == "lob" else Hk)["factors"][lvl])


def store():
    return {k: np.full((len(REPS), N), np.nan) for k in ("cov", "w", "isc")}


def put(d, ri, te, lo, hi, t):
    y = ymg[t][te]
    z = zt(y, t)
    ly, hy = yt(lo, t), yt(hi, t)
    d["cov"][ri, te] = (lo <= z) & (z <= hi)
    d["w"][ri, te] = hy - ly
    d["isc"][ri, te] = iscore(ly, hy, y)


# ---- label-only
LO = {t: store() for t in EL}
for ri, r in enumerate(REPS):
    for f in range(5):
        te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
        for t in EL:
            for g in GROUPS:
                lo_, hi_ = label_only(ymg[t][tr][g_s2[tr] == g])
                rows = te[g_s2[te] == g]
                y = ymg[t][rows]
                LO[t]["cov"][ri, rows] = (lo_ <= y) & (y <= hi_)
                LO[t]["w"][ri, rows] = hi_ - lo_
                LO[t]["isc"][ri, rows] = iscore(np.full(len(rows), lo_), np.full(len(rows), hi_), y)

# ---- reference intervals of every condition
NEED_REF = bool(set(DO) & {"r1", "r2", "r3", "r4", "r6"})
REF = {}
if NEED_REF:
    for c in CONDS:
        REF[c[:2]] = {t: store() for t in EL}
    HREF = {}
    for ri, r in enumerate(REPS):
        for f in range(5):
            U = FU[(r, f)]
            for t in EL:
                z = zt(ymg[t][U["cal"]], t)
                mu0 = np.concatenate([u[f"{t}__mu_cal"] for u in U["inner"]])
                sd0 = np.concatenate([u[f"{t}__sd_cal"] for u in U["inner"]])
                beta = 0.1 * float(np.median(sd0))
                R = np.abs(z - mu0) / (sd0 + beta)
                for c in CONDS:
                    mu_k, sd_k = te_pred(r, f, t, c[0], c[1])
                    lo, hi = cvplus(mu_k, U["k_of"], R, U["cg"], U["tg"], sd_k + beta)
                    put(REF[c[:2]][t], ri, U["te"], lo, hi, t)
                    if c[0] == "hick":
                        acc = HREF.setdefault((r, c[1], t), (np.full(N, np.nan), np.full(N, np.nan)))
                        acc[0][U["te"]], acc[1][U["te"]] = lo, hi
        print(f"reference repeat {r} done ({time.time() - T0:.0f}s)", flush=True)
    sv = pd.read_parquet(A9_IV)
    sv = sv[(sv.family == "lob") & (sv.method == A.REF)]
    worst = 0.0
    for (r, t, l), q in sv.groupby(["repeat", "element", "level"]):
        acc_lo, acc_hi = HREF[(r, l, t)]
        si = q.sample_index.values
        worst = max(worst, float(np.abs(acc_lo[si] - q.lo_z.values).max()), float(np.abs(acc_hi[si] - q.hi_z.values).max()))
    extra("Hick reference intervals (own CV+) vs saved A9 intervals.parquet", worst, len(sv))

# ---- bootstrap draws (seed 200000, one generator, groups in S2 order)
rng0 = np.random.default_rng(200_000)
GRP = {g: np.where(g_s2 == g)[0] for g in ORDER}
DRAWS = {g: rng0.integers(0, len(v), size=(NB, len(v))) for g, v in GRP.items()}
CNT = {g: boot_counts(len(GRP[g]), DRAWS[g]) for g in ORDER}


def pp(si, vals):
    return np.bincount(si, weights=np.asarray(vals, float), minlength=N), np.bincount(si, minlength=N).astype(float)


def boot_r(num, den, g):
    a_, b_ = num[GRP[g]], den[GRP[g]]
    bs = (CNT[g] @ a_) / (CNT[g] @ b_)
    lo_, hi_ = np.percentile(bs, [2.5, 97.5])
    return float(a_.sum() / b_.sum()), float(lo_), float(hi_)


def flat_pp(arrs):
    """Per-plot sums of cov and isc and counts over a list of (reps, n) stores."""
    si = np.tile(np.arange(N), len(REPS))
    cs, cn, isum = np.zeros(N), np.zeros(N), np.zeros(N)
    for d in arrs:
        s_, c_ = pp(si, d["cov"].ravel())
        cs += s_
        cn += c_
        isum += pp(si, d["isc"].ravel())[0]
    return cs, cn, isum


# ============================================================================ R1
if "r1" in DO:
    iv = pd.read_parquet(A7_IV)
    yv = np.where(iv.element == "Cu", ymg["Cu"][iv.sample_index], ymg["Zn"][iv.sample_index])
    lo_y = np.where(iv.element.isin(LOG_TARGETS), np.exp(iv.lo_z), iv.lo_z)
    hi_y = np.where(iv.element.isin(LOG_TARGETS), np.exp(iv.hi_z), iv.hi_z)
    with np.errstate(invalid="ignore"):
        extra("R1 input: saved A7 w and iscore vs own from lo_z, hi_z",
              float(max(np.nanmax(np.abs((hi_y - lo_y) - iv.w.values)), np.nanmax(np.abs(iscore(lo_y, hi_y, yv) - iv.iscore.values)))),
              len(iv))
    iv["set"] = iv.family.map({"lob": "heldout", "km": "km", "obs": "obs"})
    ri = iv.repeat.values
    lo_isc = np.where(iv.element == "Cu", LO["Cu"]["isc"][ri, iv.sample_index], LO["Zn"]["isc"][ri, iv.sample_index])
    lo_w = np.where(iv.element == "Cu", LO["Cu"]["w"][ri, iv.sample_index], LO["Zn"]["w"][ri, iv.sample_index])
    iv["lo_isc"], iv["lo_w"] = lo_isc, lo_w
    rows = []
    for (t, st, meth), d in iv.groupby(["element", "set", "method"]):
        for g in GROUPS:
            q = d[d.g_s2 == g]
            si = q.sample_index.values
            yg = ymg[t][g_s2 == g]
            rng_all, rng99 = yg.max() - yg.min(), np.percentile(yg, 99) - np.percentile(yg, 1)
            num, _ = pp(si, q.iscore.values)
            den, _ = pp(si, q.lo_isc.values)
            cs, cn = pp(si, q["cov"].values)
            ratio, rl, rh = boot_r(num, den, g)
            cv, cl, chh = boot_r(cs, cn, g)
            mw = float(np.median(q.w.values))
            rows.append(dict(element=t, g_s2=g, set=st, method=meth, rows=len(q), coverage=cv, cov_lo=cl, cov_hi=chh,
                             median_width_mgkg=mw, mean_iscore_mgkg=float(np.mean(q.iscore.values)),
                             label_only_median_width_mgkg=float(np.median(q.lo_w.values)),
                             label_only_mean_iscore_mgkg=float(np.mean(q.lo_isc.values)),
                             is_ratio_label_only=ratio, ratio_lo=rl, ratio_hi=rh, no_better_than_label_only=bool(rh >= 1 - TIE),
                             width_share_label_range_minmax=mw / rng_all, width_share_label_range_p1_p99=mw / rng99))
    compare("r1_methods_vs_label_only", pd.DataFrame(rows), ["element", "g_s2", "set", "method"])
    rows = []
    for t, g in itertools.product(EL, GROUPS):
        m = g_s2 == g
        cs, cn, _ = flat_pp([LO[t]])
        cv, cl, chh = boot_r(cs, cn, g)
        w = LO[t]["w"][:, m].ravel()
        yg = ymg[t][m]
        rows.append(dict(element=t, g_s2=g, coverage=cv, cov_lo=cl, cov_hi=chh, median_width_mgkg=float(np.median(w)),
                         mean_iscore_mgkg=float(np.mean(LO[t]["isc"][:, m])),
                         width_share_label_range_minmax=float(np.median(w) / (yg.max() - yg.min())),
                         width_share_label_range_p1_p99=float(np.median(w) / (np.percentile(yg, 99) - np.percentile(yg, 1)))))
    compare("r1_label_only_interval", pd.DataFrame(rows), ["element", "g_s2"])
    del iv

# ============================================================================ R2
if "r2" in DO:
    rows = []
    for t, g, k in itertools.product(EL, GROUPS, K_ALL):
        rec = dict(element=t, g_s2=g, level=k)
        for fam, nm in (("kmswir", "swir_only"), ("km", "full_spectrum")):
            d = REF[(fam, k)][t]
            cs, cn, _ = flat_pp([d])
            cv, cl, chh = boot_r(cs, cn, g)
            rec.update({f"{nm}_coverage": cv, f"{nm}_cov_lo": cl, f"{nm}_cov_hi": chh,
                        f"{nm}_median_width_mgkg": float(np.median(d["w"][:, g_s2 == g]))})
        rows.append(rec)
    compare("r2_km_swir_only", pd.DataFrame(rows), ["element", "g_s2", "level"])

# ============================================================================ R3
if "r3" in DO:
    R3 = {}
    for ri, r in enumerate(REPS):
        for f in range(5):
            U = FU[(r, f)]
            cal, k_of = U["cal"], U["k_of"]
            for t in EL:
                z = zt(ymg[t][cal], t)
                muC = {l: np.concatenate([u[f"{t}__mu_cal@lob@{l}"] for u in U["P1"]]) for l in LEV}
                sdC = {l: np.concatenate([u[f"{t}__sd_cal@lob@{l}"] for u in U["P1"]]) for l in LEV}
                tests = [("a", l, "lob") for l in LEV] + [("b", l, "hick") for l in HLEV]
                for part, l, fam in tests:
                    s, v = lv(l)
                    W = [c for c in LEV if lv(c)[1] == v and (part == "b" or lv(c)[0] != s)]
                    ns = len(W)
                    mu4 = np.concatenate([muC[c] for c in W])
                    sd4 = np.concatenate([sdC[c] for c in W])
                    g4, k4, z4 = np.tile(g_s2[cal], ns), np.tile(k_of, ns), np.tile(z, ns)
                    beta = 0.1 * float(np.median(sd4))
                    mp = merge(g4, ORDER)
                    mu_k, sd_k = te_pred(r, f, t, fam, l)
                    lo, hi = cvplus(mu_k, k4, np.abs(z4 - mu4) / (sd4 + beta), np.array([mp[x] for x in g4]),
                                    np.array([mp[x] for x in g_s2[U["te"]]]), sd_k + beta)
                    d = R3.setdefault((part, l, t), store())
                    put(d, ri, U["te"], lo, hi, t)
        print(f"R3 repeat {r} done ({time.time() - T0:.0f}s)", flush=True)
    rows, srows = [], []
    for part, fam in (("a", "lob"), ("b", "hick")):
        names = LEV if part == "a" else HLEV
        for t, g, v in itertools.product(EL, GROUPS, (5, 9, 16, 23)):
            ls = [l for l in names if lv(l)[1] == v]
            if not ls:
                continue
            m = g_s2 == g
            cs, cn, isum = flat_pp([R3[(part, l, t)] for l in ls])
            rcs, rcn, risum = flat_pp([REF[(fam, l)][t] for l in ls])
            _, _, losum = flat_pp([LO[t] for _ in ls])
            cv, cl, chh = boot_r(cs, cn, g)
            rr = boot_r(isum, risum, g)
            lr = boot_r(isum, losum, g)
            rows.append(dict(part=part, element=t, g_s2=g, smc=v, n_soils=len(ls), coverage=cv, cov_lo=cl, cov_hi=chh,
                             reference_coverage=float(rcs[GRP[g]].sum() / rcn[GRP[g]].sum()),
                             median_width_mgkg=float(np.median(np.concatenate([R3[(part, l, t)]["w"][:, m].ravel() for l in ls]))),
                             reference_median_width_mgkg=float(np.median(np.concatenate([REF[(fam, l)][t]["w"][:, m].ravel() for l in ls]))),
                             is_ratio_reference=rr[0], is_ratio_reference_lo=rr[1], is_ratio_reference_hi=rr[2],
                             is_ratio_label_only=lr[0], is_ratio_label_only_lo=lr[1], is_ratio_label_only_hi=lr[2]))
            for l in ls:
                q = R3[(part, l, t)]
                srows.append(dict(part=part, element=t, g_s2=g, smc=v, soil=lv(l)[0], coverage=float(np.mean(q["cov"][:, m])),
                                  reference_coverage=float(np.mean(REF[(fam, l)][t]["cov"][:, m])),
                                  median_width_mgkg=float(np.median(q["w"][:, m]))))
    compare("r3_known_level", pd.DataFrame(rows), ["part", "element", "g_s2", "smc"])
    compare("r3_known_level_per_soil", pd.DataFrame(srows), ["part", "element", "g_s2", "smc", "soil"])

# ============================================================================ R4
IS2 = {}
if "r4" in DO or "r6" in DO:
    for c in CONDS:
        if "r4" in DO or c[0] == "hick":
            IS2[c[:2]] = is2(bundle(c[0], c[1]).masked["s2"], pair)
if "r4" in DO:
    from sklearn.ensemble import HistGradientBoostingClassifier

    def X192(nb):
        return np.hstack([nb.patch["prisma"][:, keep180], nb.masked["s2"]])

    X0 = X192(b)
    DET, thr_rows = {}, []
    for r, f in itertools.product(REPS, range(5)):
        U = FU[(r, f)]
        for g in GROUPS:
            m = g_s2[U["cal"]] == g
            rows, kk = U["cal"][m], U["k_of"][m]
            dd = np.empty(len(rows))
            for k in range(K):
                dd[kk == k] = Det().fit(X0[rows[kk != k]]).dist(X0[rows[kk == k]])
            thr = float(np.percentile(dd, 95))
            DET[(r, f, g)] = (Det().fit(X0[rows]), thr)
            thr_rows.append(dict(repeat=r, fold=f, g_s2=g, n_fit=len(rows), threshold=thr))
    compare("r4b_detector_thresholds", pd.DataFrame(thr_rows), ["repeat", "fold", "g_s2"])
    HG = {}
    for r, f in itertools.product(REPS, range(5)):
        tr = np.where(folds[r] != f)[0]
        w = A.cal_copies(b, tr, r, f)
        Xc = np.hstack([w["Hw"][:, keep180], w["Mw"]])
        X = np.vstack([X0[tr], Xc])
        HG[(r, f)] = HistGradientBoostingClassifier(random_state=0).fit(
            X, np.r_[np.zeros(len(tr)), np.ones(len(Xc))], sample_weight=np.r_[np.full(len(tr), len(Xc) / len(tr)), np.ones(len(Xc))])
    DETC, HGC = {}, {}
    for c in CONDS:
        X = X192(bundle(c[0], c[1]))
        det = np.zeros((len(REPS), N), bool)
        hg = np.full((len(REPS), N), np.nan)
        for ri, r in enumerate(REPS):
            for f in range(5):
                te = FU[(r, f)]["te"]
                for g in GROUPS:
                    rows = te[g_s2[te] == g]
                    dt, thr = DET[(r, f, g)]
                    det[ri, rows] = dt.dist(X[rows]) > thr
                if c[0] in ("obs", "lob", "hick"):
                    hg[ri, te] = HG[(r, f)].predict_proba(X[te])[:, 1] > 0.5
        DETC[c[:2]] = det
        if c[0] in ("obs", "lob", "hick"):
            HGC[c[:2]] = hg
    print(f"R4 detection done ({time.time() - T0:.0f}s)", flush=True)
    rows = []
    fa = {g: float(DETC[("obs", "-")][:, g_s2 == g].mean()) for g in GROUPS}
    for (fam, lvl, ct, soil, smc) in CONDS:
        for g in GROUPS:
            m = g_s2 == g
            det = DETC[(fam, lvl)][:, m]
            rec = dict(copy_type=ct, family=fam, level=lvl, soil=soil, smc=smc, g_s2=g, rows=det.size,
                       share_detected=float(det.mean()), false_alarm_real=fa[g])
            for t in EL:
                cov = REF[(fam, lvl)][t]["cov"][:, m]
                rec[f"{t}_coverage_undetected"] = float(cov[~det].mean()) if (~det).any() else np.nan
                rec[f"{t}_coverage_all"] = float(cov.mean())
            rec["n_undetected"] = int((~det).sum())
            rows.append(rec)
    Rb = pd.DataFrame(rows)
    compare("r4b_detection", Rb, ["copy_type", "family", "level", "soil", "smc", "g_s2"])
    lab = Rb[(Rb.g_s2 == "s2_full") & Rb.family.isin(["lob", "hick"]) & (Rb.smc == 5)].share_detected.values
    med = float(np.median(lab))
    word = "detected" if med >= 0.8 - TIE else ("partly detected" if med >= 0.2 - TIE else "not detected")
    compare("r4b_summary_fullmask_5vol", pd.DataFrame([dict(n_soils=len(lab), median_share_detected=med, min_share=float(lab.min()),
                                                            max_share=float(lab.max()), label=word)]), ["n_soils"])
    # (c) scenes
    rng = np.random.default_rng(200_001)
    fl = [(r, f) for r in REPS for f in range(5)]
    srows = []
    for g in GROUPS:
        sc = []
        for _ in range(2000):
            r, f = fl[int(rng.integers(0, len(fl)))]
            te = FU[(r, f)]["te"]
            sc.append((REPS.index(r), rng.choice(te[g_s2[te] == g], size=50, replace=False)))
        real = np.array([DETC[("obs", "-")][i, p].sum() for i, p in sc])
        thr = float(np.percentile(real, 95))
        for (fam, lvl, ct, soil, smc) in CONDS:
            cnt = np.array([DETC[(fam, lvl)][i, p].sum() for i, p in sc])
            srows.append(dict(copy_type=ct, family=fam, level=lvl, soil=soil, smc=smc, g_s2=g, scene_threshold=thr,
                              share_scenes_flagged=float((cnt > thr).mean()), mean_detected_per_scene=float(cnt.mean())))
    compare("r4c_scenes", pd.DataFrame(srows), ["copy_type", "family", "level", "soil", "smc", "g_s2"])
    hrows = []
    for (fam, lvl, ct, soil, smc) in CONDS:
        if (fam, lvl) in HGC:
            for g in GROUPS:
                hrows.append(dict(copy_type=ct, family=fam, level=lvl, soil=soil, smc=smc, g_s2=g,
                                  share_detected=float(np.nanmean(HGC[(fam, lvl)][:, g_s2 == g])),
                                  false_alarm_real=float(np.nanmean(HGC[("obs", "-")][:, g_s2 == g]))))
    compare("r4d_classifier_exploratory", pd.DataFrame(hrows), ["copy_type", "family", "level", "soil", "smc", "g_s2"])
    # (a) inside / outside and flags: thresholds recomputed here
    extra("R4 input: own I_S2 of the saved conditions vs analysis_v08_a3b.lob_index",
          max(float(np.nanmax(np.abs(IS2[c] - CI[c]["I_S2"]))) for c in IS2 if c in CI), sum(1 for c in IS2 if c in CI))
    bt = D.test_bundle()
    gt = D.groups_of(bt)
    Is_te = is2(bt.masked["s2"], pair)
    SD = {}
    for r, f in itertools.product(REPS, range(5)):
        U = FU[(r, f)]
        for t in EL:
            for fam, l, src, sx in ([("obs", "-", U["full"], "")] + [("moisture", m, U["full"], f"@moisture@{m}") for m in M_ALL]
                                    + [("km", k, U["full"], f"@km@{k}") for k in K_ALL]
                                    + [("lob", l, U["LF"], f"@lob@{l}") for l in LEV]):
                SD.setdefault((fam, l, t), np.full((3, N), np.nan))[r, U["te"]] = src[f"{t}__sd_te{sx}"]
    TU = [np.load(D.TEST_UNITS / f"B__r{r}f{f}__test.npz") for r, f in itertools.product(REPS, range(5))]
    TH = {}
    for g in GROUPS:
        TH[("I_S2", g)] = np.percentile(np.concatenate([IS2[("obs", "-")][g_s2 == g], Is_te[gt == g]]), [1, 99])
        for t in EL:
            TH[(t, g)] = np.percentile(np.concatenate([np.tile(SD[("obs", "-", t)][:, g_s2 == g].ravel(), 5),
                                                       np.concatenate([u[f"{t}__sd"][gt == g] for u in TU])]), [1, 99])
    arows = []
    for (fam, lvl, ct, soil, smc) in CONDS:
        if fam == "obs":
            continue
        v = IS2[(fam, lvl)]
        for t, g in itertools.product(EL, GROUPS):
            m = g_s2 == g
            p1, p99 = TH[("I_S2", g)]
            with np.errstate(invalid="ignore"):
                ins = np.tile(((v >= p1) & (v <= p99))[m], (3, 1))
            cov = REF[(fam, lvl)][t]["cov"][:, m].astype(bool)
            sp = {"inside_vs_outside": ins}
            if fam in ("moisture", "km", "lob"):
                with np.errstate(invalid="ignore"):
                    flag = (v > p99)[None, :] | (SD[(fam, lvl, t)] > TH[(t, g)][1])
                sp["unflagged_vs_flagged"] = ~flag[:, m]
            for split, aa in sp.items():
                ni, no = int(aa.sum()), int((~aa).sum())
                ci_ = float(cov[aa].mean()) if ni else np.nan
                co_ = float(cov[~aa].mean()) if no else np.nan
                comp = ni >= 100 and no >= 100
                arows.append(dict(split=split, copy_type=ct, family=fam, level=lvl, soil=soil, smc=smc, element=t, g_s2=g,
                                  rows_in=ni, rows_out=no, coverage_in=ci_, coverage_out=co_, compared=comp,
                                  lower_coverage_in=bool(comp and ci_ < co_), note=np.nan))
            if fam not in ("moisture", "km", "lob"):
                arows.append(dict(split="unflagged_vs_flagged", copy_type=ct, family=fam, level=lvl, soil=soil, smc=smc, element=t,
                                  g_s2=g, rows_in=0, rows_out=0, coverage_in=np.nan, coverage_out=np.nan, compared=False,
                                  lower_coverage_in=False, note="not available: no outer-model sigma-hat on these copies"))
    Ra = pd.DataFrame(arows)
    compare("r4a_strata", Ra, ["split", "copy_type", "family", "level", "soil", "smc", "element", "g_s2"])
    summ = [dict(split=s, copy_type=c, strata=len(q), compared=int(q.compared.sum()), lower_coverage_in=int(q.lower_coverage_in.sum()))
            for (s, c), q in Ra.groupby(["split", "copy_type"])]
    compare("r4a_summary", pd.DataFrame(summ), ["split", "copy_type"])

# ============================================================================ R5
if "r5" in DO:
    rows = []
    for (fam, lvl, ct, soil, smc) in CONDS:
        if fam not in ("obs", "moisture", "km", "lob"):
            continue
        for t in EL:
            per = {}
            for r in REPS:
                err, sig = np.full(N, np.nan), np.full(N, np.nan)
                for f in range(5):
                    U = FU[(r, f)]
                    src, sx = (U["LF"], f"@lob@{lvl}") if fam == "lob" else (U["full"], "" if fam == "obs" else f"@{fam}@{lvl}")
                    err[U["te"]] = (zt(ymg[t][U["te"]], t) - src[f"{t}__mu_te{sx}"]) ** 2
                    sig[U["te"]] = src[f"{t}__sd_te{sx}"]
                for sub in ("all",) + GROUPS:
                    m = np.ones(N, bool) if sub == "all" else g_s2 == sub
                    e, s = err[m], sig[m]
                    rg = np.random.default_rng(1000 * r)
                    rnd = np.mean([1 - removed_share(rg.permutation(len(e)).astype(float), e) for _ in range(200)])
                    for nm, val in (("sigma", removed_share(s, e)), ("random", 1 - rnd), ("oracle", removed_share(e, e))):
                        per.setdefault((sub, nm), []).append(val)
            for (sub, nm), v in per.items():
                rows.append(dict(copy_type=ct, family=fam, level=lvl, soil=soil, smc=smc, element=t, subset=sub, ranking=nm,
                                 removed_at_20_mean=float(np.mean(v)), removed_at_20_sd=float(np.std(v, ddof=1)), repeats=len(v)))
    compare("r5_budget_wet", pd.DataFrame(rows), ["copy_type", "family", "level", "soil", "smc", "element", "subset", "ranking"])

# ============================================================================ R6
if "r6" in DO:
    def m1_groups(v4, g4):
        edges, mp = {}, {}
        for g in sorted(set(g4)):
            mm = g4 == g
            edges[g] = np.quantile(v4[mm], [1 / 3, 2 / 3])
            bn = (v4[mm] > edges[g][0]).astype(int) + (v4[mm] > edges[g][1]).astype(int)
            mp.update(merge(np.array([f"{g}|{i}" for i in bn]), [f"{g}|{i}" for i in range(3)]))
        return edges, mp

    def m1_lab(v, g, edges, mp):
        out = []
        for vi, gi in zip(v, g):
            e = edges[gi]
            out.append(mp[f"{gi}|{int(vi > e[0]) + int(vi > e[1])}"])
        return np.array(out)

    M6 = {}
    for ri, r in enumerate(REPS):
        for f in range(5):
            Dd = AV.fold_data(ctx, r, f)
            U = FU[(r, f)]
            cal, te, k_of = U["cal"], U["te"], U["k_of"]
            assert np.array_equal(cal, Dd["cal"]) and np.array_equal(te, Dd["te"])
            cat = lambda key, src: np.concatenate([u[key] for u in src])     # noqa: E731
            for t in EL:
                z = zt(ymg[t][cal], t)
                muS = np.stack([cat(f"{t}__mu_cal", U["inner"])] + [cat(f"{t}__mu_c{c}", Dd["CU"]) for c in range(3)]
                               + [cat(f"{t}__mu_cal@lob@{l}", U["P1"]) for l in LEV])
                sdS = np.stack([cat(f"{t}__sd_cal", U["inner"])] + [cat(f"{t}__sd_c{c}", Dd["CU"]) for c in range(3)]
                               + [cat(f"{t}__sd_cal@lob@{l}", U["P1"]) for l in LEV])
                vS = np.stack([o["I_S2"] * IS2.get(("obs", "-"), is2(b.masked["s2"], pair))[cal]]
                              + [o["I_S2"] * v for v in Dd["iw"]["I_S2"]] + [o["I_S2"] * CI[("lob", l)]["I_S2"][cal] for l in LEV])
                beta = 0.1 * float(np.median(sdS[0]))
                Ra7 = (np.abs(z[None, :] - muS) / (sdS + beta)).max(0)
                ns = muS.shape[0]
                g4, k4, z4 = np.tile(g_s2[cal], ns), np.tile(k_of, ns), np.tile(z, ns)
                mu4, sd4, v4 = muS.ravel(), sdS.ravel(), vS.ravel()
                bm = 0.1 * float(np.median(sd4))
                edges, mp = m1_groups(v4, g4)
                cg1 = m1_lab(v4, g4, edges, mp)
                R1m = np.abs(z4 - mu4) / (sd4 + bm)
                for l in HLEV:
                    mu_k, sd_k = te_pred(r, f, t, "hick", l)
                    tb = m1_lab(o["I_S2"] * IS2[("hick", l)][te], g_s2[te], edges, mp)
                    for meth, (lo, hi) in (("A7a_all", cvplus(mu_k, k_of, Ra7, U["cg"], U["tg"], sd_k + beta)),
                                           ("M1_IS2_all", cvplus(mu_k, k4, R1m, cg1, tb, sd_k + bm))):
                        put(M6.setdefault((meth, l, t), store()), ri, te, lo, hi, t)
            print(f"R6 r{r}f{f} done ({time.time() - T0:.0f}s)", flush=True)
    per = []
    for (meth, l, t), d in M6.items():
        s, v = lv(l)
        ref = REF[("hick", l)][t]
        for g in GROUPS:
            m = g_s2 == g
            per.append(dict(method=meth, element=t, group=g, soil=s, smc=v, coverage=float(np.mean(d["cov"][:, m].mean(1))),
                            reference_coverage=float(np.mean(ref["cov"][:, m].mean(1))),
                            width_rel_reference=float(np.median(d["w"][:, m]) / np.median(ref["w"][:, m])),
                            is_ratio_reference=float(d["isc"][:, m].sum() / ref["isc"][:, m].sum()),
                            is_ratio_label_only=float(d["isc"][:, m].sum() / LO[t]["isc"][:, m].sum())))
    PS = pd.DataFrame(per)
    compare("r6_per_soil_level", PS, ["method", "element", "group", "soil", "smc"])

    def bmed(v):
        idx = np.random.default_rng(200_002).integers(0, len(v), size=(NB, len(v)))
        lo_, hi_ = np.percentile(np.median(v[idx], axis=1), [2.5, 97.5])
        return float(np.median(v)), float(lo_), float(hi_)

    rows = []
    for meth, t, g, v in itertools.product(("A7a_all", "M1_IS2_all"), EL, GROUPS, (5, 9, 16, 23)):
        q = PS[(PS.method == meth) & (PS.element == t) & (PS.group == g) & (PS.smc == v)]
        md_, lo_, hi_ = bmed(q.coverage.values)
        rows.append(dict(method=meth, element=t, group=g, smc=v, n_soils=len(q), median_coverage=md_, boot_lo=lo_, boot_hi=hi_,
                         label="below" if hi_ < 0.9 - TIE else ("above" if lo_ > 0.9 + TIE else "contains 0.90"),
                         reference_median_coverage=float(np.median(q.reference_coverage.values)),
                         median_width_rel_reference=float(np.median(q.width_rel_reference.values)),
                         median_is_ratio_reference=float(np.median(q.is_ratio_reference.values)),
                         median_is_ratio_label_only=float(np.median(q.is_ratio_label_only.values))))
    compare("r6_cells", pd.DataFrame(rows), ["method", "element", "group", "smc"])

# ============================================================================ R7
if "r7" in DO:
    P = b.patch["prisma"]
    fixed = sorted(int(x) for x in PRISMA_DROP_AUDIT)

    def rule(Pm):
        med = np.median(Pm, axis=0)
        fl_ = [j for j in range(Pm.shape[1]) if med[j] < 0.05]
        return [j for j in fl_ if j != 1], fl_, med

    rem, flg, _ = rule(P)
    rows = [dict(repeat="all", fold="all", n_plots=N, n_removed=len(rem),
                 added=",".join(map(str, sorted(set(rem) - set(fixed)))) or "-",
                 missing=",".join(map(str, sorted(set(fixed) - set(rem)))) or "-", band1_flagged=1 in flg, band1_kept=1 not in rem)]
    for r, f in itertools.product(REPS, range(5)):
        tr = np.where(folds[r] != f)[0]
        rem, flg, med = rule(P[tr])
        near = np.argsort(np.abs(med - 0.05))[:3]
        rows.append(dict(repeat=r, fold=f, n_plots=len(tr), n_removed=len(rem),
                         added=",".join(map(str, sorted(set(rem) - set(fixed)))) or "-",
                         missing=",".join(map(str, sorted(set(fixed) - set(rem)))) or "-", band1_flagged=1 in flg,
                         band1_kept=1 not in rem, closest_bands_to_threshold=",".join(f"{j}:{med[j]:.4f}" for j in near)))
    compare("r7_band_rule_per_fold", pd.DataFrame(rows), ["repeat", "fold"])

# ============================================================================ end
CK = pd.DataFrame(CH)
CK.to_csv(OUT / "rechecks.csv", index=False)
done = sorted(p.stem for p in AN.glob("r*.csv"))
covered = sorted(c["table"] for c in CH if c["table"] in done)
s = (f"A10 independent re-check of {AN.name}: {int(CK.passed.sum())}/{len(CK)} checks passed; tables covered "
     f"{len(covered)}/{len(done)}; {int(CK['values'].sum())} values; worst |diff| {CK.max_abs_diff.max():.2e}; "
     f"{time.time() - T0:.0f}s")
(OUT / "run_summary.txt").write_text(s + "\n", encoding="utf-8")
(OUT / "meta.json").write_text(json.dumps(dict(an=str(AN), parts=DO, checks=CH, tables_in_analysis=done, seconds=time.time() - T0),
                                          indent=1, default=str), encoding="utf-8")
print(s)
if not CK.passed.all() or (set(DO) == set(PARTS) and covered != done):
    raise SystemExit(1)
