#!/usr/bin/env python
"""v0.15-a9prep: inventory of the Hick et al. (2026) laboratory moisture spectra (inputs only).

No model, no prediction, no refit, no moisture copy, no transfer fit, no coverage. The cloned repository
(data/Hick_2026/raw, untrusted) is read as CSV text only: its notebook is not run, its environment files are not
used, nothing is imported from it.

    python hick_inventory_v15.py --part hashes    --out <folder>   commit, date, SHA-256 of Data/* and LICENSE
    python hick_inventory_v15.py --part inventory --out <folder>   steps 2-4 of the block: spectra, soil properties,
                                                                   code-reuse check; writes inventory.md + CSVs

Readings fixed here before the run (the brief leaves these open):
  theta           column SM of sample_spectra.csv, read as volumetric water content in vol% (README: "levels of
                  volumetric water content (theta)"; the file states no unit; max 66.6 is only plausible as vol%).
  dry spectrum    the lowest theta of each sample; whether theta = 0 is oven-dry or air-dry is not stated in the
                  repository (reported as "theta = 0 present", not as oven/air-dry).
  PRISMA cover    the 230 PRISMA centres of data/HYPERVIEW2/wavelengths.json, the analysis model's 180 bands
                  (analysis_v08_a3b.b_input_bands), Gaussian response with FWHM = local band spacing (A1.4 rule,
                  ossl.gaussian_srf / local_spacing). A band is covered if centre +/- 3 sigma lies inside the file grid
                  and the grid has no gap there; the Gaussian mass outside the grid is also given (analytic, erf).
  S2 cover        S2A and S2B responses (analysis_v08_a3b.s2_response, B10 left out); a band is covered if no response
                  weight lies at a wavelength outside the file grid (the same "outside" share lob_setup reports).
  noise           point-to-point jump = |R(l+1) - R(l)| between neighbouring file wavelengths that both lie in the
                  window, per spectrum, no smoothing; mean and max over all spectra. Windows 1350-1450, 1800-1950,
                  2401-2500 nm (inclusive); 700-800 nm added as a quiet reference window (not in the brief).
  Lobell levels   SMC_LEVELS (5, 9, 16, 23 vol%) "inside a soil's measured range" as in lob_setup
                  (analysis_v08_a3b.py:323-325); counted only, no copy is made.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hv2bench import ossl as O  # noqa: E402
from hv2bench.data import load_wavelengths  # noqa: E402
import analysis_v08_a3b as AB  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/Hick_2026/raw"
URL = "https://github.com/DeniseHck/soil-moisture-reflectance-spectroscopy"
WINDOWS = {"1350-1450 nm": (1350, 1450), "1800-1950 nm": (1800, 1950), "2401-2500 nm (> 2400)": (2401, 2500),
           "700-800 nm (reference, not in the brief)": (700, 800)}
PROPS = ["OC_y", "clay", "silt", "sand", "CaCO3", "Ox_Fe", "BD 0-20"]
UNITS = {"OC_y": "not stated (g/kg as in LUCAS topsoil, unverified)", "clay": "not stated (%, unverified)",
         "silt": "not stated (%, unverified)", "sand": "not stated (%, unverified)",
         "CaCO3": "not stated (g/kg as in LUCAS topsoil, unverified)",
         "Ox_Fe": "not stated (g/kg as in LUCAS topsoil, unverified)",
         "BD 0-20": "g cm-3 (README: S = theta / (1 - BD / 2.65), 2.65 g cm-3; 0-20 cm from the column name)"}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def md(df, floatfmt="{:.4g}"):
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            cells.append(floatfmt.format(v) if isinstance(v, (float, np.floating)) and np.isfinite(v) else str(v))
        out.append("| " + " | ".join(cells).replace("\n", " ") + " |")
    return "\n".join(out)


def git_head(repo):
    out = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%H|%cI|%s"], capture_output=True, text=True,
                         check=True).stdout.strip()
    h, d, s = out.split("|", 2)
    return dict(commit=h, commit_date=d, subject=s)


# ============================================================================ step 1: hashes
def part_hashes(out):
    files = sorted((RAW / "Data").glob("*")) + [RAW / "LICENSE"]
    rows = [dict(file=p.relative_to(RAW).as_posix(), bytes=p.stat().st_size, sha256=sha256(p)) for p in files]
    H = pd.DataFrame(rows)
    H.to_csv(out / "hashes.csv", index=False)
    head = git_head(RAW)
    tracked = subprocess.run(["git", "-C", str(RAW), "ls-files"], capture_output=True, text=True, check=True).stdout.split()
    info = dict(url=URL, **head, cloned_into="data/Hick_2026/raw", tracked_files=tracked,
                licence_first_line=(RAW / "LICENSE").read_text(encoding="utf-8").splitlines()[0])
    (out / "clone.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(md(H))
    s = f"Hick 2026 clone {head['commit'][:12]} ({head['commit_date']}); {len(H)} files hashed (Data/* + LICENSE)"
    (out / "run_summary.txt").write_text(s + "\n", encoding="utf-8")
    print(s)


# ============================================================================ steps 2-4: inventory
def gauss_outside(c, sig, lo, hi):
    phi = lambda x: 0.5 * (1 + erf(x / sqrt(2)))  # noqa: E731
    return phi((lo - c) / sig) + 1 - phi((hi - c) / sig)


def def_range(path, name):
    """(first, last) line of a top-level def: from 'def name(' to the line before the next top-level statement."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    i = next(k for k, ln in enumerate(lines) if re.match(rf"def {name}\(", ln))
    j = i + 1
    while j < len(lines) and (not lines[j] or lines[j][0] in " \t#" or lines[j].startswith(")")):
        j += 1
    while lines[j - 1].strip() == "":
        j -= 1
    return i + 1, j


def part_inventory(out):
    D = RAW / "Data"
    sp = pd.read_csv(D / "sample_spectra.csv")
    L = ["# v0.15-a9prep: Hick et al. (2026) laboratory moisture spectra, inventory (inputs only)", "",
         "No model output: no prediction, no refit, no moisture copy, no transfer fit, no coverage number. The "
         "repository was read as CSV only (notebook not run, environment not installed, nothing imported from it).", ""]
    clone = json.loads((out.parent / "hashes" / "clone.json").read_text(encoding="utf-8")) \
        if (out.parent / "hashes" / "clone.json").exists() else git_head(RAW)
    H = pd.read_csv(out.parent / "hashes" / "hashes.csv") if (out.parent / "hashes" / "hashes.csv").exists() else None
    L += ["## 1. Source", "", f"{URL}, commit `{clone['commit']}` ({clone['commit_date']}), cloned 2026-12-07 into "
          "data/Hick_2026/raw (git-ignored). MIT licence. Cite Hick, D., Chapman, P. J., Breure, T. S., & Ziv, G. (2026), "
          "European Journal of Soil Science (README DOI is a placeholder `[insert DOI here]`; check later); Zenodo "
          "10.5281/zenodo.19461911.", ""]
    if H is not None:
        L += [md(H), ""]

    # ---------------------------------------------------------------- 2. spectra
    wl = np.sort(sp.wavelength.unique())
    step = np.unique(np.round(np.diff(wl), 9))
    gaps = [(float(a), float(b)) for a, b in zip(wl[:-1], wl[1:]) if b - a > step.min() + 1e-9]
    per = sp.groupby(["sample", "SM"]).size()
    full = bool((per == len(wl)).all())
    dup = int(sp.duplicated(["sample", "SM", "wavelength"]).sum())
    R = sp.reflectance.values
    n_nan, n_neg, n_gt1, n_zero = int(np.isnan(R).sum()), int((R < 0).sum()), int((R > 1).sum()), int((R == 0).sum())
    L += ["## 2. Spectra (Data/sample_spectra.csv)", "",
          f"- Layout: **long**, one row per (sample, SM, wavelength). Columns: {', '.join(sp.columns)}. "
          f"{len(sp):,} rows x {sp.shape[1]} columns.",
          f"- Spectra: {len(per)} (sample, theta) pairs over {sp['sample'].nunique()} samples; every spectrum has all "
          f"{len(wl)} wavelengths: {full}; duplicate (sample, SM, wavelength) rows: {dup}.",
          f"- Wavelength: {wl.min():g}-{wl.max():g} nm, step {', '.join(f'{s:g}' for s in step)} nm, "
          f"gaps: {gaps if gaps else 'none'}.",
          f"- Reflectance: {np.nanmin(R):.4f}-{np.nanmax(R):.4f} (0-1 scale, not %); NaN {n_nan}, negative {n_neg}, "
          f"> 1 {n_gt1}, exactly 0 {n_zero}.", ""]

    # PRISMA coverage
    wp = load_wavelengths(ROOT / "data/HYPERVIEW2")["prisma"]
    keep = AB.b_input_bands(len(wp))
    fw = O.local_spacing(wp)
    sig = fw / (2 * np.sqrt(2 * np.log(2)))
    lo, hi = wl.min(), wl.max()
    Pc = pd.DataFrame(dict(band=np.arange(len(wp)), centre_nm=wp, fwhm_nm=fw, in_model=keep))
    Pc["outside_mass"] = [gauss_outside(c, s, lo, hi) for c, s in zip(wp, sig)]
    Pc["covered"] = [(c - 3 * s >= lo) and (c + 3 * s <= hi) and not any(a < c + 3 * s and b > c - 3 * s for a, b in gaps)
                     for c, s in zip(wp, sig)]
    Pc.to_csv(out / "prisma_coverage.csv", index=False)
    Pm = Pc[Pc.in_model]
    notp = Pm[~Pm.covered]
    # S2 coverage
    Srows = []
    for sheet in ("S2A", "S2B"):
        g, W = AB.s2_response(sheet)
        aligned = bool(np.array_equal(g[np.clip(np.searchsorted(g, wl), 0, len(g) - 1)], wl))
        inside = (g >= lo) & (g <= hi) & np.isin(g, wl)
        for k, band in enumerate(AB.S2_COLS):
            nz = g[W[k] > 0]
            Srows.append(dict(platform=sheet, band=band, response_from_nm=float(nz.min()), response_to_nm=float(nz.max()),
                              share_outside_file=float(W[k][~inside].sum() / W[k].sum()),
                              file_grid_in_response_grid=aligned))
    Sc = pd.DataFrame(Srows)
    Sc["covered"] = Sc.share_outside_file <= 1e-12     # weight summed outside the grid (no 1 - x rounding)
    Sc.to_csv(out / "s2_coverage.csv", index=False)
    nots = Sc[~Sc.covered]
    L += ["### Wavelength coverage", "",
          f"- **PRISMA, analysis model**: {int(keep.sum())} bands, centres {Pm.centre_nm.min():.1f}-{Pm.centre_nm.max():.1f} nm "
          f"(A1.4 Gaussian, FWHM = local spacing {Pm.fwhm_nm.min():.1f}-{Pm.fwhm_nm.max():.1f} nm). Covered (+/- 3 sigma inside "
          f"{lo:g}-{hi:g} nm, no gap): {int(Pm.covered.sum())} of {len(Pm)}; largest Gaussian mass outside the file "
          f"{Pm.outside_mass.max():.1e} (band {int(Pm.band[Pm.outside_mass.idxmax()])}, {Pm.centre_nm[Pm.outside_mass.idxmax()]:.1f} nm). "
          f"**Not covered: {', '.join(f'band {int(r.band)} ({r.centre_nm:.1f} nm)' for r in notp.itertuples()) or 'none'}.**",
          f"- All 230 PRISMA bands (for reference): covered {int(Pc.covered.sum())} of 230; not covered: "
          f"{', '.join(f'{int(r.band)} ({r.centre_nm:.1f} nm)' for r in Pc[~Pc.covered].itertuples()) or 'none'}.",
          f"- **Sentinel-2 B1-B12 (B10 excluded), S2A and S2B responses**: the file grid lies on the response grid: "
          f"{bool(Sc.file_grid_in_response_grid.all())}. Largest share of a response outside the file grid: "
          f"{Sc.share_outside_file.max():.1e}. **Not covered: "
          f"{', '.join(f'{r.platform} {r.band}' for r in nots.itertuples()) or 'none'}.**", "",
          md(Sc[Sc.platform == "S2A"].drop(columns=["file_grid_in_response_grid"]), "{:.4g}"), "",
          "(S2B rows: s2_coverage.csv; per PRISMA band: prisma_coverage.csv.)", ""]

    # per-sample moisture table
    th = sp.groupby("sample").SM.unique().map(np.sort)
    lob_meta, _, _ = AB.lob_data()
    rows = []
    for s, v in th.items():
        lv_in = [x for x in AB.SMC_LEVELS if v.min() <= x <= v.max()]
        rows.append({"Sample": int(s), "Spectra": len(v), "theta values (vol%)": ", ".join(f"{x:.2f}" for x in v),
                     "min theta": float(v.min()), "max theta": float(v.max()),
                     "lowest theta = 0 (dry spectrum present)": "yes" if v.min() == 0 else f"no ({v.min():g})",
                     "Lobell levels 5/9/16/23 in range": ", ".join(map(str, lv_in)) or "none"})
    T = pd.DataFrame(rows)
    T.to_csv(out / "moisture_per_sample.csv", index=False)
    allth = sp.SM.unique()
    lob_rng = lob_meta.groupby("soil").smc.agg(["min", "max", "size"])
    n_lv = sum(len(r.split(", ")) if r != "none" else 0 for r in T["Lobell levels 5/9/16/23 in range"])
    L += ["### Moisture per sample (theta = column SM, vol%)", "", md(T, "{:.2f}"), "",
          f"- Overall: {len(per)} spectra; theta {allth.min():g}-{allth.max():.2f} vol%; {int((T['min theta'] == 0).sum())} of "
          f"{len(T)} samples have a theta = 0 spectrum (oven-dry vs air-dry not stated in the repository); spectra per "
          f"sample {T.Spectra.min()}-{T.Spectra.max()} (median {T.Spectra.median():g}); max theta per sample "
          f"{T['max theta'].min():.2f}-{T['max theta'].max():.2f} (median {T['max theta'].median():.2f}).",
          f"- Lobell & Asner (data/Lobell_2002, lob_data): {lob_meta.soil.nunique()} soils, {len(lob_meta)} spectra, SMCv "
          f"{lob_meta.smc.min():g}-{lob_meta.smc.max():g} vol% (per soil max: "
          f"{', '.join(f'{int(m):g}' for m in lob_rng['max'])}). Hick reaches {allth.max():.1f} vol% "
          f"({'below' if allth.max() < lob_meta.smc.max() else 'at or above'} Lobell's {lob_meta.smc.max():g}).",
          f"- Lobell levels inside a sample's range (lob_setup rule, counted only, no copy made): {n_lv} of "
          f"{4 * len(T)} sample-levels; 23 vol% is out of range for "
          f"{int((T['max theta'] < 23).sum())} samples.", ""]

    # noise
    sp = sp.sort_values(["sample", "SM", "wavelength"])
    cube = sp.reflectance.values.reshape(len(per), len(wl))
    keys = sp[["sample", "SM"]].drop_duplicates().values
    dry = keys[:, 1] == 0
    Nrows = []
    for name, (a, b) in WINDOWS.items():
        m = (wl >= a) & (wl <= b)
        J = np.abs(np.diff(cube[:, m], axis=1))
        i, j = np.unravel_index(np.argmax(J), J.shape)
        Nrows.append({"Window": name, "Wavelengths": int(m.sum()), "Mean jump (all 214)": float(J.mean()),
                      "Max jump": float(J.max()),
                      "Max at": f"sample {int(keys[i, 0])}, theta {keys[i, 1]:.2f}, {wl[m][j]:g}-{wl[m][j + 1]:g} nm",
                      "Mean jump, theta = 0": float(J[dry].mean()), "Mean jump, theta > 0": float(J[~dry].mean()),
                      "Mean reflectance": float(cube[:, m].mean())})
    N = pd.DataFrame(Nrows)
    N.to_csv(out / "noise.csv", index=False)
    L += ["### Noise check (no smoothing; report only)", "",
          "Point-to-point jump |R(l+1) - R(l)| between neighbouring 1-nm samples inside the window, per spectrum; mean "
          "and max over all spectra (reflectance units).", "", md(N, "{:.2e}"), ""]

    # ---------------------------------------------------------------- 3. soil properties
    at = pd.read_csv(D / "samples_attributes.csv")
    cf = pd.read_csv(D / "samples_cfactor.csv")
    sf = pd.read_csv(D / "samples_sfactor.csv")
    lu = pd.read_csv(D / "samples_LUCASID_lookuptable.csv")
    Prow = []
    for c in PROPS:
        x = pd.to_numeric(at[c], errors="coerce")
        Prow.append({"Property": c, "Unit": UNITS[c], "n": int(x.notna().sum()), "Missing": int(x.isna().sum()),
                     "Min": float(x.min()), "Median": float(x.median()), "Max": float(x.max())})
    P = pd.DataFrame(Prow)
    P.to_csv(out / "soil_properties.csv", index=False)
    tex = (at.clay + at.silt + at.sand)
    ids = {"spectra": set(sp["sample"].unique()), "attributes": set(at["index"]), "cfactor": set(cf["index"]),
           "sfactor": set(sf["index"]), "LUCAS lookup": set(lu["sample"])}
    same_ids = all(v == ids["spectra"] for v in ids.values())
    cf_w, sf_w = cf.columns[1:].astype(float), sf.columns[1:].astype(float)
    pid = lu.POINTID.dropna()
    L += ["## 3. Soil properties", "",
          f"- samples_attributes.csv: {at.shape[0]} rows x {at.shape[1]} columns: {', '.join(at.columns)}. No unit is stated "
          "in the file or the README except BD (see table). Categorical: NUTS_0 (" +
          f"{at.NUTS_0.nunique()} countries), LC1_Desc, USDA, Soil_Code, Texture. Missing values (all columns): "
          f"{int(at.isna().sum().sum())}.",
          f"- clay + silt + sand: {tex.min():g}-{tex.max():g} (median {tex.median():g}).",
          f"- Sample IDs identical in all five files: {same_ids} ({len(ids['spectra'])} IDs, "
          f"{min(ids['spectra'])}-{max(ids['spectra'])}).", "", md(P, "{:.4g}"), "",
          f"- samples_cfactor.csv: {cf.shape[0]} rows x {cf.shape[1]} columns (index + {len(cf_w)} wavelengths "
          f"{cf_w.min():g}-{cf_w.max():g} nm); NaN {int(cf.isna().sum().sum())}. samples_sfactor.csv: {sf.shape[0]} x "
          f"{sf.shape[1]} (index + {len(sf_w)} wavelengths {sf_w.min():g}-{sf_w.max():g} nm); NaN {int(sf.isna().sum().sum())}. "
          "Both are derived by the authors' notebook (c-factor of the exponential decay; s-factor on degree of saturation, "
          "README); not used here.",
          f"- samples_LUCASID_lookuptable.csv: columns {', '.join(lu.columns)}; {len(lu)} rows, POINTID present for "
          f"{len(pid)} ({pid.nunique()} unique), missing for {int(lu.POINTID.isna().sum())} (sample "
          f"{', '.join(str(int(s)) for s in lu['sample'][lu.POINTID.isna()])}, NUTS_0 "
          f"{', '.join(at.set_index('index').loc[lu['sample'][lu.POINTID.isna()], 'NUTS_0'])}). Survey year: **not stated** "
          "in the file or the README. The file also holds coordinates (TH_LAT, TH_LONG): not reproduced here. "
          "No join to the LUCAS heavy-metals file was attempted (that file has no POINT_ID; HANDOFF section 8, item 1).", ""]

    # ---------------------------------------------------------------- 4. code reuse (read only)
    a3b = ROOT / "hv2bench/scripts/analysis_v08_a3b.py"
    a7p = ROOT / "hv2bench/scripts/run_v10_a7.py"
    a7a = ROOT / "hv2bench/scripts/analysis_v10_a7.py"
    oss = ROOT / "hv2bench/hv2bench/ossl.py"
    rng = {n: def_range(a3b, n) for n in ("lob_data", "s2_response", "lob_setup", "lab_bundle", "transfer_bundle",
                                           "b_input_bands", "stage_lobell", "near23", "lv", "stage_lobfit")}
    rng7 = {n: def_range(a7p, n) for n in ("setup", "input_bundle", "copy_bundle")}
    rngo = {n: def_range(oss, n) for n in ("gaussian_srf", "local_spacing", "resample")}
    soil7 = def_range(a7a, "soil_of")
    src = a3b.read_text(encoding="utf-8").splitlines()
    ln_fx = next(i + 1 for i, s in enumerate(src) if '"Soil": int(k[1])' in s)
    ln_lvl = next(i + 1 for i, s in enumerate(src) if s.startswith("SMC_LEVELS"))
    ln_cg = next(i + 1 for i, s in enumerate(src) if s.startswith("C_GRID"))
    ln_f0 = next(i + 1 for i, s in enumerate(src) if s.strip() == "for v in SMC_LEVELS:")
    ln_f1 = next(i + 1 for i, s in enumerate(src) if 'factors[f"s{s}v{v}"]' in s)
    s2_ok = bool(Sc.file_grid_in_response_grid.all())
    r = lambda d, n, f="analysis_v08_a3b.py": f"{f}:{d[n][0]}-{d[n][1]}"  # noqa: E731
    C = pd.DataFrame([
        {"Used for": "Lobell spectra loader", "File:lines / function": r(rng, "lob_data") + " `lob_data()`",
         "Expects": "data/Lobell_2002/raw/Lobell_2002.csv with the recorded SHA-256 (LOB_SHA), one tab file per spectrum "
                    "(columns Wvl, R; one shared grid); meta columns ID, SMCv, Name, Refl_file -> soil, smc (vol%), short",
         "Hick as is?": "**no**", "Adapter needed": "a Hick loader returning the same (meta, wl, R): meta with soil = "
                    "sample, smc = SM (vol%), Name (e.g. 'Hick <id>'); wl = 350-2500 nm; R (214, 2151) from the long CSV "
                    "pivoted; its own SHA check"},
        {"Used for": "A3.5 setup: resampling, dry reference, transfer fit, level factors",
         "File:lines / function": r(rng, "lob_setup") + " `lob_setup(b)`",
         "Expects": "calls lob_data() internally (not a parameter); b.wl['prisma'] (230), b.wl['s2']; returns Rp, Rs, dry, "
                    "dry_of, fit, factors keyed 's{soil}v{level}'",
         "Hick as is?": "**no**", "Adapter needed": "lob_setup with (meta, wl, R) as arguments (or a Hick copy of it); the "
                    "math itself needs no change; the signature hash would differ (intended)"},
        {"Used for": "A3.5 (b) drift and (c) interval width / E_Lob",
         "File:lines / function": r(rng, "stage_lobell") + " `stage_lobell` ((b) drift from the `# (b) drift` block, "
                                  "(c) from `# (c) widths`); helper " + r(rng, "near23") + " `near23`",
         "Expects": "saved prediction units results/v0.8/a3/lob_units/*.npz (stage lobpred) whose signature equals "
                    "lob_setup's; meta.Name, meta.soil, meta.smc; dry_of; levels from factors; 4 soils",
         "Hick as is?": "**no**", "Adapter needed": "needs new predictions of the saved models on Hick spectra (a lobpred-like "
                    "stage with its own units folder) = model output, not allowed in this block; plus the loader / setup "
                    "adapters above and a two-digit-safe level parser"},
        {"Used for": "Lobell transfer factor -> wet copy of a plot (A3.5 transfer, A7 P1/P2)",
         "File:lines / function": r(rng, "transfer_bundle") + " `transfer_bundle(b, Fp, Fs)`; factors built in "
                                  f"analysis_v08_a3b.py:{ln_f0}-{ln_f1} (lob_setup)",
         "Expects": "Fp (230,), Fs (12,) factors on PRISMA / S2 bands; clip as-observed at 0, multiply",
         "Hick as is?": "yes (given factors)", "Adapter needed": "none for the function; the factors come from lob_setup "
                    "(adapter above)"},
        {"Used for": "A7 wet sets: the 12 Lobell copies per held-out-soil fold",
         "File:lines / function": f"run_v10_a7.py:{rng7['setup'][0]}-{rng7['setup'][1]} `setup()` (levels = "
                                  f"list(Lb['factors'])), {rng7['input_bundle'][0]}-{rng7['copy_bundle'][1]} "
                                  "`input_bundle` / `copy_bundle`; W_s and `soil_of` in analysis_v10_a7.py:"
                                  f"{soil7[0]}-{soil7[1]}",
         "Expects": "AB.lob_setup factors for 4 soils x 4 levels = 16; W_s = levels of the 3 soils other than the "
                    "held-out soil = 12 copies (analysis_v10_a7.py docstring)",
         "Hick as is?": "**no**", "Adapter needed": "lob_setup adapter; W_s definition for 28 samples (which samples / "
                    "levels enter a fold) is a registration matter for A9, not a code change"},
        {"Used for": "S2 response",
         "File:lines / function": r(rng, "s2_response") + " `s2_response(sheet)`",
         "Expects": "sheet 'S2A' / 'S2B'; data/Sentinel2_SRF/raw xlsx with SRF_SHA; returns (grid nm, W (12, n)) in "
                    "S2_COLS order (B10 left out). lob_setup aligns by searchsorted: the file grid must lie on the response grid",
         "Hick as is?": "yes", "Adapter needed": f"none (Hick grid on the response grid: {s2_ok})"},
        {"Used for": "PRISMA resampling of lab spectra",
         "File:lines / function": f"ossl.py:{rngo['gaussian_srf'][0]}-{rngo['gaussian_srf'][1]} `gaussian_srf`, "
                                  f"{rngo['local_spacing'][0]}-{rngo['local_spacing'][1]} `local_spacing` (called in "
                                  f"lob_setup: `Wp = O.gaussian_srf(wl, wp, O.local_spacing(wp))`); also "
                                  f"{rngo['resample'][0]}-{rngo['resample'][1]} `resample`",
         "Expects": "source grid (any, nm), 230 PRISMA centres; rows normalised on the source grid; band rule "
                    + r(rng, "b_input_bands") + " `b_input_bands` (180 bands)",
         "Hick as is?": "yes", "Adapter needed": "none"},
        {"Used for": "Level-name parsing",
         "File:lines / function": f"analysis_v08_a3b.py:{ln_fx} (`int(k[1])`, stage_lobfit) and " + r(rng, "lv") +
                                  " `lv()`: `int(level[1])`",
         "Expects": "one-digit soil IDs ('s4v23')",
         "Hick as is?": "**no**", "Adapter needed": f"sample IDs 1-28: 's12v5' would give soil {int('s12v5'[1])}; use "
                    "the parser of analysis_v10_a7.soil_of (`int(level[1:].split('v')[0])`) or new level keys"},
    ])
    C.to_csv(out / "code_reuse.csv", index=False)
    L += ["## 4. Code reuse check (code read only; nothing run except the read-only helpers named in section 2)", "",
          md(C), "",
          f"- **Dry-reference rule (Lobell)**: R_d = each soil's spectrum with the lowest SMCv "
          f"(`dry[s] = d.smc.idxmin()`, in {r(rng, 'lob_setup')}); in Lobell every soil's driest spectrum is at SMCv 0. "
          f"Hick: every sample has a theta = 0 spectrum, so the same rule picks theta = 0.",
          f"- **Lobell copies**: SMC_LEVELS = {AB.SMC_LEVELS} vol% (analysis_v08_a3b.py:{ln_lvl}, A2.4), per soil; a "
          f"level outside the soil's measured range is skipped (none were for Lobell: 16 factors = 4 soils x 4 levels). "
          f"No binning: the factor is evaluated at the exact level from the per-soil, per-wavelength fit "
          f"R/R_d = a + (1 - a) exp(-c SMC) (c on {len(AB.C_GRID)} log-spaced values in [1e-3, 3] per vol%, "
          f"analysis_v08_a3b.py:{ln_cg}). A7 W_s per held-out-soil fold = 3 MARMIT copies + the 3 other soils x 4 "
          "levels = 12 Lobell copies.",
          "- The adapters are not written in this block.", ""]
    (out / "inventory.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
    meta = dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__, raw=str(RAW),
                clone=clone.get("commit"), windows=WINDOWS)
    (out / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    s = (f"Hick inventory: {len(per)} spectra, {len(T)} samples, {wl.min():g}-{wl.max():g} nm step {step.min():g}, "
         f"theta {allth.min():g}-{allth.max():.2f} vol%; PRISMA model bands not covered {len(notp)}, S2 bands not "
         f"covered {len(nots)}; NaN/neg/>1 {n_nan}/{n_neg}/{n_gt1}; soil IDs consistent {same_ids}")
    (out / "run_summary.txt").write_text(s + "\n", encoding="utf-8")
    print("\n".join(L))
    print(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["hashes", "inventory"], required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise SystemExit(f"STOP: {out} is not empty; never overwritten")
    (part_hashes if a.part == "hashes" else part_inventory)(out)


if __name__ == "__main__":
    main()
