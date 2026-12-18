#!/usr/bin/env python
"""v0.16-a10run steps 5-6: copies of the A10 .md tables to docs/a10/ and docs/a10/A10_report.md.

    python a10_report_v16.py --an results/v0.16/a10/<ts> --rc <recheck folder> --docs docs/a10 --runs <json> --out <folder>

No new statistic. Each table's .md (written by analysis_v16_a10) is rendered again here from its CSV with the same
format (floats to 3 decimals, analysis_v08_a3.md_table) and must be identical text; the recheck folder must report
every check passed. The R4 summary word, the "no better than label-only" cells (A10.1) and the "not available" cells
are read from the CSVs. Nothing in docs/a10 is overwritten (stop if a file exists).
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--an", required=True)
ap.add_argument("--rc", required=True)
ap.add_argument("--docs", required=True)
ap.add_argument("--runs", required=True, help="JSON file: run folders and commits to list in the report")
ap.add_argument("--out", required=True)
a = ap.parse_args()
AN, RC, DOCS, OUT = Path(a.an), Path(a.rc), Path(a.docs), Path(a.out)
OUT.mkdir(parents=True, exist_ok=True)
RUNS = json.loads(Path(a.runs).read_text(encoding="utf-8"))
ORDER = ["r1_methods_vs_label_only", "r1_label_only_interval", "r2_km_swir_only", "r3_known_level", "r3_known_level_per_soil",
         "r4a_summary", "r4a_strata", "r4b_summary_fullmask_5vol", "r4b_detector_thresholds", "r4b_detection", "r4c_scenes",
         "r4d_classifier_exploratory", "r5_budget_wet", "r6_cells", "r6_per_soil_level", "r7_band_rule_per_fold"]


def rcsv(p):
    return pd.read_csv(p, float_precision="round_trip", keep_default_na=False, na_values=[""])


def md(df, digits=3):
    d = df.copy()
    for c in d.columns:
        if pd.api.types.is_float_dtype(d[c]):
            d[c] = d[c].map(lambda x: f"{x:.{digits}f}")
    return A.md_table(d)


# ---- the re-check must have passed, and cover every table
rc = rcsv(RC / "rechecks.csv")
assert rc.passed.all(), "re-check failed"
assert set(ORDER) <= set(rc.table), set(ORDER) - set(rc.table)
assert sorted(p.stem for p in AN.glob("r*.csv")) == sorted(ORDER)
# ---- every .md table = the CSV rendered again
T, same = {}, []
for name in ORDER:
    T[name] = rcsv(AN / f"{name}.csv")
    text = (AN / f"{name}.md").read_text(encoding="utf-8")
    again = f"## {name}\n\n{md(T[name])}\n"
    same.append(dict(table=name, rows=len(T[name]), md_equals_csv=text == again))
SM = pd.DataFrame(same)
SM.to_csv(OUT / "md_vs_csv.csv", index=False)
if not SM.md_equals_csv.all():
    raise SystemExit(f"md differs from CSV: {SM[~SM.md_equals_csv].table.tolist()}")
# ---- derived items
r4 = T["r4b_summary_fullmask_5vol"].iloc[0]
nb = T["r1_methods_vs_label_only"]
nbl = nb[nb.no_better_than_label_only.astype(bool)][["element", "g_s2", "set", "method", "is_ratio_label_only", "ratio_lo", "ratio_hi"]]
na = T["r4a_strata"]
na = na[na.note.notna()]
na_cells = na.groupby(["copy_type"]).size().rename("strata").reset_index()
derived = dict(r4_word=r4.label, r4_median=float(r4.median_share_detected), r4_n=int(r4.n_soils),
               no_better=nbl.to_dict("records"), n_cells_r1=len(nb), not_available=na_cells.to_dict("records"))
(OUT / "derived.json").write_text(json.dumps(derived, indent=1), encoding="utf-8")
# ---- copies of the .md tables (never overwrite)
DOCS.mkdir(parents=True, exist_ok=True)
for name in ORDER + ["table"]:
    dst = DOCS / f"{name}.md"
    if dst.exists():
        raise SystemExit(f"{dst} exists; never overwritten")
for name in ORDER + ["table"]:
    shutil.copyfile(AN / f"{name}.md", DOCS / f"{name}.md")
# ---- report
G = {"s2_full": "full-mask", "s2_1px": "one-pixel"}
L = ["# Amendment A10: results (v0.16-a10run)", "",
     "Registered analysis: PREREGISTRATION.md, Amendment A10 (tag `prereg-v1-a10`). Elements Cu and Zn, 90% intervals, "
     "model B and its saved units. No definition was changed. Every number below was recomputed by an independent "
     f"re-check ({int(rc.passed.sum())}/{len(rc)} checks passed, max |difference| {rc.max_abs_diff.max():.1e}, tolerance 1e-12). "
     "Tables are printed with 3 decimals; the CSVs in the results folder hold the unrounded values.", "",
     "## Summary items", "",
     f"- **R4 summary word (A10.4 b, full-mask, 5 vol%, median over the {derived['r4_n']} laboratory soils):** "
     f"**{derived['r4_word']}** (median share detected {derived['r4_median']:.3f}).",
     f"- **\"No better than label-only\" (A10.1: 95% interval of the interval-score ratio contains or lies above 1):** "
     f"{len(nbl)} of {len(nb)} method x cell x test-set rows."]
if len(nbl):
    L += ["", md(nbl.assign(g_s2=nbl.g_s2.map(G))), ""]
L += ["", "- **Not available.** R4 (a), split unflagged vs flagged (the v0.13 flag rule): the rule needs the outer models' "
      "sigma-hat on each copy. The saved units hold it for MARMIT, K-M and Lobell copies only; Hick copies (A9 units: inner "
      "models only, plus repeat-0 full models on the lab spectra) and SWIR-only K-M copies (R2: inner models only) have no "
      "outer-model prediction, and A10 makes no new prediction. These strata are listed with the note \"not available\":", "",
      md(na_cells), "",
      "- Columns: coverage = share of 90% intervals that contain the label; widths and interval scores in mg/kg; "
      "`_lo` / `_hi` = 95% percentile bootstrap interval (plots within S2 group, 2,000 resamples, seed 200000; R6 over "
      "soils, seed 200002). Interval-score ratio = method / comparator, summed over the same rows.", "",
      "## Run folders and commits", ""]
L += [f"- {k}: {v}" for k, v in RUNS.items()]
L += ["", "## Tables", ""]
heads = {"r1_methods_vs_label_only": "R1 (A10.1). Every A7 method vs the label-only interval",
         "r1_label_only_interval": "R1 (A10.1). The label-only interval itself (as-observed plots)",
         "r2_km_swir_only": "R2 (A10.2). K-M in the SWIR only (>= 1273 nm) next to full-spectrum K-M (reference method)",
         "r3_known_level": "R3 (A10.3). Known moisture level: (a) leave-one-Lobell-soil-out, (b) Lobell -> 28 Hick soils",
         "r3_known_level_per_soil": "R3 (A10.3). Per soil",
         "r4a_summary": "R4 (a) (A10.4 a). Strata with >= 100 copies on both sides, and how many have lower coverage inside / unflagged",
         "r4a_strata": "R4 (a). All strata",
         "r4b_summary_fullmask_5vol": "R4 (b). Pre-specified summary (full-mask, 5 vol%)",
         "r4b_detector_thresholds": "R4 (b). Detector thresholds per outer fold and S2 group",
         "r4b_detection": "R4 (b). Detection, false alarms and coverage of undetected copies",
         "r4c_scenes": "R4 (c). Scene level (2,000 scenes of 50 plots, seed 200001)",
         "r4d_classifier_exploratory": "R4 (d). Exploratory: gradient boosting classifier (real vs MARMIT copies)",
         "r5_budget_wet": "R5 (A10.5). Share of squared log error removed by the 20% of plots with the highest sigma-hat",
         "r6_cells": "R6 (A10.6). Moisture-aware calibration on the 28 Hick soils: cells (median over soils)",
         "r6_per_soil_level": "R6. Per soil and level",
         "r7_band_rule_per_fold": "R7 (A10.7). Band rule per outer fold"}
for name in ORDER:
    body = (AN / f"{name}.md").read_text(encoding="utf-8").split("\n", 2)[2]
    L += [f"### {heads[name]} (`{name}`, {len(T[name])} rows)", "", body.strip(), ""]
rep = DOCS / "A10_report.md"
if rep.exists():
    raise SystemExit(f"{rep} exists; never overwritten")
rep.write_text("\n".join(L) + "\n", encoding="utf-8")
s = f"A10 report: {len(ORDER)} tables, md = CSV for all; R4 word {derived['r4_word']}; no-better rows {len(nbl)}/{len(nb)}"
(OUT / "run_summary.txt").write_text(s + "\n", encoding="utf-8")
print(s)
