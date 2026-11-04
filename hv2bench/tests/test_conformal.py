"""v0.4 Task 1 tests for hv2bench/conformal.py (ridge base, synthetic data).

    python hv2bench/tests/test_conformal.py      (exit code 0 = all pass; also runs under pytest)

1. Coverage: heteroscedastic data, n = 2,000 (1,500 train/calibration + 500 test), 200 replicates:
   mean coverage of split, CV+ (K = 5) and normalised CV+ within +-1.5% of nominal (80% and 90%).
   CQR (HistGradientBoosting quantiles) checked the same way on 100 replicates.
2. Mondrian: two groups with noise SD 0.2 and 1.0: global CV+ under-covers the noisy group by more than
   3 points, Mondrian CV+ covers both groups within +-1.5%.
3. CV+ order statistics at small n match a brute-force implementation with exact rational indices.
4. Back-transform: coverage in log space equals coverage in mg/kg exactly.
5. Merge rule and AUSE sanity checks.
"""
import sys
from fractions import Fraction
from math import ceil, floor
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import conformal as C  # noqa: E402

ALPHAS = (0.2, 0.1)
TOL = 0.015


def make_data(rng, n, p=5, noisy_group=False):
    X = rng.uniform(-1, 1, (n, p))
    w = np.linspace(1, 0.2, p)
    if noisy_group:  # two groups, noise SD 0.2 and 1.0
        g = (rng.random(n) < 0.5).astype(int)
        sd = np.where(g == 1, 1.0, 0.2)
    else:            # heteroscedastic: SD grows with |x0|
        g = np.zeros(n, int)
        sd = 0.1 + 0.9 * np.abs(X[:, 0])
    y = X @ w + 0.5 * X[:, 1] ** 2 + rng.normal(0, 1, n) * sd
    return X, y, sd, g


def kfold_ids(n, K, rng):
    return rng.permutation(np.arange(n) % K)


def cvplus_parts(X, y, Xte, K, rng, scale=None, scale_te=None):
    k_of = kfold_ids(len(y), K, rng)
    mu_te, R = np.empty((K, len(Xte))), np.empty(len(y))
    for k in range(K):
        m = Ridge(1.0).fit(X[k_of != k], y[k_of != k])
        mu_te[k] = m.predict(Xte)
        R[k_of == k] = np.abs(y[k_of == k] - m.predict(X[k_of == k]))
    if scale is not None:
        R = R / scale
        scale_te = np.broadcast_to(scale_te, mu_te.shape)
    return mu_te, k_of, R, scale_te


def test_coverage_split_cvplus(n_rep=200):
    rng = np.random.default_rng(0)
    cov = {(m, a): [] for m in ("split", "cvplus", "cvplus_norm") for a in ALPHAS}
    for _ in range(n_rep):
        X, y, sd, _ = make_data(rng, 2000)
        tr, te = np.arange(1500), np.arange(1500, 2000)
        # split: 80/20 inside the 1,500 training points
        perm = rng.permutation(tr)
        fit, cal = perm[:1200], perm[1200:]
        m = Ridge(1.0).fit(X[fit], y[fit])
        mu_cal, mu_te = m.predict(X[cal]), m.predict(X[te])
        # CV+ (absolute and normalised with the true SD as the scale, a fixed function of x)
        parts = cvplus_parts(X[tr], y[tr], X[te], 5, rng)
        parts_n = cvplus_parts(X[tr], y[tr], X[te], 5, rng, scale=sd[tr], scale_te=sd[te])
        for a in ALPHAS:
            for name, (lo, hi) in (("split", C.split_interval(mu_cal, y[cal], mu_te, a)),
                                   ("cvplus", C.cvplus_interval(*parts[:3], a)),
                                   ("cvplus_norm", C.cvplus_interval(*parts_n[:3], a, parts_n[3]))):
                cov[(name, a)].append(np.mean((lo <= y[te]) & (y[te] <= hi)))
    for (name, a), v in cov.items():
        mc = float(np.mean(v))
        print(f"  {name:12s} nominal {1 - a:.2f}  mean coverage {mc:.4f}")
        assert abs(mc - (1 - a)) <= TOL, f"{name} alpha={a}: coverage {mc:.4f}"


def test_coverage_cqr(n_rep=100):
    rng = np.random.default_rng(1)
    cov = {a: [] for a in ALPHAS}
    for _ in range(n_rep):
        X, y, _, _ = make_data(rng, 2000)
        perm = rng.permutation(1500)
        fit, cal, te = perm[:1200], perm[1200:], np.arange(1500, 2000)
        for a in ALPHAS:
            q = [HistGradientBoostingRegressor(loss="quantile", quantile=qq, random_state=0).fit(X[fit], y[fit])
                 for qq in (a / 2, 1 - a / 2)]
            lo, hi = C.cqr_interval(q[0].predict(X[cal]), q[1].predict(X[cal]), y[cal],
                                    q[0].predict(X[te]), q[1].predict(X[te]), a)
            cov[a].append(np.mean((lo <= y[te]) & (y[te] <= hi)))
    for a, v in cov.items():
        mc = float(np.mean(v))
        print(f"  {'cqr':12s} nominal {1 - a:.2f}  mean coverage {mc:.4f}")
        assert abs(mc - (1 - a)) <= TOL, f"cqr alpha={a}: coverage {mc:.4f}"


def test_mondrian(n_rep=200):
    rng = np.random.default_rng(2)
    res = {(m, a, g): [] for m in ("global", "mondrian") for a in ALPHAS for g in (0, 1)}
    for _ in range(n_rep):
        X, y, _, g = make_data(rng, 2000, noisy_group=True)
        tr, te = np.arange(1500), np.arange(1500, 2000)
        mu_te, k_of, R, _ = cvplus_parts(X[tr], y[tr], X[te], 5, rng)
        for a in ALPHAS:
            for name, (lo, hi) in (("global", C.cvplus_interval(mu_te, k_of, R, a)),
                                   ("mondrian", C.mondrian_cvplus(mu_te, k_of, R, a, g[tr], g[te]))):
                c = (lo <= y[te]) & (y[te] <= hi)
                for gg in (0, 1):
                    res[(name, a, gg)].append(c[g[te] == gg].mean())
    for a in ALPHAS:
        glob_noisy = float(np.mean(res[("global", a, 1)]))
        print(f"  alpha {a}: global quiet {np.mean(res[('global', a, 0)]):.4f} noisy {glob_noisy:.4f} | "
              f"mondrian quiet {np.mean(res[('mondrian', a, 0)]):.4f} noisy {np.mean(res[('mondrian', a, 1)]):.4f}")
        assert glob_noisy < (1 - a) - 0.03, "global intervals should under-cover the noisy group"
        for gg in (0, 1):
            mc = float(np.mean(res[("mondrian", a, gg)]))
            assert abs(mc - (1 - a)) <= TOL, f"mondrian group {gg} alpha={a}: {mc:.4f}"


def _brute_cvplus(mu_te_k, k_of, R, alpha, scale_te_k=None):
    n = len(R)
    klo = floor(Fraction(str(alpha)) * (n + 1))
    khi = ceil((1 - Fraction(str(alpha))) * (n + 1))
    lo, hi = [], []
    for j in range(mu_te_k.shape[1]):
        s = [1.0] * n if scale_te_k is None else [scale_te_k[k_of[i], j] for i in range(n)]
        lv = sorted(mu_te_k[k_of[i], j] - R[i] * s[i] for i in range(n))
        hv = sorted(mu_te_k[k_of[i], j] + R[i] * s[i] for i in range(n))
        lo.append(-np.inf if klo < 1 else lv[klo - 1])
        hi.append(np.inf if khi > n else hv[khi - 1])
    return np.array(lo), np.array(hi)


def test_cvplus_small_n():
    # hand-checked indices
    assert (C.k_lower(9, 0.2), C.k_upper(9, 0.2)) == (2, 8)
    assert (C.k_lower(19, 0.1), C.k_upper(19, 0.1)) == (2, 18)
    assert (C.k_lower(5, 0.1), C.k_upper(5, 0.1)) == (0, 6)          # both bounds infinite
    assert (C.k_lower(39, 0.05), C.k_upper(39, 0.05)) == (2, 38)
    rng = np.random.default_rng(3)
    for n in range(1, 41):
        for a in (0.05, 0.1, 0.2, 0.3):
            K = min(5, n)
            k_of = np.arange(n) % K
            mu_te = rng.normal(size=(K, 4))
            R = np.abs(rng.normal(size=n))
            sc = np.abs(rng.normal(size=(K, 4))) + 0.1
            for s in (None, sc):
                got = C.cvplus_interval(mu_te, k_of, R, a, s)
                exp = _brute_cvplus(mu_te, k_of, R, a, s)
                assert np.array_equal(got[0], exp[0]) and np.array_equal(got[1], exp[1]), (n, a)
    # n = 5, alpha = 0.1: both bounds infinite
    lo, hi = C.cvplus_interval(np.zeros((5, 2)), np.arange(5), np.ones(5), 0.1)
    assert np.all(np.isneginf(lo)) and np.all(np.isposinf(hi))
    print("  CV+ order statistics match brute force for n = 1..40, 4 alphas, with and without scale")


def test_backtransform():
    rng = np.random.default_rng(4)
    for t in ("Cu", "Zn", "B"):
        y = np.exp(rng.normal(1, 0.6, 5000))
        z = C.to_target(y, t)
        mu = z + rng.normal(0, 0.5, len(z))
        w = np.abs(rng.normal(0.6, 0.3, len(z)))
        lo, hi = mu - w, mu + w
        lo[:20], hi[20:40] = -np.inf, np.inf
        cz = (lo <= z) & (z <= hi)
        lo_y, hi_y = C.from_target(lo, t), C.from_target(hi, t)
        cy = (lo_y <= y) & (y <= hi_y)
        assert np.array_equal(cz, cy), t
        m = C.interval_metrics(lo, hi, z, t, 0.1, w, (z - mu) ** 2)
        assert m["coverage"] == m["cov_mgkg"], t
    print("  coverage identical in target space and mg/kg (Cu, Zn log; B raw)")


def test_merge_rule():
    cal = np.array(["V0"] * 100 + ["V1+"] * 900)
    assert C.merge_groups(cal, ["V0", "V1+"]) == {"V0": "V0+V1+", "V1+": "V0+V1+"}
    cal = np.array(["V0"] * 400 + ["V1+"] * 900)
    assert C.merge_groups(cal, ["V0", "V1+"]) == {"V0": "V0", "V1+": "V1+"}
    cal = np.array(["V0"] * 400 + ["V1"] * 900 + ["V2"] * 30)
    assert C.merge_groups(cal, ["V0", "V1", "V2"]) == {"V0": "V0", "V1": "V1+V2", "V2": "V1+V2"}
    print("  merge rule ok")


def test_ause():
    rng = np.random.default_rng(5)
    err = rng.exponential(size=1000)
    assert abs(C.ause(err, err)) < 1e-12                           # oracle ranking -> 0
    flat = C.sparsification(np.ones(1000), err, np.arange(0, 1, 0.02))
    assert np.allclose(flat, err.mean())                             # constant u -> flat curve
    assert C.ause(-err, err) > C.ause(rng.random(1000), err) > 0     # reversed ranking worst
    print("  AUSE ok")


def main():
    for f in (test_cvplus_small_n, test_backtransform, test_merge_rule, test_ause,
              test_coverage_split_cvplus, test_coverage_cqr, test_mondrian):
        print(f.__name__)
        f()
    print("test_conformal: PASS")


if __name__ == "__main__":
    main()
