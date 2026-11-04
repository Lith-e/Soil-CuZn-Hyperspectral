"""v0.4 Task 2: pre-registered physical proxies (PREREGISTRATION.md item 5, tag prereg-v1).

Input: one plot-mean spectrum per row. The pre-registered input is the mean over the WHOLE PRISMA patch
(Bundle.patch["prisma"], data.py `_plot_features`); the soil-pixel mean (Bundle.masked["prisma"]) is a
secondary input for V1+ plots only.

Valid bands: kept by the benchmark's audit water-band list (PRISMA_DROP_AUDIT, data.py) AND, per plot,
finite with reflectance > 0. A window with fewer than 2 valid bands gives NaN ("unavailable"); windows
are never moved.

Band depth (Clark & Roush 1984, doi:10.1029/JB089iB07p06329): R_c = upper convex hull of (lambda, R)
over the valid bands of the hull window, linearly interpolated; BD = 1 - min over the feature window
of R / R_c (i.e. at the minimum of the continuum-removed spectrum).
CAI: Daughtry 2001, doi:10.2134/agronj2001.931125x.
"""
from __future__ import annotations

import numpy as np

from .data import prisma_keep

WINDOWS = {  # nm, PREREGISTRATION.md item 5
    "OM": (450, 800), "OM_swir": (1600, 1700),
    "Fe1_feat": (480, 550), "Fe1_hull": (450, 650),
    "Fe2_feat": (850, 950), "Fe2_hull": (750, 1300),
    "Clay_feat": (2180, 2230), "Clay_hull": (2120, 2260),
    "Carb_feat": (2320, 2360), "Carb_hull": (2270, 2400),
    "NIR": (850, 870), "RED": (650, 670),
    "CAI_20": (2000, 2050), "CAI_21": (2080, 2130), "CAI_22": (2190, 2240),
}
PRISMA_PROXIES = ["OM_relslope", "OM_vis", "Fe_BD1", "Fe_BD2", "Clay_BD", "Carb_BD", "NDVI_P", "CAI"]
PREREG_PROXIES = PRISMA_PROXIES + ["NDVI_S2"]   # the nine pre-registered proxies
SOIL_PROXIES = ["OM_relslope", "OM_vis", "Fe_BD1", "Fe_BD2", "Clay_BD", "Carb_BD"]
# which windows each proxy needs (for the "unavailable" share)
NEEDS = {"OM_relslope": ["OM"], "OM_vis": ["OM", "OM_swir"], "Fe_BD1": ["Fe1_feat", "Fe1_hull"],
         "Fe_BD2": ["Fe2_feat", "Fe2_hull"], "Clay_BD": ["Clay_feat", "Clay_hull"],
         "Carb_BD": ["Carb_feat", "Carb_hull"], "NDVI_P": ["NIR", "RED"],
         "CAI": ["CAI_20", "CAI_21", "CAI_22"]}


def valid_mask(R: np.ndarray, keep: np.ndarray) -> np.ndarray:
    """(n, bands): band kept by the water-band list and finite, > 0 for that plot."""
    with np.errstate(invalid="ignore"):
        return keep[None, :] & np.isfinite(R) & (R > 0)


def _win(wl, name):
    lo, hi = WINDOWS[name]
    return (wl >= lo) & (wl <= hi)


def window_mean(R, V, wl, name):
    m = V & _win(wl, name)[None, :]
    cnt = m.sum(1)
    s = np.where(m, R, 0.0).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cnt >= 2, s / cnt, np.nan)


def upper_hull(x, y):
    """Indices of the upper convex hull of points sorted by x (Andrew's monotone chain)."""
    h = []
    for i in range(len(x)):
        while len(h) >= 2:
            a, b = h[-2], h[-1]
            # drop b if it lies on or below the segment a -> i
            if (x[b] - x[a]) * (y[i] - y[a]) - (y[b] - y[a]) * (x[i] - x[a]) >= 0:
                h.pop()
            else:
                break
        h.append(i)
    return np.array(h)


def band_depth_row(r, v, wl, feat, hull):
    hm, fm = v & _win(wl, hull), v & _win(wl, feat)
    if hm.sum() < 2 or fm.sum() < 2:
        return np.nan
    x, y = wl[hm], r[hm]
    h = upper_hull(x, y)
    rc = np.interp(wl[fm], x[h], y[h])
    return float(1.0 - np.min(r[fm] / rc))


def relslope_row(r, v, wl):
    m = v & _win(wl, "OM")
    if m.sum() < 2:
        return np.nan
    slope = np.polyfit(wl[m], r[m], 1)[0]
    return float(slope / r[m].mean())


def prisma_proxies(R: np.ndarray, wl: np.ndarray, keep: np.ndarray | None = None) -> dict[str, np.ndarray]:
    """The eight PRISMA proxies for every row of R (n, 230)."""
    keep = prisma_keep(R.shape[1], "audit") if keep is None else keep
    V = valid_mask(R, keep)
    out = {}
    out["OM_relslope"] = np.array([relslope_row(R[i], V[i], wl) for i in range(len(R))])
    with np.errstate(invalid="ignore", divide="ignore"):
        out["OM_vis"] = window_mean(R, V, wl, "OM") / window_mean(R, V, wl, "OM_swir")
    for name, feat, hull in (("Fe_BD1", "Fe1_feat", "Fe1_hull"), ("Fe_BD2", "Fe2_feat", "Fe2_hull"),
                             ("Clay_BD", "Clay_feat", "Clay_hull"), ("Carb_BD", "Carb_feat", "Carb_hull")):
        out[name] = np.array([band_depth_row(R[i], V[i], wl, feat, hull) for i in range(len(R))])
    nir, red = window_mean(R, V, wl, "NIR"), window_mean(R, V, wl, "RED")
    with np.errstate(invalid="ignore", divide="ignore"):
        out["NDVI_P"] = (nir - red) / (nir + red)
    out["CAI"] = 100 * (0.5 * (window_mean(R, V, wl, "CAI_20") + window_mean(R, V, wl, "CAI_22"))
                        - window_mean(R, V, wl, "CAI_21"))
    return out


def window_availability(R, wl, keep=None) -> dict[str, np.ndarray]:
    """True where the window has >= 2 valid bands, per plot."""
    keep = prisma_keep(R.shape[1], "audit") if keep is None else keep
    V = valid_mask(R, keep)
    return {w: (V & _win(wl, w)[None, :]).sum(1) >= 2 for w in WINDOWS}


def _s2_band(wl_s2, nm):
    j = int(np.argmin(np.abs(wl_s2 - nm)))
    if abs(wl_s2[j] - nm) > 15:
        raise ValueError(f"no S2 band near {nm} nm")
    return j


def s2_proxies(S: np.ndarray, wl_s2: np.ndarray) -> dict[str, np.ndarray]:
    """NDVI_S2 (pre-registered) = (B8 - B4)/(B8 + B4); B12/B11 (extra, marginal clay proxy).
    Bands found by centre wavelength (B4 665 nm, B8 842 nm, B11 1610 nm, B12 2190 nm)."""
    b4, b8, b11, b12 = (S[:, _s2_band(wl_s2, nm)] for nm in (665, 842, 1610, 2190))
    with np.errstate(invalid="ignore", divide="ignore"):
        return {"NDVI_S2": (b8 - b4) / (b8 + b4), "S2_B12_B11": b12 / b11}


def proxy_matrix(hsi: np.ndarray, msi: np.ndarray, wl_p: np.ndarray, wl_s2: np.ndarray) -> np.ndarray:
    """The nine pre-registered proxies as an (n, 9) feature block (Task 3 'proxies as features')."""
    p = prisma_proxies(hsi, wl_p) | s2_proxies(msi, wl_s2)
    return np.stack([p[k] for k in PREREG_PROXIES], 1)
