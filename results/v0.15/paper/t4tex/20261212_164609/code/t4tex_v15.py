#!/usr/bin/env python
"""v0.15-t4tex: LaTeX body for the manuscript's Shapley table (Table 6 in the paper, "M-T4" in our reports), built from
SAVED A4 output only. No model, no fit, no Shapley computation: this script only reads saved files, re-aggregates saved
per-fold values as a check, and formats.

    python t4tex_v15.py --stage build  --out <new folder>   sources + hashes, regions, table (.tex/.md), checks,
                                                            cross-check, compile-test files
    python t4tex_v15.py --stage report --out <same folder>  compile the test document with pdflatex (if found, or
                                                            --pdflatex <path>), then write REPORT.md (never overwrites)

Inputs (read only):
    results/v0.8/a4/analysis/shapley/20261113_115607/  A4 output (run runs/20261113_115605_v08_a4_shapley)
    results/v0.8/a4/units/B__r*f*__a4.npz              stored group columns of the A4 prediction units ("groups" only)
    results/v0.11/paper/mt4/20261119_231302/           M-T4 table
    git tag prereg-v1-a4: PREREGISTRATION.md           A4.1 region definitions
    data/HYPERVIEW2/wavelengths.json                   band centres
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parent))
from hv2bench.data import load_wavelengths  # noqa: E402
import analysis_v08_a37 as R  # noqa: E402   zone_list (A3.7 zones on B's 180 input bands)
import analysis_v08_a4 as A4  # noqa: E402   GROUPS, group_cols, M4

A4_RES = ROOT / "results/v0.8/a4/analysis/shapley/20261113_115607"
A4_RUN = ROOT / "runs/20261113_115605_v08_a4_shapley"
A4_UNITS = ROOT / "results/v0.8/a4/units"
MT4 = ROOT / "results/v0.11/paper/mt4/20261119_231302"
MT4_RUN = ROOT / "runs/20261119_231300_v11_paper_mt4"
DATA = ROOT / "data/HYPERVIEW2"
TAG = "prereg-v1-a4"
A4_CODE_COMMIT = "bef71d8db574099937e43b559d35f32b1f8687c1"   # git_hash in A4_RES/meta.json
TOL = 1e-12

REGIONS = ["VIS", "NIR", "SWIR-1", "SWIR-2", "S2-VNIR", "S2-SWIR"]
COLS = [("Cu", "m4"), ("Cu", "lob23"), ("Zn", "m4"), ("Zn", "lob23")]
COLNAME = {"m4": "MARMIT m4", "lob23": "lab. transfer 23 vol%"}
# Registered A4.1 table (tag prereg-v1-a4), copied here and checked against the tagged file below.
REG_ROWS = {
    "VIS": ("Z1", "400–700", 37),
    "NIR": ("Z2–Z4", "700–1273", 55),
    "SWIR-1": ("Z5–Z8", "1273–1323 and 1518–1808", 32),
    "SWIR-2": ("Z9–Z13", "2040–2500 (to band 225, 2463 nm)", 56),
    "S2-VNIR": ("S2-VNIR", "B01–B09", 10),
    "S2-SWIR": ("S2-SWIR", "B11, B12", 2),
}
# Manuscript statements to cross-check (step 4 of the request); the manuscript is not changed.
MS = {
    "swir1_share": {("Cu", "m4"): 66, ("Cu", "lob23"): 72, ("Zn", "m4"): 48, ("Zn", "lob23"): 50},
    "s2vnir_range": (26, 34),
    "vis_range": (9, 18),
    "whole_range": (0.473, 0.636),
    "largest_cu": {14},
    "largest_zn": {11, 12},
    "swir1_fold_range": (26, 103),
}


def rel(p):
    p = Path(p).resolve()
    return p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else p.as_posix()


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, check=True).stdout


def write_new(path: Path, text: str):
    """Write a new file; never overwrite."""
    if path.exists():
        raise SystemExit(f"refusing to overwrite {rel(path)}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def read_csv(p):
    return pd.read_csv(p, float_precision="round_trip")


# ============================================================================ step 1: sources
def sources(out):
    rows = []

    def add(p, role):
        rows.append(dict(path=rel(p), role=role, bytes=p.stat().st_size, sha256=sha256(p)))

    add(MT4 / "table_mt4.md", "M-T4 table (condensed, the table in our reports)")
    for f in ("table_mt4.csv", "table_mt4_full_all_plots.csv", "table_mt4.tex", "meta.json"):
        add(MT4 / f, "M-T4 folder")
    for f in sorted(MT4_RUN.iterdir()):
        add(f, "M-T4 run record")
    for f in sorted(A4_RES.iterdir()):
        add(f, "A4 Shapley output (values used: shapley_mean.csv; checks: per_fold, additivity, coalitions_sse)")
    for f in sorted(A4_RUN.iterdir()):
        add(f, "A4 run record")
    units = sorted(A4_UNITS.glob("B__r*f*__a4.npz"))
    for f in units:
        add(f, "A4 prediction unit (only its stored 'groups' field is read)")
    add(DATA / "wavelengths.json", "band centres")
    for f in ("hv2bench/scripts/analysis_v08_a4.py", "hv2bench/scripts/analysis_v08_a37.py", "hv2bench/scripts/analysis_v07.py",
              "hv2bench/hv2bench/data.py"):
        add(ROOT / f, "code (working tree) used for region columns")
    # registration at the tag: hash of the tagged file's bytes
    reg = git("show", f"{TAG}:PREREGISTRATION.md")
    rows.append(dict(path=f"git {TAG}:PREREGISTRATION.md (commit {git('rev-list', '-n1', TAG).decode().strip()})",
                     role="A4 registration (A4.1 region table)", bytes=len(reg), sha256=hashlib.sha256(reg).hexdigest()))
    S = pd.DataFrame(rows)
    S.to_csv(out / "sources.csv", index=False)

    # code at the A4 commit vs working tree
    code_same = {}
    for f in ("hv2bench/scripts/analysis_v08_a4.py", "hv2bench/scripts/analysis_v08_a37.py", "hv2bench/scripts/analysis_v07.py",
              "hv2bench/hv2bench/data.py"):
        old = git("show", f"{A4_CODE_COMMIT}:{f}")
        code_same[f] = hashlib.sha256(old).hexdigest() == sha256(ROOT / f)
    meta = json.loads((A4_RES / "meta.json").read_text(encoding="utf-8"))
    status = json.loads((A4_RUN / "status.json").read_text(encoding="utf-8"))
    return S, reg.decode("utf-8"), units, code_same, meta, status


# ============================================================================ step 2: regions
def regions(reg_text, units):
    wl = load_wavelengths(DATA)
    wl_p, wl_s = wl["prisma"], wl["s2"]
    Z = R.zone_list(wl_p, wl_s)                      # [(name, sensor, cols)]
    G = A4.group_cols(wl_p, wl_s)                    # asserts 37/55/32/56 PRISMA and 10/2 S2 columns
    # stored groups of every A4 unit must equal these columns (the A4 shapley stage asserted the same)
    for u in units:
        with np.load(u, allow_pickle=False) as z:
            stored = json.loads(str(z["groups"]))
        assert stored == [[nm, pc.tolist(), sc.tolist()] for nm, pc, sc in G], f"{u.name}: other groups"
    # registered table: find the A4.1 rows in the tagged file
    lines = reg_text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("**A4.1 Groups (players).**"))
    reg_found = {}
    for i in range(start, start + 15):
        m = re.match(r"\| (VIS|NIR|SWIR-1|SWIR-2|S2-VNIR|S2-SWIR) \| (.+?) \| (.+?) \| (\d+) \|", lines[i])
        if m:
            reg_found[m.group(1)] = (m.group(2), m.group(3), int(m.group(4)), i + 1)
    assert set(reg_found) == set(REGIONS)
    for g in REGIONS:
        assert reg_found[g][:3] == REG_ROWS[g], (g, reg_found[g], REG_ROWS[g])
    # zone edges from the code's zone names "Zk lo–hi nm"
    edges = {}
    for k, (name, sensor, _) in enumerate(Z[:13]):
        m = re.match(r"Z(\d+) (\d+)–(\d+) nm", name)
        assert m and int(m.group(1)) == k + 1
        edges[k] = (int(m.group(2)), int(m.group(3)))
    out = []
    for (gname, zs), (nm, pc, sc) in zip(A4.GROUPS, G):
        assert gname == nm
        if pc.size:
            iv = []
            for z in zs:
                lo, hi = edges[z]
                if iv and iv[-1][1] == lo:
                    iv[-1][1] = hi
                else:
                    iv.append([lo, hi])
            rng_tex = ", ".join(f"{a}--{b}" for a, b in iv)
            rng_md = ", ".join(f"{a}–{b}" for a, b in iv)
            w = wl_p[pc]
            sensor, bands = "PRISMA", int(pc.size)
            band_names = f"PRISMA columns {pc.min()}–{pc.max()}"
        else:
            w = wl_s[sc]
            rng_tex = f"{w.min():.0f}--{w.max():.0f}"
            rng_md = f"{w.min():.0f}–{w.max():.0f}"
            sensor, bands = "S2", int(sc.size)
            band_names = "S2 columns " + ",".join(map(str, sc.tolist()))
        out.append(dict(region=gname, sensor=sensor, zones=REG_ROWS[gname][0], wavelengths_tex=rng_tex, wavelengths=rng_md,
                        band_centre_min=round(float(w.min()), 2), band_centre_max=round(float(w.max()), 2), bands=bands,
                        registered_nm=REG_ROWS[gname][1], registered_bands=REG_ROWS[gname][2],
                        registration_line=reg_found[gname][3], columns=band_names))
    Rg = pd.DataFrame(out)
    assert (Rg.bands == Rg.registered_bands).all()
    s2_names = {"S2-VNIR": wl_s[:10].round(1).tolist(), "S2-SWIR": wl_s[10:].round(1).tolist()}
    return Rg, s2_names


# ============================================================================ step 3: values and checks
def values(out):
    M = read_csv(A4_RES / "shapley_mean.csv")
    P = read_csv(A4_RES / "per_fold.csv")
    AD = read_csv(A4_RES / "additivity.csv")
    C = read_csv(A4_RES / "coalitions_sse.csv")
    chk = {}
    # folds and coalitions
    folds = P[["repeat", "fold"]].drop_duplicates()
    chk["n_outer_folds"] = int(len(folds))
    key = ["repeat", "fold", "subset", "element", "game"]
    cm = C.groupby(key)["mask"].agg(["nunique", "min", "max"])
    chk["coalitions_per_case"] = sorted(set(cm["nunique"].tolist()))
    chk["coalition_masks"] = [int(cm["min"].min()), int(cm["max"].max())]
    chk["games_in_per_fold"] = sorted(P.game.unique().tolist())
    assert chk["n_outer_folds"] == 15 and chk["coalitions_per_case"] == [64] and chk["coalition_masks"] == [0, 63]
    Pa = P[P.subset == "all"]
    # lob23 per fold = mean of the four per-soil games (saved values only)
    soil = Pa[Pa.game.str.match(r"s\dv23")].groupby(["repeat", "fold", "element", "gi"])[["phi", "phi_sse", "vN", "vN_sse"]].mean()
    lob = Pa[Pa.game == "lob23"].set_index(["repeat", "fold", "element", "gi"])[["phi", "phi_sse", "vN", "vN_sse"]]
    d = (soil.loc[lob.index] - lob).abs().max()
    chk["lob23_vs_mean_of_soils_max_abs"] = {k: float(v) for k, v in d.items()}
    assert d.max() <= TOL
    rows, add_rows = [], []
    for el, gm in COLS:
        sm = M[(M.game == gm) & (M.element == el) & (M.subset == "all")].set_index("group").loc[REGIONS]
        pf = Pa[(Pa.game == gm) & (Pa.element == el)]
        assert pf[["repeat", "fold"]].drop_duplicates().shape[0] == 15
        # re-aggregate from per_fold.csv: mean over folds (phi, vN) and pooled share
        g = pf.groupby("group")
        phi_re = g.phi.mean().loc[REGIONS]
        share_re = 100 * g.phi_sse.sum().loc[REGIONS] / pf.drop_duplicates(["repeat", "fold"]).vN_sse.sum()
        vN_re = pf.drop_duplicates(["repeat", "fold"]).vN.mean()
        largest_re = pf.assign(L=pf.gi == pf.groupby(["repeat", "fold"]).phi.transform(lambda x: int(np.argmax(x.values)))) \
            .groupby("group").L.sum().loc[REGIONS]
        e_phi = float((phi_re - sm.phi).abs().max())
        e_share = float((share_re - sm.share).abs().max())
        e_vN = float(abs(vN_re - sm.vN.iloc[0]))
        assert e_phi <= TOL and e_share <= 1e-9 and e_vN <= TOL and (largest_re == sm.largest).all()
        vN = float(sm.vN.iloc[0])
        assert (sm.vN == vN).all()
        sum_phi = float(sm.phi.sum())
        rnd = [int(f"{s:.0f}") for s in sm.share]
        add_rows.append(dict(element=el, game=gm, column=f"{el}, {COLNAME[gm]}", whole_vN_mean=vN, sum_phi_mean=sum_phi,
                             additivity_abs=abs(sum_phi - vN), additivity_ok=abs(sum_phi - vN) <= TOL,
                             share_sum_exact=float(sm.share.sum()), share_sum_printed=sum(rnd),
                             max_abs_phi_reaggregated=e_phi, max_abs_share_reaggregated=e_share, abs_vN_reaggregated=e_vN,
                             perfold_additivity_max_abs=float(AD[(AD.subset == "all") & (AD.element == el) & (AD.game == gm)].err.max())))
        for r in REGIONS:
            x = sm.loc[r]
            rows.append(dict(element=el, game=gm, region=r, phi=float(x.phi), phi_sd=float(x.phi_sd), share=float(x.share),
                             share_printed=int(f"{x.share:.0f}"), phi_over_vN_pct=100 * float(x.phi) / vN,
                             largest_folds=int(x.largest), share_fold_min=float(x.share_min), share_fold_max=float(x.share_max),
                             vN=vN, vN_sd=float(x.vN_sd),
                             source=f"{rel(A4_RES / 'shapley_mean.csv')}: game={gm}, element={el}, subset=all, group={r}"))
    V = pd.DataFrame(rows)
    AA = pd.DataFrame(add_rows)
    V.to_csv(out / "table_values.csv", index=False)
    AA.to_csv(out / "checks_additivity_shares.csv", index=False)
    chk["perfold_additivity_max_abs_all_cases"] = float(AD.err.max())
    # half-way rounding cases (none expected)
    chk["shares_within_1e-6_of_x.5"] = V[(V.share.abs() % 1 - 0.5).abs() < 1e-6][["element", "game", "region", "share"]].to_dict("records")
    chk["phi_within_1e-9_of_rounding_edge"] = V[((V.phi.abs() * 1000) % 1 - 0.5).abs() < 1e-6][["element", "game", "region", "phi"]].to_dict("records")
    return V, AA, chk


# ============================================================================ step 4: manuscript cross-check
def crosscheck(V):
    def cell(el, gm, r, k):
        return V[(V.element == el) & (V.game == gm) & (V.region == r)][k].iloc[0]

    rows = []
    sw = {c: int(cell(*c, "SWIR-1", "share_printed")) for c in COLS}
    for c, want in MS["swir1_share"].items():
        rows.append(dict(statement=f"SWIR-1 share {want}% ({c[0]}, {COLNAME[c[1]]})", saved=f"{cell(*c, 'SWIR-1', 'share'):.2f}% -> {sw[c]}%",
                         result="MATCH" if sw[c] == want else "MISMATCH"))
    for key, reg, label in (("s2vnir_range", "S2-VNIR", "S2-VNIR share"), ("vis_range", "VIS", "visible PRISMA (VIS) share")):
        vals = [cell(*c, reg, "share") for c in COLS]
        got = (int(f"{min(vals):.0f}"), int(f"{max(vals):.0f}"))
        want = MS[key]
        rows.append(dict(statement=f"{label} {want[0]}–{want[1]}%",
                         saved=", ".join(f"{c[0]} {COLNAME[c[1]]} {v:.1f}" for c, v in zip(COLS, vals)) + f" -> {got[0]}–{got[1]}%",
                         result="MATCH" if got == want else "MISMATCH"))
    vn = [cell(*c, "VIS", "vN") for c in COLS]
    got = (float(f"{min(vn):.3f}"), float(f"{max(vn):.3f}"))
    rows.append(dict(statement=f"whole-spectrum change in nMSE {MS['whole_range'][0]:.3f}–{MS['whole_range'][1]:.3f}",
                     saved=", ".join(f"{c[0]} {COLNAME[c[1]]} {v:+.3f}" for c, v in zip(COLS, vn)),
                     result="MATCH" if got == MS["whole_range"] else "MISMATCH"))
    for el, want in (("Cu", MS["largest_cu"]), ("Zn", MS["largest_zn"])):
        got = {int(cell(el, gm, "SWIR-1", "largest_folds")) for gm in ("m4", "lob23")}
        rows.append(dict(statement=f"SWIR-1 largest in {'–'.join(map(str, sorted(want)))}/15 folds ({el})",
                         saved=f"MARMIT m4 {cell(el, 'm4', 'SWIR-1', 'largest_folds')}, lab. 23 vol% {cell(el, 'lob23', 'SWIR-1', 'largest_folds')} of 15",
                         result="MATCH" if got == want else "MISMATCH"))
    lo = {c: cell(*c, "SWIR-1", "share_fold_min") for c in COLS}
    hi = {c: cell(*c, "SWIR-1", "share_fold_max") for c in COLS}
    got = (int(f"{min(lo.values()):.0f}"), int(f"{max(hi.values()):.0f}"))
    only = [f"{c[0]} {COLNAME[c[1]]}" for c in COLS if (int(f"{lo[c]:.0f}"), int(f"{hi[c]:.0f}")) == MS["swir1_fold_range"]]
    rows.append(dict(statement=f"SWIR-1 share ranges {MS['swir1_fold_range'][0]}–{MS['swir1_fold_range'][1]}% over folds",
                     saved="; ".join(f"{c[0]} {COLNAME[c[1]]} {lo[c]:.0f} to {hi[c]:.0f}" for c in COLS)
                     + f"; all four columns {got[0]}–{got[1]}%" + (f"; the stated range is that of {', '.join(only)} only" if only else ""),
                     result="MATCH" if got == MS["swir1_fold_range"] else "MISMATCH"))
    return pd.DataFrame(rows)


# ============================================================================ step 5: LaTeX and Markdown
def fmt_phi(x, tex):
    s = f"{abs(x):.3f}"
    sign = "+" if x >= 0 else ("$-$" if tex else "−")
    return sign + s


def fmt_share(p, tex):
    n = int(f"{p:.0f}")
    if n == 0:
        s = "0"
    else:
        s = (f"$-${-n}" if tex else f"−{-n}") if n < 0 else str(n)
    return s + ("\\%" if tex else "%")


def build_table(V, Rg, AA, s2_names):
    best = {c: V[(V.element == c[0]) & (V.game == c[1])].sort_values("share").region.iloc[-1] for c in COLS}
    largest = {c: int(V[(V.element == c[0]) & (V.game == c[1]) & (V.region == "SWIR-1")].largest_folds.iloc[0]) for c in COLS}
    whole = {(r.element, r.game): r.whole_vN_mean for r in AA.itertuples()}
    tex_rows, md_rows = [], []
    for r in Rg.itertuples():
        tc, mc = [], []
        for c in COLS:
            x = V[(V.element == c[0]) & (V.game == c[1]) & (V.region == r.region)].iloc[0]
            t = f"{fmt_phi(x.phi, True)} ({fmt_share(x.share, True)})"
            m = f"{fmt_phi(x.phi, False)} ({fmt_share(x.share, False)})"
            if best[c] == r.region:
                t, m = f"\\textbf{{{t}}}", f"**{m}**"
            tc.append(t)
            mc.append(m)
        tex_rows.append(f"{r.region} & {r.wavelengths_tex} & {r.bands} & " + " & ".join(tc) + r" \\")
        md_rows.append(f"| {r.region} | {r.wavelengths} | {r.bands} | " + " | ".join(mc) + " |")
    nb = int(Rg.bands.sum())
    tex_rows.append(r"\midrule")
    tex_rows.append(f"Whole spectrum & all six & {nb} & " + " & ".join(fmt_phi(whole[c], True) for c in COLS) + r" \\")
    md_rows.append(f"| Whole spectrum | all six | {nb} | " + " | ".join(fmt_phi(whole[c], False) for c in COLS) + " |")

    swir1 = Rg.set_index("region").loc["SWIR-1"].wavelengths_tex       # e.g. 1273--1323, 1518--1808
    gaps = re.findall(r"(\d+)--(\d+)", swir1)
    sw2 = Rg.set_index("region").loc["SWIR-2"].wavelengths_tex.split("--")[0]
    water = f"{gaps[0][1]}--{gaps[1][0]} and {gaps[1][1]}--{sw2}"
    cu = f"{largest[('Cu', 'm4')]}" if largest[("Cu", "m4")] == largest[("Cu", "lob23")] else f"{largest[('Cu', 'm4')]} and {largest[('Cu', 'lob23')]}"
    cu_txt = (f"{cu} of 15 folds for Cu (both games)" if largest[("Cu", "m4")] == largest[("Cu", "lob23")]
              else f"{largest[('Cu', 'm4')]} (MARMIT m4) and {largest[('Cu', 'lob23')]} (laboratory transfer) of 15 folds for Cu")
    zn_txt = (f"{largest[('Zn', 'm4')]} of 15 for Zn (both games)" if largest[("Zn", "m4")] == largest[("Zn", "lob23")]
              else f"{largest[('Zn', 'm4')]} (MARMIT m4) and {largest[('Zn', 'lob23')]} (laboratory transfer) of 15 for Zn")
    L, eps = A4.M4
    notes = (
        r"{\par\vspace{2pt}\scriptsize\raggedright Notes. "
        r"Exact Shapley values over all $2^6 = 64$ coalitions of the six input regions, computed in each outer fold and "
        r"averaged over the 15 outer folds (grouped 5-fold cross-validation, 3 repeats). Value = change in the nMSE of the "
        r"model on the test plots when the region's input bands are wetted, relative to the unwetted (as-observed) spectra "
        r"of the same plots; the six values add up to the whole-spectrum change. "
        r"Share (in parentheses) = the same Shapley split applied to the change in the sum of squared errors, summed over "
        r"the 15 folds, as a percentage of the whole-spectrum change; shares add up to 100\% before rounding, and a "
        r"negative share means that the region offsets part of the damage. Because the share is pooled over folds and the "
        r"value is a mean of per-fold nMSE changes, a share can differ by a few points from value/whole-spectrum change. "
        r"Bold: largest share in each column. "
        f"MARMIT m4: $L = {L:g}$\\,mm, $\\varepsilon = {eps:g}$. "
        r"Laboratory transfer: response of the four soils of Lobell and Asner (2002) at 23 vol\%; Shapley values were "
        r"computed per soil and fold, averaged over the four soils, then over the folds. "
        f"PRISMA wavelengths are region edges (the water bands {water}\\,nm are not model inputs); S2 wavelengths are "
        r"band centres (S2-VNIR: B01--B08, B8A, B09; S2-SWIR: B11, B12). Bands = input bands read by the model "
        r"(180 PRISMA, 12 S2). "
        f"SWIR-1 had the largest value in {cu_txt} and in {zn_txt}. "
        r"The attribution is to input spectral regions, not to model features. Registered as exploratory (no hypothesis, "
        r"no threshold).\par}"
    )
    tabular = "\n".join([
        r"{\footnotesize\setlength{\tabcolsep}{4pt}%",
        r"\begin{tabular}{@{}llrrrrr@{}}",
        r"\toprule",
        r" & & & \multicolumn{2}{c}{Cu} & \multicolumn{2}{c}{Zn} \\",
        r"\cmidrule(lr){4-5}\cmidrule(lr){6-7}",
        r"Region & Wavelengths (nm) & Bands & MARMIT m4 & \makecell[r]{Lab.\ transfer\\23 vol\%} & MARMIT m4 & "
        r"\makecell[r]{Lab.\ transfer\\23 vol\%} \\",
        r"\midrule",
        *tex_rows,
        r"\bottomrule",
        r"\end{tabular}}",
    ])
    header = ("% T-IV_shapley.tex: body of the manuscript's Shapley table (Table 6; M-T4 in our reports).\n"
              "% Generated by hv2bench/scripts/t4tex_v15.py from results/v0.8/a4/analysis/shapley/20261113_115607/shapley_mean.csv\n"
              "% (run 20261113_115605_v08_a4_shapley). No \\begin{table}, \\caption or \\label: main.tex supplies these.\n"
              "% Packages: booktabs, makecell (multirow, array, amsmath loaded by main.tex, not needed here).\n")
    tex = header + tabular + "\n" + notes + "\n"
    md = "\n".join([
        "# Table 6 (M-T4): Shapley split of the moisture-induced change in nMSE over six input regions",
        "",
        "All test plots (both S2 groups). Cell = Shapley value (Δ nMSE) and share in parentheses.",
        "",
        "| Region | Wavelengths (nm) | Bands | Cu, MARMIT m4 | Cu, lab. transfer 23 vol% | Zn, MARMIT m4 | Zn, lab. transfer 23 vol% |",
        "|---|---|---:|---:|---:|---:|---:|",
        *md_rows,
        "",
        re.sub(r"\s+", " ", notes.replace(r"{\par\vspace{2pt}\scriptsize\raggedright ", "").replace(r"\par}", "")
               .replace(r"\%", "%").replace("--", "–").replace(r"\,", " ").replace(r"$\varepsilon", "ε").replace("$", "")
               .replace("2^6", "2⁶")),
        "",
        "Source: results/v0.8/a4/analysis/shapley/20261113_115607/shapley_mean.csv (run 20261113_115605_v08_a4_shapley).",
        "",
    ])
    return tex, tabular, md, best


def test_doc():
    return "\n".join([
        r"\documentclass[twocolumn]{article}",
        r"\usepackage{booktabs,multirow,array,makecell,amsmath}",
        r"\setlength{\textwidth}{522pt}",
        r"\setlength{\oddsidemargin}{0pt}\setlength{\evensidemargin}{0pt}\setlength{\hoffset}{-0.5in}",
        r"\setlength{\paperwidth}{8.5in}",
        r"\newsavebox{\tfourbox}",
        r"\begin{document}",
        r"\begin{table*}",
        r"\centering\footnotesize",
        r"\input{T-IV_shapley.tex}",
        r"\end{table*}",
        r"\sbox{\tfourbox}{\footnotesize\input{tabular_only.tex}}",
        r"\typeout{T4TABULARWIDTH=\the\wd\tfourbox}",
        r"\typeout{T4TEXTWIDTH=\the\textwidth}",
        r"Test page for T-IV\_shapley.tex (tabular natural width \the\wd\tfourbox, text width \the\textwidth).",
        r"\end{document}",
        "",
    ])


# ============================================================================ stages
def stage_build(out):
    t0 = time.time()
    if any(out.iterdir()) if out.exists() else False:
        raise SystemExit(f"{rel(out)} is not empty; build writes into a new folder only")
    out.mkdir(parents=True, exist_ok=True)
    S, reg_text, units, code_same, meta, status = sources(out)
    Rg, s2_names = regions(reg_text, units)
    Rg.to_csv(out / "regions.csv", index=False)
    V, AA, chk = values(out)
    X = crosscheck(V)
    X.to_csv(out / "crosscheck_manuscript.csv", index=False)
    tex, tabular, md, best = build_table(V, Rg, AA, s2_names)
    assert "[CHECK]" not in tex
    write_new(out / "T-IV_shapley.tex", tex)
    write_new(out / "T-IV_shapley.md", md)
    assert tabular in tex
    write_new(out / "test" / "tabular_only.tex", tabular + "\n")
    write_new(out / "test" / "test_T-IV.tex", test_doc())
    shutil.copy2(out / "T-IV_shapley.tex", out / "test" / "T-IV_shapley.tex")
    (out / "code").mkdir()
    shutil.copy2(HERE, out / "code" / HERE.name)
    # the M-T4 table vs these values (condensed rows only)
    mt4 = pd.read_csv(MT4 / "table_mt4.csv")
    mt4_cmp = []
    colmap = {("Cu", "m4"): "Cu, MARMIT m4", ("Cu", "lob23"): "Cu, Lobell 23 vol%", ("Zn", "m4"): "Zn, MARMIT m4",
              ("Zn", "lob23"): "Zn, Lobell 23 vol%"}
    for r in ("VIS", "SWIR-1", "S2-VNIR"):
        for c in COLS:
            want = int(mt4[mt4["Band group"] == r][colmap[c]].iloc[0].rstrip("%"))
            got = int(V[(V.element == c[0]) & (V.game == c[1]) & (V.region == r)].share_printed.iloc[0])
            mt4_cmp.append(dict(region=r, column=colmap[c], mt4=want, here=got, same=want == got))
    mt4_cmp = pd.DataFrame(mt4_cmp)
    assert mt4_cmp.same.all()
    info = dict(stage="build", seconds=round(time.time() - t0, 1), checks=chk, code_same_as_a4_commit=code_same,
                a4_meta=dict(git_hash=meta.get("git_hash"), prereg_tag=meta.get("prereg_tag"), git_dirty=meta.get("git_dirty")),
                a4_run_status=status, s2_band_centres=s2_names, best_share_region=dict((f"{k[0]}|{k[1]}", v) for k, v in best.items()),
                mt4_shares_same=bool(mt4_cmp.same.all()), n_sources=int(len(S)),
                crosscheck=X.to_dict("records"), git_head=git("rev-parse", "HEAD").decode().strip())
    write_new(out / "build.json", json.dumps(info, indent=2, ensure_ascii=False))
    print(Rg.to_string())
    print(AA.to_string())
    print(X.to_string())
    print(json.dumps(chk, indent=1))
    write_new(out / "run_summary.txt", f"T-IV build: {int((X.result == 'MISMATCH').sum())}"
              + f" of {len(X)} manuscript statements MISMATCH; additivity max {AA.additivity_abs.max():.1e}; "
              f"T-IV_shapley.tex written | {rel(out)}\n")


def find_pdflatex(given):
    if given:
        return given
    p = shutil.which("pdflatex")
    if p:
        return p
    for c in (Path.home() / "AppData/Local/Programs/MiKTeX/miktex/bin/x64/pdflatex.exe",
              Path("C:/Program Files/MiKTeX/miktex/bin/x64/pdflatex.exe"),
              Path.home() / "AppData/Roaming/TinyTeX/bin/windows/pdflatex.exe",
              Path.home() / "AppData/Roaming/TinyTeX/bin/win32/pdflatex.exe"):
        if c.exists():
            return str(c)
    return None


def stage_report(out, pdflatex, summary_dir=None):
    if (out / "REPORT.md").exists():
        raise SystemExit("REPORT.md exists; not overwriting")
    info = json.loads((out / "build.json").read_text(encoding="utf-8"))
    S = pd.read_csv(out / "sources.csv")
    Rg = pd.read_csv(out / "regions.csv")
    AA = pd.read_csv(out / "checks_additivity_shares.csv")
    X = pd.read_csv(out / "crosscheck_manuscript.csv")
    V = pd.read_csv(out / "table_values.csv", float_precision="round_trip")
    comp = dict(compiled=False)
    exe = find_pdflatex(pdflatex)
    td = out / "test"
    if exe:
        assert not (td / "test_T-IV.pdf").exists()
        runs = []
        for _ in range(2):
            p = subprocess.run([exe, "-interaction=nonstopmode", "-halt-on-error", "test_T-IV.tex"], cwd=td,
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            runs.append(p.returncode)
        log = (td / "test_T-IV.log").read_text(encoding="utf-8", errors="replace")
        m = re.search(r"T4TABULARWIDTH=([\d.]+)pt", log)
        comp = dict(compiled=True, pdflatex=exe, version=subprocess.run([exe, "--version"], capture_output=True, text=True).stdout.splitlines()[0],
                    returncodes=runs, errors=re.findall(r"^! .*$", log, re.M),
                    overfull=re.findall(r"^Overfull \\hbox.*$", log, re.M), underfull=re.findall(r"^Underfull \\hbox.*$", log, re.M),
                    warnings=re.findall(r"^LaTeX Warning: .*$", log, re.M),
                    tabular_width_pt=float(m.group(1)) if m else None,
                    pdf=rel(td / "test_T-IV.pdf") if (td / "test_T-IV.pdf").exists() else None)
        (out / "compile.json").write_text(json.dumps(comp, indent=2), encoding="utf-8")
    else:
        comp["reason"] = "pdflatex not found"
        (out / "compile.json").write_text(json.dumps(comp, indent=2), encoding="utf-8")

    def mdt(df):
        cols = list(df.columns)
        return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] +
                         ["| " + " | ".join(str(v).replace("|", "\\|") for v in r) + " |" for r in df.itertuples(index=False)])

    key_src = S[~S.role.str.startswith("A4 prediction unit")]
    nunits = int(S.role.str.startswith("A4 prediction unit").sum())
    chk = info["checks"]
    share_vs_ratio = V.assign(ratio_printed=V.phi_over_vN_pct.map(lambda x: int(f"{x:.0f}")))
    diff = share_vs_ratio[share_vs_ratio.ratio_printed != share_vs_ratio.share_printed]
    lines = [
        "# v0.15-t4tex: LaTeX for the Shapley table (Table 6, M-T4)",
        "",
        f"Output folder: `{rel(out)}`. Table body: `{rel(out / 'T-IV_shapley.tex')}` (Markdown twin `T-IV_shapley.md`).",
        "Read-only block: no model run, no fit, no new Shapley computation; saved per-fold values are re-aggregated only as a check.",
        "",
        "## Result in brief",
        "",
        f"- The table is built from saved A4 values; no cell needed [CHECK].",
        f"- Additivity holds in every column (max |Σφ − whole| = {AA.additivity_abs.max():.1e}; per-fold max over all 540 saved cases {chk['perfold_additivity_max_abs_all_cases']:.1e}).",
        f"- Manuscript cross-check: {int((X.result == 'MATCH').sum())} MATCH, {int((X.result == 'MISMATCH').sum())} MISMATCH (details below).",
        ("- Compile: " + (f"pdflatex, {len(comp['errors'])} errors, {len(comp['overfull'])} overfull boxes, tabular natural width "
                          f"{comp['tabular_width_pt']} pt (limit 522, aim ≤ 500)." if comp.get("compiled") else "NOT compiled (pdflatex not found).")),
        "- Deviation from the request: the share printed is the saved, registered share (pooled over folds on squared-error "
        "sums), not value ÷ whole-spectrum change; see 'Share definition'.",
        "",
        "## 1. Sources (sha256)",
        "",
        mdt(key_src[["path", "role", "bytes", "sha256"]]),
        "",
        f"Plus {nunits} A4 prediction units `results/v0.8/a4/units/B__r*f*__a4.npz` (hashes in sources.csv; only their stored 'groups' field was read, "
        "and it equals the region columns below for all of them).",
        "",
        f"A4 run status: {info['a4_run_status']}. A4 output meta: git {info['a4_meta']['git_hash']}, tag {info['a4_meta']['prereg_tag']}, dirty {info['a4_meta']['git_dirty']}.",
        f"Code used for the region columns, working tree vs the A4 commit: {info['code_same_as_a4_commit']}.",
        "",
        "**Structure (verified from the files):** "
        f"{chk['n_outer_folds']} outer folds (repeat × fold) in per_fold.csv; coalitions per case {chk['coalitions_per_case']} "
        f"(masks {chk['coalition_masks'][0]}–{chk['coalition_masks'][1]}) in coalitions_sse.csv; games {chk['games_in_per_fold']}.",
        "",
        "**Aggregation (from the code, verified on the saved files):**",
        "- Over folds, Shapley value and whole-spectrum change: **mean of the 15 per-fold values** (nMSE). "
        "Code: `analysis_v08_a4.py` stage_shapley, `phi=(\"phi\",\"mean\")`, `vN=(\"vN\",\"mean\")` (hv2bench/scripts/analysis_v08_a4.py, lines 253–256). "
        "Re-aggregated from per_fold.csv: max |diff| " + f"{AA.max_abs_phi_reaggregated.max():.1e}.",
        "- Over folds, share: **pooled**: Σ over folds of the Shapley value on the change in the sum of squared errors ÷ Σ over folds of "
        "the whole-spectrum change in that sum (lines 255, 257; docstring lines 23–24). Re-aggregated: max |diff| "
        f"{AA.max_abs_share_reaggregated.max():.1e} percentage points.",
        "- Laboratory transfer 23 vol%: **mean of per-soil values** over the four soils (s1v23 … s4v23), in each fold, for the Shapley "
        "values and for every coalition value; then the mean over folds (registration A4.2 at the tag; code lines 208–215; docstring line 25). "
        f"Checked on per_fold.csv: lob23 rows = mean of the four soil rows, max |diff| {max(chk['lob23_vs_mean_of_soils_max_abs'].values()):.1e}. "
        "So it is not a pooled four-soil fit; for the SSE share the soil-averaged SSE Shapley values are summed over folds.",
        "",
        "## 2. Regions",
        "",
        mdt(Rg[["region", "sensor", "zones", "wavelengths", "band_centre_min", "band_centre_max", "bands", "registered_nm", "registered_bands", "registration_line"]]),
        "",
        "Wavelengths = registered zone edges for PRISMA (from `analysis_v08_a37.zone_list`, equal to the A4.1 table at the tag; "
        "`registration_line` = line in `git show prereg-v1-a4:PREREGISTRATION.md`), band centres for S2 (wavelengths.json). "
        "Bands = columns read by the model (after the 180-band rule; asserted in `analysis_v08_a4.group_cols`). "
        "The expected list in the request is correct, with one precision: SWIR-1 is 1273–1323 and 1518–1808 nm "
        "(the 1323–1518 nm water band is not an input), and S2-VNIR is B01–B08, B8A, B09 (10 bands).",
        f"S2 band centres: {info['s2_band_centres']}.",
        "",
        "## 3. Additivity and share sums",
        "",
        mdt(AA[["column", "whole_vN_mean", "sum_phi_mean", "additivity_abs", "additivity_ok", "share_sum_exact", "share_sum_printed", "perfold_additivity_max_abs"]]),
        "",
        "### Share definition",
        "",
        "The request asks for share = value ÷ whole-spectrum change. The saved share (registered, used by M-T4 and by the manuscript) is pooled over "
        "folds on squared-error sums, so it differs slightly from (mean value) ÷ (mean whole change). The table prints the saved share and the notes "
        "say how it is defined. Cells where the two would round differently:",
        "",
        mdt(diff[["element", "game", "region", "phi", "share", "phi_over_vN_pct"]].round(4)) if len(diff) else "(none)",
        "",
        "With value ÷ whole, the manuscript's Zn SWIR-1 shares (48%, 50%) would not be reproduced. One visible consequence: Zn, lab. transfer, "
        "S2-SWIR prints a value of −0.000 with a share of +1% (the pooled SSE share is +0.56%, the mean nMSE value is −0.00015).",
        "",
        "## 4. Cross-check against the manuscript text",
        "",
        mdt(X),
        "",
        "The manuscript was not changed.",
        "",
        "## 5. LaTeX file",
        "",
        f"`{rel(out / 'T-IV_shapley.tex')}`: one booktabs tabular inside a group with `\\footnotesize` and `\\tabcolsep` = 4 pt, then the notes "
        "paragraph; no table environment, caption or label. Commands used: booktabs rules, `\\cmidrule(lr)`, `\\multicolumn`, `\\makecell` "
        "(header cells), `\\textbf`. Bold = largest share per column: " + ", ".join(f"{k.replace('|', ' ')}: {v}" for k, v in info["best_share_region"].items()) + ".",
        "Lobell and Asner (2002) is written as plain text; replace it with `\\cite{lobell2002}` if that key is in the bibliography (docs/paper/refs_todo.md line 22).",
        "",
        "## 6. Compile check",
        "",
        ("```\n" + json.dumps(comp, indent=1) + "\n```") if comp.get("compiled") else "pdflatex was not found; the test document "
        "`test/test_T-IV.tex` was written but not compiled.",
        "",
        "Width measured in Computer Modern (article class default); the journal font may give a slightly different width.",
        "",
    ]
    write_new(out / "REPORT.md", "\n".join(lines))
    s = (f"T-IV report: compile {'ok' if comp.get('compiled') and not comp['errors'] else 'NOT done' if not comp.get('compiled') else 'ERRORS'}"
         + (f", tabular {comp['tabular_width_pt']} pt, overfull {len(comp['overfull'])}" if comp.get("compiled") else "")
         + f"; {int((X.result == 'MISMATCH').sum())}/{len(X)} manuscript statements MISMATCH | {rel(out)}")
    print(s)
    # the run wrapper reads run_summary.txt from its --results folder (a subfolder for this stage)
    if summary_dir:
        write_new(Path(summary_dir) / "run_summary.txt", s + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["build", "report"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pdflatex", default=None)
    ap.add_argument("--summary-dir", default=None, help="report stage: folder for run_summary.txt (the wrapper's --results)")
    a = ap.parse_args()
    out = Path(a.out).resolve()
    if a.stage == "build":
        stage_build(out)
    else:
        stage_report(out, a.pdflatex, a.summary_dir)


if __name__ == "__main__":
    main()
