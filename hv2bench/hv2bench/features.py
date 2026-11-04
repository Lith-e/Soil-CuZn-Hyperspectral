"""Feature matrices from a Bundle, for a given input configuration."""
from __future__ import annotations

import numpy as np

from .data import Bundle, prisma_keep

INPUTS = {
    "prisma": ("prisma",),
    "s2": ("s2",),
    "prisma+s2": ("prisma", "s2"),
    "air": ("air",),  # airborne oracle: training-time analysis only, not a deployable input
}


def sensor_block(b: Bundle, sensor: str, idx, drop: str = "audit"):
    X = b.spectrum(sensor)[idx]
    wl = b.wl[sensor]
    if sensor == "prisma":
        keep = prisma_keep(X.shape[1], drop)
        X, wl = X[:, keep], wl[keep]
    return X, wl


def matrix(b: Bundle, idx, inputs: str, drop: str = "audit", add_meta: bool = False):
    blocks = [sensor_block(b, s, idx, drop)[0] for s in INPUTS[inputs]]
    if add_meta:
        blocks.append(np.stack([b.n_soil["prisma"][idx], b.n_soil["s2"][idx]], 1).astype(float))
    return np.hstack(blocks)
