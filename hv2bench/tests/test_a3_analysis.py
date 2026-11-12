"""v0.8 (PREREGISTRATION.md A3.1-A3.4): helpers of scripts/analysis_v08_a3.py. Synthetic data only.

    python hv2bench/tests/test_a3_analysis.py      (exit code 0 = all pass; also runs under pytest)

1. nb_ci: the corrected resampled t interval equals the hand formula.
2. tau_rule (A3.4): trailing run of low-coverage bins; +inf when the wettest bin is not low.
3. tercile bins and the item-4 merge inside an S2 group (A3.3 M1).
4. row_spearman equals scipy's Spearman per row; a constant row gives 0.
5. pool: coverage pooled within a repeat, mean over repeats, mean of the Clopper-Pearson bounds.
6. M1 with one S2 group and a constant-score, constant-scale model equals the reference interval per bin.
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import analysis_v08_a3 as A  # noqa: E402
from hv2bench import conformal as C  # noqa: E402


def test_nb_ci():
    d = np.random.default_rng(0).normal(0.01, 0.02, 15)
    s = A.nb_ci(d)
    se = math.sqrt((1 / 15 + 0.25) * d.var(ddof=1))
    q = stats.t.ppf(0.975, 14)
    assert abs(s["lo"] - (d.mean() - q * se)) < 1e-12 and abs(s["hi"] - (d.mean() + q * se)) < 1e-12


def test_tau_rule():
    v = np.arange(100.0)
    cov = np.ones(100, bool)
    assert A.tau_rule(v, cov)[0] == np.inf                       # nothing low
    cov[70:] = False                                             # bins 7, 8, 9 low
    assert A.tau_rule(v, cov)[0] == 70.0
    cov[20:30] = False                                           # an isolated low bin does not move tau
    assert A.tau_rule(v, cov)[0] == 70.0
    cov[90:] = True                                              # wettest bin fine again -> no flag
    assert A.tau_rule(v, cov)[0] == np.inf
    rng = np.random.default_rng(1)
    p = rng.permutation(100)
    cov = v >= 0
    cov[60:] = False
    assert A.tau_rule(v[p], cov[p])[0] == 60.0                   # order of the input does not matter
    c2 = np.ones(100, bool)
    c2[[80, 81, 82, 90, 91, 92]] = False                         # 0.70 coverage in bins 8, 9
    assert A.tau_rule(v, c2)[0] == 80.0
    c2[92] = True                                                # wettest bin at exactly 0.80: not below the trigger
    assert A.tau_rule(v, c2)[0] == np.inf


def test_bins_merge():
    rng = np.random.default_rng(2)
    v = rng.normal(size=900)
    g = np.array(["s2_full"] * 600 + ["s2_1px"] * 300)
    edges, mp = A.tercile_groups(v, g)
    b, lab = A.labels(v, g, edges, mp)
    for gg in ("s2_full", "s2_1px"):
        cnt = np.bincount(b[g == gg], minlength=3)
        assert cnt.max() - cnt.min() <= 1, cnt
    # one-pixel bins hold 100 points each (< 150): 0 + 1 merge, the remaining bin is still < 150 and joins them
    assert len(set(mp.values())) == 4 and mp["s2_1px|0"] == mp["s2_1px|1"] == mp["s2_1px|2"], mp
    g2 = np.array(["s2_full"] * 600 + ["s2_1px"] * 510)
    _, mp2 = A.tercile_groups(rng.normal(size=1110), g2)
    assert len(set(mp2.values())) == 6, mp2                                      # 170 per bin: no merge
    assert all(x.startswith(gg) for x, gg in zip(lab, g))                        # merges stay inside the S2 group
    vt = np.array([-10.0, 10.0])
    bt, _ = A.labels(vt, np.array(["s2_full", "s2_full"]), edges, mp)
    assert list(bt) == [0, 2]


def test_row_spearman():
    rng = np.random.default_rng(3)
    V = rng.normal(size=(50, 5))
    V[0] = 1.0
    V[1, 2] = np.nan
    rho = A.row_spearman(V)
    for i in range(2, 50):
        assert abs(rho[i] - stats.spearmanr(V[i], np.arange(5)).statistic) < 1e-12
    assert rho[0] == 0 and rho[1] == 0


def test_pool():
    rng = np.random.default_rng(4)
    df = pd.DataFrame({"repeat": np.repeat([0, 1, 2], 200), "alpha": 0.1, "cov": rng.random(600) < 0.9,
                       "w": rng.random(600), "inf": False})
    g, m = A.pool(df, ["alpha"])
    los, his, covs = [], [], []
    for r in range(3):
        c = df[df.repeat == r]["cov"]
        lo, hi = C.clopper_pearson(int(c.sum()), len(c))
        los.append(lo), his.append(hi), covs.append(c.mean())
    assert abs(m.ci_lo[0] - np.mean(los)) < 1e-12 and abs(m.ci_hi[0] - np.mean(his)) < 1e-12
    assert abs(m.coverage[0] - np.mean(covs)) < 1e-12 and abs(m.width[0] - df.groupby("repeat").w.mean().mean()) < 1e-12


def test_m1_reduces():
    """With every calibration point in one bin, M1's interval is the plain normalised CV+ interval."""
    rng = np.random.default_rng(5)
    n, m, K = 400, 30, 5
    k_of = rng.integers(0, K, n)
    Rn = np.abs(rng.normal(size=n))
    mu_k, sc = rng.normal(size=(K, m)), 0.5 + rng.random((K, m))
    cg, tg = np.array(["a"] * n), np.array(["a"] * m)
    lo1, hi1 = C.mondrian_cvplus(mu_k, k_of, Rn, 0.1, cg, tg, sc)
    lo0, hi0 = C.cvplus_interval(mu_k, k_of, Rn, 0.1, sc)
    assert np.array_equal(lo1, lo0) and np.array_equal(hi1, hi0)


def main():
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
    print("all tests passed")


if __name__ == "__main__":
    main()
