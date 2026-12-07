#!/usr/bin/env python
"""v0.15: Amendment A9 analysis (PREREGISTRATION.md, Amendment A9; tag prereg-v1-a9). No fit, no new prediction.

Inputs (all saved): B units results/v0.8/a3/units; the A9 prediction files of run_v15_a9.py
(<units>/hick_units/*.npz, <units>/fits/fits.json); the Lobell means of results/v0.11/paper/mf3/20261119_231413/
fig_mf3_data.csv (A9.3); Hick soil properties (hick_v15.soil_properties; the LUCAS lookup file is never read).

    python analysis_v15_a9.py --out results/v0.15/a9/<ts> [--smoke]     (smoke: --out results/v0.15/a9/smoke/<ts>)

--smoke permutes the labels (default_rng(12345), as analysis_v08_a3) and uses repeat 0 only: the permuted-label
check, which must run before the real run (no real result). Every run writes a NEW folder
<out> (an empty folder; never overwritten). Not run in v0.15-a9reg (code and tests only).

Readings of details A9 leaves open (fixed here before any A9 analysis has been run):
  methods (A9.2)  "cvplus" = plain CV+; "reference" = analysis_v08_a3.REF (Mondrian sigma-hat-normalised CV+ by S2 group,
                  beta = 0.1 x median as-observed calibration sigma-hat; the "ref" of A3.3 / A7), from
                  analysis_v08_a3.four_methods on the as-observed calibration of the inner models, as A3.1
                  (coverage_frames). 90% only (alpha = 0.1). Test inputs: Hick copies, keys {t}__{mu,sd}_te@lob@<level>.
  check           the as-observed intervals of both methods must equal the saved A3.1 run
                  (results/v0.8/a3/analysis/coverage/<last>/intervals.parquet) to <= 1e-12, else STOP.
  coverage        per element x S2 group x soil x level: analysis_v08_a3.pool (pooled within a repeat over the
                  group's test plots, mean over the repeats).
  width           per element x S2 group x soil x level and method: median width (mg/kg) over the group's test
                  plots, all repeats pooled, divided by the median as-observed reference width of the same plots.
  A9.3 cells      element x group x level (16 cells); soils = those whose level is available (converged and inside
                  the soil's range). Statistic = median over soils of the per-soil coverage. Bootstrap: soils drawn
                  with replacement, 2,000 resamples; one generator default_rng(190000) per cell (fresh per cell, so
                  cells with the same number of soils share the draws); 95% percentile interval [2.5, 97.5]
                  (numpy "linear"). Label: "below" if hi < 0.90, "above" if lo > 0.90, else "contains 0.90".
                  Lobell mean = coverage_mean_4_soils of the same element, g_s2, smc and method (ref / cvplus).
                  Summary (reference only): "replicated" / "partly replicated" / "not replicated" (A9.3 text).
  A9.4            gap per soil = 0.90 - mean over the soil's available levels of the full-mask reference coverage.
                  Spearman rho (scipy) of gap with OC, clay, c-factor (hick_v15: mean over 1000-2500 nm). Bootstrap:
                  soils with replacement, 2,000 resamples, default_rng(190001) fresh per (element, property);
                  resamples with a constant column (rho undefined) are dropped and counted.
  A9.5            drift: D = log prediction (mg/kg, floored at 1e-12) - log prediction of the soil's theta = 0
                  spectrum, per repeat-0 full model, mean over the 5 models; percent = 100 (exp(D) - 1). Width: the
                  reference interval of each lab spectrum under each S2 group's calibration (as A3.5 c,
                  stage_lobell hook), width in target space / width of the soil's theta = 0 spectrum, mean over the
                  15 folds. Per soil and theta bin the mean over its spectra in the bin; then median, min, max over
                  the soils with a spectrum in the bin. Bins: 0 (reference), (0,10], (10,20], (20,30], (30,45], >45.
                  Drift is reported in log space (A9.5) and, for reading, as percent.
  outputs         --out (empty): every table as .csv + .md; intervals.parquet.
  ties            values within 1e-12 count as equal: a bound within 1e-12 of 0.90 is "contains 0.90"; the A9.4 gap is
                  rounded to 12 decimals before ranking, so soils whose mean coverage is mathematically equal tie
                  (found on the permuted-label smoke: 1-ulp differences from the summation order changed ranks).
  (v0.15-a9run, before any A9 output: smoke skips the saved-interval check; drift_log added; table (c); file layout;
   ties.)
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
import analysis_v08_a3b as AB  # noqa: E402
import hick_v15 as H  # noqa: E402
from analysis_v07 import md_table  # noqa: E402
from analysis_v10_a7 import soil_of  # noqa: E402
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from run_conformal import git_info, load_unit  # noqa: E402

ROOT = A.ROOT
EL = A.EL
ALPHA = 0.1
NOM = 0.90
METH = {"cvplus": "plain CV+", A.REF: "reference (sigma-hat-scaled CV+)"}
GROUPS = ("s2_full", "s2_1px")
LEVELS = AB.SMC_LEVELS
N_BOOT, SEED_CELL, SEED_RHO = 2000, 190000, 190001
BINS = [(-np.inf, 0.0, "0 (reference)"), (0.0, 10.0, "(0,10]"), (10.0, 20.0, "(10,20]"), (20.0, 30.0, "(20,30]"),
        (30.0, 45.0, "(30,45]"), (45.0, np.inf, ">45")]
MF3 = ROOT / "results/v0.11/paper/mf3/20261119_231413/fig_mf3_data.csv"
MF3_SHA = "86a848b9da388224ee387e6af7d5467fee60bcf5b238af6dda3267c4b93cdd32"


# ============================================================================ pure functions (unit-tested)
TIE = 1e-12      # values within 1e-12 are equal (float summation order must not decide a label or a rank)


def cell_label(lo, hi, nom=NOM):
    return "below" if hi < nom - TIE else ("above" if lo > nom + TIE else "contains 0.90")


def summary_rule(lab):
    """lab: {(element, level): label} of the full-mask reference cells. A9.3 pre-specified summary."""
    six = [("Zn", v) for v in (5, 9, 16, 23)] + [("Cu", 5), ("Cu", 9)]
    below = [lab.get(c) == "below" for c in six]
    return "replicated" if all(below) else ("partly replicated" if any(below) else "not replicated")


def boot_median(v, seed=SEED_CELL, n=N_BOOT):
    v = np.asarray(v, float)
    idx = np.random.default_rng(seed).integers(0, len(v), size=(n, len(v)))
    med = np.median(v[idx], axis=1)
    lo, hi = np.percentile(med, [2.5, 97.5])
    return float(np.median(v)), float(lo), float(hi)


def boot_spearman(x, y, seed=SEED_RHO, n=N_BOOT):
    x, y = np.asarray(x, float), np.asarray(y, float)
    rho = float(stats.spearmanr(x, y).statistic)
    idx = np.random.default_rng(seed).integers(0, len(x), size=(n, len(x)))
    bs = []
    for i in idx:
        if np.ptp(x[i]) == 0 or np.ptp(y[i]) == 0:
            continue
        bs.append(stats.spearmanr(x[i], y[i]).statistic)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return rho, float(lo), float(hi), n - len(bs)


def theta_bin(smc):
    for lo, hi, name in BINS:
        if lo < smc <= hi:
            return name
    raise ValueError(smc)


# ============================================================================ inputs
def load_hick(args, ctx):
    hu = Path(args.units_dir) / "hick_units"
    fits = json.loads((Path(args.units_dir) / "fits" / "fits.json").read_text(encoding="utf-8"))
    HU = {}
    for r in ctx["reps"]:
        for f in range(5):
            for k in range(A.INNER_K):
                n = f"B__r{r}f{f}__inner{k}"
                HU[n] = load_unit(hu / f"{n}.npz")
    for f in range(5):
        HU[f"B__r0f{f}__full"] = load_unit(hu / f"B__r0f{f}__full.npz")
    sig = {str(u["signature"]) for u in HU.values()}
    if sig != {fits["signature"]}:
        raise SystemExit(f"Hick units made from other inputs: {sig} vs {fits['signature']}")
    levels = json.loads(str(HU["B__r0f0__inner0"]["levels"]))
    assert all(json.loads(str(u["levels"])) == levels for n, u in HU.items() if "inner" in n)
    return HU, levels, fits


def frames(ctx, HU, levels):
    """As-observed + Hick-copy intervals of cvplus and the reference (alpha 0.1), A3.1 layout (analysis_v08_a3.frame)."""
    orig = A.fold_units

    def fold_units_hick(units, r, f, base="B"):
        full, inner, te, cal, k_of = orig(units, r, f, base)
        inner = [u | {k: v for k, v in HU[f"B__r{r}f{f}__inner{i}"].items() if "@lob@" in k} for i, u in enumerate(inner)]
        return full, inner, te, cal, k_of
    Y, g_s2, folds = ctx["Y"], ctx["g_s2"], ctx["folds"]
    conds = [("obs", "-")] + [("lob", l) for l in levels]
    out = []
    A.fold_units = fold_units_hick
    try:
        for r in ctx["reps"]:
            for f in range(5):
                full, inner, te, cal, k_of = A.fold_units(ctx["units"], r, f, "B")
                assert np.array_equal(te, np.where(folds[r] == f)[0])
                assert np.array_equal(np.sort(cal), np.where(folds[r] != f)[0])
                mp = C.merge_groups(g_s2[cal], A.S2_ORDER)
                cg, tg = np.array([mp[x] for x in g_s2[cal]]), np.array([mp[x] for x in g_s2[te]])
                for t in EL:
                    z_cal, mu_cal, sd_cal = A.obs_cal(inner, Y, cal, t)
                    R = np.abs(z_cal - mu_cal)
                    z = C.to_target(Y[te, TARGETS.index(t)], t)
                    for fam, lvl in conds:
                        mu_k, sd_k = A.te_k(inner, t, fam, lvl)
                        for meth, (lo, hi) in A.four_methods(mu_k, sd_k, k_of, R, sd_cal, cg, tg, ALPHA).items():
                            if meth in METH:
                                out.append(A.frame(r, f, te, t, meth, ALPHA, fam, lvl, lo, hi, z, g_s2[te]))
                print(f"r{r}f{f} assembled", flush=True)
    finally:
        A.fold_units = orig
    iv = pd.concat(out, ignore_index=True)
    lob = iv.family == "lob"
    iv["soil"] = np.where(lob, iv.level.map(lambda s: soil_of(s) if s != "-" else -1), -1)
    iv["smc"] = np.where(lob, iv.level.map(lambda s: AB.lv(s)[1] if s != "-" else 0), 0)
    return iv


def check_obs(args, iv):
    if args.smoke:      # labels permuted: residuals and so the intervals differ from the saved A3.1 run by design
        return {"skipped": "smoke (labels permuted)"}
    last = sorted((Path(args.a3_dir) / "analysis" / "coverage").iterdir())[-1]
    sv = pd.read_parquet(last / "intervals.parquet")
    sv = sv[(sv.family == "obs") & sv.method.isin(list(METH)) & np.isclose(sv.alpha, ALPHA)]
    key = ["repeat", "fold", "sample_index", "element", "method"]
    d = iv[iv.family == "obs"]
    mm = d.merge(sv, on=key, suffixes=("", "_saved"))
    assert len(mm) == len(sv) == len(d), (len(mm), len(sv), len(d))
    diff = float(max(np.abs(mm.lo_z - mm.lo_z_saved).max(), np.abs(mm.hi_z - mm.hi_z_saved).max()))
    if diff > 1e-12:
        raise SystemExit(f"STOP: as-observed intervals differ from {A.rel(last)} by {diff:.3e}")
    return {A.rel(last): diff}


# ============================================================================ A9.2-A9.4
def per_soil(iv):
    d = iv[iv.family == "lob"].rename(columns={"g_s2": "group"})
    _, m = A.pool(d, ["element", "method", "group", "soil", "smc", "level"])
    ref_obs = iv[(iv.family == "obs") & (iv.method == A.REF)][["repeat", "sample_index", "element", "w"]]
    ref_obs = ref_obs.rename(columns={"w": "w_ref_obs"})
    dw = d.merge(ref_obs, on=["repeat", "sample_index", "element"])
    assert len(dw) == len(d)
    w = (dw.groupby(["element", "method", "group", "soil", "smc"])
         .agg(median_width=("w", "median"), median_width_ref_obs=("w_ref_obs", "median")).reset_index())
    w["width_rel"] = w.median_width / w.median_width_ref_obs
    return m.merge(w, on=["element", "method", "group", "soil", "smc"])


def per_soil_table(ps):
    """(c) reference coverage per soil, mean over the soil's levels, Cu / Zn x full-mask / one-pixel; levels used."""
    q = ps[ps.method == A.REF]
    T = q.pivot_table(index="soil", columns=["element", "group"], values="coverage", aggfunc="mean")
    T.columns = [f"{t} {g}" for t, g in T.columns]
    T = T[[f"{t} {g}" for t in EL for g in GROUPS]].reset_index()
    lv_used = q.groupby("soil").smc.apply(lambda s: ", ".join(str(int(v)) for v in sorted(s.unique())))
    return T.assign(levels_used=T.soil.map(lv_used))


def cells(ps):
    lob = pd.read_csv(MF3)
    rows = []
    for meth in METH:
        mf3m = "ref" if meth == A.REF else "cvplus"
        for t in EL:
            for g in GROUPS:
                for v in LEVELS:
                    q = ps[(ps.method == meth) & (ps.element == t) & (ps.group == g) & (ps.smc == v)]
                    med, lo, hi = boot_median(q.coverage.values)
                    lm = lob[(lob.element == t) & (lob.g_s2 == g) & (lob.smc == v) & (lob.method == mf3m)]
                    assert len(lm) == 1
                    rows.append(dict(method=meth, element=t, group=g, smc=v, n_soils=len(q), median_coverage=med,
                                     boot_lo=lo, boot_hi=hi, label=cell_label(lo, hi),
                                     median_width_rel=float(q.width_rel.median()),
                                     lobell_mean=float(lm.coverage_mean_4_soils.iloc[0])))
    T = pd.DataFrame(rows)
    lab = {(r.element, r.smc): r.label for r in T[(T.method == A.REF) & (T.group == "s2_full")].itertuples()}
    return T, summary_rule(lab)


def secondary(ps):
    props = H.soil_properties()
    rows = []
    for t in EL:
        q = ps[(ps.method == A.REF) & (ps.element == t) & (ps.group == "s2_full")]
        gap = (NOM - q.groupby("soil").coverage.mean()).rename("gap").reset_index().merge(props, on="soil")
        gap["gap"] = gap.gap.round(12)          # ties within 1e-12 are ties (reading "ties")
        for p in ("OC", "clay", "c_factor"):
            rho, lo, hi, dropped = boot_spearman(gap[p], gap.gap)
            rows.append(dict(element=t, property=p, n=len(gap), rho=rho, boot_lo=lo, boot_hi=hi, resamples_dropped=dropped,
                             expected="positive" if p in ("OC", "clay") else "not stated"))
    return pd.DataFrame(rows)


# ============================================================================ A9.5 real wet spectra
def real_spectra(ctx, HU, fits):
    Lb = H.hick_setup(ctx["b"])
    if Lb["signature"] != fits["signature"]:
        raise SystemExit("hick_setup signature differs from fits.json")
    meta, dry_of = Lb["meta"], Lb["dry_of"]
    lg = lambda P: np.log(np.maximum(P, 1e-12))  # noqa: E731
    rows = []
    for t in EL:
        D = np.stack([lg(HU[f"B__r0f{f}__full"][f"{t}__raw_lab"]) - lg(HU[f"B__r0f{f}__full"][f"{t}__raw_lab"])[dry_of]
                      for f in range(5)]).mean(0)
        rows.append(pd.DataFrame(dict(quantity="drift_log", element=t, assumed_group="-", soil=meta.soil, smc=meta.smc,
                                      value=D)))
        rows.append(pd.DataFrame(dict(quantity="drift_pct", element=t, assumed_group="-", soil=meta.soil, smc=meta.smc,
                                      value=100 * np.expm1(D))))
    # reference width of each lab spectrum under each S2 group's calibration (stage_lobell hook), 15 folds
    Y, g_s2, folds = ctx["Y"], ctx["g_s2"], ctx["folds"]
    W = {(t, g): [] for t in EL for g in GROUPS}
    for r in ctx["reps"]:
        for f in range(5):
            full, inner, te, cal, k_of = A.fold_units(ctx["units"], r, f, "B")
            mp = C.merge_groups(g_s2[cal], A.S2_ORDER)
            cg0 = np.array([mp[x] for x in g_s2[cal]])
            for t in EL:
                z0, mu0, sd0 = A.obs_cal(inner, Y, cal, t)
                beta = 0.1 * float(np.median(sd0))
                Rn0 = np.abs(z0 - mu0) / (sd0 + beta)
                hk = [HU[f"B__r{r}f{f}__inner{k}"] for k in range(A.INNER_K)]
                mu_k = np.stack([u[f"{t}__mu_lab"] for u in hk])
                sd_k = np.stack([u[f"{t}__sd_lab"] for u in hk])
                for g in GROUPS:
                    ci = cg0 == mp[g]
                    lo, hi = C.cvplus_interval(mu_k, k_of[ci], Rn0[ci], ALPHA, sd_k + beta)
                    w = hi - lo
                    W[(t, g)].append(w / w[dry_of])
    for (t, g), ws in W.items():
        rows.append(pd.DataFrame(dict(quantity="ref_width_rel", element=t, assumed_group=g, soil=meta.soil, smc=meta.smc,
                                      value=np.mean(ws, axis=0))))
    per = pd.concat(rows, ignore_index=True)
    per["bin"] = per.smc.map(theta_bin)
    soil_bin = per.groupby(["quantity", "element", "assumed_group", "bin", "soil"]).value.mean().reset_index()
    out = (soil_bin.groupby(["quantity", "element", "assumed_group", "bin"])
           .agg(n_soils=("value", "size"), median=("value", "median"), min=("value", "min"), max=("value", "max"))
           .reset_index())
    order = {name: i for i, (_, _, name) in enumerate(BINS)}
    out = out.sort_values(["quantity", "element", "assumed_group", "bin"], key=lambda s: s.map(order) if s.name == "bin" else s)
    return per, out


# ============================================================================ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--units-dir", default=str(ROOT / "results/v0.15/a9"), help="run_v15_a9 output (hick_units, fits)")
    ap.add_argument("--a3-dir", default=str(ROOT / "results/v0.8/a3"))
    ap.add_argument("--data-dir", default=str(ROOT / "data/HYPERVIEW2"))
    ap.add_argument("--cache-dir", default=str(ROOT / "data/features/hv2bench"))
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    if AB.sha256(MF3) != MF3_SHA:
        raise SystemExit("fig_mf3_data.csv changed")
    t0 = time.time()
    an = Path(args.out)                  # the run's own folder, e.g. results/v0.15/a9/<ts> (smoke: .../a9/smoke/<ts>)
    an.mkdir(parents=True, exist_ok=True)
    if any(an.iterdir()):
        raise SystemExit(f"STOP: {an} is not empty; never overwritten")
    ctx = A.setup(argparse.Namespace(data_dir=args.data_dir, cache_dir=args.cache_dir, smoke=args.smoke,
                                     units_dir=args.a3_dir))
    HU, levels, fits = load_hick(args, ctx)
    iv = frames(ctx, HU, levels)
    chk = check_obs(args, iv)
    iv.to_parquet(an / "intervals.parquet", index=False)
    ps = per_soil(iv)
    ps.to_csv(an / "per_soil_level.csv", index=False)
    T, summ = cells(ps)
    T.to_csv(an / "a93_cells.csv", index=False)
    six = [("Zn", v) for v in (5, 9, 16, 23)] + [("Cu", 5), ("Cu", 9)]
    ref = T[T.method == A.REF].drop(columns="method")
    six_T = pd.concat([ref[(ref.element == t) & (ref.group == "s2_full") & (ref.smc == v)] for t, v in six])
    PS = per_soil_table(ps)
    S = secondary(ps)
    per, R5 = real_spectra(ctx, HU, fits)
    per.to_csv(an / "a95_per_spectrum.csv", index=False)
    smoke = " **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""
    tables = {"a93_reference": ("A9.3 primary read-out, reference (sigma-hat-scaled CV+), 90% intervals", ref),
              "a93_cvplus": ("A9.3 the same for plain CV+ (descriptive)", T[T.method == "cvplus"].drop(columns="method")),
              "a93_summary_cells": (f"A9.3 pre-specified summary: **{summ}** (the six full-mask reference cells)", six_T),
              "a9_per_soil": ("Reference coverage per soil, mean over the soil's levels", PS),
              "a94_spearman": ("A9.4 secondary, exploratory (no multiplicity correction): Spearman rho of the full-mask "
                               "reference coverage gap", S),
              "a95_bins": ("A9.5 real wet spectra (descriptive; no coverage): drift (log and percent) and reference "
                           "width relative to theta = 0, median and range over soils", R5)}
    L = ["# Amendment A9: supporting test on 28 laboratory soils (Hick et al. 2026)" + smoke, "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}, tag prereg-v1-a9. Levels used: {len(levels)} of "
         f"{fits['n_pairs']} (dropped: {fits['dropped'] or 'none'}). As-observed interval check: {chk}.", ""]
    for name, (title, df) in tables.items():
        df.to_csv(an / f"{name}.csv", index=False)
        md = f"# {title}{smoke}\n\n{md_table(df)}\n"
        (an / f"{name}.md").write_text(md, encoding="utf-8")
        L += [f"## {title}", "", md_table(df), ""]
    meta = dict(version=__version__, git=git_info(ROOT), args=vars(args), smoke=args.smoke, reps=ctx["reps"],
                levels=levels, fits_signature=fits["signature"], check_obs=chk, summary=summ,
                python=sys.version, platform=platform.platform(), seconds=round(time.time() - t0, 1))
    (an / "meta.json").write_text(json.dumps(meta, indent=1, default=str), encoding="utf-8")
    s = ("SMOKE (labels permuted): " if args.smoke else "") + f"A9 summary: {summ} | {A.rel(an)}"
    (an / "run_summary.txt").write_text(s, encoding="utf-8")
    print("\n".join(L))
    print(s)


if __name__ == "__main__":
    main()
