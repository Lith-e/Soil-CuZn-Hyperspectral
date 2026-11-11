#!/usr/bin/env python
"""hv2bench v0.7 analyses from saved outputs (no model is fitted or refitted; published outputs are only read).

    python scripts/analysis_v07.py --check CONF  --out results/v0.7/conformal_groups/<timestamp>
    python scripts/analysis_v07.py --check BANDS --out results/v0.7/interpretability/<timestamp>
    python scripts/analysis_v07.py --check EST   --out results/v0.7/estimates/<timestamp>

Every run writes to a NEW folder (an existing non-empty --out is refused).

CONF   per-group conformal check of the v0.4.1 in-fold winner (results/v0.4/conformal/intervals.parquet, 3 repeats):
       pooled coverage per repeat with Clopper-Pearson 95% CIs (conformal.clopper_pearson) and mean interval width
       (mg/kg), Cu and Zn, 80% and 90%, for plain CV+, normalised CV+ and Mondrian CV+ by G_S2 (plain and normalised),
       overall and per S2 group. Same convention as run_conformal.pooled (mean over repeats of the per-repeat values);
       checked against the published pooled_coverage.csv. Tuned ExtraTrees (results/v0.4/conformal_debug_et, repeat 0,
       hv2bench 0.4.0) is tabulated the same way, and the winner is compared with it cell by cell.
BANDS  how often each PRISMA band is picked as a raw band for Cu and Zn in the saved in-fold winner units
       (results/v0.4/conformal/units/winner__r{r}f{f}__{unit}.npz, `info[element]["bands"]`; pick rule
       models_classical.pick_bands: top 7 by |Pearson r| with the label, picks >= 6 bands apart, plus band 191
       always). One table (frequent picks mapped to known soil features) and one figure.
EST    wall-clock estimates (nothing is run) for the cross-sensor test and for repeats 1-2 of the A2 pilot design,
       from the fit and prediction times saved in results/v0.6/a2/units/.
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hv2bench import FOCUS, __version__  # noqa: E402

DATA = ROOT / "data/HYPERVIEW2"
WINNER = ROOT / "results/v0.4/conformal"
ET = ROOT / "results/v0.4/conformal_debug_et"
A2_UNITS = ROOT / "results/v0.6/a2/units"
METHODS = {"cvplus": "plain CV+", "cvplus_norm": "normalised CV+",
           "mondrian_cvplus_G_S2": "Mondrian CV+ (G_S2)", "mondrian_cvplus_norm_G_S2": "Mondrian normalised CV+ (G_S2)"}
SUBSETS = {"all": "overall", "s2_full": "S2 full-mask", "s2_1px": "S2 one-pixel"}
SURFACE, INK, MUTED = "#fcfcfb", "#0b0b0b", "#52514e"   # fig_v05.py (project figure style)
SLOTS = ["#2a78d6", "#eb6834"]                           # fig_v05.SLOTS[0:2]: Cu, Zn


def git_info():
    from run_conformal import git_info as gi
    return gi(ROOT)


BAR = chr(124)  # the Markdown column separator


def md_table(df: pd.DataFrame, floatfmt=".3f") -> str:
    """Markdown table: floats formatted here, cells printed as given (no numeric re-parsing), bars escaped."""
    d = df.copy()
    for c in d.columns:
        if pd.api.types.is_float_dtype(d[c]):
            d[c] = d[c].map(lambda v: "" if pd.isna(v) else format(v, floatfmt))
        d[c] = d[c].astype(str).str.replace(BAR, chr(92) + BAR, regex=False)
    d.columns = [str(c).replace(BAR, chr(92) + BAR) for c in d.columns]
    return d.to_markdown(index=False, disable_numparse=True)


def rel(p: Path) -> str:
    return str(Path(p).resolve().relative_to(ROOT)).replace("\\", "/")


# ============================================================================ CONF
def pooled_groups(iv: pd.DataFrame) -> pd.DataFrame:
    """Pooled coverage per (base, repeat, element, method, alpha, subset): every plot once per repeat."""
    from hv2bench.conformal import clopper_pearson
    iv = iv[iv.element.isin(FOCUS) & iv.method.isin(METHODS)]
    iv = iv.assign(cov=(iv.lo_z <= iv.z) & (iv.z <= iv.hi_z), w=iv.hi_mgkg - iv.lo_mgkg)
    sel = {"all": np.ones(len(iv), bool), "s2_full": (iv.g_s2 == "s2_full").values, "s2_1px": (iv.g_s2 == "s2_1px").values}
    out = []
    for s, m in sel.items():
        for key, g in iv[m].groupby(["base", "repeat", "element", "method", "alpha"]):
            k, n = int(g["cov"].sum()), len(g)
            lo, hi = clopper_pearson(k, n)
            out.append(dict(zip(["base", "repeat", "element", "method", "alpha"], key), subset=s, n=n, covered=k,
                            coverage=k / n, cov_ci_lo=lo, cov_ci_hi=hi, width_mgkg_mean=float(g.w.mean()),
                            width_mgkg_median=float(g.w.median()), n_inf=int((~np.isfinite(g.w)).sum())))
    p = pd.DataFrame(out)
    p["nominal"] = 1 - p.alpha
    p["verdict"] = np.where(p.cov_ci_hi < p.nominal, "below", np.where(p.cov_ci_lo > p.nominal, "above", "at nominal"))
    return p


def mean_over_repeats(p: pd.DataFrame) -> pd.DataFrame:
    keys = ["base", "element", "method", "alpha", "subset"]
    m = p.groupby(keys, as_index=False)[["n", "coverage", "cov_ci_lo", "cov_ci_hi", "width_mgkg_mean",
                                         "width_mgkg_median", "nominal"]].mean()
    cnt = (p.assign(below=p.verdict == "below", above=p.verdict == "above")
           .groupby(keys, as_index=False)[["below", "above"]].sum()
           .rename(columns={"below": "repeats_below", "above": "repeats_above"}))
    m = m.merge(cnt, on=keys)
    m["n_repeats"] = p.groupby(keys).repeat.nunique().values
    m["verdict"] = np.where(m.cov_ci_hi < m.nominal, "below", np.where(m.cov_ci_lo > m.nominal, "above", "at nominal"))
    return m


MARK = {"below": "↓", "above": "↑", "at nominal": "·"}


def wide_table(m: pd.DataFrame, base: str) -> pd.DataFrame:
    rows = []
    for t in FOCUS:
        for a in (0.2, 0.1):
            for meth, name in METHODS.items():
                r = {"element": t, "level": f"{round(100 * (1 - a))}%", "method": name}
                for s, sname in SUBSETS.items():
                    q = m[(m.base == base) & (m.element == t) & np.isclose(m.alpha, a) & (m.method == meth) & (m.subset == s)]
                    q = q.iloc[0]
                    r[f"{sname}: coverage [95% CI]"] = (f"{q.coverage:.3f} [{q.cov_ci_lo:.3f}, {q.cov_ci_hi:.3f}] "
                                                         f"{MARK[q.verdict]}")
                    r[f"{sname}: mean width mg/kg"] = f"{q.width_mgkg_mean:.2f}"
                rows.append(r)
    return pd.DataFrame(rows)


def check_conf(args, out):
    iv_w = pd.read_parquet(WINNER / "intervals.parquet")
    iv_e = pd.read_parquet(ET / "intervals.parquet")
    p = pd.concat([pooled_groups(iv_w), pooled_groups(iv_e)], ignore_index=True)
    p.to_csv(out / "coverage_per_repeat.csv", index=False)
    # check against the published pooled table (same convention; run_conformal.pooled)
    pub = pd.read_csv(WINNER / "pooled_coverage.csv")
    pub = pub[pub.repeat.astype(str) != "mean"].assign(repeat=lambda d: d.repeat.astype(int))
    keys = ["base", "repeat", "element", "method", "alpha", "subset"]
    mm = p[p.base == "winner"].merge(pub, on=keys, suffixes=("", "_pub"))
    assert len(mm) == (p.base == "winner").sum(), "published pooled_coverage.csv does not cover every row"
    check = {c: float(np.max(np.abs(mm[c] - mm[c + "_pub"]))) for c in ("coverage", "cov_ci_lo", "cov_ci_hi", "width_mgkg_mean")}
    m = mean_over_repeats(p)
    m.to_csv(out / "coverage_mean.csv", index=False)
    r0 = p[p.repeat == 0].assign(n_repeats=1)
    Tw, Te = wide_table(m, "winner"), wide_table(m, "et_tuned")
    Tw.to_csv(out / "table_winner.csv", index=False)
    Te.to_csv(out / "table_et_tuned_r0.csv", index=False)

    # pattern comparison, per S2 group: ExtraTrees (repeat 0) vs the winner (repeat 0, and mean of 3 repeats)
    comp = []
    for t in FOCUS:
        for a in (0.2, 0.1):
            for meth, name in METHODS.items():
                for s in ("s2_full", "s2_1px"):
                    f = lambda d, b: d[(d.base == b) & (d.element == t) & np.isclose(d.alpha, a) & (d.method == meth)  # noqa: E731
                                       & (d.subset == s)].iloc[0]
                    e, w0, w3 = f(r0, "et_tuned"), f(r0, "winner"), f(m, "winner")
                    comp.append({"element": t, "level": f"{round(100 * (1 - a))}%", "method": name, "S2 group": SUBSETS[s],
                                 "nominal": 1 - a,
                                 "ET r0 coverage": e.coverage, "ET r0": e.verdict,
                                 "winner r0 coverage": w0.coverage, "winner r0": w0.verdict,
                                 "winner mean coverage": w3.coverage, "winner mean (CI = mean of bounds)": w3.verdict,
                                 "winner repeats below / above": f"{int(w3.repeats_below)} / {int(w3.repeats_above)} of 3",
                                 "ET r0 mean width": e.width_mgkg_mean, "winner mean width": w3.width_mgkg_mean})
    Cp = pd.DataFrame(comp)
    Cp.to_csv(out / "pattern_comparison.csv", index=False)
    et_off = Cp[Cp["ET r0"] != "at nominal"]
    same_r0 = int((et_off["winner r0"] == et_off["ET r0"]).sum())
    same_m = int((et_off["winner mean (CI = mean of bounds)"] == et_off["ET r0"]).sum())
    win_off = Cp[Cp["winner mean (CI = mean of bounds)"] != "at nominal"]
    win_any = Cp[Cp["winner repeats below / above"] != "0 / 0 of 3"]
    gap = []  # one-pixel minus full-mask coverage, plain CV+ and normalised CV+
    for t in FOCUS:
        for a in (0.2, 0.1):
            for meth in ("cvplus", "cvplus_norm", "mondrian_cvplus_norm_G_S2"):
                d = Cp[(Cp.element == t) & np.isclose(Cp.nominal, 1 - a) & (Cp.method == METHODS[meth])].set_index("S2 group")
                g = lambda c: float(d.loc["S2 one-pixel", c] - d.loc["S2 full-mask", c])  # noqa: E731
                w = lambda c: float(d.loc["S2 one-pixel", c] / d.loc["S2 full-mask", c])  # noqa: E731
                gap.append({"element": t, "level": f"{round(100 * (1 - a))}%", "method": METHODS[meth],
                            "ET r0: coverage one-pixel − full-mask": g("ET r0 coverage"),
                            "winner r0: same": g("winner r0 coverage"),
                            "winner mean of 3: same": g("winner mean coverage"),
                            "ET r0: width one-pixel / full-mask": w("ET r0 mean width"),
                            "winner: width one-pixel / full-mask": w("winner mean width")})
    G = pd.DataFrame(gap)
    G.to_csv(out / "group_gap.csv", index=False)
    def cell(t, a, meth, s, c):
        return Cp[(Cp.element == t) & np.isclose(Cp.nominal, 1 - a) & (Cp.method == METHODS[meth])
                  & (Cp["S2 group"] == SUBSETS[s])].iloc[0][c]

    parts = []
    spec = [("1. plain CV+ miscovers by S2 group (Zn)", "cvplus", ["Zn"]),
            ("2. normalised CV+ under-covers the one-pixel group", "cvplus_norm", ["Cu", "Zn"]),
            ("3. Mondrian normalised CV+ (G_S2): both groups at nominal", "mondrian_cvplus_norm_G_S2", ["Cu", "Zn"])]
    WM = "winner mean (CI = mean of bounds)"
    for name, meth, els in spec:
        for t in els:
            for a in (0.2, 0.1):
                txt, same, direction, w_ok = {}, True, True, True
                for who, cc, vc in (("ET", "ET r0 coverage", "ET r0"), ("W", "winner mean coverage", WM)):
                    txt[who] = "; ".join(f"{SUBSETS[s].split()[1]} {cell(t, a, meth, s, cc):.3f} {MARK[cell(t, a, meth, s, vc)]}"
                                         for s in ("s2_full", "s2_1px"))
                for s in ("s2_full", "s2_1px"):
                    ev, wv = cell(t, a, meth, s, "ET r0"), cell(t, a, meth, s, WM)
                    same &= ev == wv
                    w_ok &= wv == "at nominal"
                    if ev != "at nominal":
                        direction &= (cell(t, a, meth, s, "winner mean coverage") > 1 - a) == (ev == "above")
                parts.append({"pattern part": name, "element": t, "level": f"{round(100 * (1 - a))}%",
                              "ExtraTrees, repeat 0": txt["ET"], "winner, mean of 3 repeats": txt["W"],
                              "winner vs ExtraTrees": "same verdicts" if same else
                              ("winner at nominal in both groups (ExtraTrees off nominal in one)" if w_ok else
                               ("same side of nominal; one winner CI contains nominal" if direction else "different"))})
    PP = pd.DataFrame(parts)
    PP.to_csv(out / "pattern_parts.csv", index=False)
    res = {"check_vs_published_max_abs_diff": check, "n_inf_widths": int(p.n_inf.sum()),
           "et_cells_off_nominal": int(len(et_off)), "of_these_winner_r0_same": same_r0,
           "of_these_winner_mean_same": same_m, "winner_mean_cells_off_nominal": int(len(win_off)),
           "winner_cells_with_any_repeat_off": int(len(win_any)), "cells": int(len(Cp))}
    show = ["element", "level", "method", "S2 group", "ET r0 coverage", "ET r0", "winner r0 coverage", "winner r0",
            "winner mean coverage", "winner mean (CI = mean of bounds)", "winner repeats below / above"]
    L = ["# v0.7 item 2: per-group conformal check of the v0.4.1 in-fold winner (saved outputs, no refit)", "",
         f"hv2bench {__version__}, git {git_info()['git_hash']}. Source: {rel(WINNER / 'intervals.parquet')} "
         "(hv2bench 0.4.1, grouped 5×3, 1,876 plots per repeat; S2 groups: 1,502 full-mask, 374 one-pixel). "
         "Coverage is pooled within a repeat (every plot once), then averaged over the 3 repeats; the CI is the mean "
         "of the per-repeat Clopper–Pearson 95% bounds (doi:10.1093/biomet/26.4.404), as in the published "
         f"{rel(WINNER / 'table_conformal.md')} (hv2bench/scripts/run_conformal.py:239-256). Width = mean interval "
         "width in mg/kg. Mark after the CI: ↓ CI below nominal, ↑ CI above nominal, · CI contains nominal.", "",
         "Check against the published pooled_coverage.csv, max |difference|: "
         + ", ".join(f"{k} {v:.1e}" for k, v in check.items()) + f". Infinite widths: {res['n_inf_widths']}.", "",
         "## Winner (v0.4.1), mean of 3 repeats", "", md_table(Tw), "",
         "## Tuned ExtraTrees (reference), repeat 0 only", "",
         f"Source: {rel(ET / 'intervals.parquet')} (hv2bench 0.4.0, RS-20 tuned ExtraTrees, repeat 0, 5 folds). Its run "
         "folder runs/20261104_160204_v04_conformal_debug_et is marked failed in RUNS.md because the wrapper crashed "
         "after the script had printed 'done' and written every output (log.txt, last lines).", "", md_table(Te), "",
         "## Does the ExtraTrees pattern hold for the winner?", "",
         "The ExtraTrees pattern, as read from the table above (it is not written down in an earlier report): "
         "(1) plain CV+ is miscalibrated per S2 group for Zn: one-pixel plots over-covered with much wider intervals "
         "than needed, full-mask plots under-covered; (2) normalised CV+ repairs the full-mask group but under-covers "
         "the one-pixel group (Cu and Zn); (3) Mondrian normalised CV+ by G_S2 brings both groups back to nominal.", "",
         "Part by part (coverage per group; ↓ CI below nominal, ↑ above, · contains nominal). 'Same side of nominal' "
         "means: wherever ExtraTrees is off nominal, the winner's coverage lies on the same side of nominal.", "",
         md_table(PP), "",
         "Coverage gap between the groups (one-pixel − full-mask) and width ratio:", "", md_table(G), "",
         "Cell by cell (4 methods × 2 groups × 2 levels × 2 elements = 32 cells):", "", md_table(Cp[show]), "",
         f"- ExtraTrees (repeat 0): {res['et_cells_off_nominal']} of {res['cells']} group cells have a CI that excludes "
         "nominal.",
         f"- Winner, same cells: {same_r0} of {res['et_cells_off_nominal']} are off nominal in the same direction in "
         f"repeat 0; {same_m} of {res['et_cells_off_nominal']} in the 3-repeat mean.",
         f"- Winner, all cells: {res['winner_mean_cells_off_nominal']} of {res['cells']} off nominal in the 3-repeat "
         f"mean; {res['winner_cells_with_any_repeat_off']} of {res['cells']} off nominal in at least one repeat.", "",
         "Caveats: the ExtraTrees reference has one repeat and comes from the pre-v0.4.1 code; a 95% CI excludes "
         "nominal by chance in about 1 of 20 cells; plots within a repeat are not fully independent (shared folds), "
         "so the Clopper–Pearson CIs are approximate. No significance test is made; this is a descriptive check.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return res


# ============================================================================ BANDS
# Zones over 400-2500 nm (non-overlapping, in order). Windows marked "prereg" are the pre-registered proxy windows
# (PREREGISTRATION.md item 5; hv2bench/hv2bench/proxies.py:22-30); "winner" = bands removed by the winner for Cu and Zn
# (hv2bench/hv2bench/data.py:24-25, models_classical.py:219-220). Shoulder width 50 nm: our choice, fixed before the
# counts were looked at.
SHOULDER = 50.0


def zones(wl_excl_1, wl_excl_2):
    (a1, b1), (a2, b2) = wl_excl_1, wl_excl_2
    return [
        ("visible: organic matter (darkening); Fe oxides 480–550 nm", 400.0, 700.0),
        ("red edge / NIR rise (no listed soil feature)", 700.0, 850.0),
        ("Fe oxides ~900 nm (prereg Fe2 feature 850–950)", 850.0, 950.0),
        ("NIR plateau (no listed soil feature)", 950.0, a1 - SHOULDER),
        ("shoulder of the ~1400 nm water band (short side)", a1 - SHOULDER, a1),
        ("water ~1400 nm: removed by the winner, cannot be picked", a1, b1),
        ("shoulder of the ~1400 nm water band (long side)", b1, b1 + SHOULDER),
        ("SWIR-1 plateau (prereg OM_vis reference 1600–1700)", b1 + SHOULDER, a2 - SHOULDER),
        ("shoulder of the ~1900 nm water band (short side)", a2 - SHOULDER, a2),
        ("water ~1900 nm: removed by the winner, cannot be picked", a2, b2),
        ("shoulder of the ~1900 nm water band (long side)", b2, b2 + SHOULDER),
        ("SWIR-2 before the clay window (no listed soil feature)", b2 + SHOULDER, 2120.0),
        ("OH / clay ~2200 nm (prereg clay hull 2120–2260)", 2120.0, 2260.0),
        ("carbonate ~2340 nm (prereg hull 2270–2400)", 2260.0, 2400.0),
        ("far SWIR end (zero-artefact bands 227–229 at 2477–2490 nm)", 2400.0, 2500.1),
    ]


def zone_of(w, Z):
    for name, lo, hi in Z:
        if lo <= w < hi:
            return name
    return "outside 400–2500 nm"


def load_picks():
    rows = []
    for f in sorted(glob.glob(str(WINNER / "units" / "winner__r*f*__*.npz"))):
        m = re.match(r"winner__r(\d)f(\d)__(\w+)\.npz", Path(f).name)
        with np.load(f) as z:
            info, ver = json.loads(str(z["info"])), str(z["version"])
        for t in FOCUS:
            b = [int(v) for v in info[t]["bands"]]
            for i, bnd in enumerate(b):
                forced = (len(b) == 8 and i == 7)  # band 191 appended because it was not among the 7 picks
                rows.append(dict(unit=Path(f).name, repeat=int(m[1]), fold=int(m[2]), kind=m[3], version=ver, element=t,
                                 band=bnd, rank=np.nan if forced else i + 1, forced=forced, k=int(info[t]["k"])))
    return pd.DataFrame(rows)


def check_bands(args, out):
    from hv2bench.data import PRISMA_DROP_WINNER, load_wavelengths
    from hv2bench.epo import ZERO_BANDS
    from hv2bench.models_classical import HS_DOMAIN_BAND
    wl = load_wavelengths(DATA)["prisma"]
    drop = np.array(sorted(PRISMA_DROP_WINNER))
    blocks = np.split(drop, np.where(np.diff(drop) > 1)[0] + 1)
    assert len(blocks) == 2
    # zone edges of the removed windows: half-way to the nearest kept band on each side
    ex = [(float((wl[b[0] - 1] + wl[b[0]]) / 2), float((wl[b[-1]] + wl[b[-1] + 1]) / 2)) for b in blocks]
    Z = zones(*ex)
    cand = np.setdiff1d(np.arange(len(wl)), drop)  # candidate bands for Cu and Zn (models_classical.py:352-356)
    P = load_picks()
    assert set(P.version) == {"0.4.1"}, "units must be the v0.4.1 winner"
    P["wl_nm"] = wl[P.band.values]
    P["zone"] = [zone_of(w, Z) for w in P.wl_nm]
    P.to_csv(out / "picks_long.csv", index=False)
    n_full, n_all = P[P.kind == "full"].unit.nunique(), P.unit.nunique()
    org = P[~P.forced]
    freq = []
    for t in FOCUS:
        d, dall = org[(org.element == t) & (org.kind == "full")], org[org.element == t]
        forced_full = P[(P.element == t) & P.forced & (P.kind == "full")].band.value_counts()
        forced_all = P[(P.element == t) & P.forced].band.value_counts()
        for bnd in sorted(set(P[P.element == t].band)):
            kf, ka = int((d.band == bnd).sum()), int((dall.band == bnd).sum())
            freq.append({"element": t, "band": bnd, "wl_nm": round(float(wl[bnd]), 1),
                         "picked_outer": kf, "share_outer": kf / n_full, "picked_all": ka, "share_all": ka / n_all,
                         "mean_rank_all": float(dall[dall.band == bnd]["rank"].mean()) if ka else np.nan,
                         "added_by_design_outer": int(forced_full.get(bnd, 0)), "added_by_design_all": int(forced_all.get(bnd, 0)),
                         "zero_artefact_band": bool(bnd in ZERO_BANDS), "zone": zone_of(float(wl[bnd]), Z)})
    F = pd.DataFrame(freq)
    F.to_csv(out / "band_frequency.csv", index=False)

    # zone summary: share of the correlation picks per zone vs the share of candidate bands in that zone
    cz = pd.Series([zone_of(w, Z) for w in wl[cand]]).value_counts()
    zs = []
    for t in FOCUS:
        d, dall = org[(org.element == t) & (org.kind == "full")], org[org.element == t]
        for name, lo, hi in Z:
            nb = int(cz.get(name, 0))
            zs.append({"element": t, "zone": name, "from_nm": round(lo), "to_nm": round(min(hi, 2500)),
                       "candidate_bands": nb, "share_of_candidates": nb / len(cand),
                       "share_of_picks_outer": float((d.zone == name).mean()),
                       "share_of_picks_all": float((dall.zone == name).mean()),
                       "outer_fits_with_a_pick": int(d[d.zone == name].unit.nunique()),
                       "all_fits_with_a_pick": int(dall[dall.zone == name].unit.nunique())})
    ZS = pd.DataFrame(zs)
    ZS["picks_vs_candidates"] = ZS.share_of_picks_all / ZS.share_of_candidates.where(ZS.share_of_candidates > 0)
    ZS.to_csv(out / "zone_summary.csv", index=False)

    # the table: bands picked in at least a third of the outer-fold fits (or of all saved fits)
    thr = 1 / 3
    T = F[(F.share_outer >= thr) | (F.share_all >= thr)].sort_values(["element", "wl_nm"])
    T = pd.DataFrame({"element": T.element, "band": T.band, "wavelength nm": T.wl_nm.map("{:.0f}".format),
                      f"picked in outer-fold fits (of {n_full})": T.picked_outer,
                      f"picked in all saved fits (of {n_all})": [f"{k} ({100 * s:.0f}%)" for k, s in zip(T.picked_all, T.share_all)],
                      "mean rank (1 = highest |r|)": T.mean_rank_all.map("{:.1f}".format),
                      "known feature (zone)": [z + (" — ZERO-ARTEFACT BAND" if za else "") for z, za in zip(T.zone, T.zero_artefact_band)]})
    T.to_csv(out / "table_frequent_picks.csv", index=False)
    dom = P[P.band == HS_DOMAIN_BAND].groupby("element").forced.agg(by_design="sum", own_pick=lambda s: int((~s).sum()))
    zt = ZS[ZS.candidate_bands > 0].copy()
    ZT = pd.DataFrame({"element": zt.element, "zone": zt.zone, "nm": [f"{a}–{b}" for a, b in zip(zt.from_nm, zt.to_nm)],
                       "candidate bands": zt.candidate_bands,
                       "share of candidates": (100 * zt.share_of_candidates).map("{:.0f}%".format),
                       f"share of picks, outer-fold fits (n = {n_full})": (100 * zt.share_of_picks_outer).map("{:.0f}%".format),
                       f"share of picks, all saved fits (n = {n_all})": (100 * zt.share_of_picks_all).map("{:.0f}%".format),
                       "picks / candidates": zt.picks_vs_candidates.map("{:.1f}×".format)})
    figure_bands(F, Z, ex, wl, n_full, n_all, HS_DOMAIN_BAND, out / "fig_band_picks.png")
    res = {"units": n_all, "outer_fold_units": n_full, "candidates": int(len(cand)),
           "frequent_bands": {t: [int(v) for v in F[(F.element == t) & (F.share_all >= thr)].band] for t in FOCUS},
           "removed_windows_nm": ex}
    L = ["# v0.7 item 3: which wavelengths the in-fold winner picks for Cu and Zn (saved outputs, no refit)", "",
         f"hv2bench {__version__}, git {git_info()['git_hash']}. Source: `info[element][\"bands\"]` in the {n_all} saved "
         f"v0.4.1 winner units ({rel(WINNER / 'units')}): {n_full} outer-fold fits (`full`, the models behind the "
         f"reported accuracy), 15 split fits and 75 inner CV+ fits (subsets of the same training folds, so the {n_all} "
         "fits are not independent).", "",
         "What a pick is: inside each training fold the winner ranks the candidate bands by |Pearson r| with the "
         "label and keeps the top 7 that are at least 6 bands apart (hv2bench/hv2bench/models_classical.py:281-296, "
         ":356-357); band 191 (2214 nm) is then always added (models_classical.py:276). For Cu and Zn the candidates "
         f"are the {len(cand)} bands left after the winner's water-band removal "
         f"(bands {blocks[0][0]}–{blocks[0][-1]} and {blocks[1][0]}–{blocks[1][-1]}, centres "
         f"{wl[blocks[0][0]]:.0f}–{wl[blocks[0][-1]]:.0f} nm and {wl[blocks[1][0]]:.0f}–{wl[blocks[1][-1]]:.0f} nm; "
         "hv2bench/hv2bench/data.py:24-25), so "
         "the 1400 and 1900 nm water bands themselves can never be picked.", "",
         f"## Frequent picks (in at least a third of the outer-fold fits or of all saved fits)", "", md_table(T), "",
         f"Band 191 (2214 nm, inside the OH / clay window): " + "; ".join(
             f"{t}: among the 7 correlation picks in {int(dom.loc[t, 'own_pick'])} of {n_all} fits, added by design in "
             f"{int(dom.loc[t, 'by_design'])}" for t in FOCUS) + ".", "",
         "## Picks by spectral zone", "",
         "Share of the 7 correlation picks per fit that fall in each zone, next to the share of candidate bands in the "
         "zone (what an even spread would give). Band 191 added by design is not counted.", "", md_table(ZT), "",
         "![band picks](fig_band_picks.png)", "",
         "Zones: pre-registered proxy windows where one exists (PREREGISTRATION.md item 5; "
         "hv2bench/hv2bench/proxies.py:22-30); a water-band shoulder is the first 50 nm outside a removed window (our "
         "choice). Band assignments (water ~1400 / 1900 nm, Al–OH clay ~2200 nm, Fe oxides ~900 nm, organic matter in "
         "the visible) follow Viscarra Rossel & Behrens 2010 (doi:10.1016/j.geoderma.2009.12.025), Stenberg et al. 2010 "
         "(doi:10.1016/S0065-2113(10)07005-7), Ben-Dor et al. 1997 (doi:10.1016/S0034-4257(96)00120-4) and Clark et al. "
         "1990 (doi:10.1029/JB095iB08p12653). DOIs checked against Crossref on 2026-11-11 (reports/web_cache/refs/); "
         "the band positions are quoted from memory of these papers and were not re-read (*unverified*).", "",
         "Limits: (1) a pick shows which wavelengths correlate most with the label in a training fold, not what the "
         "fitted model relies on: the units do not save which design columns RFE kept, and every band also enters "
         "through the PCA blocks; (2) the 6-band spacing rule forces the 7 picks apart, so they cannot all fall in one "
         "feature; (3) these are satellite spectra of fields, so a correlated band may reflect cover, moisture or "
         "atmosphere and not the soil constituent named for its zone; (4) the sign of the correlation is not saved.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return res


def figure_bands(F, Z, ex, wl, n_full, n_all, dom_band, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    spans = [("organic matter\n(visible)", 400, 700), ("Fe oxides\n~900 nm", 850, 950),
             ("OH / clay\n~2200 nm", 2120, 2260)]
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.6), sharex=True, facecolor=SURFACE)
    for ax, t, col in zip(axes, FOCUS, SLOTS):
        ax.set_facecolor(SURFACE)
        d = F[F.element == t]
        for lab, lo, hi in spans:
            ax.axvspan(lo, hi, color="#e9e7e1", lw=0, zorder=0)
        for (lo, hi), lab in zip(ex, ("water ~1400 nm\n(removed)", "water ~1900 nm\n(removed)")):
            ax.axvspan(lo, hi, facecolor="none", edgecolor="#b9b6ad", hatch="////", lw=0, zorder=0)
        if ax is axes[0]:
            for lab, lo, hi in spans:
                ax.text((lo + hi) / 2, 1.2, lab, ha="center", va="bottom", fontsize=8.5, color=MUTED)
            for (lo, hi), lab in zip(ex, ("water ~1400 nm\n(removed)", "water ~1900 nm\n(removed)")):
                ax.text((lo + hi) / 2, 1.2, lab, ha="center", va="bottom", fontsize=8.5, color=MUTED)
        own, outer = d[d.picked_all > 0], d[d.picked_outer > 0]
        ax.vlines(outer.wl_nm, 0, outer.share_outer, color=col, lw=2, zorder=3)
        ax.scatter(outer.wl_nm, outer.share_outer, s=26, color=col, edgecolor=SURFACE, lw=0.8, zorder=4,
                   label=f"share of the {n_full} outer-fold fits (Cu blue, Zn orange)")
        ax.scatter(own.wl_nm, own.share_all, s=30, facecolor="none", edgecolor=INK, lw=0.9, zorder=5,
                   label=f"share of all {n_all} saved fits")
        ax.scatter([wl[dom_band]], [1.08], marker="v", s=40, color=MUTED, zorder=5, clip_on=False,
                   label="band 191 (2214 nm): always added by design")
        top = d[(d.share_outer >= 1 / 3) | (d.share_all >= 1 / 3)].sort_values("wl_nm")
        last = -1e9
        for _, r in top.iterrows():
            y = max(r.share_outer, r.share_all) + 0.04
            dy = 0.09 if r.wl_nm - last < 45 else 0.0   # stagger labels of neighbouring bands
            ax.text(r.wl_nm, y + dy, f"{r.wl_nm:.0f}", ha="center", va="bottom", fontsize=7.5, color=INK)
            if r.zero_artefact_band:
                ax.text(r.wl_nm - 22, y - 0.16, "zero-artefact\nband", ha="right", va="top", fontsize=7.5, color=MUTED)
            last = r.wl_nm if dy == 0 else -1e9
        ax.set_ylim(0, 1.2)
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0", "25%", "50%", "75%", "100%"])
        ax.set_ylabel(f"{t}: fits that pick the band", color=INK)
        ax.grid(axis="y", alpha=0.25, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#b9b6ad")
        ax.tick_params(colors=MUTED)
    axes[1].set_xlabel("PRISMA band centre (nm)", color=INK)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], ls="", marker="o", ms=5.5, color=MUTED, markeredgecolor=SURFACE,
                      label=f"share of the {n_full} outer-fold fits (Cu blue, Zn orange)"),
               Line2D([], [], ls="", marker="o", ms=6, markerfacecolor="none", markeredgecolor=INK,
                      label=f"share of all {n_all} saved fits"),
               Line2D([], [], ls="", marker="v", ms=6.5, color=MUTED, label="band 191 (2214 nm): always added by design")]
    fig.legend(handles=handles, fontsize=8.5, frameon=False, loc="lower center", ncol=3, labelcolor=INK,
               bbox_to_anchor=(0.5, -0.04))
    axes[1].set_xlim(390, 2510)
    fig.suptitle("Raw bands picked inside the training folds by the in-fold winner (top 7 by |r| with the label, "
                 "≥ 6 bands apart)", fontsize=10.5, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(path, dpi=200, bbox_inches="tight")
    fig.savefig(Path(path).with_suffix(".svg"), bbox_inches="tight")
    plt.close(fig)


# ============================================================================ EST
def check_est(args, out):
    rows = []
    for f in sorted(A2_UNITS.glob("*.npz")):
        m = re.match(r"(.+)__r(\d)f(\d)$", f.stem)
        with np.load(f) as z:
            rows.append(dict(model=m[1], repeat=int(m[2]), fold=int(m[3]), t_fit=float(z["t_fit"]), t_pred=float(z["t_pred"])))
    U = pd.DataFrame(rows)
    U.to_csv(out / "a2_unit_times.csv", index=False)
    r0 = U[U.repeat == 0]
    per = (r0.assign(t=r0.t_fit + r0.t_pred).groupby("model").t.mean())  # s per unit incl. all perturbation predictions
    # measured overhead: wall clock of the four fit workers vs sum of unit times / 4
    walls = []
    for d in sorted((ROOT / "runs").glob("20261110_1632*_v06_a2_fit_w*")) + sorted((ROOT / "runs").glob("20261110_1633*_v06_a2_fit_w*")):
        s = json.loads((d / "status.json").read_text())
        walls.append((d.name, s["started"], s["ended"], s["seconds"]))
    wall = max(w[3] for w in walls)
    busy = float((U.t_fit + U.t_pred).sum())
    overhead = wall / (busy / 4)
    W = 4
    h = lambda s: s * overhead / W / 3600  # noqa: E731
    sc = []

    def add(item, scenario, units: dict, note):
        tot = sum(n * per[mname] for mname, n in units.items())
        sc.append({"item": item, "scenario": scenario, "fits": int(sum(units.values())),
                   "single-stream h": float(round(tot / 3600, 1)),
                   "wall-clock h (4 workers, n_jobs 6)": float(round(h(tot), 1)), "note": note})

    # A2 pilot design on repeats 1 and 2 (10 folds per model). The saved repeat-1/2 comparator units hold clean
    # predictions only (run_v06_a2.py:8-10), so the comparator is refitted to get its held-out moisture predictions.
    add("A2 repeats 1–2", "full pilot design: 3 variants + comparator + 3 baseline refits",
        {"epo_aug": 10, "epo_only": 10, "aug_only": 10, "nozero": 10, "winner_raw": 10, "winner_clr": 10, "winner_sgd1": 10},
        "all seven pilot models, 10 folds each")
    add("A2 repeats 1–2", "minimum for the success criterion: augmentation only + comparator + winner + CLR",
        {"aug_only": 10, "nozero": 10, "winner_clr": 10}, "the three models the criterion (a)–(c) uses")
    # Cross-sensor test (A2.6: PRISMA resampled to EnMAP, Sentinel-2 and Landsat-9 bands; refit on repeat 0, 5 folds)
    add("cross-sensor test", "winner only, 3 sensors", {"winner_raw": 15},
        "assumes the PRISMA-input fit time for every sensor")
    add("cross-sensor test", "winner + CLR + SG derivative, 3 sensors", {"winner_raw": 15, "winner_clr": 15, "winner_sgd1": 15},
        "same assumption")
    add("cross-sensor test", "winner + CLR + SG derivative + augmentation only, 3 sensors",
        {"winner_raw": 15, "winner_clr": 15, "winner_sgd1": 15, "aug_only": 15}, "same assumption")
    S = pd.DataFrame(sc)
    S.to_csv(out / "estimates.csv", index=False)
    used = ["nozero", "winner_raw", "winner_clr", "winner_sgd1", "epo_aug", "epo_only", "aug_only"]
    PT = per.loc[used].round(0).astype(int).rename("seconds per unit (fit + all predictions, repeat 0)").reset_index()
    res = {"overhead": round(overhead, 3), "wall_h_measured_a2_fit": round(wall / 3600, 2), "busy_h": round(busy / 3600, 2),
           "estimates": sc}
    L = ["# v0.7 item 4: time estimates (nothing was run)", "",
         f"hv2bench {__version__}, git {git_info()['git_hash']}. Basis: fit and prediction times saved in the "
         f"{len(U)} A2 units ({rel(A2_UNITS)}), measured with 4 claiming workers at n_jobs 6 on this machine "
         "(scripts/v06_a2.sh). Measured for that run: sum of unit times "
         f"{busy / 3600:.1f} h, longest worker {wall / 3600:.1f} h wall clock → overhead factor {overhead:.2f} on "
         "(sum / 4). Estimate = (sum of unit times) × overhead / 4.", "", md_table(PT, ".0f"), "", md_table(S, ".1f"), "",
         "Assumptions and blockers:", "",
         "- Both items lie inside A2.6, which the pre-registration runs only on SUCCESS; the pilot was NOT SUCCESS. "
         "Running either needs the user's approval and an amendment first.",
         "- Cross-sensor test: the EnMAP, Sentinel-2 and Landsat-9 spectral response functions have not been obtained "
         "(docs/HANDOFF.md, open item 3), and the resampling code is not written. Fit time on a resampled input is "
         "*unverified*: the estimate assumes the PRISMA-input time; with fewer bands the fits are probably faster. "
         "For Landsat-9 the winner pipeline (20 PCA components, 7 raw bands at least 6 bands apart) does not fit the "
         "number of bands and needs a definition.",
         "- A2 repeats 1–2: wet-copy seeds 60000 + 100 r + f extend to r = 1, 2 without change "
         "(hv2bench/scripts/run_v06_a2.py:11-12). Units are resumable (claimed one by one, finished units skipped).", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return res


CHECKS = {"CONF": check_conf, "BANDS": check_bands, "EST": check_est}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", choices=list(CHECKS), required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} exists and is not empty: every run needs a new folder")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    git = git_info()
    res = CHECKS[args.check](args, out)
    (out / "meta.json").write_text(json.dumps({"args": vars(args), "version": __version__, **git,
                                               "seconds": round(time.time() - t0, 1), "result": res}, indent=2, default=str))
    (out / "run_summary.txt").write_text(f"{args.check}: " + json.dumps(res, default=str)[:400], encoding="utf-8")
    print((out / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
