"""v0.5 Task 2: MARMIT limiting cases and water tables (hv2bench/simulate.py).

    python hv2bench/tests/test_simulate.py      (exit code 0 = all pass; also runs under pytest)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import simulate as S  # noqa: E402

WL = np.arange(400.0, 2501.0, 2.0)
RD = 0.15 + 0.3 * (WL - 400) / 2100


def test_water_tables():
    g, n, a = S.water_tables()
    assert g[0] == 400 and g[-1] == 2500 and np.all(np.isfinite(n)) and np.all(np.isfinite(a))
    assert 1.24 < n.min() and n.max() < 1.36                       # liquid water 0.4-2.5 um (n falls towards 2.9-um band)
    i1450, i1940, i500 = (int(np.argmin(np.abs(g - w))) for w in (1450, 1940, 500))
    assert a[i1940] > a[i1450] > 10 and a[i500] < 1e-3            # 1/cm: strong SWIR bands, transparent visible


def test_limits():
    assert np.allclose(S.marmit(RD, WL, 0.1, 0.0), RD)              # eps = 0: dry soil
    n = 1.333
    assert np.isclose(S.fresnel_t12(n, 0.0), 4 * n / (1 + n) ** 2)  # normal-incidence Fresnel
    assert 0.060 < S.rbar12(n) < 0.070                              # diffuse air-water reflectance ~0.066
    prev = S.marmit(RD, WL, 0.0, 1.0)
    assert np.all(prev < RD)                                        # a wet film darkens even at L = 0
    for L in (0.021, 0.052, 0.103, 0.205):
        cur = S.marmit(RD, WL, L, 1.0)
        assert np.all(cur <= prev + 1e-12)                          # thicker water, darker everywhere
        prev = cur


def test_levels_ordered():
    phi = [L * e for _, L, e in S.MOISTURE_LEVELS]
    assert phi == sorted(phi) and S.MOISTURE_LEVELS[0][1:] == (0.0, 0.0) and len(phi) >= 6


def main():
    test_water_tables()
    test_limits()
    test_levels_ordered()
    print("test_simulate: PASS")


if __name__ == "__main__":
    main()
