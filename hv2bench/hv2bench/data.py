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


# --------------------------------------------------------------------------------------------
# v0.9 (PREREGISTRATION.md Amendment A6, tag prereg-v1-a6): S2 within-plot information (inputs only)
# --------------------------------------------------------------------------------------------
S2_WITHIN_FILE = "{split}_s2_within.npz"


def s2_within_plot(data: np.ndarray, mask: np.ndarray):
    """A6.1 columns of one S2 cube (data (12, H, W) reflectance; mask True = NOT soil, same layout as the files).

    G1 (36): per band SD (population SD, ddof = 0), 25th and 75th percentile (numpy linear interpolation) of the soil
             pixels; order SD b1..b12, P25 b1..b12, P75 b1..b12. One soil pixel: SD 0 and both percentiles = the
             pixel value (set explicitly; ddof = 0 and the linear rule give the same values).
    G2 (13): per band mean of the masked (non-soil) pixels, b1..b12 (if the plot has no masked pixel: B's soil
             mean, i.e. the mean of the soil pixels as in _plot_features), then the soil-pixel fraction
             (soil pixels / all pixels of the patch).
    The mask must be the same in every band (true for every HYPERVIEW2 S2 file; checked here).
    Returns (g1, g2, n_soil, n_nonsoil, soil_mean)."""
    data = np.asarray(data, np.float64)
    mask = np.broadcast_to(np.asarray(mask, bool), data.shape)
    if not (mask == mask[:1]).all():
        raise ValueError("S2 mask differs between bands")
    soil = ~mask[0]
    n_soil, n_non = int(soil.sum()), int((~soil).sum())
    if n_soil == 0:
        raise ValueError("plot without S2 soil pixel: A6 G1 is not defined for it")
    S = data[:, soil]                                  # (12, n_soil)
    soil_mean = S.mean(1)
    if n_soil == 1:
        sd, p25, p75 = np.zeros(len(S)), S[:, 0].copy(), S[:, 0].copy()
    else:
        sd = S.std(1, ddof=0)
        p25, p75 = np.percentile(S, [25, 75], axis=1)
    non_mean = data[:, ~soil].mean(1) if n_non > 0 else soil_mean.copy()
    g1 = np.concatenate([sd, p25, p75])
    g2 = np.concatenate([non_mean, [n_soil / soil.size]])
    return g1, g2, n_soil, n_non, soil_mean


def s2_within_names(n_bands: int = 12):
    b = [f"b{i + 1:02d}" for i in range(n_bands)]
    g1 = [f"s2_sd_{x}" for x in b] + [f"s2_p25_{x}" for x in b] + [f"s2_p75_{x}" for x in b]
    g2 = [f"s2_nonsoil_mean_{x}" for x in b] + ["s2_soil_fraction"]
    return g1, g2


def extract_s2_within(root: str | Path, split: str):
    """A6.1 columns for every plot of a split, read from the raw S2 cubes (inputs only, no labels)."""
    folder, _, scale = SENSORS["s2"]
    files = sorted((Path(root) / split / folder).glob("*.npz"))
    idx = np.array([int(f.stem) for f in files])
    if not len(files) or not np.array_equal(idx, np.arange(len(files))):
        raise ValueError(f"{split}/{folder}: sample indices are not contiguous 0..N-1")
    out = {k: [] for k in ("g1", "g2", "n_soil", "n_nonsoil", "soil_mean", "nonsoil_all_zero")}
    for f in files:
        with np.load(f) as z:
            data, mask = z["data"].astype(np.float64) * scale, z["mask"].astype(bool)
        g1, g2, ns, nn, sm = s2_within_plot(data, mask)
        for k, v in zip(("g1", "g2", "n_soil", "n_nonsoil", "soil_mean"), (g1, g2, ns, nn, sm)):
            out[k].append(v)
        m0 = np.broadcast_to(mask, data.shape)[0]
        out["nonsoil_all_zero"].append(bool(nn > 0 and (data[:, m0] == 0).all()))
    return {k: np.array(v) for k, v in out.items()}


def load_s2_within(cache_dir: str | Path, split: str = "train") -> dict:
    """Cached A6.1 columns (written by hv2bench/scripts/prep_a6.py): {"G1": (N, 36), "G2": (N, 13), names, signature}."""
    p = Path(cache_dir) / S2_WITHIN_FILE.format(split=split)
    if not p.exists():
        raise FileNotFoundError(f"{p} missing: run hv2bench/scripts/prep_a6.py first")
    with np.load(p, allow_pickle=False) as z:
        d = {k: z[k] for k in z.files}
    return {"G1": d["g1"], "G2": d["g2"], "G1_names": [str(v) for v in d["g1_names"]],
            "G2_names": [str(v) for v in d["g2_names"]], "signature": str(d["signature"]), "path": str(p)}


def prisma_keep(n_bands: int, drop: str = "audit") -> np.ndarray:
    drop_idx = {"audit": PRISMA_DROP_AUDIT, "winner": PRISMA_DROP_WINNER, "none": []}[drop]
    keep = np.ones(n_bands, bool)
    keep[[i for i in drop_idx if i < n_bands]] = False
    return keep
