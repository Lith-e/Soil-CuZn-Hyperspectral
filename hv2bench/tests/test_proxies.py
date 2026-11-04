"""v0.4 Task 2 unit tests for hv2bench/proxies.py (synthetic spectra with known answers).

    python hv2bench/tests/test_proxies.py      (exit code 0 = pass)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import proxies as PX  # noqa: E402


def main():
    wl = np.linspace(400, 2500, 230)
    keep = np.ones(230, bool)
    # 1) straight line: hull = the line itself, every band depth 0, relslope = slope / mean
    line = 0.1 + 1e-4 * (wl - 400)
    p = PX.prisma_proxies(line[None, :], wl, keep)
    for k in ("Fe_BD1", "Fe_BD2", "Clay_BD", "Carb_BD"):
        assert abs(p[k][0]) < 1e-12, (k, p[k][0])
    m = (wl >= 450) & (wl <= 800)
    assert np.isclose(p["OM_relslope"][0], 1e-4 / line[m].mean())
    # 2) Gaussian absorption of known depth on a flat continuum, centred on a band inside 2180-2230 nm
    c = wl[np.argmin(np.abs(wl - 2205))]
    spec = 0.3 * (1 - 0.2 * np.exp(-0.5 * ((wl - c) / 15) ** 2))
    p = PX.prisma_proxies(spec[None, :], wl, keep)
    assert abs(p["Clay_BD"][0] - 0.2) < 2e-3, p["Clay_BD"][0]  # hull ends sit ~1e-3 below 0.3
    # 3) hull lies on or above every point of the hull window
    rng = np.random.default_rng(0)
    y = rng.random(40)
    x = np.sort(rng.random(40))
    h = PX.upper_hull(x, y)
    assert np.all(np.interp(x, x[h], y[h]) >= y - 1e-12)
    # 4) CAI and NDVI by hand on a step spectrum
    s = np.where(wl < 700, 0.05, 0.40)
    p = PX.prisma_proxies(s[None, :], wl, keep)
    assert np.isclose(p["NDVI_P"][0], (0.40 - 0.05) / 0.45) and np.isclose(p["CAI"][0], 0.0)
    # 5) unavailable window: drop all but one band in 2180-2230 nm -> Clay_BD NaN, others defined
    k2 = keep.copy()
    win = np.where((wl >= 2180) & (wl <= 2230))[0]
    k2[win[1:]] = False
    p = PX.prisma_proxies(spec[None, :], wl, k2)
    assert np.isnan(p["Clay_BD"][0]) and np.isfinite(p["Carb_BD"][0])
    # 6) a non-positive value makes that band invalid for that plot only
    bad = np.vstack([spec, spec])
    bad[0, win] = 0.0
    p = PX.prisma_proxies(bad, wl, keep)
    assert np.isnan(p["Clay_BD"][0]) and np.isfinite(p["Clay_BD"][1])
    print("test_proxies: PASS")


if __name__ == "__main__":
    main()
