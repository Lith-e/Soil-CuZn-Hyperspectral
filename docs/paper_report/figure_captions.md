# Figure captions, main text (v0.14-figfix, 25 Nov 2026)

Draft captions for the six re-drawn figures, one run per figure. M-F1 and M-F2: block results/v0.14/figfix/20261125_104258/
(runs 20261125_104259, 104303). M-F3 to M-F6: touch-up block results/v0.14/figfix/20261125_110234/ (runs 20261125_110234,
110238, 110242, 110245; they supersede runs 104306, 104310, 104314, 104316). PAPER_REPORT.md is not edited; these captions replace the figure captions
there when the manuscript is assembled. Every number below is read from a saved file. The file is listed under each
caption; numbers marked † are also in that run's `caption_numbers.csv` or `plotted_values.csv`, which re-read the source
and match it to ≤ 1e-12. Coverage values are rounded to 3 decimals, ratios to 2.

Method names (all figures): Plain CV+; Reference (σ̂-scaled) = normalised Mondrian CV+; M1 (moisture-index bins) =
I_S2 bins calibrated on wet copies (A7 output `M1_IS2_W`); A7a; A7b. Registered M1 (I_P bins) is not shown in these
figures (M-T2 only).

---

## Fig. 1 (M-F1). Study overview

**Caption.** Overview of the study. Top: data, model, moisture copies, 90% prediction intervals, evaluation and outputs.
Model B is the benchmark's in-fold configuration without 30 low-signal PRISMA bands; it is fixed for all moisture
analyses. Intervals: plain CV+; the reference method (CV+ scaled by the per-plot spread of the tree predictions, σ̂);
M1, calibrated on wet copies in bins of a moisture index; A7a and A7b, calibrated on per-plot wet copies. Bottom:
pre-registered analyses by date (amendments were added, never changed) and, separately, the post hoc descriptive analyses
(21–23 Nov). Tag names and commits are listed in Supplementary Table S-tags.

**Sources.** results/v0.14/figfix/20261125_104258/mf1/plotted_values.csv (box numbers checked on their source lines:
docs/HANDOFF.md lines 22, 24, 27, 28, 29, 47; 15 configurations = rows of
runs/20261031_150634_phase0_final/tables/table1_main_benchmark.csv); dates from `git for-each-ref refs/tags/prereg-v1*`
(docs/paper_report/prereg_tags.md); post-hoc dates: runs/RUNS.md rows of 2026-11-21 (v12_shift, v12_condcov) and
2026-11-23 (v13_flags).

---

## Fig. 2 (M-F2). Moisture copies of one plot and MARMIT fit error

**Caption.** (a)–(c) PRISMA reflectance of one full-mask training plot as observed (dashed) and its wet copies (light to
dark = drier to wetter); only the 180 bands used by model B are drawn. (a) MARMIT levels m1–m7 (the legend names m1 and
m7; the unlabelled curves between them are m2–m6); (b) Kubelka–Munk levels k1–k4 (unlabelled curves: k2–k3); (c) Lobell transfer copies at 5, 9, 16 and 23 vol% for soil 3 (Ustic Mollisol). Panel (c) shows copies derived
from the plot's spectrum with the fitted transfer factors, not the measured Lobell spectra. The plot (index 1141) was
chosen by a fixed rule: the full-mask plot whose mean as-observed reflectance is closest to the median of the 1,502
full-mask plots. Soil 3 was chosen by a fixed rule: the widest measured moisture range of the four laboratory soils
(2–70 vol%†). (d) Root-mean-square error of the MARMIT fit to the measured wet laboratory spectra (400–2490 nm), per soil,
against the measured soil moisture.

**Sources.** Spectra: results/v0.11/paper/mf2/20261119_231307/spectra_plot.npz (run 20261119_231305_v11_paper_mf2,
re-prediction check 1.8e-15 mg/kg ≤ 1e-12, meta.json there; plot rule and index 1141 in the same meta.json). Copies were
not regenerated in v0.14-figfix, so no new re-prediction was needed. Soil ranges†: results/v0.8/a3/analysis/lobfit/
20261113_094438/a_fit_per_spectrum.csv, column `smc` (soil 1: 2–32, soil 2: 4–58, soil 3: 2–70, soil 4: 5–44 vol%; check
in results/v0.14/figfix/20261125_104258/mf2/caption_numbers.csv). Panel (d): results/v0.11/paper/mf2/20261119_231307/
panel_b_fit_error.csv. Note: the brief said soil 3 spans 0–70 vol%; the saved file gives 2–70 vol%.

---

## Fig. 3 (M-F3). Coverage under simulated moisture (hero figure)

**Caption.** Coverage of 90% intervals of model B on wet copies of the held-out soil (leave-one-soil-out over the four
laboratory soils), by moisture level, for (a) Cu, full-mask; (b) Cu, one-pixel; (c) Zn, full-mask; (d) Zn, one-pixel
plots. Points: mean over the 4 held-out-soil folds; thin vertical bars: range (min–max) over the 4 folds. Left of the
axis break ("as obs."): coverage on the as-observed plots, not joined to the moisture line. For plain CV+ and the reference
it is one value; for M1, A7a and A7b, which have 4 calibration sets (one per held-out soil), the point is the mean over
the 4 sets and a bar shows their range. These ranges are narrow (0.001–0.017†): the bars are drawn, but 11 of the 12 are
shorter than the marker and hidden by it; only M1 in (b) extends beyond its marker. Dashed line: 0.90 target. With the reference method, full-mask Zn is below target
across the moisture range (0.829–0.857†) and full-mask Cu is below target at mild moisture (0.859† at 5 vol%, 0.878† at
9 vol%; 0.901† and 0.905† at 16 and 23 vol%). The wet copies test extrapolation from as-observed imagery: model B was
trained on the delivered spectra, whose field moisture is unknown. M1 and the reference are comparators and were not
ruled; A7a and A7b were ruled "partial" under the pre-registered rule.

**Sources.** Points and fold bars†: results/v0.10/a7/analysis/rule/20261119_103025/coverage_cells.csv (set `heldout`);
the means equal results/v0.11/paper/mf3/20261119_231413/fig_mf3_data.csv (max |diff| 2.2e-16). As observed†: plain CV+
and reference from results/v0.11/paper/mt2/20261119_230052/table_mt2.csv (`_obs`); M1, A7a, A7b from
results/v0.10/a7/analysis/report/20261119_103419/fold_table.csv (set `obs`), min = M-T2 `_obs`, max =
cell_summary.csv `obs_cov_max`. All in results/v0.14/figfix/20261125_110234/mf3/{plotted_values,caption_numbers}.csv; bar
length vs marker size per bar (in points, at print size) in mf3/obs_bar_visibility.csv.
Verdicts: results/v0.10/a7/analysis/rule/20261119_103025/pass_map.csv; status PARTIAL for A7a and A7b in
results/v0.11/paper/mt3/20261119_231259/table_mt3.csv lines 10–11. Extrapolation wording: docs/paper/methods.tex 287–290;
claims C11, C12 in docs/paper_report/02_claims_matrix.md.

---

## Fig. 4 (M-F4). Coverage–width trade-off

**Caption.** Post hoc effect sizes: coverage of the 90% interval against the interval width relative to the reference
method, on (a, b) held-out-soil copies and (c, d) Kubelka–Munk copies, for Cu and Zn. Filled markers: S2 full-mask
plots; open markers: S2 one-pixel plots. Reference, A7a and A7b: coverage = mean over the 4 folds, width ratio = median
over the 4 folds, solid bars = 95% plot-bootstrap intervals. M1 (moisture-index bins): point = mean over the 4 folds on
both axes; dashed bars with end caps = range (min–max) over the 4 folds, not bootstrap intervals. In (c) the M1 full-mask
point is drawn 0.03 to the left of its value (width ratio 0.98) so that it does not hide the reference square. Dashed line: 0.90
target; dotted line: 1.25 × reference width (rule c of the pre-registered A7 rule). The registered verdict is "partial"
for both A7a and A7b. A7a's one-pixel points lie above the target with over-covered folds (fold 97.5% lower bound
> 0.95 in all 4 held-out-soil folds and all 4 Kubelka–Munk calibration sets, for Cu and Zn). Interval-score ratios to the
reference (median over folds; held-out-soil / Kubelka–Munk; lower is better): A7a 1.19 / 1.13 (Cu full-mask), 1.10 / 1.08
(Cu one-pixel), 1.17 / 1.13 (Zn full-mask), 1.06 / 1.07 (Zn one-pixel); A7b 1.01 / 1.02, 0.97 / 0.97, 1.03 / 1.03,
0.92 / 0.94; M1 1.00 / 1.00, 0.94 / 0.93, 1.00 / 1.00, 0.93 / 0.91.

**Sources.** Reference, A7a, A7b points and bootstrap intervals: results/v0.12/tradeoff/20261121_141453/mf4_effect_data.csv
(effect sizes with CIs: tradeoff_effect_sizes.csv in the same folder; bootstrap of run 20261121_141451_v12_tradeoff, not
re-run). M1: results/v0.10/a7/analysis/report/20261119_103419/fold_table.csv (method `M1_IS2_W`). Reference consistency
check before adding M1: the reference recomputed from fold_table.csv as M1 is (mean over 4 folds) equals the saved M-F4
reference point, max |diff| 1.1e-16 ≤ 1e-9 (results/v0.14/figfix/20261125_110234/mf4/ref_consistency_check.csv). The display
shift is recorded in mf4/checks.json (`display_dodge`); plotted_values.csv holds the unshifted value.
Interval-score ratios†: results/v0.11/paper/mt2/20261119_230052/table_mt2.csv columns `_is_ref_ho`, `_is_ref_km`
(rows listed in results/v0.14/figfix/20261125_110234/mf4/caption_numbers.csv). Over-covered folds: same table, columns `_over_ho`, `_over_km` (A7a rows 10, 22:
"1,2,3,4"). The same columns also flag A7a full-mask (Cu "1,2,3,4"; Zn held-out "1,2,4") and the reference for Zn
one-pixel held-out soil ("1,3,4"); the brief asked to name only A7a's one-pixel points. Verdicts: table_mt3.csv lines
10–11 (as Fig. 3).

---

## Fig. 5 (M-F5). Reference coverage by I_S2 quintile

**Caption.** Coverage of the reference method's 90% intervals on the as-observed plots, by quintile of the S2 moisture
index I_S2 within each S2 group (1 = lowest, 5 = highest), for (a) Cu and (b) Zn. Black filled circles: S2 full-mask
(n ≈ 300† plots per bin); grey open squares: S2 one-pixel (n ≈ 75† per bin). Bars: Clopper–Pearson 95% intervals (mean
of the per-repeat bounds over 3 repeats). Dotted line: 0.90 target. Registered secondary analysis (A7.7), descriptive.
I_S2 varies with soil type as well as moisture, so a high quintile does not show that a plot is wet. With about 75 plots
per bin, the one-pixel bins are inconclusive.

**Sources.** results/v0.10/a7/analysis/rule/20261119_103025/secondary_is2_quintiles.csv (all plotted values; n per bin
mean 300.4 and 74.8†, results/v0.14/figfix/20261125_110234/mf5/caption_numbers.csv). A7.7 registered:
PREREGISTRATION.md line 2313; outcome lines 2383–2384 ("one-pixel bins n = 74-75, inconclusive"). I_S2 and soil type:
results/v0.8/a3/analysis/lobfit/20261113_094438/table.md line 49 (Spearman ρ with lab moisture 0.98–1.00 within each
soil, 0.70 pooled); claim C25 in docs/paper_report/02_claims_matrix.md.

---

## Fig. 6 (M-F6). Sampling budget

**Caption.** Share of the total squared error of model B's log-scale predictions that is left when the highest-ranked
plots are sent to the laboratory (their error is set to 0), for (a) Cu and (b) Zn, as-observed plots. Rankings: σ̂ (spread
of the per-tree predictions), the width of the reference method's 90% interval, random order (mean of 200 orders) and
the oracle (true error). Lines: mean over 3 repeats; shaded bands: ± 1 SD over the repeats. Sending the 20% of plots with
the highest σ̂ leaves 0.628† (Cu) and 0.560† (Zn) of the squared error. Ranking by σ̂ and by the reference width gives
nearly identical curves (at 20%: 0.628 vs 0.630† for Cu, 0.560 vs 0.567† for Zn), so the σ̂ line lies under the reference
squares.

**Sources.** results/v0.8/a3/analysis/budget/20261113_094430/budget.csv (rows `repeat == "mean"`, k ≤ 0.5); method
description in table.md line 3 of the same folder (log target space, random = mean of 200 seeded orders, mean ± SD over
3 repeats). Values at k = 0.2†: results/v0.14/figfix/20261125_110234/mf6/caption_numbers.csv (budget.csv rows 532, 609 for σ̂; 477, 554
for the reference width).
