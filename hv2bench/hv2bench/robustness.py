"""Test-time perturbations of PRISMA spectra. Every model receives the same perturbed input.

Removed bands are re-filled by linear interpolation over WAVELENGTH, so models that need a fixed
band count still run; index-based models then see interpolated values (the E1 comparison point).
"""
from __future__ import annotations

import numpy as np

from .data import Bundle, prisma_keep


def _interp_rows(X, wl, missing):
    X = X.copy()
    ok = ~missing
    for i in range(len(X)):
        X[i, missing] = np.interp(wl[missing], wl[ok], X[i, ok])
    return X


def _apply(b: Bundle, fn) -> Bundle:
    nb = b.copy_with()
    for store in (nb.masked, nb.patch):
        store["prisma"] = fn(store["prisma"])
    return nb


def band_dropout(b: Bundle, frac: float, seed: int, drop="audit") -> Bundle:
    """Remove a random fraction of the usable PRISMA bands (same bands for all plots)."""
    rng = np.random.default_rng(seed)
    wl = b.wl["prisma"]
    usable = np.where(prisma_keep(len(wl), drop))[0]
    inner = usable[1:-1]  # keep the end points so interpolation never extrapolates
    k = int(round(frac * len(usable)))
    missing = np.zeros(len(wl), bool)
    missing[rng.choice(inner, size=min(k, len(inner)), replace=False)] = True
    return _apply(b, lambda X: _interp_rows(X, wl, missing))


def block_dropout(b: Bundle, lo_nm: float, hi_nm: float) -> Bundle:
    wl = b.wl["prisma"]
    missing = (wl >= lo_nm) & (wl <= hi_nm)
    return _apply(b, lambda X: _interp_rows(X, wl, missing))


def gaussian_noise(b: Bundle, rel_sigma: float, seed: int) -> Bundle:
    rng = np.random.default_rng(seed)
    sd = b.spectrum("prisma").std(0)
    return _apply(b, lambda X: X + rng.normal(0, 1, X.shape) * rel_sigma * sd)


def brightness(b: Bundle, factor: float) -> Bundle:
    return _apply(b, lambda X: X * factor)


DEFAULT_TESTS = (
    [("band_drop", f, lambda b, f=f, s=0: band_dropout(b, f, s)) for f in (0.1, 0.2, 0.3, 0.5)]
    + [("block_drop", "SWIR1_1550-1750nm", lambda b: block_dropout(b, 1550, 1750)),
       ("block_drop", "Clay_2150-2250nm", lambda b: block_dropout(b, 2150, 2250)),
       ("block_drop", "Red-edge_690-760nm", lambda b: block_dropout(b, 690, 760))]
    + [("noise", s, lambda b, s=s: gaussian_noise(b, s, 0)) for s in (0.05, 0.1, 0.2)]
    + [("brightness", f, lambda b, f=f: brightness(b, f)) for f in (0.9, 1.1)]
)
