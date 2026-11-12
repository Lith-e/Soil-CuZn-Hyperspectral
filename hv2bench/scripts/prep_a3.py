#!/usr/bin/env python
"""Preparation for draft amendment A3 (label-free; nothing is fitted, no label is read, no Lobell or LUCAS file opened).

    python prep_a3.py --check NSMI --out <new folder>   band check for the moisture index (NSMI: R1800, R2119)
    python prep_a3.py --check EST  --out <new folder>   wall-clock estimates for the A3 runs, from saved unit times
    python prep_a3.py --check BANDRULE --out <new folder>   input-only band-quality rule on every PRISMA band (A3.0)
    python prep_a3.py --check ESTB --out <new folder>   time and disk estimates for the final A3 fit plan

NSMI = (R1800 - R2119) / (R1800 + R2119) (Haubrock et al. 2008, doi:10.1080/01431160701294695). On PRISMA the nearest
band centres are band 143 (1803.4 nm) and band 179 (2119.0 nm) (data/HYPERVIEW2/wavelengths.json). Band 143 is the
last band before the winner's removed window (bands 144-169, hv2bench/hv2bench/data.py:25) and lies inside the
benchmark's audit list (bands 142-158, data.py:23). The check uses the PRISMA patch means and the S2 soil-masked
means of the 1,876 training plots (inputs only):
  share of plots with a non-finite or <= 0 value; median reflectance; roughness = median over plots of
  |R_b - (R_{b-1} + R_{b+1}) / 2| / ((R_{b-1} + R_{b+1}) / 2)  (relative second difference along the spectrum).
Rule, fixed before the numbers were looked at: a band is usable if no plot has a non-finite or <= 0 value AND its
roughness is <= 2 x the median roughness of the reference bands (SWIR-1 plateau 1600-1750 nm for the short band,
2100-2300 nm for the long band). Fallback short band: the nearest usable band below band 143 that is outside the audit
list.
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

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import __version__  # noqa: E402
from hv2bench.data import PRISMA_DROP_AUDIT, PRISMA_DROP_WINNER, load_wavelengths  # noqa: E402
from hv2bench.epo import ZERO_BANDS  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import git_info as _git  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SHORT, LONG = 143, 179                     # 1803.4 nm, 2119.0 nm
REF_SHORT, REF_LONG = (1600.0, 1750.0), (2100.0, 2300.0)
ROUGH_FACTOR = 2.0


def md(df, fmt=".4f"):
    return df.to_markdown(index=False, floatfmt=fmt)


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT)).replace("\\", "/")


# ============================================================================ NSMI band check
def check_nsmi(args, out):
    # Read the cached inputs directly: load_bundle(..., "train") would also read train_gt.csv (data.py:126-130).
    with np.load(Path(args.cache_dir) / "train_features.npz") as z:
        R, S2, n_soil_s2 = z["patch_prisma"], z["masked_s2"], z["nsoil_s2"]   # the winner's inputs (data.py:215-216)
    W = load_wavelengths(Path(args.data_dir))
    wl, wl_s = W["prisma"], W["s2"]
    one_px = n_soil_s2 <= 2                              # Bundle.s2_single_pixel (data.py:88-89)
    n = len(R)
    with np.errstate(invalid="ignore", divide="ignore"):
        mid = 0.5 * (R[:, :-2] + R[:, 2:])
        rough = np.full(R.shape, np.nan)
        rough[:, 1:-1] = np.abs(R[:, 1:-1] - mid) / mid
    rough_med = np.nanmedian(np.where(np.isfinite(rough), rough, np.nan), axis=0)
    bad = (~np.isfinite(R)) | (R <= 0)
    rows = []
    for i in range(R.shape[1]):
        rows.append({"band": i, "wl_nm": round(float(wl[i]), 1), "in_audit_list": i in PRISMA_DROP_AUDIT,
                     "removed_by_winner": i in PRISMA_DROP_WINNER, "zero_band": i in ZERO_BANDS,
                     "share_bad": float(bad[:, i].mean()), "median_R": float(np.median(R[:, i])),
                     "median_R_full_mask": float(np.median(R[~one_px, i])),
                     "median_R_one_pixel": float(np.median(R[one_px, i])), "roughness": float(rough_med[i])})
    B = pd.DataFrame(rows)
    B.to_csv(out / "bands.csv", index=False)

    def ref(lo, hi):
        m = (B.wl_nm >= lo) & (B.wl_nm <= hi) & ~B.in_audit_list & ~B.removed_by_winner
        return float(B[m].roughness.median()), int(m.sum())
    ref_s, n_s = ref(*REF_SHORT)
    ref_l, n_l = ref(*REF_LONG)
    B["usable_short"] = (B.share_bad == 0) & (B.roughness <= ROUGH_FACTOR * ref_s)
    B["usable_long"] = (B.share_bad == 0) & (B.roughness <= ROUGH_FACTOR * ref_l)
    short_ok, long_ok = bool(B.usable_short[SHORT]), bool(B.usable_long[LONG])
    cand = B[(B.band < SHORT) & ~B.in_audit_list & ~B.removed_by_winner & B.usable_short]
    fb = int(cand.band.max())

    def nsmi(a, c):
        with np.errstate(invalid="ignore", divide="ignore"):
            return (R[:, a] - R[:, c]) / (R[:, a] + R[:, c])
    i11, i12 = int(np.argmin(np.abs(wl_s - 1610))), int(np.argmin(np.abs(wl_s - 2190)))
    with np.errstate(invalid="ignore", divide="ignore"):
        s2i = (S2[:, i11] - S2[:, i12]) / (S2[:, i11] + S2[:, i12])
    idx = {f"PRISMA NSMI, bands {SHORT}/{LONG} ({wl[SHORT]:.0f}/{wl[LONG]:.0f} nm)": nsmi(SHORT, LONG),
           f"PRISMA fallback, bands {fb}/{LONG} ({wl[fb]:.0f}/{wl[LONG]:.0f} nm)": nsmi(fb, LONG),
           f"S2 (B11 − B12)/(B11 + B12) ({wl_s[i11]:.0f}/{wl_s[i12]:.0f} nm)": s2i}
    I = []
    for name, v in idx.items():
        f = np.isfinite(v)
        q = np.percentile(v[f], [5, 50, 95])
        I.append({"index": name, "plots": n, "non-finite": int((~f).sum()), "5th pct": q[0], "median": q[1],
                  "95th pct": q[2], "median, S2 full-mask": float(np.median(v[f & ~one_px])),
                  "median, S2 one-pixel": float(np.median(v[f & one_px]))})
    I = pd.DataFrame(I)
    I.to_csv(out / "index_as_observed.csv", index=False)
    names = list(idx)
    rho = pd.DataFrame([{"pair": f"{names[a]} vs {names[c]}",
                         "Spearman rho (as-observed plots)": float(pd.Series(idx[names[a]]).corr(pd.Series(idx[names[c]]), method="spearman"))}
                        for a, c in ((0, 1), (0, 2), (1, 2))])
    rho.to_csv(out / "index_rank_agreement.csv", index=False)
    show = B[((B.band >= 133) & (B.band <= 146)) | ((B.band >= 175) & (B.band <= 183))].copy()
    T = show[["band", "wl_nm", "in_audit_list", "removed_by_winner", "share_bad", "median_R", "median_R_full_mask",
              "median_R_one_pixel", "roughness", "usable_short", "usable_long"]]
    L = ["# A3 preparation: band check for the moisture index (label-free; inputs of the 1,876 training plots)", "",
         f"hv2bench {__version__}, git {_git(ROOT)['git_hash']}. PRISMA patch means and S2 soil-masked means "
         "(data/features/hv2bench cache of data/HYPERVIEW2; train_gt.csv is not opened). NSMI = (R1800 − R2119)/(R1800 + R2119) "
         "(Haubrock et al. 2008, doi:10.1080/01431160701294695); nearest PRISMA centres: band "
         f"{SHORT} ({wl[SHORT]:.1f} nm) and band {LONG} ({wl[LONG]:.1f} nm).", "",
         "Roughness = median over plots of |R_b − (R_b−1 + R_b+1)/2| / ((R_b−1 + R_b+1)/2). Rule (fixed before the "
         f"numbers were looked at): usable = no plot with a non-finite or ≤ 0 value, and roughness ≤ {ROUGH_FACTOR:g} × "
         f"the median roughness of the reference bands. Reference, short band: {n_s} bands in "
         f"{REF_SHORT[0]:.0f}–{REF_SHORT[1]:.0f} nm, median roughness {ref_s:.4f} (limit {ROUGH_FACTOR * ref_s:.4f}). "
         f"Reference, long band: {n_l} bands in {REF_LONG[0]:.0f}–{REF_LONG[1]:.0f} nm, median roughness {ref_l:.4f} "
         f"(limit {ROUGH_FACTOR * ref_l:.4f}).", "", md(T), "",
         f"- Band {SHORT} ({wl[SHORT]:.1f} nm): roughness {B.roughness[SHORT]:.4f} "
         f"({B.roughness[SHORT] / ref_s:.1f} × reference), share of plots non-finite or ≤ 0: {B.share_bad[SHORT]:.4f} → "
         f"**{'usable' if short_ok else 'NOT usable'}** by the rule.",
         f"- Band {LONG} ({wl[LONG]:.1f} nm): roughness {B.roughness[LONG]:.4f} ({B.roughness[LONG] / ref_l:.1f} × "
         f"reference), share bad {B.share_bad[LONG]:.4f} → **{'usable' if long_ok else 'NOT usable'}**.",
         f"- Fallback short band (nearest usable band below {SHORT}, outside the audit list): band {fb} "
         f"({wl[fb]:.1f} nm), roughness {B.roughness[fb]:.4f} ({B.roughness[fb] / ref_s:.1f} × reference).", "",
         "## The index on the plots as observed (descriptive; the moisture of the plots is unknown)", "", md(I), "",
         md(rho), "",
         "Limits: roughness on plot means measures band-to-band irregularity (noise, residual atmospheric correction "
         "and real narrow features together), not sensor noise alone; no per-band SNR or FWHM is available for "
         "PRISMA in HYPERVIEW2 (PREREGISTRATION.md A1.4). Full per-band table: bands.csv.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"short": {"band": SHORT, "wl": float(wl[SHORT]), "roughness": float(B.roughness[SHORT]),
                      "x_reference": float(B.roughness[SHORT] / ref_s), "share_bad": float(B.share_bad[SHORT]),
                      "usable": short_ok},
            "long": {"band": LONG, "wl": float(wl[LONG]), "roughness": float(B.roughness[LONG]),
                     "x_reference": float(B.roughness[LONG] / ref_l), "usable": long_ok},
            "fallback_short": {"band": fb, "wl": float(wl[fb]), "roughness": float(B.roughness[fb])},
            "ref_roughness": {"short": ref_s, "long": ref_l}}


# ============================================================================ time estimates
def check_est(args, out):
    A2 = ROOT / "results/v0.6/a2/units"
    CF = ROOT / "results/v0.4/conformal/units"
    rows = []
    for f in sorted(glob.glob(str(A2 / "*.npz"))):
        m = re.match(r"(.+)__r(\d)f(\d)\.npz", Path(f).name)
        with np.load(f) as z:
            rows.append({"model": m.group(1), "repeat": int(m.group(2)), "t": float(z["t_fit"]) + float(z["t_pred"])})
    U = pd.DataFrame(rows)
    per = U[U.repeat == 0].groupby("model").t.mean()
    crows = []
    for f in sorted(glob.glob(str(CF / "winner__r*f*__*.npz"))):
        kind = re.match(r"winner__r\d+f\d+__([a-z]+)\d*\.npz", Path(f).name).group(1)
        with np.load(f) as z:
            crows.append({"kind": kind, "t_fit": float(z["t_fit"])})
    Cc = pd.DataFrame(crows).groupby("kind").t_fit.mean()
    inner_ratio = float(Cc["inner"] / Cc["full"])
    overhead, workers = 1.03, 4   # measured for the A2 fit run (results/v0.7/estimates/20261111_115553/table.md)
    sc = []

    def add(item, scenario, seconds, fits, note):
        sc.append({"item": item, "scenario": scenario, "fits": fits, "single-stream h": seconds / 3600,
                   "wall-clock h (4 workers, n_jobs 6)": seconds * overhead / workers / 3600, "note": note})
    four = ["nozero", "aug_only", "winner_clr", "winner_sgd1"]
    s = sum(per[m] for m in four) * 10
    add("8a: A2 repeats 1–2", "comparator, augmentation only, + CLR, + SG derivative; six elements", s, 40,
        "10 folds each; unit times of repeat 0")
    add("8a: A2 repeats 1–2", "same, Cu and Zn only", s / 3, 40,
        "unverified: assumes equal fit time per element (2 of 6)")
    full, inner = per["nozero"], per["nozero"] * inner_ratio
    s = 15 * full + 75 * inner
    add("items 0–4, 7: main-model units", "15 full + 75 inner CV+ fits of the winner without zero bands; six elements", s,
        90, f"inner / full fit-time ratio {inner_ratio:.2f} from the v0.4 conformal units; per-tree and zone "
            "predictions not included")
    add("items 0–4, 7: main-model units", "same, Cu and Zn only", s / 3, 90, "unverified: equal fit time per element")
    s = sum(per[m] for m in four) * 5
    add("item 5: Lobell & Asner refit", "four models, repeat 0, 5 folds; six elements", s, 20, "models are not saved, so "
        "the fits are repeated when the data are available")
    add("item 5: Lobell & Asner refit", "same, Cu and Zn only", s / 3, 20, "unverified: equal fit time per element")
    s = per["nozero"] * 10
    add("8b: cross-sensor", "winner without zero bands, EnMAP-like and S2-like PRISMA input, repeat 0", s, 10,
        "unverified: assumes the PRISMA-input fit time")
    S = pd.DataFrame(sc)
    S.to_csv(out / "estimates.csv", index=False)
    PT = per.loc[four].round(0).astype(int).rename("seconds per unit (fit + all predictions, repeat 0)").reset_index()
    L = ["# A3 preparation: time estimates (nothing was run)", "",
         f"hv2bench {__version__}, git {_git(ROOT)['git_hash']}. Basis: unit times saved by the A2 runs ({rel(A2)}; "
         f"{len(U)} units) and by the v0.4 conformal run ({rel(CF)}: mean fit time full {Cc['full']:.0f} s, inner "
         f"{Cc['inner']:.0f} s). Estimate = (sum of unit times) × {overhead} / {workers}, the overhead measured for the "
         "A2 fit run (results/v0.7/estimates/20261111_115553/table.md).", "", md(PT, ".0f"), "", md(S, ".1f"), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"inner_ratio": inner_ratio, "estimates": sc}


# ============================================================================ band-quality rule (A3.0)
LOW_SIGNAL = 0.05      # the dataset audit's threshold (scripts/audit_extra_checks.py:64-68, run 20261021_172640)
AUDIT_KEPT = (1,)      # flagged by the audit but kept: 411 nm, "just dark blue reflectance, not a defect; keep"
#                        (reports/HYPERVIEW2_dataset_guide.md:181); never part of PRISMA_DROP_AUDIT (data.py:23)
AUDIT_JSON = ROOT / "runs/20261021_172640_audit_extra_checks/extra_checks.json"
SENS_THRESHOLDS = (0.03, 0.04, 0.05, 0.06, 0.08, 0.10)


def _runs(idx):
    idx = np.asarray(sorted(idx), int)
    if not len(idx):
        return []
    return [(int(r[0]), int(r[-1])) for r in np.split(idx, np.where(np.diff(idx) != 1)[0] + 1)]


def _fmt_runs(idx):
    return ", ".join(f"{a}" if a == b else f"{a}–{b}" for a, b in _runs(idx)) or "none"


def check_bandrule(args, out):
    """Input-only band-quality rule, applied to every PRISMA band (no label is read; nothing is fitted).

    Rule: a band is FLAGGED if the median over the 1,876 training plots of the plot's patch-mean reflectance (the
    in-fold winner's PRISMA input, models_classical.py:215-216) is < 0.05. This is the benchmark's low-signal rule
    from the dataset audit (threshold and statistic unchanged; the audit used the soil-pixel mean, which is computed
    here too). A flagged band is REMOVED unless the audit kept it (band 1, 411 nm). The script reports what the rule
    flags on both statistics, the margins, and how the removed set relates to the audit list, the zero bands and
    the winner's own water-band filter.
    """
    with np.load(Path(args.cache_dir) / "train_features.npz") as z:   # inputs only (train_gt.csv is not opened)
        Rp, Rm, n_soil_s2 = z["patch_prisma"], z["masked_prisma"], z["nsoil_s2"]
    wl = load_wavelengths(Path(args.data_dir))["prisma"]
    one_px = n_soil_s2 <= 2
    nb = Rp.shape[1]
    med_p, med_m = np.median(Rp, 0), np.median(Rm, 0)
    B = pd.DataFrame({
        "band": np.arange(nb), "wl_nm": np.round(wl, 1),
        "median_patch": med_p, "median_patch_full_mask": np.median(Rp[~one_px], 0),
        "median_patch_one_pixel": np.median(Rp[one_px], 0), "median_soil_pixel": med_m,
        "share_plots_patch_le0": ((~np.isfinite(Rp)) | (Rp <= 0)).mean(0),
        "flagged_patch": med_p < LOW_SIGNAL, "flagged_soil_pixel": med_m < LOW_SIGNAL,
        "in_audit_list": np.isin(np.arange(nb), PRISMA_DROP_AUDIT),
        "removed_by_winner_filter": np.isin(np.arange(nb), PRISMA_DROP_WINNER),
        "zero_band": np.isin(np.arange(nb), ZERO_BANDS)})
    B["removed_by_rule"] = B.flagged_patch & ~B.band.isin(AUDIT_KEPT)
    B["kept_cu_zn_input"] = ~B.removed_by_rule & ~B.removed_by_winner_filter
    B.to_csv(out / "bands_rule.csv", index=False)

    flagged_p, flagged_m = B.band[B.flagged_patch].tolist(), B.band[B.flagged_soil_pixel].tolist()
    removed = B.band[B.removed_by_rule].tolist()
    extra = B.band[B.removed_by_rule & ~B.removed_by_winner_filter].tolist()      # new for Cu and Zn
    option_b = sorted((set(ZERO_BANDS) | {142, 143, 226}) - set(PRISMA_DROP_WINNER))
    audit_runs = [tuple(r["bands"]) for r in json.loads(AUDIT_JSON.read_text())["prisma_low_signal_runs"]]
    hi_flag = B[B.flagged_patch].sort_values("median_patch").iloc[-1]
    lo_keep = B[~B.flagged_patch].sort_values("median_patch").iloc[0]
    hi_rem = B[B.removed_by_rule].sort_values("median_patch").iloc[-1]

    R = pd.DataFrame([{"run (bands)": f"{a}–{b}" if a != b else f"{a}", "nm": f"{wl[a]:.0f}–{wl[b]:.0f}" if a != b else f"{wl[a]:.0f}",
                       "bands": b - a + 1, "max median, patch mean": float(med_p[a:b + 1].max()),
                       "max median, soil-pixel mean": float(med_m[a:b + 1].max()),
                       "already removed by the winner's filter": f"{int(B.removed_by_winner_filter[a:b + 1].sum())} of {b - a + 1}",
                       "zero bands (A2.3)": _fmt_runs(B.band[a:b + 1][B.zero_band[a:b + 1]].tolist()),
                       "rule": "kept (audit: dark blue reflectance, not a defect)" if a in AUDIT_KEPT else "removed"}
                      for a, b in _runs(flagged_p)])
    R.to_csv(out / "flagged_runs.csv", index=False)
    S = pd.DataFrame([{"threshold": t, "flagged bands (patch mean)": _fmt_runs(np.where(med_p < t)[0]),
                       "n": int((med_p < t).sum()),
                       "vs 0.05": ("same" if t == LOW_SIGNAL else
                                   ("adds " if t > LOW_SIGNAL else "drops ") +
                                   _fmt_runs(sorted(set(np.where(med_p < t)[0]) ^ set(flagged_p))))}
                      for t in SENS_THRESHOLDS])
    S.to_csv(out / "threshold_sensitivity.csv", index=False)
    edge = B[B.band.isin([0, 1, 2, 3, 98, 99, 107, 108, 141, 142, 143, 144, 158, 159, 222, 224, 225, 226, 227, 228, 229])]
    E = edge[["band", "wl_nm", "median_patch", "median_patch_full_mask", "median_patch_one_pixel", "median_soil_pixel",
              "flagged_patch", "removed_by_rule", "removed_by_winner_filter", "zero_band"]]
    checks = {"flagged_same_on_both_statistics": flagged_p == flagged_m,
              "flagged_runs_equal_audit_2026_10_21": _runs(flagged_p) == audit_runs,
              "removed_equals_audit_list": removed == sorted(PRISMA_DROP_AUDIT),
              "all_zero_bands_removed": set(ZERO_BANDS) <= set(removed),
              "new_for_cu_zn_equals_option_B": extra == option_b}
    L = ["# A3 preparation: input-only band-quality rule, applied to every PRISMA band (label-free; nothing fitted)", "",
         f"hv2bench {__version__}, git {_git(ROOT)['git_hash']}. Inputs of the 1,876 training plots "
         "(data/features/hv2bench cache of data/HYPERVIEW2; train_gt.csv is not opened).", "",
         f"**Rule.** A band is *flagged* if the median over the plots of the plot's patch-mean reflectance (the "
         f"in-fold winner's PRISMA input) is < {LOW_SIGNAL:g}. This is the benchmark's low-signal rule from the dataset "
         "audit of 2026-10-21 (scripts/audit_extra_checks.py:64-68; run 20261021_172640_audit_extra_checks), with "
         "the same threshold. A flagged band is *removed*, except band 1 (411 nm), which the audit kept as \"just "
         "dark blue reflectance, not a defect\" (reports/HYPERVIEW2_dataset_guide.md:181).", "",
         f"**Flagged ({len(flagged_p)} bands):** {_fmt_runs(flagged_p)}. **Removed ({len(removed)} bands):** "
         f"{_fmt_runs(removed)}.", "", md(R), "",
         f"- Bands the rule removes that the winner's own water-band filter (bands 97–114, 144–169; data.py:25) "
         f"keeps, i.e. the change to the Cu and Zn input: **{', '.join(str(v) for v in extra)}** "
         f"({', '.join(f'{wl[v]:.0f}' for v in extra)} nm). Cu and Zn input: {int(B.kept_cu_zn_input.sum())} of {nb} bands.",
         f"- Margins (patch mean): highest median among the removed bands {hi_rem.median_patch:.4f} (band "
         f"{int(hi_rem.band)}, {hi_rem.wl_nm:.0f} nm); among all flagged bands {hi_flag.median_patch:.4f} (band "
         f"{int(hi_flag.band)}); lowest median among the unflagged bands {lo_keep.median_patch:.4f} (band "
         f"{int(lo_keep.band)}, {lo_keep.wl_nm:.0f} nm).", "",
         "Checks:", "", *[f"- {k}: **{v}**" for k, v in checks.items()], "",
         "## Bands at the edges of the flagged runs", "", md(E), "",
         "## Sensitivity of the flagged set to the threshold (descriptive; the rule uses 0.05)", "", md(S), "",
         "Limits: the rule uses plot means over all 1,876 training plots, so it is one fixed band list, not an "
         "in-fold choice (no label enters it). The median differs between the S2 groups (edge table): in the "
         "one-pixel plots the flagged SWIR bands are not below 0.05. Full per-band table: bands_rule.csv.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"threshold": LOW_SIGNAL, "flagged": _fmt_runs(flagged_p), "removed": _fmt_runs(removed),
            "new_for_cu_zn": extra, "cu_zn_input_bands": int(B.kept_cu_zn_input.sum()), "checks": checks}


# ============================================================================ estimates for the final A3 fit plan
def check_estb(args, out):
    """Wall-clock and disk estimates (nothing is run) for the A3 fits as decided on 2026-11-12: main model on the
    A3.0 band set (15 full + 75 inner CV+ fits), the A2 moisture table on the same band set for all three repeats
    (augmentation only, + CLR, + SG derivative; the comparator is the main model's full units), Cu and Zn only,
    and the two exact-match test fits. Basis: the unit times saved by the A2 runs and the v0.4 conformal run, as
    in --check EST. Disk: an upper bound for the saved ExtraTrees (every leaf holds one training row)."""
    from sklearn.tree._tree import NODE_DTYPE
    A2 = ROOT / "results/v0.6/a2/units"
    CF = ROOT / "results/v0.4/conformal/units"
    rows = []
    for f in sorted(glob.glob(str(A2 / "*.npz"))):
        m = re.match(r"(.+)__r(\d)f(\d)\.npz", Path(f).name)
        with np.load(f) as z:
            rows.append({"model": m.group(1), "repeat": int(m.group(2)), "t": float(z["t_fit"]) + float(z["t_pred"]),
                         "n_fit": int(len(z["fit_rows"]))})
    U = pd.DataFrame(rows)
    r0 = U[U.repeat == 0]
    per, n_train = r0.groupby("model").t.mean(), float(r0[r0.model == "nozero"].n_fit.mean())
    crows = []
    for f in sorted(glob.glob(str(CF / "winner__r*f*__*.npz"))):
        kind = re.match(r"winner__r\d+f\d+__([a-z]+)\d*\.npz", Path(f).name).group(1)
        with np.load(f) as z:
            crows.append({"kind": kind, "t_fit": float(z["t_fit"])})
    Cc = pd.DataFrame(crows).groupby("kind").t_fit.mean()
    inner_ratio = float(Cc["inner"] / Cc["full"])
    overhead, workers, share = 1.03, 4, 2 / 6     # overhead as in --check EST; share = Cu, Zn of six elements
    sc = []

    def add(item, fits, seconds, wall_seconds=None):
        wall = seconds * overhead / workers if wall_seconds is None else wall_seconds
        sc.append({"item": item, "fits": fits, "single-stream h, six elements": seconds / 3600,
                   "wall-clock h, six elements": wall / 3600, "single-stream h, Cu and Zn only": seconds * share / 3600,
                   "wall-clock h, Cu and Zn only": wall * share / 3600})
    add("exact-match tests: comparator and augmentation only, repeat 0 fold 0, band set of the saved unit", 2,
        per["nozero"] + per["aug_only"], wall_seconds=max(per["nozero"], per["aug_only"]))   # two workers side by side
    s_b = per["nozero"] * (15 + 75 * inner_ratio)
    add("main model on the A3.0 band set: 15 full + 75 inner CV+ fits", 90, s_b)
    s_a = 15 * (per["aug_only"] + per["winner_clr"] + per["winner_sgd1"])
    add("A2 moisture table on the A3.0 band set: augmentation only, + CLR, + SG derivative, 3 repeats", 45, s_a)
    add("main model + A2 moisture table (one launch)", 135, s_b + s_a)
    S = pd.DataFrame(sc)
    S.to_csv(out / "estimates.csv", index=False)

    node_bytes, trees = NODE_DTYPE.itemsize + 8, 5000          # node record + one float64 value per node
    gb = lambda n_rows: trees * (2 * n_rows - 1) * node_bytes * 2 / 1e9   # noqa: E731  (two elements: Cu, Zn)
    D = pd.DataFrame([
        {"saved models": "main model, full fits", "fits": 15, "training rows per fit": n_train, "GB per fit (upper bound)": gb(n_train)},
        {"saved models": "main model, inner CV+ fits (4/5 of the training fold)", "fits": 75,
         "training rows per fit": 0.8 * n_train, "GB per fit (upper bound)": gb(0.8 * n_train)},
        {"saved models": "augmentation only, repeat 0 (plots + 3 wet copies)", "fits": 5, "training rows per fit": 4 * n_train,
         "GB per fit (upper bound)": gb(4 * n_train)},
        {"saved models": "winner + CLR and winner + SG derivative, repeat 0", "fits": 10, "training rows per fit": n_train,
         "GB per fit (upper bound)": gb(n_train)}])
    D["GB total (upper bound)"] = D.fits * D["GB per fit (upper bound)"]
    D.to_csv(out / "disk.csv", index=False)
    import shutil
    free_gb = shutil.disk_usage(ROOT).free / 1e9
    PT = per.loc[["nozero", "aug_only", "winner_clr", "winner_sgd1"]].round(0).astype(int) \
        .rename("seconds per unit, six elements (fit + all predictions, repeat 0)").reset_index()
    L = ["# A3 preparation: time and disk estimates for the final fit plan (nothing was run)", "",
         f"hv2bench {__version__}, git {_git(ROOT)['git_hash']}. Basis: unit times saved by the A2 runs ({rel(A2)}; "
         f"{len(U)} units) and by the v0.4 conformal run ({rel(CF)}: mean fit time full {Cc['full']:.0f} s, inner "
         f"{Cc['inner']:.0f} s, ratio {inner_ratio:.2f}). Wall clock = single stream × {overhead} / {workers} "
         "(4 workers at n_jobs 6; overhead measured for the A2 fit run, results/v0.7/estimates/20261111_115553/table.md); "
         "the two test fits run side by side, so their wall clock is the longer of the two.", "",
         md(PT, ".0f"), "", md(S, ".1f"), "",
         "*Unverified:* the Cu-and-Zn-only columns assume equal fit time per element (2 of 6); the test fits measure "
         "it. The saved unit times belong to the A2.3 band set (183 bands) and include about 40 perturbation "
         "predictions per unit; the new units predict 12 conditions with per-tree SD and write the fitted models "
         "to disk, which is not in these numbers.", "",
         "## Disk space for the saved fitted models (upper bound)", "",
         f"Bound: {trees} trees × (2 × training rows − 1) nodes × {node_bytes} bytes per node (scikit-learn node "
         f"record {NODE_DTYPE.itemsize} bytes + one float64 value) × 2 elements, uncompressed. The real size is "
         "smaller: leaves merge where labels repeat (Cu has 28 distinct values), some fits choose max_depth 25–30 or "
         "min_samples_leaf 2, and the files are compressed. The test fits measure it.", "",
         md(D, ".1f"), "",
         f"Total upper bound: **{D['GB total (upper bound)'].sum():.0f} GB**. Free space on the project drive now: "
         f"{free_gb:.0f} GB.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"inner_ratio": inner_ratio, "n_train": n_train, "estimates": sc,
            "disk_upper_bound_gb": float(D["GB total (upper bound)"].sum()), "free_gb": free_gb}


CHECKS = {"NSMI": check_nsmi, "EST": check_est, "BANDRULE": check_bandrule, "ESTB": check_estb}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", choices=list(CHECKS), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--data-dir", default=str(ROOT / "data/HYPERVIEW2"))
    ap.add_argument("--cache-dir", default=str(ROOT / "data/features/hv2bench"))
    args = ap.parse_args()
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} exists and is not empty: every run needs a new folder")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    res = CHECKS[args.check](args, out)
    (out / "meta.json").write_text(json.dumps({"args": vars(args), "version": __version__, **_git(ROOT),
                                               "seconds": round(time.time() - t0, 1), "result": res}, indent=2, default=str))
    (out / "run_summary.txt").write_text(f"{args.check}: " + json.dumps(res, default=str)[:400], encoding="utf-8")
    print((out / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
