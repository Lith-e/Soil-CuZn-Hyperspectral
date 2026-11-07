"""v0.5 Task 1: OSSL v1.2 VisNIR spectra and soil-lab values, resampled to PRISMA (PREREGISTRATION.md A1.2-A1.4).

Files (downloaded in v0.4 from the official list https://docs.soilspectroscopy.org/db-access.html):
  data/OSSL/raw/ossl_visnir_L0_v1.2.csv.gz, data/OSSL/raw/ossl_soillab_L1_v1.2.csv.gz.
Join key: dataset.code_ascii_txt + id.layer_uuid_txt (unique in both files, results/v0.4/ossl/inventory.json).

A1.2: only the CC-BY datasets KSSL.SSL and ICRAF.ISRIC (licence column checked on load).
Kept: samples whose spectrum has a finite value at every 2-nm column from 400 to 2500 nm.
A1.4: Gaussian band responses centred on the 230 PRISMA centres (wavelengths.json), FWHM = local band spacing
(mean distance to the neighbouring centres; one neighbour at the ends) or a fixed FWHM (sensitivity run).
Responses are evaluated on the OSSL 2-nm grid restricted to 400-2500 nm and renormalised to sum 1 there
(implementation detail: the tails of the first and last bands are cut at the kept range).
Noise: additive Gaussian per band, sigma_b = median over the subset of the resampled reflectance in band b / SNR.
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

KEY = ["dataset.code_ascii_txt", "id.layer_uuid_txt"]
CCBY = ("KSSL.SSL", "ICRAF.ISRIC")
LICENCE_COL = "scan.visnir.license.title_ascii_txt"
CONSTITUENTS = {"oc": "oc_usda.c729_w.pct", "clay": "clay.tot_usda.a334_w.pct", "caco3": "caco3_usda.a54_w.pct"}
WL_LO, WL_HI = 400, 2500


def load_ccby(raw_dir: str | Path, cache_dir: str | Path | None = None):
    """Returns (meta DataFrame with KEY, licence, constituents; spectra (n, k) float32; wavelengths (k,) nm)."""
    raw_dir = Path(raw_dir)
    cache = Path(cache_dir) / "ossl_ccby_400-2500.npz" if cache_dir else None
    if cache and cache.exists():
        with np.load(cache, allow_pickle=False) as z:
            meta = pd.DataFrame({c: z[f"meta__{c}"] for c in z["meta_cols"]})
            return meta, z["R"], z["wl"]
    vis = pd.read_csv(raw_dir / "ossl_visnir_L0_v1.2.csv.gz", low_memory=False)
    vis = vis[vis[KEY[0]].isin(CCBY)]
    sc = [c for c in vis.columns if re.fullmatch(r"scan_visnir\.\d+_ref", c)]
    wl_all = np.array([int(c.split(".")[1].split("_")[0]) for c in sc])
    keep_c = (wl_all >= WL_LO) & (wl_all <= WL_HI)
    R = vis[[c for c, k in zip(sc, keep_c) if k]].to_numpy(np.float64)
    full = np.isfinite(R).all(1)
    vis, R = vis[full], R[full]
    lab = pd.read_csv(raw_dir / "ossl_soillab_L1_v1.2.csv.gz", low_memory=False,
                      usecols=KEY + list(CONSTITUENTS.values()))
    meta = vis[KEY + [LICENCE_COL]].reset_index(drop=True).merge(lab, on=KEY, how="left", validate="one_to_one")
    meta = meta.rename(columns={v: k for k, v in CONSTITUENTS.items()})
    lic = meta.groupby(KEY[0])[LICENCE_COL].agg(lambda s: sorted(set(map(str, s))))
    for ds, ls in lic.items():
        if any("CC" not in l for l in ls):
            raise ValueError(f"{ds}: non-CC licence on a kept row: {ls}")
    R, wl = R.astype(np.float32), wl_all[keep_c].astype(float)
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cols = list(meta.columns)
        np.savez_compressed(cache, R=R, wl=wl, meta_cols=np.array(cols),
                            **{f"meta__{c}": (meta[c].to_numpy(float) if pd.api.types.is_numeric_dtype(meta[c])
                                              else meta[c].astype(str).to_numpy(dtype="U"))
                               for c in cols})
    return meta, R, wl


def local_spacing(centres: np.ndarray) -> np.ndarray:
    d = np.diff(centres)
    out = np.empty_like(centres)
    out[0], out[-1] = d[0], d[-1]
    out[1:-1] = 0.5 * (d[:-1] + d[1:])
    return out


def gaussian_srf(src_wl: np.ndarray, centres: np.ndarray, fwhm: np.ndarray | float) -> np.ndarray:
    """(n_bands, n_src) response matrix; each row sums to 1 over src_wl."""
    fwhm = np.broadcast_to(np.asarray(fwhm, float), centres.shape)
    sig = fwhm / (2 * np.sqrt(2 * np.log(2)))
    W = np.exp(-0.5 * ((src_wl[None, :] - centres[:, None]) / sig[:, None]) ** 2)
    return W / W.sum(1, keepdims=True)


def resample(R: np.ndarray, src_wl: np.ndarray, centres: np.ndarray, fwhm="spacing") -> np.ndarray:
    f = local_spacing(centres) if isinstance(fwhm, str) and fwhm == "spacing" else float(fwhm)
    return np.asarray(R, np.float64) @ gaussian_srf(src_wl, centres, f).T


def add_noise(Rb: np.ndarray, snr: float, seed: int, sigma_ref: np.ndarray | None = None):
    """Additive Gaussian noise, sigma_b = median_b(reference) / SNR (A1.4). sigma_ref defaults to Rb itself."""
    ref = Rb if sigma_ref is None else sigma_ref
    sig = np.median(ref, axis=0) / snr
    rng = np.random.default_rng(seed)
    return Rb + rng.normal(size=Rb.shape) * sig[None, :], sig
