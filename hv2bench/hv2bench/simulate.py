"""v0.5 Task 2: moisture (MARMIT) and vegetation / residue cover simulation (PREREGISTRATION.md A1.5-A1.7).

MARMIT (Bablet et al. 2018, doi:10.1016/j.rse.2018.07.031), equations from the open thesis (Bablet 2018,
https://www.ipgp.fr/~jacquemoud/publications/these_Bablet_2018.pdf, eqs. 2.17, 2.18, 3.1-3.5, pp. 35, 46-47):
    R_w = r12 + t12 t21 R_d T_w^2 / (1 - r21 R_d T_w^2),   T_w = exp(-alpha(lambda) L)
    t12 = (t_s + t_p) / 2 at incidence theta (Fresnel, eqs. 3.3-3.4),  r12 = 1 - t12
    r21 = 1 - (1 - rbar12) / n^2  (rbar12 = hemispherical air-water reflectance, eq. 2.18),  t21 = 1 - r21
    R_M = eps R_w + (1 - eps) R_d
theta = 15 deg; L in mm (converted to cm, alpha in 1/cm); levels m0-m7 from thesis Fig. 3.5 (A1.5).
Water tables (A1.5): n from Segelstein (1981); alpha from Buiteveld et al. (1994) 400-784 nm, Kou et al. (1993)
785-1350 nm, Wieliczka et al. (1989) 1351-2500 nm (the set named in the official MARMIT repository README);
OMLC files in data/literature/water_optics/. Each table is interpolated linearly to a 1-nm grid 400-2500 nm,
spliced as above, then interpolated to the requested wavelengths.
Cover (A1.6): R = (1 - c) R_soil + c R_endmember, c in {0, .1, .2, .4, .6, .8}. Joint vegetation x moisture:
moisture is applied to the soil component only, then mixed: R = (1 - c) R_M(R_soil) + c R_veg.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

THETA_DEG = 15.0
MOISTURE_LEVELS = [  # (name, L in mm, eps); thesis Fig. 3.5b (Entisol, Lob02) + largest printed L (Fig. 3.5a)
    ("m0", 0.0, 0.0), ("m1", 0.021, 0.48), ("m2", 0.033, 0.75), ("m3", 0.042, 0.91), ("m4", 0.052, 1.00),
    ("m5", 0.103, 1.00), ("m6", 0.161, 1.00), ("m7", 0.205, 1.00)]
COVERS = (0.0, 0.1, 0.2, 0.4, 0.6, 0.8)
WATER_DIR = Path(__file__).resolve().parents[2] / "data" / "literature" / "water_optics"
SPLICE = (("buiteveld94.txt", 400, 784), ("kou93b.txt", 785, 1350), ("wieliczka89.txt", 1351, 2500))


def _read_table(path: Path, col: int = 1, wl_scale: float = 1.0):
    wl, v = [], []
    for line in path.read_text(encoding="latin-1").splitlines():
        parts = line.split()
        if len(parts) <= col:
            continue
        try:
            a, b = float(parts[0]), float(parts[col])
        except ValueError:
            continue
        wl.append(a * wl_scale)
        v.append(b)
    wl, v = np.array(wl), np.array(v)
    o = np.argsort(wl)
    return wl[o], v[o]


@lru_cache(maxsize=1)
def water_tables(water_dir: str | None = None):
    """(wl 400..2500 nm step 1, n_w, alpha in 1/cm)."""
    d = Path(water_dir) if water_dir else WATER_DIR
    grid = np.arange(400.0, 2501.0)
    alpha = np.full(len(grid), np.nan)
    for fname, lo, hi in SPLICE:
        w, a = _read_table(d / fname)
        m = (grid >= lo) & (grid <= hi)
        if w.min() > lo or w.max() < hi:
            raise ValueError(f"{fname} does not cover {lo}-{hi} nm")
        alpha[m] = np.interp(grid[m], w, a)
    w, n = _read_table(d / "segelstein81_index.txt", col=1, wl_scale=1000.0)  # microns -> nm
    return grid, np.interp(grid, w, n), alpha


def water_at(wl_nm, water_dir=None):
    g, n, a = water_tables(water_dir)
    wl_nm = np.asarray(wl_nm, float)
    if wl_nm.min() < g[0] or wl_nm.max() > g[-1]:
        raise ValueError("wavelengths outside 400-2500 nm")
    return np.interp(wl_nm, g, n), np.interp(wl_nm, g, a)


def fresnel_t12(n, theta_deg=THETA_DEG):
    x = np.sin(np.deg2rad(theta_deg)) ** 2
    a, b = np.sqrt(1 - x), np.sqrt(n ** 2 - x)
    ts = 4 * a * b / (a + b) ** 2
    tp = 4 * n ** 2 * a * b / (n ** 2 * a + b) ** 2
    return 0.5 * (ts + tp)


def rbar12(n):
    """Hemispherical air-water reflectance, thesis eq. 2.18 (Stern 1964)."""
    return ((3 * n ** 2 + 2 * n + 1) / (3 * (n + 1) ** 2)
            - 2 * n ** 3 * (n ** 2 + 2 * n - 1) / ((n ** 2 + 1) ** 2 * (n ** 2 - 1))
            + n ** 2 * (n ** 2 + 1) / (n ** 2 - 1) ** 2 * np.log(n)
            - n ** 2 * (n ** 2 - 1) ** 2 / (n ** 2 + 1) ** 3 * np.log(n * (n + 1) / (n - 1)))


def marmit(Rd, wl_nm, L_mm, eps, theta_deg=THETA_DEG, water_dir=None):
    """Wet-soil reflectance R_M for dry reflectance Rd (..., n_wl) on wavelengths wl_nm."""
    Rd = np.asarray(Rd, float)
    n, alpha = water_at(wl_nm, water_dir)
    t12 = fresnel_t12(n, theta_deg)
    r12 = 1 - t12
    r21 = 1 - (1 - rbar12(n)) / n ** 2
    t21 = 1 - r21
    Tw2 = np.exp(-2 * alpha * (L_mm / 10.0))
    Rw = r12 + t12 * t21 * Rd * Tw2 / (1 - r21 * Rd * Tw2)
    return eps * Rw + (1 - eps) * Rd


def cover_mix(R_soil, R_end, c):
    return (1 - c) * np.asarray(R_soil, float) + c * np.asarray(R_end, float)[None, :]


def parallel_proxies(R, wp, keep, n_jobs=12, chunk=20_000):
    """proxies.prisma_proxies on row chunks in parallel processes (same numbers as one call)."""
    from joblib import Parallel, delayed

    from .proxies import prisma_proxies
    parts = Parallel(n_jobs=n_jobs)(delayed(prisma_proxies)(R[i:i + chunk], wp, keep)
                                    for i in range(0, len(R), chunk))
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
