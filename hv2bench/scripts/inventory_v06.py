#!/usr/bin/env python
"""hv2bench v0.6 inventories (draft A2.8 / A2.9 preparation). No model is fitted on any real label, and the
HYPERVIEW2 label file is never opened (prep_v06.LabelGuard): HYPERVIEW2's Cu / Zn distribution is taken from
the published quantiles in runs/20261021_180828_zn_cu_prisma_analysis/analysis.json and
reports/audit/summary.json.

    python inventory_v06.py --check OSSL  --out results/v0.6/prep/D_inventory_ossl/<timestamp>
    python inventory_v06.py --check DS801 --out results/v0.6/prep/D_inventory_ds801/<timestamp>
    python inventory_v06.py --check EST   --out results/v0.6/prep/C_estimate_a28_a29/<timestamp>
    python inventory_v06.py --check PLOT  --out results/v0.6/prep/D_distributions/<timestamp>
    python inventory_v06.py --check summary          (-> results/v0.6/prep/inventory_summary.md)

OSSL   4a: samples with a VisNIR spectrum and Mehlich-3 Cu (cu.ext_usda.a1063_mg.kg) or Zn
       (zn.ext_usda.a1073_mg.kg), per source dataset, with the site metadata of the soil-site table
       (data/OSSL/raw/ossl_soilsite_L0_v1.2.csv.gz). Also describes the Cu / Zn samples that have no VisNIR
       spectrum, because the first set turns out to be empty.
DS801  4b: USGS Data Series 801, 0-5 cm table (data/USGS_DS801/raw/Appendix_2b_Top5_18Sept2013.txt).
PLOT   Cu and Zn distributions of the inventoried sources next to HYPERVIEW2's published quantiles.
EST    5: wall-clock estimates for draft A2.8 (learning curve) and A2.9 (OSSL lab ceiling), from SYNTHETIC
       timing (random data of the right shapes) and the saved winner fit times of the newest TIMING run.
Every run writes to a NEW folder (an existing non-empty --out is refused).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hv2bench import __version__  # noqa: E402
import checks_v053 as V053  # noqa: E402
from diagnostics_v051 import md_table  # noqa: E402
from prep_v06 import LabelGuard, newest  # noqa: E402

PREP = ROOT / "results/v0.6/prep"
HV2_METHOD = "Mehlich-3 (organisers, pers. comm.)"
CHECKS = {"OSSL": "D_inventory_ossl", "DS801": "D_inventory_ds801", "PLOT": "D_distributions",
          "EST": "C_estimate_a28_a29"}
OSSL_RAW = ROOT / "data/OSSL/raw"
DS801_TXT = ROOT / "data/USGS_DS801/raw/Appendix_2b_Top5_18Sept2013.txt"
HV2_QUANT = ROOT / "runs/20261021_180828_zn_cu_prisma_analysis/analysis.json"
HV2_SUMMARY = ROOT / "reports/audit/summary.json"
KEY = ["dataset.code_ascii_txt", "id.layer_uuid_txt"]
CU, ZN = "cu.ext_usda.a1063_mg.kg", "zn.ext_usda.a1073_mg.kg"
Q = (1, 5, 25, 50, 75, 95, 99)
# Licences that allow research use (names as in the soil-site file; text at the URL in the same row).
RESEARCH_OK = {"CC-BY": "yes (attribution)", "CC0": "yes (public domain dedication)",
               "ODC Open Database License": "yes (attribution, share-alike)",
               "JRC License Agreement": "yes, non-commercial research only, after registration with ESDAC"}


def quantiles(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if not len(x):
        return {f"q{q}": np.nan for q in Q} | {"n": 0, "min": np.nan, "max": np.nan}
    return {f"q{q}": float(np.percentile(x, q)) for q in Q} | {"n": int(len(x)), "min": float(x.min()),
                                                                "max": float(x.max())}


def hv2_published():
    """HYPERVIEW2 Cu / Zn quantiles from published outputs (the label file is not opened)."""
    a = json.loads(HV2_QUANT.read_text(encoding="utf-8"))["targets"]
    s = json.loads(HV2_SUMMARY.read_text(encoding="utf-8"))["targets"]
    out = {}
    for el in ("Cu", "Zn"):
        qq = a[el]["quantiles"]
        out[el] = {f"q{q}": float(qq[str(q)]) for q in Q} | {"n": 1876, "min": s[el]["min"], "max": s[el]["max"]}
    return out


def _span(lo, hi, fmt="{:g}"):
    if pd.isna(lo) and pd.isna(hi):
        return "–"
    return f"{fmt.format(lo)}–{fmt.format(hi)}"


def _top(s, k=3):
    vc = s.dropna().astype(str).value_counts()
    return "; ".join(f"{i} {v}" for i, v in vc.head(k).items()) if len(vc) else "–"


# ============================================================================ 4a OSSL
def check_ossl(args, out):
    with LabelGuard() as guard:
        vis = pd.read_csv(OSSL_RAW / "ossl_visnir_L0_v1.2.csv.gz", low_memory=False)
        sc = [c for c in vis.columns if re.fullmatch(r"scan_visnir\.\d+_ref", c)]
        has = np.isfinite(vis[sc].to_numpy(float))
        wl = np.array([int(c.split(".")[1].split("_")[0]) for c in sc])
        v = vis[KEY + ["scan.visnir.license.title_ascii_txt"]].copy()
        v["visnir_any"] = has.any(1)
        v["visnir_400_2500"] = has[:, (wl >= 400) & (wl <= 2500)].all(1)
        del vis, has
        lab = pd.read_csv(OSSL_RAW / "ossl_soillab_L1_v1.2.csv.gz", low_memory=False, usecols=KEY + [CU, ZN])
        site = pd.read_csv(OSSL_RAW / "ossl_soilsite_L0_v1.2.csv.gz", low_memory=False)
    assert not guard.seen
    for name, d in (("visnir", v), ("lab", lab), ("site", site)):
        assert not d.duplicated(KEY).any(), f"duplicate keys in {name}"
    m = site.merge(v, on=KEY, how="left", validate="one_to_one").merge(lab, on=KEY, how="left",
                                                                         validate="one_to_one")
    m["cu"], m["zn"] = m[CU].notna(), m[ZN].notna()
    m["cuzn"] = m.cu | m.zn
    m["visnir_any"] = m.visnir_any.fillna(False).astype(bool)
    m["eligible"] = m.visnir_any & m.cuzn
    ds = "dataset.code_ascii_txt"

    # Table 1: every dataset: spectra, Cu / Zn, overlap, licences
    g = m.groupby(ds)
    T1 = pd.DataFrame({
        "rows (soil-site table)": g.size(),
        "VisNIR spectrum (any value)": g.visnir_any.sum(),
        "VisNIR 400–2500 nm complete": g.visnir_400_2500.sum(),
        "Mehlich-3 Cu": g.cu.sum(), "Mehlich-3 Zn": g.zn.sum(),
        "VisNIR and (Cu or Zn)": g.eligible.sum(),
        "dataset licence": g["dataset.license.title_ascii_txt"].agg(lambda s: "; ".join(sorted(set(map(str, s))))),
        "VisNIR scan licence": g["scan.visnir.license.title_ascii_txt"].agg(
            lambda s: "; ".join(sorted(set(map(str, s.dropna())))) or "–"),
    }).reset_index().rename(columns={ds: "dataset"})
    for c in T1.columns[1:7]:
        T1[c] = T1[c].astype(int)
    T1.to_csv(out / "ossl_by_dataset.csv", index=False)
    n_elig = int(m.eligible.sum())

    # Table 2: metadata of the eligible samples (VisNIR + Cu/Zn) or, if none, of the Cu/Zn samples
    def describe(sub):
        rows = []
        for name, d in sub.groupby(ds):
            pt = d["latitude.point_wgs84_dd"].notna() & d["longitude.point_wgs84_dd"].notna()
            err = d.loc[pt, "location.point.error_any_m"]
            lic = sorted(set(map(str, d["dataset.license.title_ascii_txt"])))
            rows.append({
                "dataset": name, "n (Cu or Zn)": len(d), "Cu": int(d.cu.sum()), "Zn": int(d.zn.sum()),
                "licence": "; ".join(lic),
                "research use": "; ".join(RESEARCH_OK.get(x, "unverified: read the licence") for x in lic),
                "licence URL": "; ".join(sorted(set(map(str, d["dataset.license.address_idn_url"])))),
                "countries (ISO 3166)": _top(d["location.country_iso.3166_txt"], 6),
                "n countries": int(d["location.country_iso.3166_txt"].nunique()),
                "depth upper (cm)": _span(d["layer.upper.depth_usda_cm"].min(), d["layer.upper.depth_usda_cm"].max()),
                "depth lower (cm)": _span(d["layer.lower.depth_usda_cm"].min(), d["layer.lower.depth_usda_cm"].max()),
                "upper depth 0 cm": int((d["layer.upper.depth_usda_cm"] == 0).sum()),
                "sampling dates": _span(d["observation.date.begin_iso.8601_yyyy.mm.dd"].min(),
                                        d["observation.date.end_iso.8601_yyyy.mm.dd"].max(), "{}"),
                "distinct date windows": int(d[["observation.date.begin_iso.8601_yyyy.mm.dd",
                                                "observation.date.end_iso.8601_yyyy.mm.dd"]].drop_duplicates().shape[0]),
                "with point coordinates": int(pt.sum()),
                "location error (m): min / median / max": (f"{err.min():g} / {err.median():g} / {err.max():g}"
                                                          if err.notna().any() else "not given"),
                "distinct Open Location Codes": int(d.loc[pt, "id.location_olc_txt"].nunique()),
                "distinct sites (coordinates rounded to 0.01°)": int(
                    d.loc[pt, ["latitude.point_wgs84_dd", "longitude.point_wgs84_dd"]].round(2).drop_duplicates().shape[0]),
                "texture: n with value / classes": f"{int(d['layer.texture_usda_txt'].notna().sum())} / "
                                                   f"{int(d['layer.texture_usda_txt'].nunique())}",
                "texture (top 3)": _top(d["layer.texture_usda_txt"]),
                "taxonomy: n with value / distinct taxa": f"{int(d['pedon.taxa_usda_txt'].notna().sum())} / "
                                                          f"{int(d['pedon.taxa_usda_txt'].nunique())}",
                "taxonomy (top 3)": _top(d["pedon.taxa_usda_txt"]),
                "dataset DOI": "; ".join(sorted(set(map(str, d["dataset.doi_idf_url"])))),
            })
        return pd.DataFrame(rows)
    basis = "VisNIR spectrum and Mehlich-3 Cu or Zn" if n_elig else \
        "Mehlich-3 Cu or Zn, NO VisNIR spectrum (the eligible set is empty)"
    T2 = describe(m[m.eligible] if n_elig else m[m.cuzn])
    T2.to_csv(out / "ossl_cuzn_metadata.csv", index=False)

    # distributions (mg/kg) per dataset, for the plot
    sub = m[m.eligible] if n_elig else m[m.cuzn]
    D = []
    for name, d in sub.groupby(ds):
        for el, col in (("Cu", CU), ("Zn", ZN)):
            D.append({"source": f"OSSL {name}", "element": el, "method": "Mehlich-3 (OSSL L1)",
                      "has_visnir": bool(n_elig), **quantiles(d[col])})
    pd.DataFrame(D).to_csv(out / "ossl_cuzn_quantiles.csv", index=False)

    # LUCAS note for 4c (no Cu / Zn in OSSL; ids for a later join)
    lu = m[m[ds] == "LUCAS.SSL"]
    lucas = {"n": int(len(lu)), "with VisNIR": int(lu.visnir_any.sum()),
             "id examples": lu["id.layer_local_c"].head(3).tolist(),
             "id prefixes (year)": lu["id.layer_local_c"].astype(str).str.split(".").str[0].value_counts().to_dict(),
             "countries": int(lu["location.country_iso.3166_txt"].nunique()),
             "location error (m)": sorted(set(lu["location.point.error_any_m"].dropna().tolist()))[:5]}

    L = ["## 4a. OSSL v1.2: VisNIR spectra with Mehlich-3 Cu / Zn", "",
         "Files: data/OSSL/raw/ossl_visnir_L0_v1.2.csv.gz, ossl_soillab_L1_v1.2.csv.gz, ossl_soilsite_L0_v1.2.csv.gz "
         "(SHA-256 in data/OSSL/raw/MANIFEST.json); join key dataset code + layer id (unique in all three). "
         f"Cu = `{CU}`, Zn = `{ZN}` (both 'Extractable, Mehlich3', mg/kg: OSSL L1 dictionary, "
         "reports/web_cache/docs_soilspectroscopy_org_db_desc_html.txt:60, :117). A VisNIR spectrum = at least one "
         "finite value in the scan_visnir columns.", "",
         f"**Samples with a VisNIR spectrum and Mehlich-3 Cu or Zn: {n_elig}.**", "",
         md_table(T1), "",
         f"### Metadata: {basis}", "",
         md_table(T2.set_index("dataset").T.rename_axis("field").reset_index()), "",
         f"LUCAS.SSL (for 4c): {lucas['n']:,} samples, {lucas['with VisNIR']:,} with VisNIR, "
         f"{lucas['countries']} countries, location error {lucas['location error (m)']} m; layer ids look like "
         f"`<year>.<point id>` (e.g. {', '.join(lucas['id examples'])}; prefixes {lucas['id prefixes (year)']}). "
         "No Cu or Zn column is filled for LUCAS in OSSL L1.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"eligible": n_elig, "cuzn_any_visnir_none": int(m.cuzn.sum()),
            "by_dataset_cuzn": T1.set_index("dataset")[["Mehlich-3 Cu", "Mehlich-3 Zn"]].to_dict(),
            "lucas": lucas}


# ============================================================================ 4b DS 801
STRICT_CROP = {"row crops", "small grains", "fallow"}  # NLCD 1992 cultivated classes (matched ignoring case)
BROAD_EXTRA = {"pasture/hay"}


def _num(s):
    """(values, censored mask, missing mask) for a DS 801 column: '<x' = below detection, 'N.S.' / '' = missing."""
    s = s.astype(str).str.strip()
    cens = s.str.startswith("<")
    miss = s.isin(["", "nan", "N.S.", "INS"])
    val = pd.to_numeric(s.where(~cens & ~miss), errors="coerce")
    return val, cens, miss


def _decimals(s):
    s = s.astype(str).str.strip()
    return s.str.split(".").str[1].fillna("").str.len()


def check_ds801(args, out):
    lines = DS801_TXT.read_text(encoding="latin-1").splitlines()
    h = next(i for i, ln in enumerate(lines) if ln.startswith("Top5_LabID\t"))
    cols = lines[h].split("\t")
    units = lines[h + 1].split("\t")
    rows = [ln.split("\t") for ln in lines[h + 2:] if ln.strip()]
    d = pd.DataFrame([r + [""] * (len(cols) - len(r)) for r in rows], columns=cols).iloc[:, :len(cols)]
    d = d[d.SiteID.str.strip() != ""]
    unit = dict(zip(cols, units))
    n = len(d)
    cu, cu_c, cu_m = _num(d.Top5_Cu)
    zn, zn_c, zn_m = _num(d.Top5_Zn)
    both = cu.notna() & zn.notna()
    lat, lon = pd.to_numeric(d.Latitude, errors="coerce"), pd.to_numeric(d.Longitude, errors="coerce")
    dl, dn = _decimals(d.Latitude), _decimals(d.Longitude)
    date = pd.to_datetime(d.CollDate.str.strip(), format="%m/%d/%y", errors="coerce")
    date4 = pd.to_datetime(d.CollDate.str.strip(), format="%m/%d/%Y", errors="coerce")
    lc1, lc2 = d.LandCover1.str.strip().replace("", np.nan), d.LandCover2.str.strip().replace("", np.nan)
    l2 = lc2.str.lower()
    pc = lc1 == "Planted/Cultivated"
    strict = pc & l2.isin(STRICT_CROP)
    broad = pc & l2.isin(STRICT_CROP | BROAD_EXTRA)
    orch = l2.str.startswith("orchards", na=False)
    med_lat = float(lat.median())
    res_lat_m = 1e-4 * 111_320
    res_lon_m = 1e-4 * 111_320 * np.cos(np.radians(med_lat))

    T = pd.DataFrame([
        ("rows (samples, 0–5 cm)", n, ""),
        ("distinct SiteID", d.SiteID.nunique(), ""),
        ("states", d.StateID.nunique(), ""),
        ("Top5_Depth values", "; ".join(f"{k} {v}" for k, v in d.Top5_Depth.str.strip().value_counts().items()), ""),
        ("Cu numeric / below detection / missing", f"{int(cu.notna().sum())} / {int(cu_c.sum())} / {int(cu_m.sum())}",
         f"unit {unit['Top5_Cu']}"),
        ("Zn numeric / below detection / missing", f"{int(zn.notna().sum())} / {int(zn_c.sum())} / {int(zn_m.sum())}",
         f"unit {unit['Top5_Zn']}"),
        ("sites with 0–5 cm Cu and Zn (both numeric)", int(both.sum()), ""),
        ("latitude decimals (count)", "; ".join(f"{k}: {v}" for k, v in dl.value_counts().sort_index().items()),
         "trailing zeros are not written, so fewer decimals need not mean lower precision"),
        ("longitude decimals (count)", "; ".join(f"{k}: {v}" for k, v in dn.value_counts().sort_index().items()), ""),
        ("coordinate resolution", f"0.0001° ≈ {res_lat_m:.1f} m N–S, {res_lon_m:.1f} m E–W at the median latitude "
                                  f"{med_lat:.1f}°", "GPS, WGS-84 (metadata); GPS accuracy not stated"),
        ("CollDate parsed as MM/DD/YY / as MM/DD/YYYY / unparsed",
         f"{int(date.notna().sum())} / {int(date4.notna().sum())} / {int((date.isna() & date4.isna()).sum())}",
         "metadata says mm/dd/yyyy; the file uses two-digit years"),
        ("collection dates", f"{date.min():%Y-%m-%d} to {date.max():%Y-%m-%d}", ""),
        ("by year", "; ".join(f"{int(k)}: {v}" for k, v in date.dt.year.value_counts().sort_index().items()), ""),
        ("LandCover1 filled", int(lc1.notna().sum()), "NLCD 1992 classification system (metadata)"),
        ("LandCover2 filled", int(lc2.notna().sum()), ""),
        ("likely cropland, strict (Planted/Cultivated + Row Crops / Small Grains / Fallow)", int(strict.sum()),
         f"with Cu and Zn: {int((strict & both).sum())}"),
        ("likely cropland, broad (strict + Pasture/Hay)", int(broad.sum()),
         f"with Cu and Zn: {int((broad & both).sum())}"),
        ("orchards / vineyards / tree farms (Non-Natural Woody; not counted above)", int(orch.sum()),
         f"with Cu and Zn: {int((orch & both).sum())}"),
    ], columns=["item", "value", "note"])
    T.to_csv(out / "ds801_summary.csv", index=False)
    LC1 = lc1.fillna("(empty)").value_counts().rename_axis("LandCover1").reset_index(name="sites")
    LC2 = (pd.DataFrame({"LandCover1": lc1.fillna("(empty)"), "LandCover2": lc2.fillna("(empty)")})
           .value_counts().rename("sites").reset_index())
    LC2 = LC2[LC2.LandCover1.isin(["Planted/Cultivated", "Non-Natural Woody"])]
    LC1.to_csv(out / "ds801_landcover1.csv", index=False)
    LC2.to_csv(out / "ds801_landcover2_cultivated.csv", index=False)
    D = []
    for lab_, mask in (("USGS DS 801, all sites", both), ("USGS DS 801, cropland (strict)", strict & both)):
        for el, x in (("Cu", cu), ("Zn", zn)):
            D.append({"source": lab_, "element": el, "method": "near-total 4-acid, ICP-AES", "has_visnir": False,
                      **quantiles(x[mask])})
    pd.DataFrame(D).to_csv(out / "ds801_cuzn_quantiles.csv", index=False)
    L = ["## 4b. USGS Data Series 801: 0–5 cm samples", "",
         "Smith et al. (2013), https://doi.org/10.3133/ds801 (public domain, USGS). File: "
         "data/USGS_DS801/raw/Appendix_2b_Top5_18Sept2013.txt (SHA-256 in data/USGS_DS801/raw/MANIFEST.json); "
         "field definitions: Appendix_5_Metadata.pdf. Cu and Zn: ICP-AES after a near-total digestion in HCl, HNO3, "
         "HClO4 and HF (metadata, attributes Top5_Cu and Top5_Zn), i.e. **total, not Mehlich-3**. The file holds no "
         "spectra.", "", md_table(T), "", md_table(LC1), "", md_table(LC2), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"rows": n, "cu_zn_sites": int(both.sum()), "strict_cropland": int(strict.sum()),
            "strict_cropland_cuzn": int((strict & both).sum()), "broad_cropland": int(broad.sum()),
            "orchards": int(orch.sum()),
            "dates": [f"{date.min():%Y-%m-%d}", f"{date.max():%Y-%m-%d}"]}


# ============================================================================ distribution plot
FLOOR = 0.01  # mg/kg; lowest value drawn on the log axis
def check_plot(args, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    with LabelGuard() as guard:
        hv = hv2_published()
    assert not guard.seen
    o = newest(PREP / CHECKS["OSSL"])
    u = newest(PREP / CHECKS["DS801"])
    D = pd.concat([pd.read_csv(o / "ossl_cuzn_quantiles.csv"), pd.read_csv(u / "ds801_cuzn_quantiles.csv")])
    D = pd.concat([pd.DataFrame([{"source": "HYPERVIEW2 (train, published quantiles)", "element": el,
                                  "method": HV2_METHOD, "has_visnir": True, **hv[el]}
                                 for el in ("Cu", "Zn")]), D], ignore_index=True)
    D.to_csv(out / "distributions.csv", index=False)
    fam = lambda s: "HYPERVIEW2" if s.startswith("HYPERVIEW2") else ("OSSL" if s.startswith("OSSL") else "USGS DS 801")  # noqa: E731
    # reference palette slots 1-3 (dataviz skill, references/palette.md; validated all-pairs for 3 slots)
    col = {"HYPERVIEW2": "#2a78d6", "OSSL": "#eb6834", "USGS DS 801": "#1baf7a"}
    ink, ink2, grid, surf = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
    sources = list(dict.fromkeys(D.source))
    fig, axes = plt.subplots(1, 2, figsize=(11, 0.55 * len(sources) + 1.6), sharey=True, facecolor=surf)
    for ax, el in zip(axes, ("Cu", "Zn")):
        ax.set_facecolor(surf)
        for i, s in enumerate(sources):
            r = D[(D.source == s) & (D.element == el)].iloc[0]
            y = len(sources) - 1 - i
            c = col[fam(s)]
            if r.n == 0:
                continue
            fl = lambda v: max(v, FLOOR)  # noqa: E731  log axis: values below FLOOR drawn at FLOOR
            ax.plot([fl(r.q1), r.q99], [y, y], color=c, lw=1.2, solid_capstyle="round")
            ax.plot([fl(r.q5), r.q95], [y, y], color=c, lw=3, solid_capstyle="round")
            if r.q1 < FLOOR:
                ax.plot([FLOOR], [y], marker="<", ms=8, color=c, mec=surf, mew=1.5)
            ax.add_patch(plt.Rectangle((fl(r.q25), y - 0.22), r.q75 - fl(r.q25), 0.44, facecolor=c, edgecolor=surf,
                                       lw=2, alpha=0.9))
            ax.plot([r.q50, r.q50], [y - 0.3, y + 0.3], color=ink, lw=2)
            ax.text(r.q99 * 1.08, y, f"n={int(r.n):,}", va="center", fontsize=8, color=ink2)
        ax.set_xscale("log")
        ax.set_title(f"{el} (mg/kg, log scale)", color=ink, fontsize=11, loc="left")
        ax.grid(axis="x", color=grid, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_color(ink2)
        ax.tick_params(colors=ink2, labelsize=9, left=False)
        lo = max(D[D.element == el].q1.min(), FLOOR)
        hi = D[D.element == el].q99.max()
        ax.set_xlim(lo / 1.6, hi * 2.2)
    axes[0].set_yticks(range(len(sources)))
    axes[0].set_yticklabels([f"{s}\n{D[D.source == s].method.iloc[0]}" for s in sources][::-1], fontsize=8.5,
                            color=ink)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=c, lw=6, label=k) for k, c in col.items()]
    handles += [Line2D([], [], color=ink, lw=2, label="median"), Line2D([], [], color=ink2, lw=3, label="5–95 %"),
                Line2D([], [], color=ink2, lw=1.2, label="1–99 %; box 25–75 %")]
    fig.legend(handles=handles, loc="lower center", ncol=6, frameon=False, fontsize=8.5, labelcolor=ink)
    fig.suptitle("Cu and Zn concentrations: HYPERVIEW2 vs candidate external sources (extraction methods differ)",
                 x=0.01, ha="left", fontsize=11.5, color=ink)
    fig.tight_layout(rect=(0, 0.06, 1, 0.97))
    fig.savefig(out / "cuzn_distributions.png", dpi=160, facecolor=surf)
    T = D[["source", "element", "method", "n", "min", "q1", "q5", "q25", "q50", "q75", "q95", "q99", "max"]]
    L = ["## Cu and Zn distributions next to HYPERVIEW2", "",
         "HYPERVIEW2: published quantiles of the 1,876 training plots (runs/20261021_180828_zn_cu_prisma_analysis/"
         "analysis.json:38-70; min / max from reports/audit/summary.json:310-383); train_gt.csv not opened. The "
         "HYPERVIEW2 labels are Mehlich-3 (organisers, personal communication, J. Nalepa, 10 Nov 2026; "
         "data/HYPERVIEW2/README.md line 28 says only 'laboratory extracted'), the same extraction as the OSSL "
         "values. DS 801 values are near-total and are not on the same scale; the plot shows ranges only. Log "
         "axis: quantiles below "
         f"{FLOOR} mg/kg (exact zeros in KSSL, the 0.001 value in AfSIS-1 Cu) are drawn at {FLOOR} and marked ◂; the "
         "table gives the true values.", "",
         f"Inputs: {o.relative_to(ROOT).as_posix()}, {u.relative_to(ROOT).as_posix()}.", "",
         "![Cu and Zn distributions](cuzn_distributions.png)", "", md_table(T, floatfmt=".3g"), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"sources": sources}


# ============================================================================ 5 time estimates
def _et_time(n, p, n_jobs, reps, trees, mf, leaf, seed=0):
    from joblib import parallel_config
    from sklearn.ensemble import ExtraTreesRegressor
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, p))
    y = X[:, :5] @ rng.normal(size=5) + rng.normal(size=n)
    ts = []
    for _ in range(reps):
        with parallel_config(backend="threading"):
            t0 = time.perf_counter()
            ExtraTreesRegressor(n_estimators=trees, max_features=mf, min_samples_leaf=leaf, bootstrap=False,
                                random_state=1, n_jobs=n_jobs).fit(X, y)
            ts.append(time.perf_counter() - t0)
    return float(np.median(ts))


def _rs_time(n, p, n_jobs, seed=0):
    """The real A2.9 search: SPECS['et'] with --tune 20 in inner grouped 3-fold CV (models_classical.SkModel)."""
    from hv2bench.models_classical import SPECS, SkModel
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, p))
    y = X[:, :5] @ rng.normal(size=5) + rng.normal(size=n)
    groups = np.arange(n)
    m = SkModel("et", tune=20, n_jobs=n_jobs, seed=0)
    t0 = time.perf_counter()
    m._search(SPECS["et"]["make"](0, n_jobs), X, y, groups)
    t_et = time.perf_counter() - t0
    mp = SkModel("plsr", tune=0, n_jobs=n_jobs, seed=0)
    t0 = time.perf_counter()
    mp._search(SPECS["plsr"]["make"](0, n_jobs), X, y, groups)
    return t_et, time.perf_counter() - t0


def check_est(args, out):
    with LabelGuard() as guard:
        fd = pd.read_csv(V053.ET_RUN / "folds.csv")
    assert not guard.seen
    n_tr = [int((fd.fold_r0 != f).sum()) for f in range(5)]
    tim = newest(PREP / "C_timing")
    t_w = json.loads((tim / "meta.json").read_text(encoding="utf-8"))["result"]["t_winner"]
    nj, W = args.n_jobs, args.workers
    rec = {"timing_run": tim.name, "t_winner_s": t_w, "n_train_r0": n_tr}

    # ---- A2.8: fit-time ratio vs training fraction (winner-like ExtraTrees, synthetic, as in TIMING r_aug)
    fr = [0.2, 0.4, 0.6, 0.8, 1.0]
    nn = int(np.mean(n_tr))
    t_f = {f: _et_time(int(round(f * nn)), 40, nj, 3, 300, None, 1) for f in fr}
    ratio = {f: t_f[f] / t_f[1.0] for f in fr}
    units = [(f, k) for f in fr for k in range(5)]

    def makespan(costs, w):  # longest-first list scheduling on w workers
        loads = [0.0] * w
        for c in sorted(costs, reverse=True):
            loads[loads.index(min(loads))] += c
        return max(loads)
    c28 = [ratio[f] * t_w for f, _ in units]
    c28_reuse = [ratio[f] * t_w for f, _ in units if f < 1.0]
    A28 = pd.DataFrame([{"fraction": f, "training plots (mean over folds)": int(round(f * nn)),
                         "ExtraTrees time ratio vs 1.0 (synthetic)": round(ratio[f], 3),
                         "assumed winner fit (s)": round(ratio[f] * t_w), "fits": 5} for f in fr])
    est28 = {"single_stream_h": sum(c28) / 3600, "wall_h": makespan(c28, W) / 3600,
             "single_stream_h_reuse_1.0": sum(c28_reuse) / 3600, "wall_h_reuse_1.0": makespan(c28_reuse, W) / 3600}

    # ---- A2.9: tuned ExtraTrees + PLSR per (fold, sensor, target); synthetic single-fit scaling + calibration
    sizes = [500, 1000, 2000, 4000, 8000]
    P = {"PRISMA-like": 230, "S2-like": 12}
    mf, leaf = 0.65, 3  # mean of the search space (max_features U(0.3, 1.0), min_samples_leaf 1-5)
    single = {(s, n): _et_time(n, P[s], nj, 1, 1000, mf, leaf) for s in P for n in sizes}
    fitp = {}
    for s in P:
        x = np.log([n for n in sizes])
        yv = np.log([single[(s, n)] for n in sizes])
        b, a = np.polyfit(x, yv, 1)
        fitp[s] = (float(np.exp(a)), float(b))
    t1 = lambda s, n: fitp[s][0] * n ** fitp[s][1]  # noqa: E731
    compose = lambda s, n: 60 * t1(s, 2 * n / 3) + t1(s, n)  # noqa: E731  20 draws x 3 inner folds + refit
    # calibration: the real RandomizedSearchCV at one size vs the composition
    n_cal = 1000
    rs_true = {s: _rs_time(n_cal, P[s], nj) for s in P}
    cal = {s: rs_true[s][0] / compose(s, n_cal) for s in P}
    pls = {s: rs_true[s][1] for s in P}
    # load: 4 concurrent copies of one fit vs the same fit alone
    n_load, s_load = 2000, "PRISMA-like"
    alone = single[(s_load, n_load)]
    cmd = [sys.executable, "-u", __file__, "--et-worker", str(n_load), str(P[s_load]), str(nj)]
    procs = [subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True, cwd=ROOT) for _ in range(W)]
    loaded = [float(p_.communicate()[0].strip().splitlines()[-1]) for p_ in procs]
    load = float(np.median(loaded)) / alone
    rows = []
    for n_total in args.ossl_n:
        n_train = int(round(0.8 * n_total))
        costs = []
        for s in P:
            c = cal[s] * compose(s, n_train) * load + pls[s] * (n_train / n_cal) * load
            costs += [c] * (5 * 2)  # 5 folds x 2 targets
        rows.append({"OSSL samples (hypothetical)": n_total, "training rows per fold": n_train,
                     "fits (fold x sensor x target)": len(costs),
                     "PRISMA-like fit (s)": round(costs[0]), "S2-like fit (s)": round(costs[-1]),
                     "single stream (h)": round(sum(costs) / 3600, 2),
                     f"wall clock, {W} workers (h)": round(makespan(costs, W) / 3600, 2)})
    A29 = pd.DataFrame(rows)
    S = pd.DataFrame([{"input": s, "bands": P[s], **{f"one fit n={n} (s)": round(single[(s, n)], 2) for n in sizes},
                       "exponent b (t ∝ n^b)": round(fitp[s][1], 2),
                       f"real RS-20 search n={n_cal} (s)": round(rs_true[s][0], 1),
                       "calibration (real / composed)": round(cal[s], 2),
                       f"PLSR grid n={n_cal} (s)": round(pls[s], 2)} for s in P])
    A28.to_csv(out / "a28_fractions.csv", index=False)
    A29.to_csv(out / "a29_estimates.csv", index=False)
    S.to_csv(out / "a29_scaling.csv", index=False)
    rec |= {"A28": est28, "A28_ratio": ratio, "A29": rows, "A29_calibration": cal, "A29_load_factor": load,
            "A29_loaded_s": loaded, "A29_alone_s": alone, "A29_exponent": {s: fitp[s][1] for s in P}}
    L = ["## 5. Run-time estimates for draft A2.8 and A2.9 (synthetic timing; no labels)", "",
         f"Wall clock = {W} claiming workers at n_jobs {nj} (longest-first scheduling of the fits).", "",
         "### A2.8 learning curve (winner without zero bands, repeat 0, 5 folds × 5 fractions)", "",
         f"Winner fit at full training size: {t_w:.0f} s (mean of saved v0.4 fit times under the same load, TIMING "
         f"run {tim.name}). Fit time at fraction f = that × the ExtraTrees fit-time ratio t(f·n)/t(n), timed on "
         f"synthetic data ({nn} × 40, 300 trees, max_features None, n_jobs {nj}, median of 3), the method used for "
         "the augmentation ratio in TIMING. Assumes the winner's inner searches scale like one ExtraTrees fit.", "",
         md_table(A28), "",
         f"Total: {est28['single_stream_h']:.1f} h single stream, **{est28['wall_h']:.1f} h wall clock**. If the "
         f"fraction-1.0 fits are the A2.3 repeat-0 units (same code, folds and seeds): "
         f"{est28['single_stream_h_reuse_1.0']:.1f} h / **{est28['wall_h_reuse_1.0']:.1f} h**.", "",
         "### A2.9 OSSL lab ceiling (PLSR + tuned ExtraTrees, 2 sensors × 2 targets × 5 folds)", "",
         "**The eligible OSSL set is empty (4a), so the size is hypothetical.** Tuned ExtraTrees = SPECS['et'] with "
         "--tune 20 (1,000 trees, inner grouped 3-fold, hv2bench/hv2bench/models_classical.py:128-132); PLSR = "
         "component grid (models_classical.py:108-116). Cost per fit = 60 inner fits at 2/3 of the rows + 1 refit, "
         "each from a power law fitted to single synthetic ExtraTrees fits (max_features 0.65, min_samples_leaf 3: "
         f"the means of the search space), × a calibration factor (the real search at n = {n_cal} / the composed "
         f"value), × a load factor ({W} copies of one PRISMA-like fit at n = {n_load} run at the same time vs alone: "
         f"{load:.2f}). Moisture predictions (m1–m4) add seconds and are not counted. One pooled model per sensor "
         "and target; per-dataset results come from the same predictions.", "",
         md_table(S), "", md_table(A29), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return rec


# ============================================================================ summary
def summary(args):
    git = V053.git_info()
    L = ["# v0.6 inventories and run-time estimates (draft A2.8 / A2.9)", "",
         f"hv2bench {__version__}, git {git['git_hash']}. No model was fitted on real labels and "
         "data/HYPERVIEW2/train_gt.csv was not opened (HYPERVIEW2 distributions are published quantiles). Each "
         "check folder holds one sub-folder per run; the newest is used. Draft amendment: "
         "reports/prereg-v1-a2_DRAFT_v0.6.md (A2.8, A2.9).", ""]
    for c in ("OSSL", "DS801", "4c", "PLOT", "EST"):
        if c == "4c":
            L += ["## 4c. LUCAS heavy metals", "",
                  "Skipped by instruction: waiting for ESDAC approval. Prepared: OSSL LUCAS.SSL layer ids have the "
                  "form `<year>.<point id>` (see 4a), so the heavy-metals file can be joined by point id once it "
                  "arrives; LUCAS use also needs the A1.2 licence confirmation.", ""]
            continue
        run = newest(PREP / CHECKS[c])
        if run is None:
            L += [f"## {c}: no run found", ""]
            continue
        txt = (run / "table.md").read_text(encoding="utf-8").rstrip()
        if c == "DS801":
            txt += ("

**Status (decision 2026-11-10):** recorded as a candidate for a later satellite test; not "
                    "part of amendment A2.")
        if c == "OSSL":
            txt += ("

**Decision 2026-11-10:** the OSSL Mehlich-3 samples are not used (no VisNIR spectra); A2.9 "
                    "uses LUCAS VisNIR + LUCAS Heavy Metals (aqua regia) once the file is provided.")
        txt = txt.replace("](cuzn_distributions.png)", f"]({CHECKS[c]}/{run.name}/cuzn_distributions.png)")
        L += [txt, "", f"Output: {CHECKS[c]}/{run.name}/.", ""]
    (PREP / "inventory_summary.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {PREP / 'inventory_summary.md'}")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--et-worker":  # helper for the load test
        n, p, nj = map(int, sys.argv[2:5])
        print(_et_time(n, p, nj, 1, 1000, 0.65, 3))
        return
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", choices=list(CHECKS) + ["summary"], required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--n-jobs", type=int, default=6)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--ossl-n", type=int, nargs="+", default=[1000, 4000, 20000],
                    help="hypothetical numbers of eligible OSSL samples for the A2.9 estimate")
    args = ap.parse_args()
    if args.check == "summary":
        return summary(args)
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} exists and is not empty: every run needs a new folder")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    git = V053.git_info()
    res = {"OSSL": check_ossl, "DS801": check_ds801, "PLOT": check_plot, "EST": check_est}[args.check](args, out)
    (out / "meta.json").write_text(json.dumps({"args": vars(args), "version": __version__, **git,
                                               "seconds": round(time.time() - t0, 1), "result": res}, indent=2,
                                              default=str), encoding="utf-8")
    (out / "run_summary.txt").write_text(f"{args.check}: " + json.dumps(res, default=str)[:400], encoding="utf-8")
    print((out / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
