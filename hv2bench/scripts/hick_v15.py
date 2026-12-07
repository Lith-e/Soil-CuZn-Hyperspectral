#!/usr/bin/env python
"""v0.15 (Amendment A9, tag prereg-v1-a9): Hick et al. (2026) laboratory spectra as inputs of the Lobell machinery.

Data: data/Hick_2026/raw (clone of github.com/DeniseHck/soil-moisture-reflectance-spectroscopy, commit
5297661042708e1a484870d14a3988a722420945; MIT; inventory results/v0.15/a9prep/20261207_115209). Only the CSV files
are read; nothing is run or imported from the repository. samples_LUCASID_lookuptable.csv (POINT IDs and
coordinates) is hashed (A9.6) but never parsed, and nothing from it enters any output.

    hick_data()            (meta, wl, R) in the layout of analysis_v08_a3b.lob_data, after the six SHA-256 checks
    hick_setup(b)          analysis_v08_a3b.lob_setup(b, data=hick_data()): resampling, dry reference, transfer fit,
                           factors s{soil}v{level} for every level of SMC_LEVELS inside a soil's theta range
    convergence(Lb)        per (soil, level) pair: converged or not (reading below)
    spike_bands(Lb, b)     PRISMA / S2 bands touched by the soil-14 spike (A9.1)
    soil_properties()      OC, clay and the c-factor summary per soil (A9.4)

Readings of details A9 leaves open (fixed here before any A9 model output):
  theta           column SM, vol% (inventory). meta.smc = SM; dry reference = the theta = 0 spectrum, which is each
                  soil's lowest theta (lob_setup's rule `d.smc.idxmin()` picks it; checked in hick_data).
  convergence     the transfer fit is a grid search over c (C_GRID, 2,000 values in [1e-3, 3] per vol%) with a closed
                  form for a. A soil's fit has NOT converged if, at any file wavelength (350-2500 nm), the best c lies
                  at either end of C_GRID (the optimum may lie outside the searched range), or a or the fitted
                  reflectance is not finite. All levels of such a soil are dropped and reported (A9.1). A factor <= 0
                  is reported, not a reason to drop (no exclusion by fit error).
  spike           soil 14, theta = 0, the jump between 1899 and 1900 nm (inventory noise check). A PRISMA band is
                  "touched" if 1899 or 1900 nm lies within its centre +/- 3 sigma (A1.4 Gaussian, FWHM = local
                  spacing); its weight on those two wavelengths is reported, and whether it is one of the analysis
                  model's 180 bands. An S2 band is touched if its response is > 0 at 1899 or 1900 nm.
  c-factor (A9.4) samples_cfactor.csv holds one value per wavelength (350-2500 nm; within a soil it varies by about
                  26 %, median coefficient of variation). Scalar per soil = mean over 1000-2500 nm (the SWIR domain
                  of the Hick et al. study; README "Shortwave Infrared (SWIR) domain"). [DECISION for the user before
                  the A9 run; ranks are what A9.4 uses.]
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3b as AB  # noqa: E402
from hv2bench import ossl as O  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HICK_DIR = ROOT / "data/Hick_2026/raw"
HICK_COMMIT = "5297661042708e1a484870d14a3988a722420945"
# results/v0.15/a9prep/20261207_115209/hashes/hashes.csv (runs/RUNS.md, v15_a9prep_hashes)
HICK_SHA = {
    "Data/sample_spectra.csv": "9c68576f4f7c906c307d789e30c63d6411a52d722a79a64cef4a1a72a67601cc",
    "Data/samples_LUCASID_lookuptable.csv": "1ea8222c139e269d307d14fcd3162e3dd950c68a97746591f6cfae87c0f72b96",
    "Data/samples_attributes.csv": "f19fff6d42f21a7acefbd975919752cca554faf03048d4cf1c598aa11199c2c6",
    "Data/samples_cfactor.csv": "27ef81e004e850fb70195b8fa1d13a2c4732d17ca50db9fe591e8c93bd64b093",
    "Data/samples_sfactor.csv": "935ad2aefb4c579f54fe68150f3c47bd3a0ecdd62e5c65eca71ce9a94415da04",
    "LICENSE": "8b748e2bd7eb69d252f4e5444ce3ef2fe7f9532ddf68147a2d777ab8b5135ba6",
}
SPIKE = dict(soil=14, smc=0.0, wl=(1899.0, 1900.0))
CFACTOR_RANGE = (1000.0, 2500.0)


def check_hashes(root=HICK_DIR, expected=None):
    """{file: (ok, sha)}; raises SystemExit if any of the six files differs from the inventory."""
    expected = HICK_SHA if expected is None else expected
    res = {f: (AB.sha256(root / f) == h, AB.sha256(root / f)) for f, h in expected.items()}
    bad = [f for f, (ok, _) in res.items() if not ok]
    if bad:
        raise SystemExit(f"Hick files differ from the inventory SHA-256: {bad}")
    return res


def hick_data(root=HICK_DIR):
    """(meta, wl, R): the 214 Hick spectra, rows sorted by (soil, theta); meta has the lob_data columns used
    downstream (soil, smc, short, Name, ID, SMCv) and a 0..n-1 index (lob_setup indexes R with it)."""
    check_hashes(root)
    d = pd.read_csv(root / "Data/sample_spectra.csv")
    assert list(d.columns) == ["wavelength", "SM", "reflectance", "sample"], list(d.columns)
    assert not d.duplicated(["sample", "SM", "wavelength"]).any()
    W = d.pivot_table(index=["sample", "SM"], columns="wavelength", values="reflectance", aggfunc="first").sort_index()
    assert not W.isna().any().any(), "a spectrum lacks a wavelength"
    wl = W.columns.values.astype(float)
    R = W.values.astype(float)
    keys = W.index.to_frame(index=False)
    meta = pd.DataFrame({"ID": keys["sample"].astype(int), "SMCv": keys["SM"].astype(float)})
    meta = meta.assign(soil=meta.ID, smc=meta.SMCv, short="H" + meta.ID.astype(str), Name="Hick " + meta.ID.astype(str))
    lowest = meta.groupby("soil").smc.min()
    assert (lowest == 0).all(), "a soil without a theta = 0 spectrum"
    assert (meta.groupby("soil").smc.apply(lambda s: (s == 0).sum()) == 1).all(), "more than one theta = 0 spectrum"
    return meta.reset_index(drop=True), wl, R


def hick_setup(b):
    return AB.lob_setup(b, data=hick_data())


def convergence(Lb):
    """(per-soil fit table, per-pair table with 'converged'), from lob_setup's fit and factors (reading above)."""
    meta, wl, R = Lb["meta"], Lb["wl"], Lb["R"]
    soils = []
    for s, f in Lb["fit"].items():
        d = meta[meta.soil == s]
        pred = R[Lb["dry"][s]][None, :] * (f["a"] + (1 - f["a"]) * np.exp(-np.outer(d.smc.values, f["c"])))
        c_lo, c_hi = int((f["c"] == AB.C_GRID[0]).sum()), int((f["c"] == AB.C_GRID[-1]).sum())
        finite = bool(np.isfinite(f["a"]).all() and np.isfinite(pred).all())
        soils.append(dict(soil=int(s), spectra=f["n"], smc_max=f["smc_max"], r2=f["r2"], rmse=f["rmse"],
                          c_at_lower_end=c_lo, c_at_upper_end=c_hi, a_negative=f["a_negative"], finite=finite,
                          converged=bool(finite and c_lo == 0 and c_hi == 0),
                          c_at_end_wavelengths=",".join(f"{w:g}" for w in wl[(f["c"] == AB.C_GRID[0]) | (f["c"] == AB.C_GRID[-1])][:20])))
    S = pd.DataFrame(soils)
    conv = dict(zip(S.soil, S.converged))
    pairs = []
    for k, (Fp, Fs) in Lb["factors"].items():
        s, v = AB.lv(k)
        f = Lb["fit"][s]
        F = f["a"] + (1 - f["a"]) * np.exp(-f["c"] * v)
        pairs.append(dict(level=k, soil=s, smc=v, converged=conv[s], factor_finite=bool(np.isfinite(F).all()),
                          factor_min_file=float(F.min()), factor_max_file=float(F.max()),
                          n_factor_le0_file=int((F <= 0).sum()), prisma_factor_min=float(Fp.min()),
                          s2_factor_min=float(Fs.min())))
    P = pd.DataFrame(pairs)
    P["converged"] = P.converged & P.factor_finite
    return S, P


def spike_bands(Lb, b):
    wl, wp = Lb["wl"], b.wl["prisma"]
    keep = AB.b_input_bands(len(wp))
    sig = O.local_spacing(wp) / (2 * np.sqrt(2 * np.log(2)))
    Wp = O.gaussian_srf(wl, wp, O.local_spacing(wp))
    at = np.isin(wl, SPIKE["wl"])
    rows = []
    for j, (c, s) in enumerate(zip(wp, sig)):
        if any(abs(w - c) <= 3 * s for w in SPIKE["wl"]):
            rows.append(dict(sensor="PRISMA", band=int(j), centre_nm=float(c), weight_on_1899_1900=float(Wp[j, at].sum()),
                             in_analysis_model=bool(keep[j])))
    for sheet in ("S2A", "S2B"):
        g, W = AB.s2_response(sheet)
        for k, band in enumerate(AB.S2_COLS):
            w = W[k][np.isin(g, SPIKE["wl"])].sum() / W[k].sum()
            if w > 0:
                rows.append(dict(sensor=sheet, band=band, centre_nm=np.nan, weight_on_1899_1900=float(w),
                                 in_analysis_model=True))
    T = pd.DataFrame(rows, columns=["sensor", "band", "centre_nm", "weight_on_1899_1900", "in_analysis_model"])
    m = Lb["meta"]
    i = int(m.index[(m.soil == SPIKE["soil"]) & (m.smc == SPIKE["smc"])][0])
    j0 = int(np.where(wl == SPIKE["wl"][0])[0][0])
    jump = float(Lb["R"][i, j0 + 1] - Lb["R"][i, j0])
    return T, jump


def soil_properties(root=HICK_DIR):
    """OC_y, clay and the c-factor (mean over CFACTOR_RANGE) per soil; the LUCAS lookup file is not read."""
    at = pd.read_csv(root / "Data/samples_attributes.csv")
    cf = pd.read_csv(root / "Data/samples_cfactor.csv").set_index("index")
    w = cf.columns.astype(float)
    m = (w >= CFACTOR_RANGE[0]) & (w <= CFACTOR_RANGE[1])
    out = pd.DataFrame({"soil": at["index"].astype(int), "OC": at["OC_y"].astype(float), "clay": at["clay"].astype(float)})
    out["c_factor"] = out.soil.map(cf.loc[:, m].mean(axis=1))
    assert out.notna().all().all()
    return out.sort_values("soil").reset_index(drop=True)
