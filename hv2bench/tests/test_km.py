"""v0.6: Kubelka-Munk wet-soil model (Sadeghi et al. 2015, sigma ~ 1 form; simulate.km_wet). Synthetic data only.

    python hv2bench/tests/test_km.py      (exit code 0 = all pass; also runs under pytest)

1. w = 0: no change (the added remission Delta r = 0, R_wet = R_dry); km_R inverts km_r.
2. Reflectance falls monotonically with w (strictly where alpha_w > 0).
3. No change where alpha_w = 0 (exactly) and a negligible change where the water tables give alpha_w ~ 0.
4. The level solver (median relative drop at one band) hits its target.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import simulate as S  # noqa: E402

WL = np.linspace(402.0, 2490.0, 230)


def dry(n=300, seed=0):
    rng = np.random.default_rng(seed)
    x = (WL - 400) / 2100
    return np.clip(0.05 + rng.uniform(0.1, 0.3, (n, 1)) * x[None, :] ** 0.6 + 0.01 * rng.normal(size=(n, 230)),
                   0.01, 0.9)


def test_zero_and_inverse():
    R = dry()
    assert np.array_equal(S.km_wet(R, WL, 0.0), R)
    r0 = S.km_r(R)
    assert np.allclose(S.km_r(S.km_wet(R, WL, 0.0)) - r0, 0.0, atol=0)          # Delta r = 0 at w = 0
    assert np.allclose(S.km_R(r0), R, rtol=0, atol=1e-12)                        # exact inverse
    assert np.allclose(S.km_wet(R, WL, 0.0, alpha=np.ones(230)), R)
    print("  1 ok")


def test_monotonic():
    R = dry()
    _, a = S.water_at(WL)
    prev = R
    for w in (0.001, 0.01, 0.05, 0.1, 0.5, 1.0, 5.0):
        cur = S.km_wet(R, WL, w)
        assert np.all(cur <= prev + 1e-15)
        assert np.all(cur[:, a > 1e-3] < prev[:, a > 1e-3])
        assert np.all(cur > 0)
        prev = cur
    print("  2 ok")


def test_no_change_without_absorption():
    R = dry()
    a = np.where(WL < 900, 0.0, 1.0)
    W = S.km_wet(R, WL, 1.0, alpha=a)
    assert np.array_equal(W[:, WL < 900], R[:, WL < 900])                      # alpha = 0: exactly unchanged
    assert np.all(W[:, WL >= 900] < R[:, WL >= 900])
    _, aw = S.water_at(WL)
    vis = (WL >= 400) & (WL <= 560)
    assert aw[vis].max() < 1e-3                                                  # tables: alpha_w < 1e-3 per cm, 400-560 nm
    rel = 1 - S.km_wet(R, WL, 0.1)[:, vis] / R[:, vis]
    assert np.abs(rel).max() < 1e-3, np.abs(rel).max()                            # w = 0.1 cm: < 0.1% change
    print(f"  3 ok (max |relative change| 400-560 nm at w = 0.1 cm: {np.abs(rel).max():.1e})")


def test_solver():
    R = dry()
    b = int(np.argmin(np.abs(WL - 2200)))
    for t in (0.10, 0.25, 0.45):
        w = S.km_solve_w(R, WL, b, t)
        got = np.median(1 - S.km_wet(R, WL, w)[:, b] / R[:, b])
        assert abs(got - t) < 1e-9, (t, got)
    print("  4 ok")


def main():
    test_zero_and_inverse()
    test_monotonic()
    test_no_change_without_absorption()
    test_solver()
    print("test_km: PASS")


if __name__ == "__main__":
    main()
