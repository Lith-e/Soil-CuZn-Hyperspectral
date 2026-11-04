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


def additive_offset(b: Bundle, c: float) -> Bundle:
    """v0.4: add c reflectance to PRISMA AND S2 (soil-pixel and patch means), clipped at 0."""
    nb = b.copy_with()
    for store in (nb.masked, nb.patch):
        for s in ("prisma", "s2"):
            if s in store:
                store[s] = np.maximum(store[s] + c, 0.0)
    return nb


def contiguous_dropout(b: Bundle, frac: float, seed: int, drop="audit") -> Bundle:
    """v0.4: remove one contiguous run of the usable PRISMA bands (frac of them, same run for all plots),
    at a seeded random position that keeps both end bands; re-filled by interpolation over wavelength."""
    rng = np.random.default_rng(seed)
    wl = b.wl["prisma"]
    usable = np.where(prisma_keep(len(wl), drop))[0]
    k = int(round(frac * len(usable)))
    start = int(rng.integers(1, len(usable) - 1 - k + 1))  # block = usable[start : start + k], inside [1, n-2]
    missing = np.zeros(len(wl), bool)
    missing[usable[start:start + k]] = True
    return _apply(b, lambda X: _interp_rows(X, wl, missing))


# v0.4 Task 3 robustness set (perturb test inputs only). Gain = existing brightness() (PRISMA only).
V04_TESTS = (
    [("offset", c, lambda b, c=c: additive_offset(b, c)) for c in (-0.02, -0.01, 0.01, 0.02)]
    + [("gain", f, lambda b, f=f: brightness(b, f)) for f in (0.9, 0.95, 1.05, 1.1)]
    + [("band_drop_random", f, lambda b, f=f: band_dropout(b, f, 0)) for f in (0.1, 0.3, 0.5)]
    + [("band_drop_contiguous", f, lambda b, f=f: contiguous_dropout(b, f, 0)) for f in (0.1, 0.3, 0.5)]
)

DEFAULT_TESTS = (
    [("band_drop", f, lambda b, f=f, s=0: band_dropout(b, f, s)) for f in (0.1, 0.2, 0.3, 0.5)]
    + [("block_drop", "SWIR1_1550-1750nm", lambda b: block_dropout(b, 1550, 1750)),
       ("block_drop", "Clay_2150-2250nm", lambda b: block_dropout(b, 2150, 2250)),
       ("block_drop", "Red-edge_690-760nm", lambda b: block_dropout(b, 690, 760))]
    + [("noise", s, lambda b, s=s: gaussian_noise(b, s, 0)) for s in (0.05, 0.1, 0.2)]
    + [("brightness", f, lambda b, f=f: brightness(b, f)) for f in (0.9, 1.1)]
)
