#!/usr/bin/env python
"""v0.8: amendment A3 analyses from the saved B units and fitted models (PREREGISTRATION.md, tag prereg-v1-a3).

Nothing is fitted here. Inputs: results/v0.8/a3/units (B refit, A2 moisture table models), results/v0.8/a3/models
(saved fitted B models, used by --stage calpred for predictions only), results/v0.4/conformal (v0.4.1 winner),
results/v0.6/a2/units (model A = winner without zero bands).

    python analysis_v08_a3.py --stage tables   --out <results folder>   A3.0 (f) accuracy table; A3.8a moisture table
    python analysis_v08_a3.py --stage coverage --out ...                A3.1 coverage under simulated moisture
    python analysis_v08_a3.py --stage index    --out ...                A3.2 moisture index, simulated part (V1, V2)
    python analysis_v08_a3.py --stage calpred  --out ... --claim        predictions of the saved inner models on the
                                                                        MARMIT calibration copies of A3.3 (resumable,
                                                                        one file per inner model; no label is used)
    python analysis_v08_a3.py --stage calib    --out ...                A3.3 moisture-aware calibration; A3.4 flag

Every analysis stage writes to a NEW folder <out>/analysis/<stage>/<timestamp>/. --smoke permutes the labels (fixed
seed) and uses repeat 0 only: it exercises the code on the real units without showing a real result.

Readings of the registered text, fixed in this file before any of these analyses was run on the real labels
(where the text leaves a detail open, the reading is listed here and repeated in the output):

  SD            "mean ± SD over the 15 folds" = sample SD (ddof 1), as in run_v06_a2.py.
  NB interval   mean d ± t(0.975, 14) · sqrt((1/15 + 0.25) · var(d)) (Nadeau & Bengio 2003; run_v06_a2.nb_stats).
  A3.1          the four CV+ methods exactly as run_conformal.fold_intervals; calibration scores and beta from the
                as-observed inner calibration folds; the test plot's inner-model predictions and per-tree SD are
                those stored for the wet copy. Coverage pooled within a repeat, mean over repeats, CI = mean of the
                per-repeat Clopper-Pearson bounds. Width = mean width in mg/kg; ratio = width / as-observed width
                of the same method, element, level and subset.
  A3.2 o        sign of Spearman rho between the index and phi = L*eps, all 1,876 plots x m0-m4 pooled (one sign
                per index, both S2 groups together).
  A3.2 V1       per plot, Spearman rho between the index and the level order (5 points); per moisture model, over
                all plots: median |rho| >= 0.9 AND share of plots with sign(rho) = o >= 0.95. A plot with a constant
                or non-finite index counts as rho = 0. Shown per S2 group as well (the rule uses all plots).
  A3.2 V2       per S2 group and moisture model, Spearman rho between index and water amount over plots x 5 levels;
                holds if |rho| >= 0.5 and sign = o in all four (2 groups x 2 models).
  m0 / k0       the as-observed spectrum clipped at 0 (what the wet-copy code starts from; run_v06_a2._both).
  A3.3 copies   epo.wet_copies on the outer training fold (rows in index order), C = 3, default_rng(90000+100r+f).
  A3.3 beta     0.1 x median sigma-hat over the whole calibration set (as-observed plots and copies).
  A3.3 bins     tercile edges = the 1/3 and 2/3 quantiles (numpy default) of o*I over the calibration set, per outer
                fold and S2 group; bin = number of edges below the value. Item-4 merge rule inside each S2 group.
  A3.3 (a)      a cell = (tercile bin of the test copy, before any merge; S2 groups pooled) x (k1..k4). A cell with
                no test copy has no CI, so it cannot be one of the "at least 11 of the 12" cells that contain nominal
                (it counts as a miss); the number of non-empty cells is printed. (Found with permuted labels: wet
                copies move out of the driest bin. Fixed before the real run.)
  A3.3 (b)      width ratio on E_KM = (mean over k1-k4 of the level's mean width, M1) / (same, reference). The mean
                of the four per-level ratios is printed next to it.
  A3.3 M2       gamma = least-squares slope (with intercept) of log(|z-mu|/(sigma+beta)) on o*I_P per fold and S2
                group; "mean" = the mean of o*I_P over that group's calibration points; zero residuals are left out
                of the fit.
  A3.4          scores of the calibration points use the reference method's beta (as-observed scores), so they are
                comparable with its 90% quantile. 10 equal-count bins = numpy.array_split of the points sorted by
                o*I. tau = smallest o*I in the first bin of the trailing run of bins with coverage < 0.80.
                "At least 50 copies flagged" = mean number per repeat >= 50. A level with no unflagged copy fails
                (i). tau is set per element (coverage is per element).
  V3, E_Lob     not run here (Lobell & Asner tests wait for the user's word).
"""
from __future__ import annotations

import argparse
import gc
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench import simulate as S  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from hv2bench.epo import wet_copies  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis_v07 import md_table  # noqa: E402
from run_conformal import claim, git_info, load_unit, release, save_atomic  # noqa: E402
from run_v06_a2 import _both  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
V04 = ROOT / "results/v0.4/conformal"
A2U = ROOT / "results/v0.6/a2/units"
EL = ("Cu", "Zn")
JJ = [TARGETS.index(t) for t in EL]
INNER_K = 5
TOL = 1e-9
M_ALL = [n for n, _, _ in S.MOISTURE_LEVELS[1:]]
M_MAIN, M_STRESS = M_ALL[:4], M_ALL[4:]
K_ALL = [n for n, _ in S.KM_LEVELS]
CONDS = [("obs", "-")] + [("moisture", n) for n in M_ALL] + [("km", n) for n in K_ALL]
FAM_NAME = {"obs": "as observed", "moisture": "MARMIT", "km": "Kubelka–Munk"}
METHODS = {"cvplus": "plain CV+", "cvplus_norm": "normalised CV+", "mondrian_cvplus_G_S2": "Mondrian CV+ (G_S2)",
           "mondrian_cvplus_norm_G_S2": "Mondrian normalised CV+ (G_S2) = reference"}
REF = "mondrian_cvplus_norm_G_S2"
SUBSETS = {"all": "overall", "s2_full": "S2 full-mask", "s2_1px": "S2 one-pixel"}
S2_ORDER = ["s2_1px", "s2_full"]
MARK = {"below": "↓", "above": "↑", "at": "·"}
# A3.2 indices: PRISMA band pairs (full 230-band numbering) and the S2 pair (nearest centres to 1610 / 2190 nm)
PRISMA_IDX = {"I_P": (174, 193), "I_P2": (138, 179), "NSMI_143": (143, 179)}
USED_IDX = ("I_P", "I_P2", "I_S2")
V1_RHO, V1_SHARE, V2_RHO = 0.9, 0.95, 0.5                       # A3.2
CAL_COPIES, CAL_SEED = 3, 90_000                                # A3.3
A_CELLS, A_GAP, B_OBS, B_KM = 11, 0.05, 1.25, 2.0               # A3.3 success rule
F_TRIGGER, F_UNFLAGGED, F_GAP, F_MIN, F_BINS = 0.80, 0.85, 0.05, 50, 10   # A3.4


def sfx(fam, lvl):
    return "" if fam == "obs" else f"@{fam}@{lvl}"


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT)).replace("\\", "/")


# ============================================================================ shared helpers
def nmse(y, p, mu):
    return float(((p - y) ** 2).mean() / ((y - mu) ** 2).mean())


def nb_ci(d, ratio=0.25):
    """Two-sided 95% interval of the corrected resampled t-test (Nadeau & Bengio 2003) over J fold differences."""
    d = np.asarray(d, float)
    J = len(d)
    s2 = d.var(ddof=1)
    se = math.sqrt((1 / J + ratio) * s2)
    q = float(stats.t.ppf(0.975, J - 1))
    return dict(mean=float(d.mean()), sd=math.sqrt(s2), lo=float(d.mean() - q * se), hi=float(d.mean() + q * se), J=J)


def pm(v):
    v = np.asarray(v, float)
    return f"{v.mean():.3f} ± {v.std(ddof=1):.3f}"


def ci_txt(s, d=3):
    return f"{s['mean']:+.{d}f} [{s['lo']:+.{d}f}, {s['hi']:+.{d}f}]"


def pool(df, keys):
    """Coverage pooled within a repeat, then mean over repeats; CI = mean of the per-repeat Clopper-Pearson 95%
    bounds (run_conformal.pooled). df needs: repeat, cov (bool), w (mg/kg width), alpha. Returns (per repeat, mean)."""
    g = (df.groupby(keys + ["repeat"], observed=True, sort=False)
         .agg(n=("cov", "size"), k=("cov", "sum"), width=("w", "mean"), n_inf=("inf", "sum")).reset_index())
    k, n = g.k.values.astype(float), g.n.values.astype(float)
    with np.errstate(invalid="ignore"):
        g["ci_lo"] = np.where(k == 0, 0.0, stats.beta.ppf(0.025, k, n - k + 1))
        g["ci_hi"] = np.where(k == n, 1.0, stats.beta.ppf(0.975, k + 1, n - k))
    g["coverage"] = k / n
    m = (g.groupby(keys, observed=True, sort=False)
         .agg(n=("n", "mean"), coverage=("coverage", "mean"), ci_lo=("ci_lo", "mean"), ci_hi=("ci_hi", "mean"),
              width=("width", "mean"), n_inf=("n_inf", "sum"), repeats=("repeat", "nunique")).reset_index())
    if "alpha" in m:
        nom = 1 - m.alpha
        m["nominal"] = nom
        m["verdict"] = np.where(m.ci_hi < nom, "below", np.where(m.ci_lo > nom, "above", "at"))
    return g, m


def cell(q):
    return f"{q.coverage:.3f} [{q.ci_lo:.3f}, {q.ci_hi:.3f}] {MARK[q.verdict]}"


def with_subsets(df):
    return pd.concat([df.assign(subset="all"), df.assign(subset=df.g_s2)], ignore_index=True)


def setup(args):
    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    assert [TARGETS[j] for j in JJ] == list(EL)
    groups = make_groups(b.y, b.patch["prisma"])
    folds = repeated_folds(groups, 5, 3, 0)
    Y = b.y.copy()
    if args.smoke:
        Y = Y[np.random.default_rng(12345).permutation(len(Y))]   # labels permuted: no real result is produced
    g_s2 = np.where(b.s2_single_pixel(), "s2_1px", "s2_full")
    reps = [0] if args.smoke else [0, 1, 2]
    return dict(b=b, groups=groups, folds=folds, Y=Y, g_s2=g_s2, reps=reps, units=Path(args.units_dir) / "units",
                models=Path(args.units_dir) / "models", caldir=Path(args.units_dir) / "calib_units")


def fold_units(units, r, f, base="B"):
    full = load_unit(units / f"{base}__r{r}f{f}__full.npz")
    inner = [load_unit(units / f"{base}__r{r}f{f}__inner{k}.npz") for k in range(INNER_K)]
    te = full["te"]
    assert all(np.array_equal(u["te"], te) for u in inner), (r, f)
    cal = np.concatenate([u["cal"] for u in inner])
    k_of = np.concatenate([np.full(len(u["cal"]), k) for k, u in enumerate(inner)])
    return full, inner, te, cal, k_of


def obs_cal(inner, Y, cal, t):
    """As-observed calibration fold: target-space label, out-of-fold prediction and sigma-hat."""
    z = C.to_target(Y[cal, TARGETS.index(t)], t)
    return z, np.concatenate([u[f"{t}__mu_cal"] for u in inner]), np.concatenate([u[f"{t}__sd_cal"] for u in inner])


def te_k(inner, t, fam, lvl):
    s = sfx(fam, lvl)
    return np.stack([u[f"{t}__mu_te{s}"] for u in inner]), np.stack([u[f"{t}__sd_te{s}"] for u in inner])


def frame(r, f, te, t, meth, a, fam, lvl, lo, hi, z, g, **extra):
    lo_y, hi_y = C.from_target(lo, t), C.from_target(hi, t)
    w = hi_y - lo_y
    return pd.DataFrame(dict(repeat=r, fold=f, sample_index=te, element=t, method=meth, alpha=a, family=fam,
                             level=lvl, lo_z=lo, hi_z=hi, z=z, g_s2=g, cov=(lo <= z) & (z <= hi), w=w,
                             inf=~np.isfinite(w), **extra))


# ============================================================================ stage tables (A3.0 f, A3.8 a)
A38 = {"B": "B: rule applied (comparator)", "aug_only": "augmentation only", "winner_clr": "winner + CLR",
       "winner_sgd1": "winner + SG derivative"}
PARTS = {"MARMIT m5–m6 (held out)": ("moisture", ["m5", "m6"]), "Kubelka–Munk k1–k4 (held out)": ("km", K_ALL),
         "MARMIT m1–m4 (context)": ("moisture", M_MAIN)}


def stage_tables(args, an, ctx):
    Y, folds, units = ctx["Y"], ctx["folds"], ctx["units"]
    acc, mo = [], []
    for r in ctx["reps"]:
        for f in range(5):
            te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
            y, mu = Y[te][:, JJ], Y[tr][:, JJ].mean(0)
            W = load_unit(V04 / "units" / f"winner__r{r}f{f}__full.npz")
            A = load_unit(A2U / f"nozero__r{r}f{f}.npz")
            U = {"B": load_unit(units / f"B__r{r}f{f}__full.npz")}
            U.update({m: load_unit(units / f"{m}__r{r}f{f}.npz") for m in A38 if m != "B"})
            for u in [W, A] + list(U.values()):
                assert np.array_equal(u["te"], te), (r, f)
            P = {"v0.4.1 winner": np.stack([W[f"{t}__raw_te"] for t in EL], 1), "A": A["P@clean@-"][:, JJ]}

            def pred(m, fam, lvl):
                if m == "B":
                    return np.stack([U["B"][f"{t}__raw_te{sfx(fam, lvl)}"] for t in EL], 1)
                return U[m]["P@clean@-" if fam == "obs" else f"P@{fam}@{lvl}"][:, JJ]
            for m in A38:
                P0 = pred(m, "obs", "-")
                assert np.all(np.isfinite(P0)), (m, r, f)
                e0 = [nmse(y[:, j], P0[:, j], mu[j]) for j in range(2)]
                acc.append(dict(repeat=r, fold=f, model=m, Cu=e0[0], Zn=e0[1]))
                for fam, lvl in CONDS[1:]:
                    Pl = pred(m, fam, lvl)
                    el = [nmse(y[:, j], Pl[:, j], mu[j]) for j in range(2)]
                    mo.append(dict(repeat=r, fold=f, model=m, family=fam, level=lvl, change=np.mean(el) - np.mean(e0)))
            for m in ("v0.4.1 winner", "A"):
                acc.append(dict(repeat=r, fold=f, model=m, Cu=nmse(y[:, 0], P[m][:, 0], mu[0]),
                                Zn=nmse(y[:, 1], P[m][:, 1], mu[1])))
    Acc, Mo = pd.DataFrame(acc), pd.DataFrame(mo)
    Acc.to_csv(an / "accuracy_folds.csv", index=False)
    Mo.to_csv(an / "moisture_folds.csv", index=False)
    piv = {t: Acc.pivot(index=["repeat", "fold"], columns="model", values=t) for t in EL}
    check = None
    if not args.smoke:
        pub = pd.read_csv(V04 / "accuracy.csv")
        pub = pub[(pub.base == "winner") & (pub.subset == "all")].set_index(["repeat", "fold", "target"]).nmse
        check = max(abs(piv[t]["v0.4.1 winner"][(r, f)] - pub[(r, f, t)]) for t in EL for r in ctx["reps"] for f in range(5))
    bands = {"v0.4.1 winner": 186, "A": 183, "B": 180}
    names = {"v0.4.1 winner": "v0.4.1 winner", "A": "A: zero bands removed (A2.3)", "B": "**B: rule applied (main model)**"}
    Ta = pd.DataFrame([{"Model": names[m], "PRISMA bands in the Cu and Zn input": bands[m],
                        "Cu nMSE": pm(piv["Cu"][m]), "Zn nMSE": pm(piv["Zn"][m])} for m in names])
    dif = {(c, t): nb_ci(piv[t]["B"] - piv[t][c]) for c in ("v0.4.1 winner", "A") for t in EL}
    Td = pd.DataFrame([{"Difference (per fold)": f"B − {c}", "Cu: mean [95% NB interval]": ci_txt(dif[(c, "Cu")], 4),
                        "Zn: mean [95% NB interval]": ci_txt(dif[(c, "Zn")], 4)} for c in ("v0.4.1 winner", "A")])

    # ---- A3.8 (a)
    key = ["repeat", "fold"]
    part_fold = {}   # (part, level or "mean") -> DataFrame index (repeat, fold), columns models
    for pname, (fam, lv) in PARTS.items():
        d = Mo[(Mo.family == fam) & Mo.level.isin(lv)]
        for L in lv:
            part_fold[(pname, L)] = d[d.level == L].pivot(index=key, columns="model", values="change")
        part_fold[(pname, "mean")] = d.groupby(key + ["model"]).change.mean().unstack("model")
    rows, rep_rows = [], []
    for (pname, L), D in part_fold.items():
        for m in A38:
            row = {"Moisture model": pname, "Level": L, "Model": A38[m], "Change in (Cu+Zn)/2 nMSE": pm(D[m])}
            if m == "B":
                row["Difference from the comparator [95% NB interval]"] = "comparator"
            else:
                s = nb_ci(D[m] - D["B"])
                row["Difference from the comparator [95% NB interval]"] = ci_txt(s)
                row["_d"], row["_lo"], row["_hi"] = s["mean"], s["lo"], s["hi"]
            if m == "aug_only" and pname.endswith("(context)"):
                row["Model"] += " (inside its training range)"
            row["_mean"], row["_sd"], row["_m"] = float(D[m].mean()), float(D[m].std(ddof=1)), m
            rows.append(row)
        if L == "mean":
            byrep = D.groupby(level="repeat").mean()
            for r in byrep.index:
                order = " < ".join(byrep.loc[r, list(A38)].sort_values().index)
                rep_rows.append({"Moisture model": pname, "Repeat": str(r), **{A38[m]: float(byrep.loc[r, m]) for m in A38},
                                 "Order (smallest change first)": order})
            order = " < ".join(D[list(A38)].mean().sort_values().index)
            rep_rows.append({"Moisture model": pname, "Repeat": "all 15 folds", **{A38[m]: float(D[m].mean()) for m in A38},
                             "Order (smallest change first)": order})
    Tb = pd.DataFrame(rows)
    Tb.to_csv(an / "moisture_table.csv", index=False)
    Tr = pd.DataFrame(rep_rows)
    Tr.to_csv(an / "moisture_by_repeat.csv", index=False)
    To = pd.DataFrame([{"Model": A38[m], "Cu nMSE, as observed": pm(piv["Cu"][m]), "Zn nMSE, as observed": pm(piv["Zn"][m])}
                       for m in A38])
    rep0 = []
    for pname in PARTS:
        d = Tr[Tr["Moisture model"] == pname].set_index("Repeat")
        if len(ctx["reps"]) < 3:
            continue
        same_order = d["Order (smallest change first)"].nunique() == 1
        inside = {A38[m]: bool(min(d.loc["1", A38[m]], d.loc["2", A38[m]]) <= d.loc["0", A38[m]]
                               <= max(d.loc["1", A38[m]], d.loc["2", A38[m]])) for m in A38}
        gap = {A38[m]: float(d.loc["0", A38[m]] - d.loc["all 15 folds", A38[m]]) for m in A38}
        rep0.append({"Moisture model": pname, "Same model order in every repeat": same_order,
                     "Repeat 0 inside the range of repeats 1–2 (models)": ", ".join(k for k, v in inside.items() if v) or "none",
                     "Repeat 0 − 15-fold mean": "; ".join(f"{k} {v:+.3f}" for k, v in gap.items())})
    T0 = pd.DataFrame(rep0)
    show = [c for c in Tb.columns if not c.startswith("_")]
    git = git_info(ROOT)
    L = ["# A3 tables from the saved units (no fit): accuracy (A3.0 f) and the A2 moisture table under B (A3.8 a)", "",
         f"hv2bench {__version__}, git {git['git_hash']}. Tag prereg-v1-a3. Grouped 5×3, 15 folds. nMSE = MSE / MSE of the "
         "training-fold mean (item 1). ± = sample SD over the folds. NB interval = two-sided 95% interval of the "
         "corrected resampled t-test (Nadeau & Bengio 2003, doi:10.1023/A:1024068626366; n_test/n_train = 0.25; 14 "
         "degrees of freedom). **Descriptive only: no test decision, no multiplicity correction.**"
         + (" **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""), "",
         "## (a) Accuracy (A3.0 f)", "",
         f"Sources: v0.4.1 winner {rel(V04 / 'units')} (full units"
         + (f"; fold nMSE equals the published accuracy.csv, max |difference| {check:.1e}" if check is not None else "")
         + f"); A {rel(A2U)} (nozero units); B {rel(units)} (B full units). B has no six-element score (Cu and Zn "
         "only, A3.0 g).", "", md_table(Ta), "", md_table(Td), "",
         "## (b) A2 moisture table under the A3.0 band set (A3.8 a; descriptive, does not reopen the A2 verdict)", "",
         "Change = (Cu + Zn)/2 nMSE under the moisture level − the same model's as-observed value, per fold. "
         "Difference from the comparator = change(model) − change(B) per fold. The two held-out moisture models "
         "are never averaged.", "", md_table(Tb[show]), "",
         "As-observed accuracy of the four models:", "", md_table(To), "",
         "### Was repeat 0 representative? (mean over each part's levels; not a registered rule)", "",
         md_table(Tr, ".3f"), "", md_table(T0) if len(T0) else "(needs three repeats)", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    heldout = Tb[(Tb.Level == "mean") & Tb["Moisture model"].str.contains("held out")]
    summ = "; ".join(f"{r['Moisture model'].split(' (')[0]} {r['_m']} {r['_mean']:+.3f}" for _, r in heldout.iterrows())
    b = {t: (float(piv[t]["B"].mean()), float(piv[t]["B"].std(ddof=1))) for t in EL}
    return {"accuracy": {m: {t: [float(piv[t][m].mean()), float(piv[t][m].std(ddof=1))] for t in EL} for m in names},
            "differences": {f"B - {c} / {t}": v for (c, t), v in dif.items()}, "check_v041_vs_published": check,
            "moisture": Tb.drop(columns=show[3:]).to_dict("records"), "repeat0": rep0,
            "summary": f"B nMSE Cu {b['Cu'][0]:.3f} ± {b['Cu'][1]:.3f}, Zn {b['Zn'][0]:.3f} ± {b['Zn'][1]:.3f}; "
                       f"B − v0.4.1: Cu {ci_txt(dif[('v0.4.1 winner', 'Cu')])}, Zn {ci_txt(dif[('v0.4.1 winner', 'Zn')])}; "
                       f"moisture change (mean over levels): {summ}"}


# ============================================================================ stage coverage (A3.1)
def four_methods(mu_k, sd_k, k_of, R, sd_cal, cg, tg, a):
    """The four CV+ methods of T9 (run_conformal.fold_intervals); beta as in item 11."""
    beta = 0.1 * float(np.median(sd_cal))
    Rn, sc = R / (sd_cal + beta), sd_k + beta
    return {"cvplus": C.cvplus_interval(mu_k, k_of, R, a), "cvplus_norm": C.cvplus_interval(mu_k, k_of, Rn, a, sc),
            "mondrian_cvplus_G_S2": C.mondrian_cvplus(mu_k, k_of, R, a, cg, tg),
            "mondrian_cvplus_norm_G_S2": C.mondrian_cvplus(mu_k, k_of, Rn, a, cg, tg, sc)}


def coverage_frames(units, base, Y, g_s2, folds, reps, conds):
    out = []
    for r in reps:
        for f in range(5):
            full, inner, te, cal, k_of = fold_units(units, r, f, base)
            assert np.array_equal(te, np.where(folds[r] == f)[0])
            assert np.array_equal(np.sort(cal), np.where(folds[r] != f)[0])
            mp = C.merge_groups(g_s2[cal], S2_ORDER)
            cg, tg = np.array([mp[x] for x in g_s2[cal]]), np.array([mp[x] for x in g_s2[te]])
            for t in EL:
                z_cal, mu_cal, sd_cal = obs_cal(inner, Y, cal, t)
                R = np.abs(z_cal - mu_cal)
                z = C.to_target(Y[te, TARGETS.index(t)], t)
                for fam, lvl in conds:
                    mu_k, sd_k = te_k(inner, t, fam, lvl)
                    for a in C.ALPHAS:
                        for meth, (lo, hi) in four_methods(mu_k, sd_k, k_of, R, sd_cal, cg, tg, a).items():
                            out.append(frame(r, f, te, t, meth, a, fam, lvl, lo, hi, z, g_s2[te]))
    return pd.concat(out, ignore_index=True)


def stage_coverage(args, an, ctx):
    Y, folds, g_s2 = ctx["Y"], ctx["folds"], ctx["g_s2"]
    check = None
    if not args.smoke:   # the same code on the v0.4.1 winner's units must give the published pooled coverage
        iv = with_subsets(coverage_frames(V04 / "units", "winner", Y, g_s2, folds, ctx["reps"], CONDS[:1]))
        g, _ = pool(iv, ["element", "method", "alpha", "subset"])
        pub = pd.read_csv(V04 / "pooled_coverage.csv")
        pub = pub[pub.repeat.astype(str) != "mean"].assign(repeat=lambda d: d.repeat.astype(int))
        mm = g.merge(pub[pub.base == "winner"], on=["repeat", "element", "method", "alpha", "subset"], suffixes=("", "_pub"))
        assert len(mm) == len(g), "published pooled_coverage.csv does not cover every row"
        check = {"coverage": float(np.abs(mm.coverage - mm.coverage_pub).max()),
                 "ci_lo": float(np.abs(mm.ci_lo - mm.cov_ci_lo).max()), "ci_hi": float(np.abs(mm.ci_hi - mm.cov_ci_hi).max()),
                 "width_mgkg_mean": float(np.abs(mm.width - mm.width_mgkg_mean).max())}
        if max(check.values()) > 1e-9:
            raise SystemExit(f"this code does not reproduce the published v0.4.1 pooled coverage: {check}")
    iv = coverage_frames(ctx["units"], "B", Y, g_s2, folds, ctx["reps"], CONDS)
    iv.to_parquet(an / "intervals.parquet", index=False)
    keys = ["element", "method", "alpha", "family", "level", "subset"]
    g, m = pool(with_subsets(iv), keys)
    obs = m[m.family == "obs"][["element", "method", "alpha", "subset", "width"]].rename(columns={"width": "width_obs"})
    m = m.merge(obs, on=["element", "method", "alpha", "subset"])
    m["width_ratio"] = m.width / m.width_obs
    g.to_csv(an / "coverage_per_repeat.csv", index=False)
    m.to_csv(an / "coverage_mean.csv", index=False)

    def q(t, meth, a, fam, lvl, s):
        return m[(m.element == t) & (m.method == meth) & np.isclose(m.alpha, a) & (m.family == fam) & (m.level == lvl)
                 & (m.subset == s)].iloc[0]
    L = ["# A3.1 Coverage under simulated moisture: main model B (saved units, no fit)", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a3. Grouped 5×3; "
         f"{int(m.n[m.subset == 'all'].iloc[0])} plots per repeat and level. Intervals are calibrated on the "
         "**as-observed** training plots only; the test plot's PRISMA and S2 inputs are replaced by the wet copy, the "
         "label is unchanged. Coverage is pooled within a repeat and averaged over the repeats; CI = mean of the "
         "per-repeat Clopper–Pearson 95% bounds (doi:10.1093/biomet/26.4.404; hv2bench/scripts/run_conformal.py:239-256). "
         "Mark: ↓ CI below nominal, ↑ CI above nominal, · CI contains nominal. Width = mean interval width in mg/kg; "
         "(×) = ratio to the as-observed width of the same method. **Moisture models are never pooled.** MARMIT m1–m4 "
         "= main range, m5–m7 = stress test."
         + (" **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""), "",
         ("Check: the same code on the v0.4.1 winner's units reproduces the published pooled_coverage.csv, max "
          "|difference| " + ", ".join(f"{k} {v:.1e}" for k, v in check.items()) + ".") if check else "", "",
         f"Infinite interval bounds: {int(iv.inf.sum())} of {len(iv)} intervals.", "",
         "Limitation: the copies of one plot at different levels are not independent, so levels are never pooled "
         "inside one CI; plots within a repeat share folds, so the CIs are approximate (as in T9). The pilot already "
         "showed that point error rises under moisture, so a drop in coverage is expected: this table measures its "
         "size.", ""]
    for fam in ("moisture", "km"):
        levels = [("obs", "-")] + [c for c in CONDS if c[0] == fam]
        for t in EL:
            for a in (0.1, 0.2):
                rows = []
                for cf, lv in levels:
                    row = {"Level": "as observed" if cf == "obs" else lv}
                    for meth, name in METHODS.items():
                        x = q(t, meth, a, cf, lv, "all")
                        row[name] = f"{cell(x)}; {x.width:.2f} ({x.width_ratio:.2f}×)"
                    rows.append(row)
                L += [f"## {FAM_NAME[fam]}, {t}, {round(100 * (1 - a))}%: overall (coverage [95% CI]; mean width mg/kg)", "",
                      md_table(pd.DataFrame(rows)), ""]
        rows = []
        for t in EL:
            for a in (0.1, 0.2):
                for cf, lv in levels:
                    row = {"Element": t, "Nominal": f"{round(100 * (1 - a))}%", "Level": "as observed" if cf == "obs" else lv}
                    for s, sn in SUBSETS.items():
                        x = q(t, REF, a, cf, lv, s)
                        row[f"{sn}: coverage [95% CI]"] = cell(x)
                        row[f"{sn}: width mg/kg (×)"] = f"{x.width:.2f} ({x.width_ratio:.2f}×)"
                    rows.append(row)
        L += [f"## {FAM_NAME[fam]}: reference method (Mondrian normalised CV+, G_S2), overall and per S2 group", "",
              md_table(pd.DataFrame(rows)), ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    ref90 = m[(m.method == REF) & np.isclose(m.alpha, 0.1) & (m.subset == "all")].set_index(["element", "family", "level"])
    s = "; ".join(f"{t} obs {ref90.loc[(t, 'obs', '-')].coverage:.3f}, m4 {ref90.loc[(t, 'moisture', 'm4')].coverage:.3f}, "
                  f"m7 {ref90.loc[(t, 'moisture', 'm7')].coverage:.3f}, k4 {ref90.loc[(t, 'km', 'k4')].coverage:.3f}" for t in EL)
    cells = m[(m.family != "obs")]
    return {"check_v041_vs_published": check, "n_inf": int(iv.inf.sum()),
            "cells_below": int((cells.verdict == "below").sum()), "cells": int(len(cells)),
            "summary": f"A3.1 reference method, 90% coverage overall: {s}; {int((cells.verdict == 'below').sum())} of "
                       f"{len(cells)} wet cells (4 methods, 2 levels, 3 subsets) below nominal"}


# ============================================================================ stage index (A3.2, simulated part)
def s2_pair(wl_s):
    return int(np.argmin(np.abs(wl_s - 1610))), int(np.argmin(np.abs(wl_s - 2190)))


def idx_from(H, M, pair):
    with np.errstate(invalid="ignore", divide="ignore"):
        out = {n: (H[:, a] - H[:, c]) / (H[:, a] + H[:, c]) for n, (a, c) in PRISMA_IDX.items()}
        out["I_S2"] = (M[:, pair[0]] - M[:, pair[1]]) / (M[:, pair[0]] + M[:, pair[1]])
    return out


def cond_bundle(b, fam, lvl):
    if fam == "obs":
        return b
    if fam == "moisture":
        L, e = {n: (L, e) for n, L, e in S.MOISTURE_LEVELS}[lvl]
        return _both(b, lambda X, wl: S.marmit(X, wl, L, e))
    w = dict(S.KM_LEVELS, k0=0.0)[lvl]
    return _both(b, lambda X, wl: S.km_wet(X, wl, w))


def cond_index(b):
    """Index values of all plots under every condition (inputs only): {(family, level): {index: (n,)}}."""
    pair = s2_pair(b.wl["s2"])
    out = {}
    for fam, lvl in CONDS + [("moisture", "m0"), ("km", "k0")]:
        nb = cond_bundle(b, fam, lvl)
        out[(fam, lvl)] = idx_from(nb.patch["prisma"], nb.masked["s2"], pair)
    return out


def row_spearman(V):
    """Spearman rho of each row of V (n, L) with 0..L-1; a constant or non-finite row gives 0."""
    L = V.shape[1]
    bad = ~np.isfinite(V).all(1)
    r = stats.rankdata(np.where(np.isfinite(V), V, 0.0), axis=1)
    x = np.arange(L) - (L - 1) / 2
    rc = r - r.mean(1, keepdims=True)
    den = np.sqrt((rc ** 2).sum(1) * (x ** 2).sum())
    rho = np.where(den > 0, (rc * x).sum(1) / np.where(den > 0, den, 1.0), 0.0)
    rho[bad] = 0.0
    return rho


VAL = {"moisture": (["m0"] + M_MAIN, [L * e for _, L, e in S.MOISTURE_LEVELS[:5]]),
       "km": (["k0"] + K_ALL, [0.0] + [w for _, w in S.KM_LEVELS])}


def index_validation(CI, one_px):
    """Orientation o, V1 and V2 for every index (A3.2). Returns (o, V1 frame, V2 frame, status dict)."""
    names = list(PRISMA_IDX) + ["I_S2"]
    grp = {"all plots": np.ones(len(one_px), bool), "S2 full-mask": ~one_px, "S2 one-pixel": one_px}
    o, v1, v2, status = {}, [], [], {}
    for n in names:
        M = {fam: np.stack([CI[(fam, lv)][n] for lv in lvls], 1) for fam, (lvls, _) in VAL.items()}
        amt = np.tile(np.asarray(VAL["moisture"][1]), (len(one_px), 1))
        fin = np.isfinite(M["moisture"])
        o[n] = float(np.sign(stats.spearmanr(M["moisture"][fin], amt[fin]).statistic))
        ok1, ok2 = True, True
        for fam, (lvls, amounts) in VAL.items():
            rho = row_spearman(M[fam])
            for gname, gm in grp.items():
                med, share = float(np.median(np.abs(rho[gm]))), float((np.sign(rho[gm]) == o[n]).mean())
                v1.append({"index": n, "moisture model": FAM_NAME[fam], "plots": gname, "n": int(gm.sum()),
                           "median |rho|": med, "share with sign o": share,
                           "non-finite index values": int((~np.isfinite(M[fam][gm])).sum()),
                           "holds": bool(med >= V1_RHO and share >= V1_SHARE)})
                if gname == "all plots":
                    ok1 &= bool(med >= V1_RHO and share >= V1_SHARE)
                A = np.tile(np.asarray(amounts), (int(gm.sum()), 1))
                X = M[fam][gm]
                f2 = np.isfinite(X)
                rr = float(stats.spearmanr(X[f2], A[f2]).statistic)
                v2.append({"index": n, "moisture model": FAM_NAME[fam], "plots": gname, "points": int(f2.sum()),
                           "Spearman rho": rr, "sign = o": bool(np.sign(rr) == o[n]),
                           "holds": bool(abs(rr) >= V2_RHO and np.sign(rr) == o[n])})
                if gname != "all plots":
                    ok2 &= bool(abs(rr) >= V2_RHO and np.sign(rr) == o[n])
        status[n] = {"o": o[n], "V1": ok1, "V2": ok2}
    return o, pd.DataFrame(v1), pd.DataFrame(v2), status


def stage_index(args, an, ctx):
    b = ctx["b"]
    one_px = b.s2_single_pixel()
    CI = cond_index(b)
    o, V1, V2, status = index_validation(CI, one_px)
    V1.to_csv(an / "v1_within_plot.csv", index=False)
    V2.to_csv(an / "v2_across_plots.csv", index=False)
    med = []
    for fam, lvl in [("obs", "-"), ("moisture", "m0")] + [c for c in CONDS if c[0] == "moisture"] + [("km", "k0")] + \
            [c for c in CONDS if c[0] == "km"]:
        for n in list(PRISMA_IDX) + ["I_S2"]:
            v = CI[(fam, lvl)][n]
            med.append({"condition": f"{FAM_NAME[fam]} {lvl}".replace(" -", ""), "index": n,
                        "median, S2 full-mask": float(np.nanmedian(v[~one_px])),
                        "median, S2 one-pixel": float(np.nanmedian(v[one_px])),
                        "5th–95th pct, all plots": "{:.3f} to {:.3f}".format(*np.nanpercentile(v, [5, 95])),
                        "non-finite": int((~np.isfinite(v)).sum())})
    Med = pd.DataFrame(med)
    Med.to_csv(an / "index_by_level.csv", index=False)
    clip = {n: float(np.nanmax(np.abs(CI[("obs", "-")][n] - CI[("moisture", "m0")][n]))) for n in status}
    role = {"I_P": "primary (NINSOL; bands 174, 193)", "I_P2": "sensitivity (shifted NSMI; bands 138, 179)",
            "I_S2": "S2 version, sensitivity (B11, B12)", "NSMI_143": "not used; reported once (NSMI; bands 143, 179)"}
    St = pd.DataFrame([{"Index": n, "Role": role[n], "Orientation o": f"{s['o']:+.0f}",
                        "V1 within plot (sanity)": "holds" if s["V1"] else "FAILS",
                        "V2 across plots (decisive)": "holds" if s["V2"] else "**FAILS**",
                        "Status so far": ("V2 holds; V3 (Lobell & Asner) not yet run" if s["V2"] else
                                          "**not validated** (V2 fails; V3 cannot change this)")}
                       for n, s in status.items()])
    wl = b.wl["prisma"]
    pair = s2_pair(b.wl["s2"])
    L = ["# A3.2 Moisture index from the spectra: simulated part (V1, V2); inputs only, no label, no fit", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a3. The 1,876 training plots "
         f"({int((~one_px).sum())} S2 full-mask, {int(one_px.sum())} one-pixel); PRISMA patch mean and S2 soil-masked "
         "mean (the spectra the model uses). Bands: " +
         ", ".join(f"{n} = PRISMA {a} ({wl[a]:.1f} nm) and {c} ({wl[c]:.1f} nm)" for n, (a, c) in PRISMA_IDX.items()) +
         f"; I_S2 = S2 bands at {b.wl['s2'][pair[0]]:.0f} and {b.wl['s2'][pair[1]]:.0f} nm. Index = (R_short − "
         "R_long)/(R_short + R_long). Water amount: MARMIT φ = L·ε over m0–m4; Kubelka–Munk w over k0–k4. m0 / k0 = "
         "the as-observed spectrum clipped at 0 (largest change of an index by the clip: "
         + ", ".join(f"{n} {v:.1e}" for n, v in clip.items()) + "). Orientation o = sign of the Spearman ρ between "
         "index and φ over all plots × m0–m4.", "",
         "**V3 (measured moisture, Lobell & Asner) is decisive too and has not been run.** Thresholds: V1 median |ρ| "
         f"≥ {V1_RHO} and sign o in ≥ {V1_SHARE:.0%} of plots (sanity check only); V2 |ρ| ≥ {V2_RHO} with sign o in "
         "both S2 groups and for both moisture models (decisive).", "", md_table(St), "",
         "## V2 across plots (decisive): Spearman ρ between index and water amount, plots × 5 levels pooled", "",
         "The 'all plots' rows are shown for information; the rule uses the two S2 groups.", "", md_table(V2), "",
         "## V1 within plot (sanity check): per-plot Spearman ρ between index and level", "",
         "The rule uses the 'all plots' rows.", "", md_table(V1), "",
         "## Index values by level (medians; m5–m7 lie outside the validation range)", "", md_table(Med), "",
         "Limits (A3.2): the index wavelengths and the index–moisture relation depend on the soil; band 174 lies next "
         "to the removed 1900 nm window and its level differs between the S2 groups, so the index is used within S2 "
         "group; the simulation adds water on top of an unknown field moisture; V2 on simulated copies cannot show "
         "that the index tracks real moisture (that is V3).", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"status": status,
            "summary": "A3.2 simulated: " + "; ".join(
                f"{n} o {s['o']:+.0f}, V1 {'holds' if s['V1'] else 'fails'}, V2 {'holds' if s['V2'] else 'FAILS'}"
                for n, s in status.items()) + "; V3 not run"}


# ============================================================================ stage calpred (A3.3 calibration copies)
def cal_copies(b, tr, r, f):
    """The C = 3 MARMIT wet copies of the outer training fold (A3.3): rows of copy c = c * len(tr) + position in tr."""
    return wet_copies(b.patch["prisma"][tr], b.masked["s2"][tr], b.wl["prisma"], b.wl["s2"], CAL_COPIES,
                      np.random.default_rng(CAL_SEED + 100 * r + f))


def cpath(caldir, r, f, k):
    return caldir / f"B__r{r}f{f}__inner{k}__calcopies.npz"


def stage_calpred(args, ctx):
    import joblib
    from joblib import parallel_config
    b, folds, caldir = ctx["b"], ctx["folds"], ctx["caldir"]
    caldir.mkdir(parents=True, exist_ok=True)
    git = git_info(ROOT)
    t0 = time.time()
    for r in ctx["reps"]:
        for f in range(5):
            tr = np.where(folds[r] != f)[0]
            w = None
            for k in range(INNER_K):
                p = cpath(caldir, r, f, k)
                if p.exists() or (args.claim and not claim(p)):
                    continue
                try:
                    if p.exists():
                        continue
                    t1 = time.time()
                    U = load_unit(ctx["units"] / f"B__r{r}f{f}__inner{k}.npz")
                    cal = U["cal"]
                    if w is None:
                        w = cal_copies(b, tr, r, f)
                    pos = np.searchsorted(tr, cal)
                    assert np.array_equal(tr[pos], cal)
                    model = joblib.load(ctx["models"] / f"B__r{r}f{f}__inner{k}.joblib")
                    arr = dict(cal=cal, L=np.stack([w["L"][c * len(tr) + pos] for c in range(CAL_COPIES)]),
                               eps=np.stack([w["eps"][c * len(tr) + pos] for c in range(CAL_COPIES)]))
                    with parallel_config(backend=args.backend):
                        P0 = model.predict(b, cal)[:, JJ]   # the saved model must reproduce its stored predictions
                        d0 = float(np.abs(P0 - np.stack([U[f"{t}__raw_cal"] for t in EL], 1)).max())
                        if not d0 <= TOL:
                            raise SystemExit(f"STOP: B r{r}f{f} inner{k}: the saved model differs from its stored "
                                             f"calibration predictions by {d0:.3e} mg/kg")
                        for c in range(CAL_COPIES):
                            nb = b.copy_with()
                            nb.patch["prisma"][cal] = w["Hw"][c * len(tr) + pos]
                            nb.masked["s2"][cal] = w["Mw"][c * len(tr) + pos]
                            o = C.base_outputs(model, nb, cal)
                            for t in EL:
                                for key in ("raw", "mu", "sd"):
                                    arr[f"{t}__{key}_c{c}"] = o[t][key]
                    del model
                    gc.collect()
                    save_atomic(p, version=__version__, git=json.dumps(git), reload_max_abs_diff=d0, **arr)
                    print(f"B__r{r}f{f}__inner{k} calibration copies: {len(cal)} plots × {CAL_COPIES} copies, "
                          f"{time.time() - t1:.0f}s (elapsed {(time.time() - t0) / 3600:.2f} h)", flush=True)
                finally:
                    if args.claim:
                        release(p)
    n = len(list(caldir.glob("*.npz")))
    (Path(args.out) / "run_summary.txt").write_text(f"calpred: {n} of {15 * INNER_K} calibration-copy units on disk",
                                                    encoding="utf-8")
    print(f"collected {n} units", flush=True)


# ============================================================================ stage calib (A3.3, A3.4)
def tercile_groups(v_cal, g_cal):
    """Tercile edges of v per S2 group and the item-4 merge map inside each group (A3.3 M1)."""
    edges, mp = {}, {}
    for g in np.unique(g_cal):
        m = g_cal == g
        edges[g] = np.quantile(v_cal[m], [1 / 3, 2 / 3])
        lab = np.char.add(f"{g}|", bins_of(v_cal[m], edges[g]).astype(str))
        mp.update(C.merge_groups(lab, [f"{g}|{i}" for i in range(3)]))
    return edges, mp


def bins_of(v, e):
    return (v > e[0]).astype(int) + (v > e[1]).astype(int)


def labels(v, g, edges, mp):
    b = np.zeros(len(v), int)
    for gg, e in edges.items():
        m = g == gg
        b[m] = bins_of(v[m], e)
    return b, np.array([mp[f"{x}|{i}"] for x, i in zip(g, b)])


def tau_rule(v, covered, n_bins=F_BINS, level=F_TRIGGER):
    """A3.4: tau = the smallest v in the first bin of the trailing run of equal-count bins (sorted by v) whose
    coverage is below `level`; +inf if the wettest bin is not below it. Returns (tau, coverage per bin)."""
    order = np.argsort(v, kind="stable")
    parts = np.array_split(order, n_bins)
    cov = np.array([covered[p].mean() for p in parts])
    j = n_bins
    while j > 0 and cov[j - 1] < level:
        j -= 1
    return (np.inf if j == n_bins else float(v[parts[j][0]])), cov


def calib_fold(ctx, r, f, o, CI, conds=None, hook=None):
    """conds: the evaluation conditions (default CONDS). hook: called once per element with the calibration objects
    of this fold (A3.5 c: intervals for spectra that are not rows of the bundle). Neither changes a result."""
    b, Y, g_s2, folds = ctx["b"], ctx["Y"], ctx["g_s2"], ctx["folds"]
    full, inner, te, cal, k_of = fold_units(ctx["units"], r, f)
    tr = np.where(folds[r] != f)[0]
    assert np.array_equal(np.sort(cal), tr) and np.array_equal(te, np.where(folds[r] == f)[0])
    w = cal_copies(b, tr, r, f)
    pos = np.searchsorted(tr, cal)
    CU = [load_unit(cpath(ctx["caldir"], r, f, k)) for k in range(INNER_K)]
    assert np.array_equal(np.concatenate([u["cal"] for u in CU]), cal)
    rows_c = [c * len(tr) + pos for c in range(CAL_COPIES)]
    assert all(np.array_equal(np.concatenate([u["L"][c] for u in CU]), w["L"][rows_c[c]]) for c in range(CAL_COPIES))
    iw = idx_from(w["Hw"], w["Mw"], s2_pair(b.wl["s2"]))
    n4 = 1 + CAL_COPIES
    g4, k4 = np.tile(g_s2[cal], n4), np.tile(k_of, n4)
    v4 = {n: o[n] * np.concatenate([CI[("obs", "-")][n][cal]] + [iw[n][rc] for rc in rows_c]) for n in USED_IDX}
    assert all(np.isfinite(v).all() for v in v4.values())
    mp_ref = C.merge_groups(g_s2[cal], S2_ORDER)
    cg0, tg0 = np.array([mp_ref[x] for x in g_s2[cal]]), np.array([mp_ref[x] for x in g_s2[te]])
    mp4 = C.merge_groups(g4, S2_ORDER)
    cg4s, tg4s = np.array([mp4[x] for x in g4]), np.array([mp4[x] for x in g_s2[te]])
    grp = {n: tercile_groups(v4[n], g4) for n in USED_IDX}
    cg = {n: labels(v4[n], g4, *grp[n])[1] for n in USED_IDX}
    frames, taus, info = [], [], []
    for t in EL:
        z0, mu0, sd0 = obs_cal(inner, Y, cal, t)
        mu4 = np.concatenate([mu0] + [np.concatenate([u[f"{t}__mu_c{c}"] for u in CU]) for c in range(CAL_COPIES)])
        sd4 = np.concatenate([sd0] + [np.concatenate([u[f"{t}__sd_c{c}"] for u in CU]) for c in range(CAL_COPIES)])
        z4 = np.tile(z0, n4)
        R0, R4 = np.abs(z0 - mu0), np.abs(z4 - mu4)
        beta_ref, beta_m = 0.1 * float(np.median(sd0)), 0.1 * float(np.median(sd4))
        Rn0, Rn4 = R0 / (sd0 + beta_ref), R4 / (sd4 + beta_m)
        # M2: gamma per S2 group (I_P)
        gam, xm = {}, {}
        for g in np.unique(g4):
            m = g4 == g
            x, yv = v4["I_P"][m], np.log(np.where(Rn4[m] > 0, Rn4[m], np.nan))
            ok = np.isfinite(yv)
            xm[g] = float(x.mean())
            gam[g] = float(np.polyfit(x[ok] - xm[g], yv[ok], 1)[0])
        ex4 = np.exp(np.array([gam[g] for g in g4]) * (v4["I_P"] - np.array([xm[g] for g in g4])))
        Rn2 = Rn4 / ex4
        # A3.4: tau per S2 group and index (reference scores and quantile)
        s4 = R4 / (sd4 + beta_ref)
        qref = {g: C._kth_smallest(Rn0[cg0 == g], C.k_upper(int((cg0 == g).sum()), 0.1)) for g in np.unique(cg0)}
        covered = s4 <= np.array([qref[mp_ref[g]] for g in g4])
        tau = {}
        for n in USED_IDX:
            for g in np.unique(g4):
                m = g4 == g
                tau[(n, g)], bc = tau_rule(v4[n][m], covered[m])
                taus.append(dict(repeat=r, fold=f, element=t, index=n, g_s2=g, tau=tau[(n, g)], n_cal=int(m.sum()),
                                 cal_coverage=float(covered[m].mean()), share_cal_flagged=float((v4[n][m] >= tau[(n, g)]).mean()),
                                 **{f"bin{i}": float(c) for i, c in enumerate(bc)}))
        info.append(dict(repeat=r, fold=f, element=t, beta_ref=beta_ref, beta_m=beta_m,
                         **{f"gamma_{g}": v for g, v in gam.items()},
                         **{f"merge_{n}": json.dumps(grp[n][1]) for n in USED_IDX}))
        if hook is not None:
            hook(dict(r=r, f=f, t=t, k_of=k_of, k4=k4, R0=R0, Rn0=Rn0, Rn4=Rn4, beta_ref=beta_ref, beta_m=beta_m,
                      cg0=cg0, mp_ref=mp_ref, cg=cg, grp=grp))
        z = C.to_target(Y[te, TARGETS.index(t)], t)
        for fam, lvl in (conds or CONDS):
            mu_k, sd_k = te_k(inner, t, fam, lvl)
            vt = {n: o[n] * CI[(fam, lvl)][n][te] for n in USED_IDX}
            assert all(np.isfinite(v).all() for v in vt.values())
            bl = {n: labels(vt[n], g_s2[te], *grp[n]) for n in USED_IDX}
            extra = {f"bin_{n}": bl[n][0] for n in USED_IDX}
            extra.update({f"flag_{n}": vt[n] >= np.array([tau[(n, g)] for g in g_s2[te]]) for n in USED_IDX})
            ext = np.exp(np.array([gam[g] for g in g_s2[te]]) * (vt["I_P"] - np.array([xm[g] for g in g_s2[te]])))
            for a in C.ALPHAS:
                iv = {"ref": C.mondrian_cvplus(mu_k, k_of, Rn0, a, cg0, tg0, sd_k + beta_ref),
                      "M2_I_P": C.mondrian_cvplus(mu_k, k4, Rn2, a, cg4s, tg4s, (sd_k + beta_m) * ext[None, :])}
                for n in USED_IDX:
                    iv[f"M1_{n}"] = C.mondrian_cvplus(mu_k, k4, Rn4, a, cg[n], bl[n][1], sd_k + beta_m)
                for meth, (lo, hi) in iv.items():
                    frames.append(frame(r, f, te, t, meth, a, fam, lvl, lo, hi, z, g_s2[te], **extra))
    return pd.concat(frames, ignore_index=True), taus, info


CAL_METHODS = {"ref": ("reference method (calibrated on as-observed plots)", "I_P"),
               "M1_I_P": ("M1 with I_P (primary)", "I_P"), "M1_I_P2": ("M1 with I_P2 (sensitivity)", "I_P2"),
               "M1_I_S2": ("M1 with I_S2 (sensitivity)", "I_S2"), "M2_I_P": ("M2 with I_P (secondary, reported only)", "I_P")}
EVAL = {"E_obs (as observed)": ("obs", ["-"]), "E_M: MARMIT m1–m4 (same model as the calibration)": ("moisture", M_MAIN),
        "E_stress: MARMIT m5–m7 (outside the calibrated range)": ("moisture", M_STRESS),
        "E_KM: Kubelka–Munk k1–k4 (held out; decides)": ("km", K_ALL)}


def stage_calib(args, an, ctx):
    b = ctx["b"]
    missing = [cpath(ctx["caldir"], r, f, k).name for r in ctx["reps"] for f in range(5) for k in range(INNER_K)
               if not cpath(ctx["caldir"], r, f, k).exists()]
    if missing:
        raise SystemExit(f"{len(missing)} calibration-copy units missing (run --stage calpred), e.g. {missing[:3]}")
    CI = cond_index(b)
    o, _, _, status = index_validation(CI, b.s2_single_pixel())
    frames, taus, info = [], [], []
    for r in ctx["reps"]:
        for f in range(5):
            fr, ta, inf_ = calib_fold(ctx, r, f, o, CI)
            frames.append(fr)
            taus += ta
            info += inf_
            print(f"r{r}f{f} assembled", flush=True)
    iv = pd.concat(frames, ignore_index=True)
    iv.to_parquet(an / "intervals.parquet", index=False)
    Tau, Info = pd.DataFrame(taus), pd.DataFrame(info)
    Tau.to_csv(an / "tau_per_fold.csv", index=False)
    Info.to_csv(an / "fold_info.csv", index=False)
    merged = {n: int(sum(len(set(json.loads(s).values())) < 6 for s in Info[f"merge_{n}"])) for n in USED_IDX}

    # ---- overall coverage and width per evaluation level
    _, m = pool(with_subsets(iv), ["element", "method", "alpha", "family", "level", "subset"])
    m.to_csv(an / "coverage_mean.csv", index=False)
    ov = m[m.subset == "all"].set_index(["element", "method", "alpha", "family", "level"])

    # ---- A3.3 success rule
    rule, cells_out = [], []
    for meth, (mname, idx) in CAL_METHODS.items():
        d = iv[(iv.method == meth) & (iv.family == "km")].assign(bin=lambda x: x[f"bin_{idx}"])
        _, cm = pool(d, ["element", "alpha", "level", "bin"])
        cm["method"] = meth
        cells_out.append(cm)
        for t in EL:
            for a in (0.1, 0.2):
                c = cm[(cm.element == t) & np.isclose(cm.alpha, a)]
                n_at, worst = int((c.verdict == "at").sum()), float(c.coverage.min())
                ok_a = bool(n_at >= A_CELLS and worst >= (1 - a) - A_GAP)   # an empty cell has no CI: it is not counted in n_at
                w_obs = float(ov.loc[(t, meth, a, "obs", "-")].width / ov.loc[(t, "ref", a, "obs", "-")].width)
                wk = [float(ov.loc[(t, meth, a, "km", k)].width) for k in K_ALL]
                wr = [float(ov.loc[(t, "ref", a, "km", k)].width) for k in K_ALL]
                w_km, w_km2 = float(np.mean(wk) / np.mean(wr)), float(np.mean(np.array(wk) / np.array(wr)))
                ok_b = bool(w_obs <= B_OBS and w_km <= B_KM)
                bad = c[(c.verdict != "at") | (c.coverage < (1 - a) - A_GAP)]
                rule.append({"method": meth, "Method": mname, "Element": t, "Nominal": f"{round(100 * (1 - a))}%",
                             "cells": int(len(c)), "(a) cells with CI containing nominal (need ≥ 11 of 12)": n_at,
                             "cells below / conservative": f"{int((c.verdict == 'below').sum())} / {int((c.verdict == 'above').sum())}",
                             "(a) lowest cell coverage": worst, "(a)": "met" if ok_a else "NOT met",
                             "(b) width × reference, E_obs (≤ 1.25)": w_obs, "(b) width × reference, E_KM (≤ 2.0)": w_km,
                             "E_KM, mean of the per-level ratios": w_km2, "(b)": "met" if ok_b else "NOT met",
                             "(a) and (b)": "met" if (ok_a and ok_b) else "NOT met",
                             "cells that miss": "; ".join(f"{x.level} bin {int(x.bin) + 1}: {cell(x)}" for x in bad.itertuples()) or "none"})
    Rule = pd.DataFrame(rule)
    Rule.to_csv(an / "a33_rule.csv", index=False)
    Cells = pd.concat(cells_out, ignore_index=True)
    Cells.to_csv(an / "a33_cells.csv", index=False)
    validated = bool(status["I_P"]["V2"])
    verdict = {}
    for t in EL:
        q = Rule[(Rule.method == "M1_I_P") & (Rule.Element == t) & (Rule.Nominal == "90%")].iloc[0]
        verdict[t] = "met" if q["(a) and (b)"] == "met" else "NOT met"

    # ---- A3.4 flag
    ref90 = iv[(iv.method == "ref") & np.isclose(iv.alpha, 0.1)]
    flag_rows, flag_rule, obs_rate = [], [], []
    for n in USED_IDX:
        d = ref90.assign(flag=ref90[f"flag_{n}"])
        _, fm = pool(d, ["element", "alpha", "family", "level", "flag"])
        for t in EL:
            for ename, (fam, lv) in EVAL.items():
                ok_all = True
                for L_ in lv:
                    c = fm[(fm.element == t) & (fm.family == fam) & (fm.level == L_)].set_index("flag")
                    un, fl = (c.loc[False] if False in c.index else None), (c.loc[True] if True in c.index else None)
                    n_fl = float(fl.n) * float(fl.repeats) / len(ctx["reps"]) if fl is not None else 0.0
                    i_ok = bool(un is not None and un.coverage >= F_UNFLAGGED)
                    ii_app = bool(fl is not None and n_fl >= F_MIN)
                    ii_ok = bool((not ii_app) or (un is not None and un.coverage - fl.coverage >= F_GAP))
                    ok_all &= i_ok and ii_ok
                    tot = n_fl + (float(un.n) * float(un.repeats) / len(ctx["reps"]) if un is not None else 0.0)
                    flag_rows.append({"index": n, "Element": t, "Set": ename.split(" (")[0].split(":")[0], "Level": L_,
                                      "flag rate": n_fl / tot, "flagged per repeat": n_fl,
                                      "coverage, unflagged [95% CI]": cell(un) if un is not None else "no unflagged copy",
                                      "coverage, flagged [95% CI]": cell(fl) if fl is not None else "none flagged",
                                      "(i) unflagged ≥ 0.85": "met" if i_ok else "NOT met",
                                      "(ii) flagged ≥ 0.05 lower": ("met" if ii_ok else "NOT met") if ii_app else "n/a (< 50 flagged)"})
                if fam != "obs":
                    flag_rule.append({"index": n, "Element": t, "Set": ename, "Flag": "PASSES" if ok_all else "FAILS"})
            dd = d[(d.element == t) & (d.family == "obs")]
            obs_rate.append({"index": n, "Element": t, "S2 full-mask": float(dd[dd.g_s2 == "s2_full"].flag.mean()),
                             "S2 one-pixel": float(dd[dd.g_s2 == "s2_1px"].flag.mean()), "overall": float(dd.flag.mean())})
    Flag, FRule, ObsRate = pd.DataFrame(flag_rows), pd.DataFrame(flag_rule), pd.DataFrame(obs_rate)
    Flag.to_csv(an / "a34_flag_levels.csv", index=False)
    FRule.to_csv(an / "a34_flag_rule.csv", index=False)
    ObsRate.to_csv(an / "a34_flag_rate_as_observed.csv", index=False)
    TauS = (Tau.assign(no_flag=~np.isfinite(Tau.tau), tau_f=Tau.tau.where(np.isfinite(Tau.tau)))
            .groupby(["index", "element", "g_s2"])
            .agg(folds=("tau", "size"), folds_without_flag=("no_flag", "sum"), tau_median=("tau_f", "median"),
                 tau_min=("tau_f", "min"), tau_max=("tau_f", "max"), share_cal_flagged=("share_cal_flagged", "mean"),
                 cal_coverage=("cal_coverage", "mean")).reset_index())
    TauS.to_csv(an / "a34_tau_summary.csv", index=False)

    # ---- tables
    def cov_table(meths, a):
        rows = []
        for t in EL:
            for ename, (fam, lv) in EVAL.items():
                for L_ in lv:
                    row = {"Element": t, "Set": ename.split(":")[0].split(" (")[0], "Level": "as observed" if fam == "obs" else L_}
                    for meth in meths:
                        x = ov.loc[(t, meth, a, fam, L_)]
                        row[CAL_METHODS[meth][0].split(" (")[0]] = f"{cell(x)}; {x.width:.2f}"
                    rows.append(row)
        return pd.DataFrame(rows)
    show_rule = [c for c in Rule.columns if c != "method"]
    cap = ("**I_P is not validated (A3.2 V2 fails on the simulated copies): by A3.2, A3.3 and A3.4 are reported as "
           "exploratory and no success is claimed for them, whatever the rules below give.**" if not validated else
           "I_P passed V2 on the simulated copies; V3 (Lobell & Asner) has not been run, so its validation status is open.")
    L = ["# A3.3 Moisture-aware calibration and A3.4 flag: main model B (saved models and units, no fit)", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a3. Calibration: MARMIT copies only "
         f"(C = {CAL_COPIES} per training plot, L ~ U(0, 0.052 mm), ε ~ U(0, 1), seed 90000 + 100 r + f), scored by the "
         "saved inner CV+ model that did not see the plot; calibration set = as-observed plots + copies. Kubelka–Munk "
         "and MARMIT m5–m7 are never used for calibration, bin edges or thresholds. Coverage and CI as in A3.1 "
         "(pooled within a repeat, mean over repeats, mean of the Clopper–Pearson bounds). Mark: ↓ below, ↑ above "
         "(conservative), · CI contains nominal. Orientation o: " + ", ".join(f"{n} {o[n]:+.0f}" for n in USED_IDX) + ". "
         f"Folds in which a tercile group was merged (item 4, < 150 points): {merged}. Infinite bounds: "
         f"{int(iv.inf.sum())}." + (" **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""),
         "", cap, "", "E_Lob (Lobell-transfer) is not part of this run.", "",
         "## A3.3 success rule (E_KM; 12 cells = 3 index bins × k1–k4, per element and nominal level)", "",
         md_table(Rule[show_rule]), "",
         "**Rule for M1 with I_P at 90%: " + "; ".join(f"{t} {verdict[t]}" for t in EL) + ".** "
         + ("Reported as exploratory (index not validated)." if not validated else ""), "",
         "## Coverage [95% CI]; mean width mg/kg, 90%: all evaluation sets", "",
         md_table(cov_table(["ref", "M1_I_P", "M2_I_P", "M1_I_P2", "M1_I_S2"], 0.1)), "",
         "## The same at 80%", "", md_table(cov_table(["ref", "M1_I_P", "M2_I_P", "M1_I_P2", "M1_I_S2"], 0.2)), "",
         "Limitations (A3.3): the 4 states of one calibration plot are not independent, so the finite-sample conformal "
         "guarantee does not strictly hold for the mixed calibration set; coverage is judged empirically on held-out "
         "plots. The as-observed plots already carry unknown field moisture; the simulation adds water on top.", "",
         "## A3.4 \"Too wet to trust\" flag (reference method, 90% interval; τ set on MARMIT copies only)", "",
         f"Trigger {F_TRIGGER}; passes on a moisture model if at every level (i) unflagged coverage ≥ {F_UNFLAGGED} and "
         f"(ii) where ≥ {F_MIN} copies are flagged (mean per repeat) their coverage is ≥ {F_GAP} lower.", "",
         md_table(FRule), "", "τ per fold and S2 group (summary; a fold without a flag has τ = +∞):", "", md_table(TauS), "",
         "Flag rate on the as-observed test plots (descriptive only):", "", md_table(ObsRate), "",
         "Per level (I_P):", "", md_table(Flag[Flag["index"] == "I_P"].drop(columns="index")), "",
         "Per level for I_P2 and I_S2: a34_flag_levels.csv.", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    fkm = FRule[(FRule["index"] == "I_P") & FRule.Set.str.startswith("E_KM")].set_index("Element").Flag
    return {"I_P_V2": validated, "a33_rule_M1_I_P_90": verdict, "a34_flag_E_KM_I_P": fkm.to_dict(),
            "rule": Rule.to_dict("records"), "flag_rule": FRule.to_dict("records"), "obs_flag_rate": ObsRate.to_dict("records"),
            "summary": "A3.3 rule (M1, I_P, 90%, E_KM): " + ", ".join(f"{t} {verdict[t]}" for t in EL)
                       + "; A3.4 flag on E_KM: " + ", ".join(f"{t} {v}" for t, v in fkm.items())
                       + ("; exploratory (I_P not validated: V2 fails)" if not validated else "; I_P V2 holds, V3 not run")}


# ============================================================================ main
STAGES = {"tables": stage_tables, "coverage": stage_coverage, "index": stage_index, "calib": stage_calib}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=list(STAGES) + ["calpred"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--units-dir", default=str(ROOT / "results/v0.8/a3"))
    ap.add_argument("--data-dir", default=str(ROOT / "data/HYPERVIEW2"))
    ap.add_argument("--cache-dir", default=str(ROOT / "data/features/hv2bench"))
    ap.add_argument("--claim", action="store_true")
    ap.add_argument("--backend", default="threading")
    ap.add_argument("--smoke", action="store_true", help="labels permuted, repeat 0 only (code check; no real result)")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    ctx = setup(args)
    cfg = {"args": vars(args), "version": __version__, **git_info(ROOT), "prereg_tag": "prereg-v1-a3",
           "label_permutation_seed": 12345 if args.smoke else None, "repeats": ctx["reps"],
           "cal_seed": "90000 + 100 r + f", "cal_copies": CAL_COPIES, "indices": PRISMA_IDX,
           "thresholds": {"V1": [V1_RHO, V1_SHARE], "V2": V2_RHO, "A3.3": [A_CELLS, A_GAP, B_OBS, B_KM],
                          "A3.4": [F_TRIGGER, F_UNFLAGGED, F_GAP, F_MIN, F_BINS]}}
    if args.stage == "calpred":
        if args.smoke:
            raise SystemExit("calpred uses no label; run it without --smoke")
        (out / f"config_calpred_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(json.dumps(cfg, indent=2, default=str))
        stage_calpred(args, ctx)
    else:
        an = out / "analysis" / args.stage / time.strftime("%Y%m%d_%H%M%S")
        an.mkdir(parents=True, exist_ok=False)
        res = STAGES[args.stage](args, an, ctx)
        (an / "meta.json").write_text(json.dumps(cfg | {"seconds": round(time.time() - t0, 1), "result": res}, indent=2,
                                                 default=str), encoding="utf-8")
        (out / "run_summary.txt").write_text(("SMOKE (labels permuted): " if args.smoke else "") + res["summary"]
                                             + f" | {rel(an)}", encoding="utf-8")
        print((an / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
