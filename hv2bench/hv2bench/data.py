"""Load HYPERVIEW2 .npz cubes into per-plot feature vectors, with caching.

Mask convention (verified in the dataset audit): mask == True means NOT soil.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from . import TARGETS

SENSORS = {
    "prisma": ("hsi_satellite", "hsi_satellite_wavelengths", 1.0),
    "s2": ("msi_satellite", "msi_satellite_wavelengths", 1.0),
    "air": ("hsi_airborne", "hsi_aerial_wavelengths", 1.0 / 10000.0),  # int16 reflectance x 1e4
}

# PRISMA band indices with near-zero median reflectance (dataset audit, guide section 6.2)
PRISMA_DROP_AUDIT = list(range(99, 108)) + list(range(142, 159)) + list(range(226, 230))
# Bands removed by the Hype-Spectral winner (1328-1523 nm and 1812-2044 nm)
PRISMA_DROP_WINNER = list(range(97, 115)) + list(range(144, 170))


def _plot_features(path: Path, scale: float):
    with np.load(path) as z:
        data = z["data"].astype(np.float64) * scale
        mask = z["mask"].astype(bool)
    if mask.shape != data.shape:  # some files may store a 2-D mask
        mask = np.broadcast_to(mask, data.shape)
    soil = ~mask
    n_soil = int(soil.any(axis=0).sum())
    patch_mean = data.mean(axis=(1, 2))
    cnt = soil.sum(axis=(1, 2))
    with np.errstate(invalid="ignore", divide="ignore"):
        masked_mean = np.where(soil, data, 0.0).sum(axis=(1, 2)) / cnt
    masked_mean = np.where(cnt > 0, masked_mean, patch_mean)  # per-band fallback
    return masked_mean, patch_mean, n_soil


def _load_sensor(root: Path, split: str, sensor: str):
    folder, _, scale = SENSORS[sensor]
    files = sorted((root / split / folder).glob("*.npz"))
    if not files:
        raise FileNotFoundError(f"No .npz files in {root / split / folder}")
    idx = np.array([int(f.stem) for f in files])
    if not np.array_equal(idx, np.arange(len(files))):
        raise ValueError(f"{split}/{folder}: sample indices are not contiguous 0..N-1")
    out = [_plot_features(f, scale) for f in files]
    return (np.stack([o[0] for o in out]), np.stack([o[1] for o in out]),
            np.array([o[2] for o in out]))


def load_wavelengths(root: Path) -> dict[str, np.ndarray]:
    with open(root / "wavelengths.json") as f:
        wl = json.load(f)
    return {s: np.array(list(wl[key].values()), dtype=float) for s, (_, key, _) in SENSORS.items()}


@dataclass
class Bundle:
    """All per-plot features for one split. Rows are sample_index 0..N-1."""
    masked: dict[str, np.ndarray]
    patch: dict[str, np.ndarray]
    n_soil: dict[str, np.ndarray]
    wl: dict[str, np.ndarray]
    y: np.ndarray | None = None  # (N, 6) in TARGETS order
    prisma_policy: str = "masked"  # "masked" (fallback to patch if 0 soil px) or "patch" (winner)
    meta: dict = field(default_factory=dict)

    @property
    def n(self) -> int:
        return len(self.n_soil["prisma"])

    def spectrum(self, sensor: str) -> np.ndarray:
        if sensor == "prisma" and self.prisma_policy == "patch":
            return self.patch["prisma"]
        return self.masked[sensor]

    def visibility(self) -> np.ndarray:
        """V0 = no PRISMA soil pixel, V1 = one, V2 = two or more."""
        k = self.n_soil["prisma"]
        return np.where(k == 0, "V0", np.where(k == 1, "V1", "V2"))

    def s2_single_pixel(self) -> np.ndarray:
        return self.n_soil["s2"] <= 2

    def copy_with(self, **overrides) -> "Bundle":
        b = Bundle(masked={k: v.copy() for k, v in self.masked.items()},
                   patch={k: v.copy() for k, v in self.patch.items()},
                   n_soil=dict(self.n_soil), wl=dict(self.wl), y=self.y,
                   prisma_policy=self.prisma_policy, meta=dict(self.meta))
        for k, v in overrides.items():
            setattr(b, k, v)
        return b


def load_bundle(root: str | Path, split: str = "train", cache_dir: str | Path | None = None,
                sensors=("prisma", "s2", "air"), prisma_policy: str = "masked") -> Bundle:
    root = Path(root)
    if split == "test":
        sensors = tuple(s for s in sensors if s != "air")
    cache = Path(cache_dir) / f"{split}_features.npz" if cache_dir else None
    arrays = {}
    if cache and cache.exists():
        with np.load(cache) as z:
            arrays = {k: z[k] for k in z.files}
    missing = [s for s in sensors if f"masked_{s}" not in arrays]
    for s in missing:
        m, p, k = _load_sensor(root, split, s)
        arrays[f"masked_{s}"], arrays[f"patch_{s}"], arrays[f"nsoil_{s}"] = m, p, k
    if cache and missing:
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache, **arrays)
    wl = load_wavelengths(root)
    b = Bundle(masked={s: arrays[f"masked_{s}"] for s in sensors},
               patch={s: arrays[f"patch_{s}"] for s in sensors},
               n_soil={s: arrays[f"nsoil_{s}"] for s in sensors},
               wl={s: wl[s] for s in sensors}, prisma_policy=prisma_policy)
    for s in sensors:
        if b.masked[s].shape[1] != len(b.wl[s]):
            raise ValueError(f"{s}: {b.masked[s].shape[1]} bands but {len(b.wl[s])} wavelengths")
    if split == "train":
        gt = pd.read_csv(root / "train_gt.csv").sort_values("sample_index")
        if not np.array_equal(gt["sample_index"].values, np.arange(b.n)):
            raise ValueError("train_gt.csv sample_index does not match image files")
        b.y = gt[TARGETS].values.astype(float)  # match by column NAME, never by position
    return b


def prisma_keep(n_bands: int, drop: str = "audit") -> np.ndarray:
    drop_idx = {"audit": PRISMA_DROP_AUDIT, "winner": PRISMA_DROP_WINNER, "none": []}[drop]
    keep = np.ones(n_bands, bool)
    keep[[i for i in drop_idx if i < n_bands]] = False
    return keep
