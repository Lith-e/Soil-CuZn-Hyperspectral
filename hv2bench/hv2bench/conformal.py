"""v0.4: conformal prediction intervals (PREREGISTRATION.md items 3, 4, 11).

All interval maths runs in the benchmark's TARGET SPACE z: log(mg/kg) for Cu, Zn, Fe, S and raw mg/kg
for B, Mn (LOG_TARGETS in models_classical.py). Intervals are back-transformed to mg/kg at the end.
Base models trained on raw mg/kg (the in-fold Hype-Spectral, tuned ExtraTrees) are used unchanged:
target-space prediction = log(model output); per-tree predictions are log-transformed before sigma-hat
and tree quantiles (PREREGISTRATION.md item 3, fixed before tagging).

Methods (alpha = miscoverage, e.g. 0.1 for 90%):
  none          alpha/2 and 1-alpha/2 quantiles of per-tree predictions (no calibration)
  split         split conformal, absolute residuals (Lei et al. 2018, doi:10.1080/01621459.2017.1307116)
  cqr           split conformalised quantile regression (Romano et al. 2019, arXiv:1905.03222)
  cvplus        CV+ (Barber et al. 2021, doi:10.1214/20-AOS1965, section 3)
  cvplus_norm   CV+ with scores |y - mu| / (sigma + beta)
  mondrian_*    the CV+ variants, calibrated per group (Vovk 2013, doi:10.1007/s10994-013-5355-6)

Order statistics follow Barber et al. 2021: lower = floor(alpha (n+1))-th smallest, upper =
ceil((1-alpha)(n+1))-th smallest; an index outside 1..n gives an infinite bound.
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np
from scipy.stats import beta as beta_dist

from . import TARGETS
from .models_classical import LOG_TARGETS, HS_ORDER, HypeSpectral, SkModel

ALPHAS = (0.2, 0.1)
MIN_GROUP_CAL = 150  # PREREGISTRATION.md item 4: smaller calibration groups are merged


# ----------------------------------------------------------------------------- target space
def is_log(t: str) -> bool:
    return t in LOG_TARGETS


def to_target(y, t: str):
    y = np.asarray(y, float)
    return np.log(y) if is_log(t) else y


def from_target(z, t: str):
    z = np.asarray(z, float)
    if not is_log(t):
        return z
    with np.errstate(over="ignore"):
        return np.exp(z)  # exp(+-inf) = inf / 0, so infinite bounds stay infinite / zero


# ----------------------------------------------------------------------------- order statistics
def _frac(a: float) -> Fraction:
    return Fraction(a).limit_denominator(10 ** 6)  # 0.1 -> 1/10 exactly, avoids float ceil/floor errors


def k_lower(n: int, alpha: float) -> int:
    """floor(alpha (n+1)), exact for decimal alphas."""
    return int((_frac(alpha) * (n + 1)).__floor__())


def k_upper(n: int, alpha: float) -> int:
    """ceil((1-alpha)(n+1)), exact for decimal alphas."""
    return int(((1 - _frac(alpha)) * (n + 1)).__ceil__())


def _kth_smallest(v: np.ndarray, k: int, axis=0):
    """k-th smallest (1-based) along axis; -inf if k < 1, +inf if k > n."""
    n = v.shape[axis]
    if k < 1:
        return np.full(np.delete(v.shape, axis), -np.inf) if v.ndim > 1 else -np.inf
    if k > n:
        return np.full(np.delete(v.shape, axis), np.inf) if v.ndim > 1 else np.inf
    return np.take(np.partition(v, k - 1, axis=axis), k - 1, axis=axis)


# ----------------------------------------------------------------------------- interval methods
def tree_interval(Ztrees: np.ndarray, alpha: float):
    """Ztrees: (n_trees, m) per-tree predictions in target space."""
    lo, hi = np.quantile(Ztrees, [alpha / 2, 1 - alpha / 2], axis=0)
    return lo, hi


def split_interval(mu_cal, z_cal, mu_te, alpha):
    R = np.abs(np.asarray(z_cal) - np.asarray(mu_cal))
    q = _kth_smallest(R, k_upper(len(R), alpha))
    return mu_te - q, mu_te + q


def cqr_interval(qlo_cal, qhi_cal, z_cal, qlo_te, qhi_te, alpha):
    E = np.maximum(qlo_cal - z_cal, z_cal - qhi_cal)
    Q = _kth_smallest(E, k_upper(len(E), alpha))
    return qlo_te - Q, qhi_te + Q


def cvplus_interval(mu_te_k, k_of_cal, R, alpha, scale_te_k=None):
    """CV+ bounds for m test points.

    mu_te_k:    (K, m) test predictions of each inner model (fitted without inner fold k)
    k_of_cal:   (n,) inner fold of each calibration point
    R:          (n,) calibration scores |z_i - mu_{-k(i)}(x_i)|, divided by the scale if normalised
    scale_te_k: (K, m) optional sigma_{-k}(x) + beta for normalised scores
    """
    M = mu_te_k[k_of_cal]                                   # (n, m)
    D = R[:, None] if scale_te_k is None else R[:, None] * scale_te_k[k_of_cal]
    n = len(R)
    lo = _kth_smallest(M - D, k_lower(n, alpha), axis=0)
    hi = _kth_smallest(M + D, k_upper(n, alpha), axis=0)
    return lo, hi


def merge_groups(cal_labels, order, min_size=MIN_GROUP_CAL):
    """Merge rule (PREREGISTRATION.md item 4). `order` lists the groups so that neighbours are adjacent.
    While a group has fewer than min_size calibration points, it is merged into its neighbour (the
    previous group in `order`, or the next one for the first group). Returns {label: merged label}."""
    blocks = [[g] for g in order]
    while len(blocks) > 1:
        sizes = [int(np.isin(cal_labels, b).sum()) for b in blocks]
        i = int(np.argmin(sizes))
        if sizes[i] >= min_size:
            break
        j = i - 1 if i > 0 else 1
        lo, hi = sorted((i, j))
        blocks[lo] = blocks[lo] + blocks[hi]
        del blocks[hi]
    return {g: "+".join(b) for b in blocks for g in b}


def mondrian_cvplus(mu_te_k, k_of_cal, R, alpha, cal_g, te_g, scale_te_k=None):
    lo, hi = np.empty(mu_te_k.shape[1]), np.empty(mu_te_k.shape[1])
    for g in np.unique(te_g):
        ci, ti = cal_g == g, te_g == g
        s = None if scale_te_k is None else scale_te_k[:, ti]
        lo[ti], hi[ti] = cvplus_interval(mu_te_k[:, ti], k_of_cal[ci], R[ci], alpha, s)
    return lo, hi


# ----------------------------------------------------------------------------- metrics
def clopper_pearson(k: int, n: int, level=0.95):
    a = (1 - level) / 2
    lo = 0.0 if k == 0 else float(beta_dist.ppf(a, k, n - k + 1))
    hi = 1.0 if k == n else float(beta_dist.ppf(1 - a, k + 1, n - k))
    return lo, hi


def winkler(lo, hi, z, alpha):
    """Interval score (Winkler 1972, doi:10.1080/01621459.1972.10481224); lower is better."""
    return (hi - lo) + (2 / alpha) * np.maximum(lo - z, 0) + (2 / alpha) * np.maximum(z - hi, 0)


def sparsification(u, err, fracs):
    """Mean error of the points kept after removing the fraction `fracs` with the highest u.
    Ties in u are removed proportionally (expected value), so constant u gives a flat curve."""
    u, err = np.asarray(u, float), np.asarray(err, float)
    n = len(err)
    vals, inv = np.unique(-u, return_inverse=True)       # blocks in order of decreasing u
    bsum = np.bincount(inv, weights=err, minlength=len(vals))
    bcnt = np.bincount(inv, minlength=len(vals)).astype(float)
    C, S = np.concatenate([[0], np.cumsum(bcnt)]), np.concatenate([[0], np.cumsum(bsum)])
    r = np.floor(np.asarray(fracs) * n)
    b = np.clip(np.searchsorted(C, r, side="left") - 1, 0, len(vals) - 1)
    removed = S[b] + (r - C[b]) * bsum[b] / bcnt[b]
    return (S[-1] - removed) / (n - r)


def ause(u, err, fracs=np.arange(0, 1.0, 0.02)):
    """Area under the sparsification error (Ilg et al. 2018, doi:10.1007/978-3-030-01234-2_40):
    curve(u) - curve(oracle = err itself), both divided by the mean error of all points."""
    base = float(np.mean(err))
    if base <= 0:
        return np.nan
    c = sparsification(u, err, fracs) / base
    o = sparsification(err, err, fracs) / base
    return float(np.trapezoid(c - o, fracs))


def interval_metrics(lo, hi, z, t, alpha, u_rank, err):
    """One row of metrics. lo/hi/z in target space; u_rank ranks points for AUSE; err = squared error."""
    n = len(z)
    cov = (lo <= z) & (z <= hi)
    k = int(cov.sum())
    ci = clopper_pearson(k, n)
    lo_y, hi_y, y = from_target(lo, t), from_target(hi, t), from_target(z, t)
    w, wy = hi - lo, hi_y - lo_y
    return dict(n=n, covered=k, coverage=k / n, cov_ci_lo=ci[0], cov_ci_hi=ci[1],
                cov_mgkg=float(((lo_y <= y) & (y <= hi_y)).mean()),
                width_mean=float(np.mean(w)), width_median=float(np.median(w)),
                width_mgkg_mean=float(np.mean(wy)), width_mgkg_median=float(np.median(wy)),
                winkler=float(np.mean(winkler(lo, hi, z, alpha))),
                winkler_mgkg=float(np.mean(winkler(lo_y, hi_y, y, alpha))),
                ause=ause(u_rank, err) if n >= 10 else np.nan,
                n_inf=int((~np.isfinite(w)).sum()))


# ----------------------------------------------------------------------------- base-model adapters
def _per_tree(est, X) -> np.ndarray:
    X32 = np.ascontiguousarray(X, dtype=np.float32)  # what ExtraTreesRegressor.predict does internally
    return np.stack([t.predict(X32, check_input=False) for t in est.estimators_])


def _elements(model):
    """Yields (element, estimator, feature function) for each element of a fitted base model."""
    if isinstance(model, HypeSpectral):
        for wi, t in enumerate(HS_ORDER):
            if wi not in model.models:   # v0.8: element not fitted (HypeSpectralInFold(elements=...))
                continue

            def feats(b, idx, wi=wi):
                hsi, msi = model._raw(b, idx)
                return model.design(hsi, msi, wi)[:, model.sel[wi]]
            yield t, model.models[wi], feats
    elif isinstance(model, SkModel):
        for j, t in enumerate(TARGETS):
            est = model.models[j] if model.per_target else None
            yield t, est, (lambda b, idx: model._X(b, idx))
    else:
        raise TypeError(f"unsupported base model {type(model).__name__}")


def base_outputs(model, b, idx, tree_q=None) -> dict:
    """Predictions of a fitted base model on rows idx.

    Returns {element: {"raw": mg/kg, "mu": target space, "sd": sigma-hat (NaN without trees),
                       "q": tree quantiles at tree_q levels (only if tree_q given)}}.
    """
    P = model.predict(b, idx)
    out = {}
    for t, est, feats in _elements(model):
        j = TARGETS.index(t)
        raw = P[:, j]
        d = {"raw": raw, "mu": to_target(np.maximum(raw, 1e-12) if is_log(t) else raw, t)}
        trees = getattr(est, "estimators_", None)
        if trees is not None and len(trees) > 1:
            T = _per_tree(est, feats(b, idx))
            if not np.allclose(T.mean(0), raw, rtol=1e-6, atol=1e-9):
                raise AssertionError(f"{t}: mean of per-tree predictions != model prediction")
            Tz = to_target(np.maximum(T, 1e-12), t) if is_log(t) else T
            d["sd"] = Tz.std(0)
            if tree_q is not None:
                d["q"] = np.quantile(Tz, tree_q, axis=0)
        else:
            d["sd"] = np.full(len(idx), np.nan)
        out[t] = d
    return out


def final_features(model, b, idx) -> dict:
    """The base model's final per-element feature matrix (CQR input)."""
    return {t: feats(b, idx) for t, _, feats in _elements(model)}
