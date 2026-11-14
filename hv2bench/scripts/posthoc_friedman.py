"""POST-HOC, NOT REGISTERED: Friedman test on the final 15-model Phase-0 benchmark (table T1).

    python posthoc_friedman.py --final runs/20261031_150634_phase0_final --out <folder>

Uses the saved fold-level nMSE only. No model is fitted, nothing is predicted, no label file is read.

Readings of open details (written before the run):
  * "The final 15-model benchmark" = the rows of <final>/tables/table1_main_benchmark.csv (one configuration per
    model, PRISMA + S2, grouped 5-fold x 3 repeats). Its winner row is the v0.2 in-fold Hype-Spectral run, not the
    v0.4.1 winner and not model B.
  * The final package holds no fold-level table. The fold-level values are the fold_metrics.csv files of the source
    runs listed in <final>/config.json (builder_config.grouped). They are loaded with the loader and the filters of
    the package builder (scripts/build_phase0_report_v2.load; cv = grouped, PRISMA policy = masked, inputs =
    prisma+s2, subset = all), and the rows of the 15 T1 configurations are kept.
  * Stop rule (the user's): if not all 15 configurations are present on identical folds, nothing is tested and
    the missing ones are reported. Checked here: every configuration has exactly one nMSE per (repeat, fold) and
    target for the same 15 (repeat, fold) cells; the test-fold size n is the same for all configurations in each
    cell; folds.csv of every source run equals <final>/reproducibility/folds.csv; the mean over the 15 folds
    reproduces the T1 means (|difference| <= 1e-9).
  * Test: scipy.stats.friedmanchisquare (Friedman 1937, doi:10.1080/01621459.1937.10503522; tie-corrected
    chi-square approximation, df = k - 1; https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.friedmanchisquare.html),
    one test per target (score, Cu, Zn), blocks = the 15 folds, treatments = the 15 configurations.
    Average rank: rank 1 = lowest nMSE within a fold (ties get the mean rank), averaged over the 15 folds.
  * Limit, stated in the output: the 15 folds are 5 folds x 3 repeats of the same 1,876 plots, so the blocks are
    not independent (shared training plots; every plot is tested once per repeat). The p-value is descriptive.

Writes <out>/{friedman.csv, avg_ranks.csv, checks.json, table.md, meta.json, run_summary.txt}.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from build_phase0_report_v2 import load  # noqa: E402

TARGETS = ["score", "Cu", "Zn"]
T1_MEAN = {"score": "Score mean", "Cu": "Cu nMSE mean", "Zn": "Zn nMSE mean"}
N_MODELS, N_FOLDS = 15, 15


def git_hash():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--final", default="runs/20261031_150634_phase0_final")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    final, out = ROOT / a.final, Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    t1 = pd.read_csv(final / "tables" / "table1_main_benchmark.csv")
    cfg = json.loads((final / "config.json").read_text(encoding="utf-8"))["builder_config"]
    grouped = [ROOT / d for d in cfg["grouped"]]
    fm = load(grouped)
    fm = fm[(fm.cv == "grouped") & (fm.policy == "masked") & (fm.inputs == "prisma+s2") & (fm.subset == "all")]
    fm = fm[fm.config.isin(t1.config) & fm.target.isin(TARGETS)]

    # ------------------------------------------------------------------ stop rule: 15 models on identical folds
    problems = []
    if len(t1) != N_MODELS or t1.config.duplicated().any():
        problems.append(f"T1 has {len(t1)} rows ({t1.config.nunique()} distinct configurations), expected {N_MODELS}")
    cells_ref = None
    for c, run in zip(t1.config, t1.run):
        g = fm[fm.config == c]
        if g.empty:
            problems.append(f"{c}: no fold-level rows found")
            continue
        if set(g.run) != {run}:
            problems.append(f"{c}: fold-level rows come from {sorted(set(g.run))}, T1 names {run}")
        for t in TARGETS:
            gt = g[g.target == t]
            cells = sorted(zip(gt.repeat, gt.fold))
            if len(cells) != N_FOLDS or len(set(cells)) != N_FOLDS or gt.nmse.isna().any():
                problems.append(f"{c} / {t}: {len(cells)} rows, {len(set(cells))} distinct (repeat, fold) cells, "
                                f"{int(gt.nmse.isna().sum())} missing values; expected {N_FOLDS}")
            elif cells_ref is None:
                cells_ref = cells
            elif cells != cells_ref:
                problems.append(f"{c} / {t}: (repeat, fold) cells differ from the first configuration")
    n_cell = fm.groupby(["repeat", "fold"]).n.nunique()
    if (n_cell != 1).any():
        problems.append(f"test-fold size n differs between configurations in {int((n_cell != 1).sum())} cells")
    folds_ref = pd.read_csv(final / "reproducibility" / "folds.csv")
    folds_same = {}
    for run in sorted(set(t1.run)):
        f = ROOT / "runs" / run / "results" / "folds.csv"
        folds_same[run] = bool(f.exists() and pd.read_csv(f).equals(folds_ref))
        if not folds_same[run]:
            problems.append(f"{run}: folds.csv missing or different from the final package's folds.csv")
    mean_diff = {}
    for t in TARGETS:
        m = fm[fm.target == t].groupby("config").nmse.mean()
        d = (t1.set_index("config")[T1_MEAN[t]] - m).abs()
        mean_diff[t] = float(d.max()) if d.notna().all() else float("nan")
        if not (mean_diff[t] <= 1e-9):
            problems.append(f"{t}: fold means do not reproduce the T1 means (largest |difference| {mean_diff[t]})")
    checks = dict(n_configs=int(fm.config.nunique()), cells=cells_ref, folds_csv_equal=folds_same,
                  max_abs_diff_to_T1_means=mean_diff, problems=problems)
    (out / "checks.json").write_text(json.dumps(checks, indent=2, default=str), encoding="utf-8")
    if problems:
        msg = "STOP (post-hoc Friedman, not registered): not all 15 models on identical folds: " + "; ".join(problems)
        (out / "run_summary.txt").write_text(msg, encoding="utf-8")
        print(msg)
        sys.exit(2)
    print(f"checks passed: {N_MODELS} configurations x {N_FOLDS} identical folds; folds.csv equal in "
          f"{len(folds_same)} source runs; T1 means reproduced (max |difference| {max(mean_diff.values()):.1e})")

    # ------------------------------------------------------------------ Friedman test and average ranks
    names = t1.set_index("config").name
    fr_rows, ranks = [], pd.DataFrame({"config": list(t1.config), "model": list(t1.name)})
    for t in TARGETS:
        wide = fm[fm.target == t].pivot(index=["repeat", "fold"], columns="config", values="nmse")[list(t1.config)]
        assert wide.shape == (N_FOLDS, N_MODELS) and not wide.isna().any().any()
        fr = stats.friedmanchisquare(*[wide[c].values for c in wide.columns])
        r = wide.rank(axis=1, method="average")
        fr_rows.append({"target": t, "n_models": wide.shape[1], "n_folds": wide.shape[0], "chi2": fr.statistic,
                        "df": wide.shape[1] - 1, "p": fr.pvalue, "ties_within_a_fold": int((r % 1 != 0).any(axis=1).sum())})
        ranks[f"avg_rank_{t}"] = r.mean(axis=0).reindex(ranks.config).values
        ranks[f"nmse_mean_{t}"] = wide.mean(axis=0).reindex(ranks.config).values
    F = pd.DataFrame(fr_rows)
    ranks = ranks.sort_values("avg_rank_score").reset_index(drop=True)
    F.to_csv(out / "friedman.csv", index=False)
    ranks.to_csv(out / "avg_ranks.csv", index=False)

    lines = ["# POST-HOC, NOT REGISTERED: Friedman test on the final 15-model benchmark (T1)", "",
             f"Source: fold-level nMSE (mg/kg predictions; dimensionless) of the {N_MODELS} configurations of "
             f"{a.final}/tables/table1_main_benchmark.csv, read from the fold_metrics.csv of their source runs "
             f"({', '.join(sorted(set(t1.run)))}). PRISMA + S2, grouped 5-fold × 3 repeats = {N_FOLDS} folds, identical "
             "for all configurations (checks.json). No fit, no prediction, no label file. The winner row is the v0.2 "
             "in-fold Hype-Spectral run (not the v0.4.1 winner, not model B).", "",
             "Test: scipy.stats.friedmanchisquare (Friedman 1937, doi:10.1080/01621459.1937.10503522), one test per "
             "target; blocks = folds, treatments = configurations; df = k − 1.", "",
             "| Target | Models | Folds | χ² | df | p |", "|---|---|---|---|---|---|"]
    for _, r in F.iterrows():
        lines.append(f"| {r.target} | {r.n_models} | {r.n_folds} | {r.chi2:.2f} | {r.df} | {r.p:.2e} |")
    lines += ["", "## Average rank per model (1 = lowest nMSE in a fold; mean over the 15 folds)", "",
              "| Model | Configuration | Score | Cu | Zn |", "|---|---|---|---|---|"]
    for _, r in ranks.iterrows():
        lines.append(f"| {names[r.config]} | {r.config} | {r.avg_rank_score:.2f} | {r.avg_rank_Cu:.2f} | {r.avg_rank_Zn:.2f} |")
    lines += ["", "Limits: the 15 folds are 5 folds × 3 repeats of the same 1,876 plots, so the blocks are not "
              "independent (shared training plots; every plot is tested once per repeat) and the p-values are "
              "descriptive. The test says only that the configurations do not all rank alike; it does not say which "
              "pairs differ (the paired tests against the in-fold winner are in table1_significance.csv). Post-hoc: "
              "run after the benchmark results were known, not in PREREGISTRATION.md.", ""]
    (out / "table.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "meta.json").write_text(json.dumps(dict(
        label="POST-HOC, NOT REGISTERED", final=a.final, git=git_hash(), scipy=scipy.__version__,
        pandas=pd.__version__, numpy=np.__version__, python=sys.version, time=time.strftime("%Y-%m-%dT%H:%M:%S"),
        source_runs=sorted(set(t1.run))), indent=2), encoding="utf-8")
    best = {t: ranks.sort_values(f"avg_rank_{t}").iloc[0] for t in TARGETS}
    summary = ("POST-HOC, NOT REGISTERED: Friedman, 15 models x 15 folds (saved fold nMSE of T1): " + "; ".join(
        f"{r.target}: chi2 {r.chi2:.2f}, df {r.df}, p {r.p:.2e}" for _, r in F.iterrows())
        + "; best average rank: " + ", ".join(f"{t} {best[t].model} {best[t][f'avg_rank_{t}']:.2f}" for t in TARGETS)
        + " | blocks are not independent (5 folds x 3 repeats); descriptive")
    (out / "run_summary.txt").write_text(summary, encoding="utf-8")
    print("\n".join(lines))
    print(summary)


if __name__ == "__main__":
    main()
