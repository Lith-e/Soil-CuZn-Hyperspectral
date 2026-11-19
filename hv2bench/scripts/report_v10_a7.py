#!/usr/bin/env python
"""v0.10: A7 reporting items of the note of 19 Nov 2026 (PREREGISTRATION.md, "A7 reporting note"). Read-only.

Reads one finished analysis folder of analysis_v10_a7.py (intervals.parquet, fold_coverage.csv, width_ratio.csv,
pass_map.csv, secondary_is2_quintiles.csv) and writes a NEW folder <out>/<timestamp>/ with report.md and CSVs.
No fit, no prediction, no change to the A7.6 rule or to the analysis outputs.

    python report_v10_a7.py --analysis results/v0.10/a7/analysis/rule/<stamp> --out results/v0.10/a7/analysis/report

Readings (fixed before the reporting script is run on real labels):
  cell            element x S2 group; reported per set "heldout" (held-out-soil copies) and "km" (K-M copies), per
                  held-out-soil fold s (1-4), and summarised over the 4 folds by the median (the form of rule (c)).
  (i)  is_ratio   mean interval score (Gneiting & Raftery 2007, mg/kg, as saved per row) of the method divided by the
                  reference's mean interval score on the same rows (same element, fold, set, S2 group, repeats, plots,
                  copies).
  (ii) w_obs      median width (mg/kg) of the method over its rows of the cell, fold and set, divided by the reference's
                  median width on the as-observed test plots of the same element and S2 group (family "obs"; the
                  reference does not depend on the fold, which analysis_v10_a7 asserts).
  (iii) over      a fold is "over-covered" if the lower bound of its 97.5% plot-bootstrap interval (fold_coverage.csv,
                  ci_lo) is > 0.95; the cell lists those folds per set. Descriptive, not part of the rule.
  worst fold      as analysis_v10_a7.pass_map: the held-out soil with the lowest held-out-soil fold coverage.
  diagnostic map  rules (a)-(c) applied to every method (analysis_v10_a7.pass_map with all methods). Only A7a and A7b
                  are ruled (A7.6); the other rows are diagnostic.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v10_a7 as M  # noqa: E402
from analysis_v08_a3 import md_table  # noqa: E402
from run_conformal import git_info  # noqa: E402

OVER = 0.95
SETS = ("heldout", "km")


def fold_extras(iv):
    """Per element x method x fold x set x S2 group: mean interval score, ratio to the reference, median width and its
    ratio to the reference's as-observed median width."""
    iv = iv[iv.family.isin(["lob", "km", "obs"])].copy()
    iv["set"] = iv.family.map({"lob": "heldout", "km": "km", "obs": "obs"})
    keys = ["element", "method", "heldout", "set", "g_s2"]
    a = iv.groupby(keys).agg(iscore=("iscore", "mean"), median_width=("w", "median"), n=("w", "size")).reset_index()
    ref = a[a.method == "ref"][["element", "heldout", "set", "g_s2", "iscore", "n"]].rename(
        columns={"iscore": "iscore_ref", "n": "n_ref"})
    a = a.merge(ref, on=["element", "heldout", "set", "g_s2"], how="left")
    assert (a.n == a.n_ref).all(), "method and reference must cover the same rows"
    a["is_ratio"] = a.iscore / a.iscore_ref
    obs = iv[(iv.method == "ref") & (iv.set == "obs")]
    for (t, g), d in obs.groupby(["element", "g_s2"]):
        per = d.groupby("heldout").w.median()
        assert np.allclose(per.values, per.values[0]), "reference as observed must not depend on the fold"
    w_obs = obs.groupby(["element", "g_s2"]).w.median().rename("w_ref_obs").reset_index()
    a = a.merge(w_obs, on=["element", "g_s2"], how="left")
    a["w_obs_ratio"] = a.median_width / a.w_ref_obs
    return a.drop(columns=["n_ref"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--analysis", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    src = Path(args.analysis)
    out = Path(args.out) / time.strftime("%Y%m%d_%H%M%S")
    out.mkdir(parents=True, exist_ok=False)
    meta_src = json.loads((src / "meta.json").read_text(encoding="utf-8"))
    iv = pd.read_parquet(src / "intervals.parquet")
    F = pd.read_csv(src / "fold_coverage.csv")
    Wd = pd.read_csv(src / "width_ratio.csv")
    P = pd.read_csv(src / "pass_map.csv")

    X = fold_extras(iv)
    T = F.merge(X, on=["element", "method", "heldout", "set", "g_s2"], how="left", validate="one_to_one")
    T = T.merge(Wd[["element", "method", "heldout", "set", "g_s2", "width_ratio"]],
                on=["element", "method", "heldout", "set", "g_s2"], how="left")
    T["over_covered"] = T.ci_lo > OVER
    assert T.iscore.notna().all() and T.w_obs_ratio.notna().all()
    T.to_csv(out / "fold_table.csv", index=False)

    # per-cell summary over the 4 folds
    rows = []
    for (meth, t, g), d in T[T.set.isin(SETS + ("obs",))].groupby(["method", "element", "g_s2"], sort=False):
        r = dict(method=meth, element=t, g_s2=g)
        for st in SETS + ("obs",):
            q = d[d.set == st].sort_values("heldout")
            pre = {"heldout": "ho", "km": "km", "obs": "obs"}[st]
            r[f"{pre}_cov_min"], r[f"{pre}_cov_max"] = q.coverage.min(), q.coverage.max()
            r[f"{pre}_w_ref"] = q.width_ratio.median()
            r[f"{pre}_w_obs"] = q.w_obs_ratio.median()
            r[f"{pre}_is_ratio"] = q.is_ratio.median()
            r[f"{pre}_iscore"] = q.iscore.median()
            r[f"{pre}_over_folds"] = ",".join(str(s) for s in q[q.over_covered].heldout) or "-"
        ho = d[d.set == "heldout"].sort_values("coverage").iloc[0]
        r["worst_fold"], r["worst_cov"], r["worst_ci"] = int(ho.heldout), ho.coverage, f"[{ho.ci_lo:.3f}, {ho.ci_hi:.3f}]"
        rows.append(r)
    S = pd.DataFrame(rows)
    S.to_csv(out / "cell_summary.csv", index=False)

    M.RULED = tuple(M.METHODS)
    Pd, vd = M.pass_map(F, Wd)
    Pd.to_csv(out / "pass_map_all_methods_diagnostic.csv", index=False)

    f3 = lambda x: f"{x:.3f}"                                   # noqa: E731
    def cov_ci(r):
        return f"{r.coverage:.3f} [{r.ci_lo:.3f}, {r.ci_hi:.3f}]" + (" OVER" if r.over_covered else "")

    per = T[T.set.isin(SETS)].copy()
    per["cov (97.5% CI)"] = per.apply(cov_ci, axis=1)
    per = per[["method", "element", "g_s2", "set", "heldout", "cov (97.5% CI)", "verdict_ok", "worst_slab", "width_ratio",
               "w_obs_ratio", "iscore", "is_ratio"]]
    for c in ("worst_slab", "width_ratio", "w_obs_ratio", "iscore", "is_ratio"):
        per[c] = per[c].map(f3)
    order = list(M.METHODS)
    per["_o"] = per.method.map(order.index)
    per = per.sort_values(["element", "g_s2", "set", "heldout", "_o"]).drop(columns="_o")

    L = [f"# A7 report items (note of 19 Nov 2026){' — PERMUTED LABELS (smoke)' if meta_src['smoke'] else ''}", "",
         f"Source: {src.as_posix()} (git {meta_src['git']['git_hash'][:7]}, repeats {meta_src['reps']}); "
         f"report git {git_info(M.ROOT)['git_hash'][:7]}. Over-covered: fold 97.5% CI lower bound > {OVER} (descriptive).",
         "", "## Registered pass map (A7.6; A7a and A7b only)", "", md_table(P), "",
         "Verdict: " + "; ".join(f"{m}: **{v}**" for m, v in meta_src["verdict"].items()), "",
         "## Cell summary (median over the 4 folds; coverage min-max over folds)", "", md_table(S), "",
         "## Per cell and fold: coverage with 97.5% CI, width / reference (same copies), width / reference as observed, "
         "interval score (mg/kg) and its ratio to the reference", "", md_table(per), "",
         "## Diagnostic only: rules (a)-(c) applied to every method (only A7a and A7b are ruled)", "", md_table(Pd), "",
         "Diagnostic verdicts: " + "; ".join(f"{m}: {v}" for m, v in vd.items()), ""]
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out / "meta.json").write_text(json.dumps(dict(source=str(src), source_meta=meta_src, git=git_info(M.ROOT), over=OVER),
                                              indent=1), encoding="utf-8")
    print(f"report written: {out}")


if __name__ == "__main__":
    main()
