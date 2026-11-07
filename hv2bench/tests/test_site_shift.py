"""v0.5 Task 4: weighted CV+ reduces to CV+ with equal weights; weighted coverage under a known shift.

    python hv2bench/tests/test_site_shift.py      (exit code 0 = all pass; also runs under pytest)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from hv2bench import conformal as C  # noqa: E402
from run_site_shift import weighted_cvplus  # noqa: E402


def test_equal_weights_match_cvplus():
    rng = np.random.default_rng(0)
    for n, m, K in ((50, 7, 5), (199, 11, 5), (1502, 3, 5)):
        k_of = rng.integers(0, K, n)
        mu = rng.normal(size=(K, m))
        R = np.abs(rng.normal(size=n))
        sc = np.abs(rng.normal(size=(K, m))) + 0.1
        for a in (0.2, 0.1):
            for s in (None, sc):
                lo0, hi0 = C.cvplus_interval(mu, k_of, R, a, s)
                lo1, hi1 = weighted_cvplus(mu, k_of, R, a, np.full(n, 3.7), np.full(m, 3.7), s)
                assert np.array_equal(lo0, lo1) and np.array_equal(hi0, hi1)


def test_weighted_coverage_under_shift():
    # y = x + N(0, (0.2 + |x|)^2); source x ~ N(0,1), target x ~ N(1.5, 1); oracle density-ratio weights
    rng = np.random.default_rng(1)
    n, m, a = 1000, 4000, 0.1
    xs, xt = rng.normal(0, 1, n), rng.normal(1.5, 1, m)
    ys, yt = xs + rng.normal(size=n) * (0.2 + np.abs(xs)), xt + rng.normal(size=m) * (0.2 + np.abs(xt))
    w = lambda x: np.exp(1.5 * x - 1.125)  # noqa: E731  N(1.5,1)/N(0,1)
    k_of = rng.integers(0, 5, n)
    mu = np.tile(xt, (5, 1))                 # the "model" is the true mean, so scores are pure noise
    R = np.abs(ys - xs)
    lo, hi = weighted_cvplus(mu, k_of, R, a, w(xs), w(xt))
    lo0, hi0 = C.cvplus_interval(mu, k_of, R, a)
    cov_w, cov_0 = np.mean((lo <= yt) & (yt <= hi)), np.mean((lo0 <= yt) & (yt <= hi0))
    assert cov_w > 0.87 and cov_0 < 0.85, (cov_w, cov_0)


def main():
    test_equal_weights_match_cvplus()
    test_weighted_coverage_under_shift()
    print("test_site_shift: PASS")


if __name__ == "__main__":
    main()
