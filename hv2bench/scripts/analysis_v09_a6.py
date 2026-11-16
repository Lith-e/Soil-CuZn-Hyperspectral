#!/usr/bin/env python
"""v0.9: Amendment A6 analysis (PREREGISTRATION.md, "Amendment A6", tag prereg-v1-a6). Nothing is fitted here.

    python analysis_v09_a6.py --stage rule --out results/v0.9/a6        A6.2 rule and A6.3 per-S2-group table
    ... --smoke --out results/v0.9/a6_smoke --units-dir results/v0.9/a6_smoke
                                                                        the same on the permuted-label units, repeat 0
                                                                        fold 0 (code check; no real result)

Inputs: B = saved full units of the A3 refit (results/v0.8/a3/units/B__r<r>f<f>__full.npz); G1 and G2 =
<units-dir>/units (run_v09_a6.py). Writes to a NEW folder <out>/analysis/rule/<timestamp>/.
Reused code: analysis_v08_a3 (setup, nmse), analysis_v09_a5 (nb_stats, holm, check_b_accuracy, fmt).

Readings of the registered text, fixed in this file BEFORE any real A6 unit exists (the text leaves these open):

  nMSE          per fold and element, on the raw as-observed predictions in mg/kg (<el>__raw_te), denominator = mean
                squared distance of the test labels from the training-fold mean (item 1; analysis_v08_a3.nmse).
  difference    d = nMSE(candidate) - nMSE(B) per fold (J = 15 folds); "improves by >= 0.02" = mean_15(d) <= -0.02.
  NB            corrected resampled t (Nadeau & Bengio 2003, doi:10.1023/A:1024068626366), n_test/n_train = 0.25,
                J - 1 degrees of freedom (analysis_v09_a5.nb_stats).
  Holm          over the two candidates, separately for each element (as in A5): two-sided NB p of d for G1 and G2,
                Holm step-down adjusted (monotone). "95% NB interval below 0 (Holm over the two candidates)" = mean(d) < 0
                AND Holm-adjusted p < 0.05 (equivalent to the interval at the Holm level lying below 0). The table shows
                the unadjusted 95% interval next to the Holm p.
  other element one-sided 95% NB upper bound of the other element's d = mean + t(0.95, J-1) * se; "not worse by more
                than 0.01" = that bound < 0.01. No multiplicity adjustment (a non-inferiority bound, as A5.3 (a)).
  SUCCESS       per candidate: for at least one element e (Cu or Zn), [mean d_e <= -0.02 AND mean d_e < 0 AND Holm p_e <
                0.05] AND [upper bound of the other element's d < 0.01]. No adjustment over the two elements (the text
                registers Holm over the candidates only).
  A6.3          descriptive, per S2 group (S2 full-mask, S2 one-pixel = n_soil(S2) <= 2, as A3): nMSE within the group =
                MSE over the group's test plots / mean squared distance of those labels from the training-fold mean
                (all training plots); mean +- SD over the 15 folds, and the NB interval of d (no test, no rule).
                RFE: number of new columns among the selected design columns (unit key <el>__n_new_kept), mean +- SD
                over the 15 folds, with the number of new columns (G1 36, G2 13) and the mean k.
  checks        (real run) B's as-observed fold nMSE equals the A3.0 (f) table (accuracy_folds.csv, latest folder);
                every candidate unit carries the signature of the current S2 within-plot cache, the right candidate
                name and smoke = False. Any mismatch stops the analysis.
  smoke         labels permuted with default_rng(12345) (as the smoke fits); repeat 0 fold 0 only; with J = 1 no
                interval exists, so the rule reads "not evaluable".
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

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import __version__  # noqa: E402
from hv2bench.data import load_s2_within  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
import analysis_v09_a5 as X5  # noqa: E402
from analysis_v07 import md_table  # noqa: E402
from run_conformal import git_info, load_unit  # noqa: E402

ROOT = A.ROOT
EL, JJ = A.EL, A.JJ
B_DIR = ROOT / "results/v0.8/a3"
CANDS = ("G1", "G2")
MODELS = ("B",) + CANDS
NAMES = {"B": "B (comparator)", "G1": "G1 soil-pixel statistics", "G2": "G2 non-soil context"}
N_NEW = {"G1": 36, "G2": 13}
IMPROVE, OTHER_MARGIN, LEVEL = 0.02, 0.01, 0.05     # A6.2
GROUPS = ("all", "s2_full", "s2_1px")


def setup(args):
    ctx = A.setup(args)
    ctx["fold_list"] = [(0, 0)] if args.smoke else [(r, f) for r in range(3) for f in range(5)]
    W = load_s2_within(args.cache_dir, "train")
    ctx["sig"] = W["signature"]
    ctx["g2_nonsoil_constant"] = bool((W["G2"][:, :12] == W["G2"][:1, :12]).all())
    return ctx


def load_full(ctx, args, m, r, f):
    if m == "B":
        u = load_unit(B_DIR / "units" / f"B__r{r}f{f}__full.npz")
    else:
        u = load_unit(Path(args.units_dir) / "units" / f"{m}__r{r}f{f}__full.npz")
        if str(u["s2_within_signature"]) != ctx["sig"]:
            raise SystemExit(f"{m} r{r}f{f}: S2 within-plot signature differs from the current cache")
        if str(u["candidate"]) != m:
            raise SystemExit(f"{m} r{r}f{f}: unit belongs to {u['candidate']}")
        if bool(u["smoke"]) != bool(args.smoke):
            raise SystemExit(f"{m} r{r}f{f}: smoke flag {bool(u['smoke'])} in a {'smoke' if args.smoke else 'real'} analysis")
    assert np.array_equal(u["te"], np.where(ctx["folds"][r] == f)[0]), (m, r, f)
    return u


def fold_table(ctx, args):
    """Per model, fold, element, S2 group: nMSE (as observed); per candidate unit: new columns kept by RFE and k."""
    Y, folds, g = ctx["Y"], ctx["folds"], ctx["g_s2"]
    rows, rfe = [], []
    for r, f in ctx["fold_list"]:
        te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
        for m in MODELS:
            u = load_full(ctx, args, m, r, f)
            info = json.loads(str(u["info"]))
            for j, t in enumerate(EL):
                y, mu, p = Y[te, JJ[j]], Y[tr, JJ[j]].mean(), u[f"{t}__raw_te"]
                for sub in GROUPS:
                    s = np.ones(len(te), bool) if sub == "all" else (g[te] == sub)
                    rows.append(dict(model=m, repeat=r, fold=f, element=t, subset=sub, n=int(s.sum()),
                                     nmse=A.nmse(y[s], p[s], mu)))
                if m != "B":
                    rfe.append(dict(model=m, repeat=r, fold=f, element=t, n_new=N_NEW[m], k=int(info[t]["k"]),
                                    n_new_kept=int(u[f"{t}__n_new_kept"]), n_base=int(u[f"{t}__n_base"])))
    return pd.DataFrame(rows), pd.DataFrame(rfe)


def rule_table(N):
    """A6.2 per candidate and element. N: fold nMSE (subset 'all')."""
    P = N[N.subset == "all"].pivot_table(index=["repeat", "fold"], columns=["model", "element"], values="nmse")
    rows = []
    for t in EL:
        for c in CANDS:
            s = X5.nb_stats(P[(c, t)] - P[("B", t)])
            rows.append(dict(candidate=c, element=t, nmse_B=float(P[("B", t)].mean()), nmse_cand=float(P[(c, t)].mean()),
                             diff=s["mean"], lo=s["lo"], hi=s["hi"], p=s["p"], upper1=s["upper1"], J=s["J"]))
    T = pd.DataFrame(rows)
    for t in EL:
        i = T.index[T.element == t]
        T.loc[i, "p_holm"] = X5.holm(T.loc[i, "p"].values)
    ev = np.isfinite(T.p_holm)
    T["improve_met"] = np.where(ev, (T["diff"] <= -IMPROVE) & (T["diff"] < 0) & (T.p_holm < LEVEL), None)
    other = {(r.candidate, r.element): r.upper1 for r in T.itertuples()}
    T["other_element"] = T.element.map({"Cu": "Zn", "Zn": "Cu"})
    T["other_upper1"] = [other[(r.candidate, r.other_element)] for r in T.itertuples()]
    T["other_met"] = np.where(np.isfinite(T.other_upper1), T.other_upper1 < OTHER_MARGIN, None)
    T["path_met"] = [None if (r.improve_met is None or r.other_met is None) else bool(r.improve_met and r.other_met)
                     for r in T.itertuples()]
    return T


def verdicts(T):
    out = {}
    for c in CANDS:
        v = T[T.candidate == c].path_met.tolist()
        out[c] = "not evaluable" if any(x is None for x in v) else ("SUCCESS" if any(v) else "not met")
    return out


def group_table(N, ctx):
    rows = []
    for t in EL:
        for sub in GROUPS:
            d = N[(N.element == t) & (N.subset == sub)]
            P = d.pivot_table(index=["repeat", "fold"], columns="model", values="nmse")
            n_plots = int((ctx["g_s2"] == sub).sum()) if sub != "all" else len(ctx["g_s2"])
            for m in MODELS:
                row = {"Element": t, "Plots": f"{A.SUBSETS[sub]} ({n_plots})", "Model": NAMES[m],
                       "nMSE mean ± SD": f"{P[m].mean():.3f} ± {P[m].std(ddof=1):.3f}" if len(P) > 1 else f"{P[m].mean():.3f}"}
                if m == "B":
                    row["cand − B [95% NB]"] = "comparator"
                else:
                    s = X5.nb_stats(P[m] - P["B"])
                    row["cand − B [95% NB]"] = (f"{X5.fmt(s['mean'], 3, True)} [{X5.fmt(s['lo'], 3, True)}, "
                                                f"{X5.fmt(s['hi'], 3, True)}]")
                rows.append(row)
    return pd.DataFrame(rows)


def rfe_table(R):
    rows = []
    for (m, t), d in R.groupby(["model", "element"], sort=False):
        sd = lambda v: f" ± {v.std(ddof=1):.1f}" if len(v) > 1 else ""  # noqa: E731
        rows.append({"Candidate": NAMES[m], "Element": t, "New columns": int(d.n_new.iloc[0]),
                     "Kept by RFE (mean ± SD)": f"{d.n_new_kept.mean():.1f}{sd(d.n_new_kept)}",
                     "Folds with ≥ 1 kept": f"{int((d.n_new_kept > 0).sum())} of {len(d)}",
                     "k (mean)": f"{d.k.mean():.1f}"})
    return pd.DataFrame(rows)


def stage_rule(args, an, ctx):
    N, R = fold_table(ctx, args)
    N.to_csv(an / "fold_nmse.csv", index=False)
    R.to_csv(an / "rfe_new_columns.csv", index=False)
    check = None
    if not args.smoke:
        D = N[N.subset == "all"].rename(columns={"nmse": "obs"})
        check = X5.check_b_accuracy(D)
    T = rule_table(N)
    T.to_csv(an / "rule_table.csv", index=False)
    V = verdicts(T)
    yn = X5.yn
    rows = []
    for r in T.itertuples():
        rows.append({
            "Candidate": NAMES[r.candidate], "Element": r.element,
            "nMSE: B / cand": f"{X5.fmt(r.nmse_B)} / {X5.fmt(r.nmse_cand)}",
            "cand − B [95% NB]": f"{X5.fmt(r.diff, 4, True)} [{X5.fmt(r.lo, 4, True)}, {X5.fmt(r.hi, 4, True)}]",
            "Holm p": X5.fmt(r.p_holm, 3),
            "improve ≥ 0.02, below 0": yn(r.improve_met),
            f"other ({r.other_element}) one-sided 95% upper": X5.fmt(r.other_upper1, 4, True),
            "other < 0.01": yn(r.other_met),
            "rule via this element": yn(r.path_met)})
    Tm = pd.DataFrame(rows)
    Tm = Tm.rename(columns={c: "other element: one-sided 95% upper" for c in Tm.columns if c.startswith("other (")})
    G = group_table(N, ctx)
    G.to_csv(an / "group_nmse.csv", index=False)
    Rt = rfe_table(R)
    Rt.to_csv(an / "rfe_table.csv", index=False)
    J = len(ctx["fold_list"])
    L = ["# A6.2 rule: candidates G1 and G2 against B (Cu and Zn, as observed)", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a6. {J} folds (repeated_folds(groups, 5, "
         "3, 0)); B = saved A3 full units (no refit). nMSE on mg/kg predictions. d = nMSE(cand) − nMSE(B) per fold. NB = "
         "Nadeau–Bengio corrected resampled t (doi:10.1023/A:1024068626366; n_test/n_train = 0.25; J − 1 df); interval "
         "two-sided 95% (unadjusted); Holm over the two candidates per element. Rule per candidate: for Cu or Zn, mean d "
         "≤ −0.02 with Holm p < 0.05 and d < 0, and the other element's one-sided 95% upper bound < 0.01. Thresholds as "
         "registered."
         + (" **SMOKE RUN: labels permuted, repeat 0 fold 0 only; the numbers mean nothing.**" if args.smoke else ""), "",
         ("Check: B's as-observed fold nMSE equals " + "; ".join(f"{k} (max |difference| {v:.1e})" for k, v in check.items())
          + ".") if check else "", "", md_table(Tm), "",
         "**Verdicts (A6.2):** " + "; ".join(f"{NAMES[c]}: **{V[c]}**" for c in CANDS) + ".", "",
         "## A6.3 nMSE per S2 group (descriptive, no rule)", "", md_table(G), "",
         "## New columns kept by RFE (descriptive)", "", md_table(Rt), "",
         "G2 may partly identify sites rather than soil (A6.3)."
         + (" In this dataset G2's 12 non-soil mean columns are the same for every plot (every masked S2 pixel is exactly "
            "0; prep_a6 checks), so its only varying column is the soil-pixel fraction." if ctx["g2_nonsoil_constant"] else "")
         + " B stays the main model for all reliability analyses (A3–A5); a succeeding candidate is an accuracy "
         "variant only.", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"verdicts": V, "check": check, "rule": T.to_dict("records"),
            "summary": "A6.2 rule: " + "; ".join(f"{c} {V[c]}" for c in CANDS) + "; d (cand − B) " + ", ".join(
                f"{r.candidate} {r.element} {X5.fmt(r.diff, 4, True)}" for r in T.itertuples()) + "; RFE new kept " + ", ".join(
                f"{q.model} {q.element} {q.n_new_kept:.1f}" for q in R.groupby(["model", "element"], sort=False)
                .n_new_kept.mean().reset_index().itertuples())}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["rule"], default="rule")
    ap.add_argument("--out", required=True)
    ap.add_argument("--units-dir", default=str(ROOT / "results/v0.9/a6"))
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
    cfg = {"args": vars(args), "version": __version__, **git_info(ROOT), "prereg_tag": "prereg-v1-a6",
           "python": sys.version, "platform": platform.platform(), "folds": ctx["fold_list"],
           "label_permutation_seed": 12345 if args.smoke else None,
           "thresholds": {"improve": IMPROVE, "other": OTHER_MARGIN, "level": LEVEL}, "nb_ratio": X5.RATIO,
           "s2_within_signature": ctx["sig"]}
    an = out / "analysis" / args.stage / time.strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)
    res = stage_rule(args, an, ctx)
    (an / "meta.json").write_text(json.dumps(cfg | {"seconds": round(time.time() - t0, 1), "result": res}, indent=2,
                                             default=str), encoding="utf-8")
    (out / "run_summary.txt").write_text(("SMOKE (labels permuted): " if args.smoke else "") + res["summary"]
                                         + f" | {A.rel(an)}", encoding="utf-8")
    print((an / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
