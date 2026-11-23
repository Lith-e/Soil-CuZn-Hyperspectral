#!/usr/bin/env python
"""v0.13: read-only check of the REFERENCE method at 90% per S2 group x element x copy type x moisture level (23 Nov 2026).
POST HOC, DESCRIPTIVE. No refit, no new prediction, no rule, no threshold.

    python refcheck_v13.py --out results/v0.13/refcheck [--smoke]

Sources: saved A7 intervals (Lobell, K-M); MARMIT reference intervals assembled from saved predictions by the unchanged
flags_v13.interval_table (not saved as a table by v0.13); outer-model sigma-hat as in flags_v13.load_sd; real 1-99% I_S2 range read
from results/v0.13/flags/20261123_101123/p99_thresholds.csv; Table A read from results/v0.13/bins/20261123_101154.

Readings: the reference does not depend on the held-out soil, so MARMIT and K-M use the calibration of fold 1 (identity over the 4
folds is checked); a Lobell level is evaluated in the fold of its own soil. n = plots per repeat. Coverage, Clopper-Pearson 95% bounds,
median width and median sigma-hat are computed per repeat, then averaged over repeats. Copies of a plot across repeats are not
independent. Checks (STOP on failure): inside-range fractions equal the saved v0.13 values; Lobell and K-M coverage equal the saved
A7 coverage_cells.csv. --smoke permutes the labels, repeat 0: code check only.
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
import analysis_v08_a3 as A  # noqa: E402
import analysis_v10_a7 as AV  # noqa: E402
import descriptive_v12 as D  # noqa: E402
import flags_v13 as F  # noqa: E402
from run_conformal import git_info  # noqa: E402

ROOT = A.ROOT
FLAGS = ROOT / "results/v0.13/flags/20261123_101123"
BINS = ROOT / "results/v0.13/bins/20261123_101154"
TOL = 1e-12
NOTE = "POST HOC, DESCRIPTIVE, read-only. No refit, no new prediction, no rule or threshold; no pass/fail claim."
KEYS = ["repeat", "fold", "element", "level", "sample_index"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    F.need([FLAGS / "p99_thresholds.csv", FLAGS / "flag_rates_by_level.csv", BINS / "table_A_ci_below_090.csv",
            F.A7_RULE / "coverage_cells.csv"])
    an = Path(args.out) / time.strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)

    ctx = AV.setup(argparse.Namespace(smoke=args.smoke, out=str(F.A7_DIR)))
    ctx["smoke"] = args.smoke
    CI, g, levels = ctx["CI"], ctx["g_s2"], ctx["levels"]
    SD = F.load_sd(levels, len(g))
    P = pd.read_csv(FLAGS / "p99_thresholds.csv")
    P = P[P.quantity == "I_S2"].set_index("g_s2")
    iv, worst_km = F.interval_table(ctx)
    iv = iv[iv.method == "ref"].copy()

    parts = []
    for fam in ("moisture", "km"):
        d = iv[iv.family == fam].sort_values(KEYS + ["heldout"])
        base = d[d.heldout == 1]
        for s in (2, 3, 4):
            o = d[d.heldout == s]
            if not (np.array_equal(base[KEYS].to_numpy(), o[KEYS].to_numpy()) and np.array_equal(base["cov"].to_numpy(), o["cov"].to_numpy())
                    and np.nanmax(np.abs(base.w.to_numpy() - o.w.to_numpy())) <= TOL):
                F.stop(f"{fam}: reference differs between held-out folds 1 and {s}")
        parts.append(base)
    lob = iv[iv.family == "lob"]
    if not (lob.level.map(AV.soil_of) == lob.heldout).all():
        F.stop("a Lobell level is outside the fold of its own soil")
    parts.append(lob)
    d = pd.concat(parts, ignore_index=True)
    sig = np.empty(len(d))
    smp, rep = d.sample_index.to_numpy(), d.repeat.to_numpy()
    for (fam, l, t), ix in d.groupby(["family", "level", "element"], sort=False).indices.items():
        sig[ix] = SD[(fam, l, t)][rep[ix], smp[ix]]
    d["sigma"] = sig

    q = (d.groupby(["family", "level", "g_s2", "element", "repeat"], sort=False)
         .agg(n=("cov", "size"), k=("cov", "sum"), w=("w", "median"), s=("sigma", "median")).reset_index())
    if q.groupby(["family", "level", "g_s2", "element"]).n.nunique().max() != 1:
        F.stop("n differs between repeats")
    q["cov"] = q.k / q.n
    q["lo"], q["hi"] = F.cp(q.k, q.n)
    S = q.groupby(["family", "level", "g_s2", "element"], sort=False).agg(
        n=("n", "first"), n_repeats=("n", "size"), coverage=("cov", "mean"), ci_lo=("lo", "mean"), ci_hi=("hi", "mean"),
        median_width_mgkg=("w", "mean"), median_sigma_hat=("s", "mean")).reset_index()
    frac = []
    for x in S.itertuples():
        v = CI[(x.family, x.level)]["I_S2"][g == x.g_s2]
        frac.append(float(((v >= P.loc[x.g_s2, "P1"]) & (v <= P.loc[x.g_s2, "P99"])).mean()))
    S["frac_inside_real_1_99"] = frac
    S.insert(0, "copy_type", S.family.map(F.COPY))
    S["ci_entirely_below_090"] = S.ci_hi < 0.90

    saved = pd.read_csv(FLAGS / "flag_rates_by_level.csv")
    saved = saved[saved.copy_type.isin(F.T_NAME)].drop_duplicates(["copy_type", "level", "g_s2", "element"])
    m = S.merge(saved[["copy_type", "level", "g_s2", "element", "share_inside_real_1_99"]], on=["copy_type", "level", "g_s2", "element"], validate="1:1")
    if len(m) != len(S):
        F.stop("rows do not match the saved v0.13 flag table")
    worst_frac = float((m.frac_inside_real_1_99 - m.share_inside_real_1_99).abs().max())
    if worst_frac > TOL:
        F.stop(f"inside-range fractions differ from the saved values by {worst_frac:.2e}")
    worst_cov = None
    if not args.smoke:
        C = pd.read_csv(F.A7_RULE / "coverage_cells.csv")
        C = C[(C.method == "ref") & (((C.set == "heldout")) | ((C.set == "km") & (C.heldout == 1)))]
        c = S[S.family.isin(["lob", "km"])].merge(C[["element", "g_s2", "level", "coverage"]], on=["element", "g_s2", "level"],
                                                  suffixes=("", "_saved"), validate="1:1")
        if len(c) != int(S.family.isin(["lob", "km"]).sum()):
            F.stop("rows do not match the saved A7 coverage cells")
        worst_cov = float((c.coverage - c.coverage_saved).abs().max())
        if worst_cov > TOL:
            F.stop(f"coverage differs from the saved A7 cells by {worst_cov:.2e}")

    order = {"marmit": 0, "km": 1, "lobell": 2}
    lv = {l: i for i, l in enumerate(list(A.M_ALL) + list(A.K_ALL) + levels)}
    S = S.assign(a=S.copy_type.map(order), b=S.level.map(lv)).sort_values(["g_s2", "element", "a", "b"]).drop(columns=["a", "b", "family"])
    S.to_csv(an / "reference_by_level.csv", index=False)
    TA = pd.read_csv(BINS / "table_A_ci_below_090.csv")
    TA.to_csv(an / "table_A_bins_20261123_101152.csv", index=False)
    L = ["# Reference method at 90% by moisture level (v0.13)" + (" - PERMUTED LABELS, NOT A RESULT" if args.smoke else ""), "", NOTE, "",
         "n = plots per repeat; coverage, Clopper-Pearson 95% bounds, median width (mg/kg) and median sigma-hat (log scale) are means over "
         "repeats. MARMIT copies are not held out from the calibration of A7a/A7b, but the reference is calibrated on as-observed plots only.",
         "", "## Reference by level", "", D.md(S), "", "## The 5 Table A bins (run 20261123_101152)", "", D.md(TA), ""]
    (an / "report.md").write_text("\n".join(L), encoding="utf-8")
    summary = (f"refcheck{' (PERMUTED LABELS)' if args.smoke else ''}: {len(S)} reference rows; {int(S.ci_entirely_below_090.sum())} with CI below 0.90; "
               f"inside-range check {worst_frac:.1e}; A7 coverage check {worst_cov if worst_cov is None else format(worst_cov, '.1e')}; K-M interval check {worst_km:.1e}")
    meta = {"args": vars(args), **git_info(ROOT), "note": NOTE, "permuted_labels": bool(args.smoke), "seconds": round(time.time() - t0, 1),
            "sources": [F.rel(FLAGS), F.rel(BINS), F.rel(F.A7_RULE / "intervals.parquet"), F.rel(F.A3 / "units"), F.rel(F.A3 / "lob_units")],
            "check_inside_max_diff": worst_frac, "check_a7_coverage_max_diff": worst_cov, "check_km_k1_max_diff": worst_km, "summary": summary}
    (an / "meta.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    (Path(args.out) / "run_summary.txt").write_text(summary + f" | {F.rel(an)}", encoding="utf-8")
    print(summary, "|", F.rel(an), flush=True)


if __name__ == "__main__":
    main()
