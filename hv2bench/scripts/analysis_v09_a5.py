#!/usr/bin/env python
"""v0.9: Amendment A5 analysis (PREREGISTRATION.md, "Amendment A5", tag prereg-v1-a5). Nothing is fitted here.

    python analysis_v09_a5.py --stage rule      --out results/v0.9/a5   A5.2 endpoints, A5.3 success rule
    python analysis_v09_a5.py --stage secondary --out results/v0.9/a5   A5.4 coverage per S2 group (plot bootstrap) and
                                                                        D on MARMIT (descriptive)
    ... --smoke --out results/v0.9/a5_smoke --units-dir results/v0.9/a5_smoke
                                                                        the same on the permuted-label units, repeat 0
                                                                        fold 0 (code check; no real result)

Inputs: B = saved units of the A3 refit (results/v0.8/a3/units; Lobell-transfer keys from results/v0.8/a3/lob_units),
F1 and F2 = <units-dir>/units (run_v09_a5.py). Every analysis writes to a NEW folder <out>/analysis/<stage>/<timestamp>/.
Reused code: analysis_v08_a3 (setup, fold_units, nmse, nb_ci, four_methods, obs_cal, te_k, frame), analysis_v08_a3b
(lob_setup signature, BOOT_N, BOOT_SEED and the lobboot draw order), run_conformal (load_unit).

Readings of the registered text, fixed in this file BEFORE any real A5 unit exists (the text leaves these open):

  nMSE          per fold and element, on the raw predictions in mg/kg (<el>__raw_te...), denominator = mean squared
                distance of the test labels from the training-fold mean (item 1; analysis_v08_a3.nmse).
  D_KM          per fold and element: mean over k1-k4 of nMSE(k) - nMSE(as observed).
  D_Lob         per fold and element: mean over the 16 copies (4 soils x 5, 9, 16, 23 vol%) of nMSE(copy) - nMSE(obs).
  R             1 - mean_15(D(candidate)) / mean_15(D(B)). Its interval (descriptive, not part of the rule) is the
                95% NB interval of D(candidate) - D(B) divided by -mean_15(D(B)), i.e. mean D(B) treated as fixed.
  NB            corrected resampled t (Nadeau & Bengio 2003, doi:10.1023/A:1024068626366), n_test/n_train = 0.25,
                J = 15 fold differences, J - 1 degrees of freedom (as analysis_v08_a3.nb_ci).
  (a)           one-sided 95% upper bound = mean + t(0.95, J-1) * se of nMSE_obs(candidate) - nMSE_obs(B); met if < 0.02.
                No multiplicity adjustment ((a) is a non-inferiority bound; the text asks Holm only in (b) and (c)).
  (b), (c)      two-sided NB p-value of D(candidate) - D(B); Holm over the two candidates, separately for each element
                and environment (E_KM, E_Lob): the smaller p is compared with 0.025, the other with 0.05 (adjusted p
                = Holm step-down, monotone). "Interval below 0, Holm-adjusted" = mean difference < 0 AND Holm-adjusted
                p < 0.05 (equivalent to the interval at the Holm level lying below 0). Met if that holds and R >= 0.25.
  SUCCESS       (a), (b), (c) all met for Cu AND Zn. If both succeed, the larger mean over Cu and Zn of R on E_Lob first.
  coverage      A5.4: reference method (Mondrian normalised CV+ by S2 group) at 90%, calibrated on the as-observed
                calibration folds of the 5 inner fits (as A3.1). Per S2 group and overall; as observed, each of k1-k4 and
                their mean (E_KM), each transfer level as the mean of the four soils and the mean of all 16 copies
                (E_Lob). Point value = mean over plots of the plot's share of covered copies (= coverage pooled within a
                repeat and averaged over the repeats, every plot occurring equally often). Interval = the A3 plot
                bootstrap (analysis_v08_a3b.stage_lobboot): plots resampled with replacement inside each S2 group,
                2,000 resamples, default_rng(130000), draws in the same order; percentile 95%.
  MARMIT        D on m1-m4 (mean of the four levels) and m5-m7 (mean of three), per fold; mean +- SD and the NB
                interval of the difference from B. Descriptive only (the candidates were designed on MARMIT).
  checks        (real run) B's as-observed fold nMSE equals the A3.0 (f) table (accuracy_folds.csv, latest folder);
                B's E_Lob per-S2-group coverage and bootstrap interval equal the A3 lobboot table; every candidate unit
                carries the same Lobell input signature as B's and smoke = False. Any mismatch stops the analysis.
  smoke         labels permuted with default_rng(12345) (as the smoke fits); repeat 0 fold 0 only; with J = 1 no
                interval exists, so the rule columns are NaN and the rule reads "not evaluable".
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
import analysis_v08_a3b as Q  # noqa: E402
from analysis_v07 import md_table  # noqa: E402
from run_conformal import git_info, load_unit  # noqa: E402

ROOT = A.ROOT
EL, JJ = A.EL, A.JJ
B_DIR = ROOT / "results/v0.8/a3"
CANDS = ("F1", "F2")
MODELS = ("B",) + CANDS
NAMES = {"B": "B (comparator)", "F1": "F1 no SWIR-1", "F2": "F2 block PCA"}
ACC_MARGIN, R_MIN, LEVEL = 0.02, 0.25, 0.05            # A5.3
RATIO = 0.25                                           # n_test / n_train (NB)
KM = A.K_ALL
M14, M57 = A.M_MAIN, A.M_STRESS
SMC = Q.SMC_LEVELS
ALPHA = 0.1


# ============================================================================ statistics
def nb_stats(d, ratio=RATIO):
    """NB corrected resampled t over J fold differences: mean, se, two-sided 95% interval, one-sided 95% upper bound,
    two-sided p. NaN when J < 2."""
    d = np.asarray(d, float)
    J = len(d)
    if J < 2:
        nan = float("nan")
        return dict(mean=float(d.mean()) if J else nan, se=nan, lo=nan, hi=nan, upper1=nan, p=nan, J=J)
    s2 = d.var(ddof=1)
    se = math.sqrt((1 / J + ratio) * s2)
    q2, q1 = float(stats.t.ppf(0.975, J - 1)), float(stats.t.ppf(0.95, J - 1))
    m = float(d.mean())
    p = float(2 * stats.t.sf(abs(m / se), J - 1)) if se > 0 else (0.0 if m != 0 else 1.0)
    return dict(mean=m, se=se, lo=m - q2 * se, hi=m + q2 * se, upper1=m + q1 * se, p=p, J=J)


def holm(p):
    """Holm step-down adjusted p-values (monotone), NaN kept."""
    p = np.asarray(p, float)
    out = np.full(len(p), np.nan)
    ok = np.where(np.isfinite(p))[0]
    if len(ok) == 0:
        return out
    order = ok[np.argsort(p[ok], kind="stable")]
    m, run = len(ok), 0.0
    for i, j in enumerate(order):
        run = max(run, min(1.0, (m - i) * p[j]))
        out[j] = run
    return out


# ============================================================================ data
def setup(args):
    ctx = A.setup(args)
    ctx["fold_list"] = [(0, 0)] if args.smoke else [(r, f) for r in range(3) for f in range(5)]
    ctx["Lb_sig"] = Q.lob_setup(ctx["b"])["signature"]
    return ctx


def load_fold(ctx, args, m, r, f):
    """(full, inner, te, cal, k_of) with the 12 conditions and the 16 transfer copies under one key scheme."""
    if m == "B":
        full, inner, te, cal, k_of = A.fold_units(B_DIR / "units", r, f, "B")
        lob = B_DIR / "lob_units"
        lf = load_unit(lob / f"B__r{r}f{f}__full.npz")
        li = [load_unit(lob / f"B__r{r}f{f}__inner{k}.npz") for k in range(A.INNER_K)]
        for u in [lf] + li:
            if str(u["signature"]) != ctx["Lb_sig"]:
                raise SystemExit(f"B Lobell unit r{r}f{f}: input signature differs")
        full = full | {k: v for k, v in lf.items() if "@lob@" in k}
        inner = [u | {k: v for k, v in l.items() if "@lob@" in k} for u, l in zip(inner, li)]
    else:
        full, inner, te, cal, k_of = A.fold_units(ctx["units"], r, f, m)
        for u in [full] + inner:
            if str(u["signature"]) != ctx["Lb_sig"]:
                raise SystemExit(f"{m} r{r}f{f}: Lobell input signature differs from B's")
            if bool(u["smoke"]) != bool(args.smoke):
                raise SystemExit(f"{m} r{r}f{f}: smoke flag {bool(u['smoke'])} in a {'smoke' if args.smoke else 'real'} analysis")
    assert np.array_equal(te, np.where(ctx["folds"][r] == f)[0]), (m, r, f)
    return full, inner, te, cal, k_of


def all_conds(lob_levels):
    return ([("obs", "-")] + [("moisture", n) for n in A.M_ALL] + [("km", n) for n in KM]
            + [("lob", lv) for lv in lob_levels])


def lob_levels():
    return [f"s{s}v{v}" for s in (1, 2, 3, 4) for v in SMC]


# ============================================================================ stage rule (A5.2, A5.3)
def fold_nmse(ctx, args):
    Y, folds = ctx["Y"], ctx["folds"]
    rows = []
    for r, f in ctx["fold_list"]:
        te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
        for m in MODELS:
            full, _, te_u, _, _ = load_fold(ctx, args, m, r, f)
            for j, t in enumerate(EL):
                y, mu = Y[te, JJ[j]], Y[tr, JJ[j]].mean()
                for fam, lvl in all_conds(lob_levels()):
                    p = full[f"{t}__raw_te{A.sfx(fam, lvl)}"]
                    rows.append(dict(model=m, repeat=r, fold=f, element=t, family=fam, level=lvl, nmse=A.nmse(y, p, mu)))
    return pd.DataFrame(rows)


def damages(N):
    key = ["model", "repeat", "fold", "element"]
    obs = N[N.family == "obs"].set_index(key).nmse
    out = {"obs": obs}
    for name, sel in {"D_KM": N.family == "km", "D_Lob": N.family == "lob",
                      "D_M14": (N.family == "moisture") & N.level.isin(M14),
                      "D_M57": (N.family == "moisture") & N.level.isin(M57)}.items():
        out[name] = N[sel].groupby(key).nmse.mean() - obs
    D = pd.DataFrame(out).reset_index()
    return D


def check_b_accuracy(D):
    src = sorted((B_DIR / "analysis" / "tables").iterdir())[-1]
    ref = pd.read_csv(src / "accuracy_folds.csv")
    ref = ref[ref.model == "B"].set_index(["repeat", "fold"])
    b = D[D.model == "B"]
    diff = max(abs(float(row.obs) - float(ref.loc[(row.repeat, row.fold), row.element])) for row in b.itertuples())
    if diff > 1e-9:
        raise SystemExit(f"B's as-observed nMSE differs from the A3.0 (f) table {A.rel(src)} by {diff:.3e}")
    return {A.rel(src / "accuracy_folds.csv"): diff}


def rule_table(D):
    piv = {c: D.pivot_table(index=["repeat", "fold"], columns=["model", "element"], values=c) for c in
           ("obs", "D_KM", "D_Lob")}
    rows = []
    for t in EL:
        for c in CANDS:
            a = nb_stats(piv["obs"][(c, t)] - piv["obs"][("B", t)])
            row = dict(candidate=c, element=t, nmse_B=float(piv["obs"][("B", t)].mean()),
                       nmse_cand=float(piv["obs"][(c, t)].mean()), acc_diff=a["mean"], acc_upper1=a["upper1"],
                       a_met=bool(a["upper1"] < ACC_MARGIN) if np.isfinite(a["upper1"]) else None)
            for env in ("D_KM", "D_Lob"):
                dB, dC = piv[env][("B", t)], piv[env][(c, t)]
                s = nb_stats(dC - dB)
                mB = float(dB.mean())
                R = 1 - float(dC.mean()) / mB if mB != 0 else float("nan")
                row |= {f"{env}_B": mB, f"{env}_sdB": float(dB.std(ddof=1)) if len(dB) > 1 else float("nan"),
                        f"{env}_cand": float(dC.mean()), f"{env}_sdcand": float(dC.std(ddof=1)) if len(dC) > 1 else float("nan"),
                        f"{env}_diff": s["mean"], f"{env}_lo": s["lo"], f"{env}_hi": s["hi"], f"{env}_p": s["p"],
                        f"{env}_R": R, f"{env}_R_lo": (-s["hi"] / mB) if mB > 0 else float("nan"),
                        f"{env}_R_hi": (-s["lo"] / mB) if mB > 0 else float("nan"), f"{env}_DB_positive": bool(mB > 0)}
            rows.append(row)
    T = pd.DataFrame(rows)
    for t in EL:
        for env in ("D_KM", "D_Lob"):
            i = T.index[T.element == t]
            T.loc[i, f"{env}_p_holm"] = holm(T.loc[i, f"{env}_p"].values)
    for env, col in (("D_KM", "b_met"), ("D_Lob", "c_met")):
        ev = np.isfinite(T[f"{env}_p_holm"])
        T[col] = np.where(ev, (T[f"{env}_R"] >= R_MIN) & (T[f"{env}_diff"] < 0) & (T[f"{env}_p_holm"] < LEVEL)
                          & T[f"{env}_DB_positive"], None)
    return T


def verdicts(T):
    out = {}
    for c in CANDS:
        d = T[T.candidate == c]
        cells = d[["a_met", "b_met", "c_met"]].values.ravel()
        if any(v is None or (isinstance(v, float) and np.isnan(v)) for v in cells):
            out[c] = "not evaluable"
        else:
            out[c] = "SUCCESS" if all(bool(v) for v in cells) else "not met"
    succ = [c for c in CANDS if out[c] == "SUCCESS"]
    first = max(succ, key=lambda c: float(T[T.candidate == c].D_Lob_R.mean())) if len(succ) == 2 else None
    return out, first


def fmt(v, d=3, sign=False):
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "n/a"
    return f"{v:+.{d}f}" if sign else f"{v:.{d}f}"


def yn(v):
    return "n/a" if v is None or (isinstance(v, float) and np.isnan(v)) else ("met" if bool(v) else "not met")


def stage_rule(args, an, ctx):
    N = fold_nmse(ctx, args)
    N.to_csv(an / "fold_nmse.csv", index=False)
    D = damages(N)
    D.to_csv(an / "fold_damage.csv", index=False)
    check = None if args.smoke else check_b_accuracy(D)
    T = rule_table(D)
    T.to_csv(an / "rule_table.csv", index=False)
    V, first = verdicts(T)
    rows = []
    for r in T.itertuples():
        rows.append({
            "Candidate": NAMES[r.candidate], "Element": r.element,
            "nMSE obs: B / cand": f"{fmt(r.nmse_B)} / {fmt(r.nmse_cand)}",
            "cand − B [one-sided 95% NB upper]": f"{fmt(r.acc_diff, 4, True)} [{fmt(r.acc_upper1, 4, True)}]",
            "(a) < 0.02": yn(r.a_met),
            "D_KM: B / cand": f"{fmt(r.D_KM_B)} / {fmt(r.D_KM_cand)}",
            "R_KM [interval]": f"{fmt(r.D_KM_R, 2, True)} [{fmt(r.D_KM_R_lo, 2, True)}, {fmt(r.D_KM_R_hi, 2, True)}]",
            "ΔD_KM [95% NB]; Holm p": f"{fmt(r.D_KM_diff, 4, True)} [{fmt(r.D_KM_lo, 4, True)}, {fmt(r.D_KM_hi, 4, True)}]; "
                                      f"{fmt(r.D_KM_p_holm, 3)}",
            "(b)": yn(r.b_met),
            "D_Lob: B / cand": f"{fmt(r.D_Lob_B)} / {fmt(r.D_Lob_cand)}",
            "R_Lob [interval]": f"{fmt(r.D_Lob_R, 2, True)} [{fmt(r.D_Lob_R_lo, 2, True)}, {fmt(r.D_Lob_R_hi, 2, True)}]",
            "ΔD_Lob [95% NB]; Holm p": f"{fmt(r.D_Lob_diff, 4, True)} [{fmt(r.D_Lob_lo, 4, True)}, {fmt(r.D_Lob_hi, 4, True)}]; "
                                       f"{fmt(r.D_Lob_p_holm, 3)}",
            "(c)": yn(r.c_met)})
    Tm = pd.DataFrame(rows)
    J = len(ctx["fold_list"])
    L = ["# A5.3 success rule: candidates F1 and F2 against B (Cu and Zn)", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a5. {J} folds (repeated_folds(groups, 5, "
         "3, 0)); B = saved A3 units (no refit). nMSE on mg/kg predictions; D = nMSE(wet) − nMSE(as observed) per fold "
         "and element; D_KM = mean over k1–k4; D_Lob = mean over the 16 Lobell-transfer copies; R = 1 − mean D(cand) / mean "
         "D(B). NB = Nadeau–Bengio corrected resampled t (doi:10.1023/A:1024068626366; n_test/n_train = 0.25; J − 1 df). "
         "Holm over the two candidates per element and environment. R interval: descriptive (NB interval of ΔD divided by "
         "−mean D(B)); not part of the rule. Thresholds 0.02 and 0.25 as registered."
         + (" **SMOKE RUN: labels permuted, repeat 0 fold 0 only; the numbers mean nothing.**" if args.smoke else ""), "",
         ("Check: B's as-observed fold nMSE equals " + "; ".join(f"{k} (max |difference| {v:.1e})" for k, v in check.items())
          + ".") if check else "", "", md_table(Tm), "",
         "**Verdicts (A5.3):** " + "; ".join(f"{NAMES[c]}: **{V[c]}**" for c in CANDS)
         + (f". Both succeed: {NAMES[first]} is reported first (larger mean R on E_Lob)." if first else "."), "",
         "B stays the main model whatever the outcome (A5.5).", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"verdicts": V, "first": first, "check": check, "rule": T.to_dict("records"),
            "summary": "A5.3 rule: " + "; ".join(f"{c} {V[c]}" for c in CANDS) + "; R_Lob " + ", ".join(
                f"{r.candidate} {r.element} {fmt(r.D_Lob_R, 2, True)}" for r in T.itertuples()) + "; R_KM " + ", ".join(
                f"{r.candidate} {r.element} {fmt(r.D_KM_R, 2, True)}" for r in T.itertuples())}


# ============================================================================ stage secondary (A5.4)
def ref_frames(ctx, args, m, conds):
    """Reference-method 90% intervals (A3.1 code path: analysis_v08_a3.four_methods) for one model."""
    Y, g_s2 = ctx["Y"], ctx["g_s2"]
    out = []
    for r, f in ctx["fold_list"]:
        full, inner, te, cal, k_of = load_fold(ctx, args, m, r, f)
        assert np.array_equal(np.sort(cal), np.where(ctx["folds"][r] != f)[0])
        mp = C.merge_groups(g_s2[cal], A.S2_ORDER)
        cg, tg = np.array([mp[x] for x in g_s2[cal]]), np.array([mp[x] for x in g_s2[te]])
        for t in EL:
            z_cal, mu_cal, sd_cal = A.obs_cal(inner, Y, cal, t)
            R = np.abs(z_cal - mu_cal)
            z = C.to_target(Y[te, TARGETS.index(t)], t)
            for fam, lvl in conds:
                mu_k, sd_k = A.te_k(inner, t, fam, lvl)
                lo, hi = A.four_methods(mu_k, sd_k, k_of, R, sd_cal, cg, tg, ALPHA)[A.REF]
                out.append(A.frame(r, f, te, t, A.REF, ALPHA, fam, lvl, lo, hi, z, g_s2[te]).assign(model=m))
    return pd.concat(out, ignore_index=True)


def boot_draws(g_s2, plots):
    """Plot ids drawn as in analysis_v08_a3b.stage_lobboot (same seed, same order: S2 full-mask, then one-pixel)."""
    gp = g_s2[plots]
    grp = {"s2_full": plots[gp == "s2_full"], "s2_1px": plots[gp == "s2_1px"]}
    rng = np.random.default_rng(Q.BOOT_SEED)
    draws = {k: v[rng.integers(0, len(v), size=(Q.BOOT_N, len(v)))] for k, v in grp.items()}
    draws["all"] = np.concatenate([draws["s2_full"], draws["s2_1px"]], 1)
    grp["all"] = plots
    return grp, draws


def boot_cells(iv, g_s2, n_total):
    """Per model, element, cell (as observed, k1..k4, KM mean, transfer level v = mean of four soils, Lob mean), subset:
    point coverage = mean over plots of the plot's share of covered copies; percentile 95% plot-bootstrap interval."""
    plots = np.sort(iv.sample_index.unique())
    grp, draws = boot_draws(g_s2, plots)
    rows = []
    for (m, t), d in iv.groupby(["model", "element"], sort=False):
        lob = d[d.family == "lob"]
        smc = lob.level.str.split("v").str[1].astype(int)
        cells = {("obs", "as observed"): d[d.family == "obs"]}
        for k in KM:
            cells[("E_KM", k)] = d[(d.family == "km") & (d.level == k)]
        cells[("E_KM", "mean k1–k4")] = d[d.family == "km"]
        for v in SMC:
            cells[("E_Lob", f"{v} vol%")] = lob[smc == v]
        cells[("E_Lob", "mean of 16")] = lob
        for (env, what), q in cells.items():
            if len(q) == 0:                    # condition not in this frame (unit test passes a subset)
                continue
            cnt = np.bincount(q.sample_index.values, minlength=n_total)
            assert (cnt[plots] == cnt[plots[0]]).all() and cnt[plots[0]] > 0 and cnt.sum() == cnt[plots].sum(), (m, t, env, what)
            c = np.zeros(n_total)
            c[plots] = np.bincount(q.sample_index.values, weights=q["cov"].values.astype(float), minlength=n_total)[plots] / cnt[plots]
            for sub in ("s2_full", "s2_1px", "all"):
                bs = c[draws[sub]].mean(1)
                lo, hi = np.percentile(bs, [2.5, 97.5])
                rows.append(dict(model=m, element=t, env=env, cell=what, subset=sub, n_plots=len(grp[sub]),
                                 coverage=float(c[grp[sub]].mean()), ci_lo=float(lo), ci_hi=float(hi),
                                 width=float(q[q.g_s2 == sub].w.mean() if sub != "all" else q.w.mean())))
    R = pd.DataFrame(rows)
    R["verdict"] = np.where(R.ci_hi < 1 - ALPHA, "below", np.where(R.ci_lo > 1 - ALPHA, "above", "at"))
    return R


def check_b_lobboot(R):
    src = sorted((B_DIR / "analysis" / "lobboot").iterdir())[-1]
    ref = pd.read_csv(src / "bootstrap_coverage.csv")
    ref = ref[(ref.method == "ref")]
    mine = R[(R.model == "B") & ((R.env == "obs") | ((R.env == "E_Lob") & R.cell.str.endswith("vol%")))].copy()
    mine["what"] = np.where(mine.env == "obs", "as observed", "mean of the four soils")
    mine["smc"] = np.where(mine.env == "obs", 0, mine.cell.str.split(" ").str[0]).astype(int)
    mm = mine.merge(ref[ref.soil == 0], on=["element", "subset", "what", "smc"], suffixes=("", "_ref"))
    if len(mm) != len(mine):
        raise SystemExit(f"lobboot table {A.rel(src)} does not cover every B cell ({len(mm)} of {len(mine)})")
    d = {k: float(np.abs(mm[k] - mm[f"{k}_ref"]).max()) for k in ("coverage", "ci_lo", "ci_hi")}
    if max(d.values()) > 1e-9:
        raise SystemExit(f"B's E_Lob bootstrap differs from {A.rel(src)}: {d}")
    return {A.rel(src / "bootstrap_coverage.csv"): d}


def stage_secondary(args, an, ctx):
    conds = [("obs", "-")] + [("km", k) for k in KM] + [("lob", lv) for lv in lob_levels()]
    iv = pd.concat([ref_frames(ctx, args, m, conds) for m in MODELS], ignore_index=True)
    iv.to_parquet(an / "intervals_ref90.parquet", index=False)
    R = boot_cells(iv, ctx["g_s2"], len(ctx["Y"]))
    R.to_csv(an / "coverage_bootstrap.csv", index=False)
    check = None if args.smoke else check_b_lobboot(R)
    cellf = lambda q: f"{q.coverage:.3f} [{q.ci_lo:.3f}, {q.ci_hi:.3f}] {A.MARK[q.verdict]}"  # noqa: E731
    tabs = []
    for env, cols in (("E_KM", KM + ["mean k1–k4"]), ("E_Lob", [f"{v} vol%" for v in SMC] + ["mean of 16"])):
        rows = []
        for t in EL:
            for sub in ("s2_full", "s2_1px", "all"):
                for m in MODELS:
                    q = R[(R.model == m) & (R.element == t) & (R.subset == sub)]
                    row = {"Element": t, "Plots": f"{A.SUBSETS[sub]} ({int(q.n_plots.iloc[0])})", "Model": NAMES[m],
                           "As observed": cellf(q[q.env == "obs"].iloc[0])}
                    for cc in cols:
                        row[cc] = cellf(q[(q.env == env) & (q.cell == cc)].iloc[0])
                    rows.append(row)
        tabs.append((env, pd.DataFrame(rows)))
    # ---- D on MARMIT (descriptive)
    N = fold_nmse(ctx, args)
    D = damages(N)
    D.to_csv(an / "fold_damage.csv", index=False)
    mrows = []
    for t in EL:
        for part, col in (("MARMIT m1–m4", "D_M14"), ("MARMIT m5–m7", "D_M57")):
            P = D[D.element == t].pivot_table(index=["repeat", "fold"], columns="model", values=col)
            for m in MODELS:
                row = {"Element": t, "Moisture": part, "Model": NAMES[m],
                       "D mean ± SD": f"{P[m].mean():.4f} ± {P[m].std(ddof=1):.4f}" if len(P) > 1 else f"{P[m].mean():.4f}"}
                if m == "B":
                    row["cand − B [95% NB]"], row["R"] = "comparator", ""
                else:
                    s = nb_stats(P[m] - P["B"])
                    row["cand − B [95% NB]"] = f"{fmt(s['mean'], 4, True)} [{fmt(s['lo'], 4, True)}, {fmt(s['hi'], 4, True)}]"
                    row["R"] = fmt(1 - P[m].mean() / P["B"].mean(), 2, True)
                mrows.append(row)
    Tm = pd.DataFrame(mrows)
    Tm.to_csv(an / "marmit_damage.csv", index=False)
    J = len(ctx["fold_list"])
    L = ["# A5.4 secondary (descriptive, no rule): coverage per S2 group on E_KM and E_Lob; D on MARMIT", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a5. {J} folds. Reference method = Mondrian "
         "normalised CV+ by S2 group, 90%, calibrated on the as-observed calibration folds of the 5 inner fits (A3.1 code). "
         "Point = mean over plots of the plot's share of covered copies; 95% interval = A3 plot bootstrap (plots resampled "
         f"inside each S2 group, {Q.BOOT_N} resamples, seed {Q.BOOT_SEED}). Mark: ↓ interval below 0.90, ↑ above, · contains 0.90. "
         "E_Lob columns = mean of the four soils at each level."
         + (" **SMOKE RUN: labels permuted, repeat 0 fold 0 only; the numbers mean nothing.**" if args.smoke else ""), "",
         ("Check: B's E_Lob values equal " + "; ".join(f"{k} (max |difference| " + ", ".join(f"{a} {b:.1e}" for a, b in v.items())
                                                       + ")" for k, v in check.items()) + ".") if check else "", ""]
    for env, T in tabs:
        T.to_csv(an / f"table_coverage_{env}.csv", index=False)
        L += [f"## Coverage, {env}", "", md_table(T), ""]
    L += ["## D on MARMIT (descriptive only: the candidates were designed on MARMIT, A5.4)", "", md_table(Tm), ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    r = R[(R.cell.isin(["mean k1–k4", "mean of 16"])) & (R.subset != "all")]
    return {"check": check, "summary": "A5.4 ref 90% coverage (E_KM mean / E_Lob mean): " + "; ".join(
        f"{q.model} {q.element} {q.subset} {q.env} {q.coverage:.3f}" for q in r.itertuples())}


STAGES = {"rule": stage_rule, "secondary": stage_secondary}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=list(STAGES), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--units-dir", default=str(ROOT / "results/v0.9/a5"))
    ap.add_argument("--data-dir", default=str(ROOT / "data/HYPERVIEW2"))
    ap.add_argument("--cache-dir", default=str(ROOT / "data/features/hv2bench"))
    ap.add_argument("--smoke", action="store_true", help="labels permuted, repeat 0 fold 0 (code check; no real result)")
    args = ap.parse_args()
    if args.smoke != ("smoke" in Path(args.units_dir).name):
        raise SystemExit("--smoke must be used with the smoke units folder, and only with it")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    ctx = setup(args)
    cfg = {"args": vars(args), "version": __version__, **git_info(ROOT), "prereg_tag": "prereg-v1-a5",
           "python": sys.version, "platform": platform.platform(), "folds": ctx["fold_list"],
           "label_permutation_seed": 12345 if args.smoke else None, "thresholds": {"acc": ACC_MARGIN, "R": R_MIN,
           "level": LEVEL}, "nb_ratio": RATIO, "boot": [Q.BOOT_N, Q.BOOT_SEED], "lob_signature": ctx["Lb_sig"]}
    an = out / "analysis" / args.stage / time.strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)
    res = STAGES[args.stage](args, an, ctx)
    (an / "meta.json").write_text(json.dumps(cfg | {"seconds": round(time.time() - t0, 1), "result": res}, indent=2,
                                             default=str), encoding="utf-8")
    (out / "run_summary.txt").write_text(("SMOKE (labels permuted): " if args.smoke else "") + res["summary"]
                                         + f" | {A.rel(an)}", encoding="utf-8")
    print((an / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
