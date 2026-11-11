# Paper assets: tables and figures produced so far (hv2bench v0.7, 2026-11-11)

Tracked copy of results/v0.7/paper_assets.md (copied 2026-11-11). One change from the source: row T9b's place, by the user's decision of 2026-11-11 (the paper cites the winner table T9 only).

Paper: "Physically Guided, Coverage-Calibrated Estimation of Soil Copper and Zinc from PRISMA and Sentinel-2"
(title fixed in PREREGISTRATION.md, A2). Direction after the A2 pilot (NOT SUCCESS): benchmark + coverage-calibrated
uncertainty + interpretability and robustness analysis (docs/HANDOFF.md, section 6).

How to read this list:

- **File** is relative to the project root. **Source run** is the folder under `runs/` that produced it (its
  `config.json`, `env.json`, `log.txt` and `status.json` hold the command, versions and exit status).
- **Status**: `final` = newest version, numbers will not change unless a new run supersedes it; `pending` = planned,
  not run. Superseded versions are not listed (they stay on disk and are marked in runs/RUNS.md).
- **Place** is a suggestion only (main / supplement); the user decides. A2.3 is the one item whose place is fixed by
  the pre-registration (supplement).
- All numbers come from grouped 5-fold × 3-repeat CV on the 1,876 training plots unless stated. No result uses the
  hidden test labels.

## 1. Benchmark (Phase 0)

| ID | Item | Type | File | Source run | Status | Place |
|---|---|---|---|---|---|---|
| T1 | Main benchmark: all models, six-element score, Cu and Zn nMSE (15 folds) | table | runs/20261031_150634_phase0_final/tables/table1_main_benchmark.csv (.tex) | 20261031_150634_phase0_final | final | main |
| T1b | Significance of T1 (paired tests vs the in-fold winner) | table | runs/20261031_150634_phase0_final/tables/table1_significance.csv | 20261031_150634_phase0_final | final | supplement |
| T2 | Input ablation (PRISMA, S2, airborne, PRISMA + S2) | table | runs/20261031_150634_phase0_final/tables/table2_inputs.csv (.tex) | 20261031_150634_phase0_final | final | main |
| T3 | Leakage decomposition (leaky protocol → grouped, in-fold) | table | runs/20261031_150634_phase0_final/tables/table3_leakage.csv (.tex) | 20261031_150634_phase0_final | final | main |
| T4 | Subgroups (S2 one-pixel / full-mask, PRISMA visibility) | table | runs/20261031_150634_phase0_final/tables/table4_subgroups.csv (.tex) | 20261031_150634_phase0_final | final | supplement |
| T5 | Full leaderboard (every model × input) | table | runs/20261031_150634_phase0_final/tables/table5_full_leaderboard.csv (.tex) | 20261031_150634_phase0_final | final | supplement |
| T6 | Deep-model tuning (untuned vs RS-12) | table | runs/20261031_150634_phase0_final/deep_tuning.md (.csv) | 20261031_150634_phase0_final | final | supplement |
| F1 | nMSE per model | figure | runs/20261031_150634_phase0_final/figures/fig1_nmse_per_model_dc.png (.pdf; _sc = single column) | 20261031_150634_phase0_final | final | main |
| F2 | Robustness to random removal of PRISMA bands | figure | runs/20261031_150634_phase0_final/figures/fig2_band_removal_dc.png (.pdf; _sc) | 20261031_150634_phase0_final | final | supplement |
| F3 | Robustness to brightness scaling, additive noise and removal of one spectral block | figure | runs/20261031_150634_phase0_final/figures/fig3_perturbations_dc.png (.pdf; _sc) | 20261031_150634_phase0_final | final | supplement |
| F4 | Leakage waterfall | figure | runs/20261031_150634_phase0_final/figures/fig4_leakage_waterfall_dc.png (.pdf; _sc) | 20261031_150634_phase0_final | final | main |

Captions: runs/20261031_150634_phase0_final/captions.md. Methods text: methods_benchmark.md in the same folder.

## 2. Coverage-calibrated uncertainty (v0.4.1 in-fold winner)

| ID | Item | Type | File | Source run | Status | Place |
|---|---|---|---|---|---|---|
| T7 | Winner accuracy per fold (Cu 0.538 ± 0.032, Zn 0.374 ± 0.031, score 0.422 ± 0.014) | table | results/v0.4/conformal/accuracy.csv | 20261105_201707_v04_conformal_winner_assemble | final | main (text) |
| T8 | Conformal methods: coverage and width, all methods and subsets (median width) | table | results/v0.4/conformal/table_conformal.md (pooled_coverage.csv) | 20261105_201707_v04_conformal_winner_assemble | final | supplement |
| T9 | **Per-S2-group coverage, CP CIs and mean width: plain / normalised / Mondrian G_S2 CV+, Cu and Zn, 80% and 90%** | table | results/v0.7/conformal_groups/20261111_115545/table.md (table_winner.csv) | 20261111_115545_v07_CONF | final | main |
| T9b | Same for tuned ExtraTrees (repeat 0) and the winner-vs-ExtraTrees pattern comparison | table | results/v0.7/conformal_groups/20261111_115545/table.md (table_et_tuned_r0.csv, pattern_parts.csv, pattern_comparison.csv, group_gap.csv) | 20261111_115545_v07_CONF | final | not cited in the paper (user decision 2026-11-11; kept on disk) |
| T10 | Sampling-budget curve and AUSE | table | results/v0.5/budget/table_budget.md | 20261107_143818_v05_budget | final | main |
| F5 | Sampling-budget curve | figure | results/v0.5/budget/fig_budget.png | 20261107_143818_v05_budget | final | main |

## 3. S2-coverage subpopulation shift (v0.5 Task 4; file names keep the old name "site_shift", A2.2)

| ID | Item | Type | File | Source run | Status | Place |
|---|---|---|---|---|---|---|
| T11 | Train on full-mask, test on one-pixel plots: accuracy, coverage, local recalibration (weighted CV+ not applicable, A1.9) | table | results/v0.5/site_shift/table_site_shift.md | 20261107_153456_v05_site_shift_assemble | final | main |
| F6 | Local recalibration vs number of target plots | figure | results/v0.5/site_shift/fig_site_shift_local.png | 20261107_153456_v05_site_shift_assemble | final | main |
| F7 | Mean spectra of the two S2 groups | figure | results/v0.5/site_shift/fig_site_shift_spectra.png | 20261107_153456_v05_site_shift_assemble | final | supplement |
| T12 | Shift classifier inputs and mask artefacts (AUC 1.000) | table | results/v0.5.1/diagnostics/D1_shift_classifier/table.md | 20261109_101522_v051_D1 | final | supplement |
| T13 | Error decomposition under the shift (bias share, grouped bootstrap) | table | results/v0.5.1/diagnostics/D2_error_decomposition/table.md | 20261109_101449_v051_D2 | final | supplement |
| T14 | Interval coverage, width and Winkler score under the shift | table | results/v0.5.1/diagnostics/D3_interval_widths/table.md | 20261109_101508_v051_D3 | final | supplement |
| T15 | No acquisition metadata; batch proxies vs the S2 group | table | results/v0.5.2/checks/C1_metadata/20261109_102905/table.md | 20261109_102905_v052_C1 | final | supplement |
| T16 | Test-set composition (381 of 1,888 one-pixel; inputs only) | table | results/v0.5.2/checks/C2_test_composition/20261109_103036/table.md | 20261109_103036_v052_C2 | final | supplement |
| T17 | S2-group training-mean baseline | table | results/v0.5.3/A1_group_mean_baseline/20261109_104415/table.md | 20261109_104415_v053_A1 | final | supplement |
| T18 | Between- and within-group skill of the winner and tuned ExtraTrees | table | results/v0.5.3/A2_between_within/20261109_104421/table.md | 20261109_104422_v053_A2 | final | supplement |

## 4. Physical proxies and the bottleneck (negative result, E4 variant 1)

| ID | Item | Type | File | Source run | Status | Place |
|---|---|---|---|---|---|---|
| T19 | Proxy–Cu/Zn signal check on HYPERVIEW2 (Spearman, partial) | table | results/v0.4/proxies/report.md | 20261104_160546_v04_check_proxies | final | supplement |
| T20 | OSSL proxy validation (only OM_vis passes; Fe-oxide mixtures fail) | table | results/v0.5/validation/report.md | 20261107_154342_v05_validate_proxies | final | main |
| T21 | splib07 endmember selection (A1.8) | table | results/v0.5/endmembers/selection.md | 20261107_153738_v05_select_endmembers | final | supplement |
| T22 | Cover and moisture simulation: failure limits, applicability rule | table | results/v0.5/mixing/report.md | 20261107_161329_v05_mixing | final | supplement |
| F8 | Proxy ρ vs cover and moisture | figure | results/v0.5/mixing/fig_mixing_rho.png | 20261107_161329_v05_mixing | final | supplement |
| T23 | Proxy–Cu/Zn table within subgroups | table | results/v0.5/proxies_subgroups/report.md | 20261107_180420_v05_proxies_subgroups | final | supplement |
| T24 | Bottleneck accuracy and non-inferiority (failed: Δ Cu +0.069, Zn +0.073) | table | results/v0.5/bottleneck/table_bottleneck.md | 20261107_202835_v05_bottleneck_assemble | final | main |
| T25 | OM_vis under moisture, gain and offset vs its training range | table | results/v0.5.1/diagnostics/D4_om_vis_moisture/table.md | 20261109_101539_v051_D4 | final | supplement |
| F9 | OM_vis under moisture | figure | results/v0.5.1/diagnostics/D4_om_vis_moisture/fig_om_vis_moisture.png | 20261109_101539_v051_D4 | final | supplement |
| T26 | Moisture attribution, f vs λ·g | table | results/v0.5.2/checks/C5_moisture_attribution/20261109_102938/table.md | 20261109_102938_v052_C5 | final | supplement |

## 5. Robustness and simple-fix transforms

| ID | Item | Type | File | Source run | Status | Place |
|---|---|---|---|---|---|---|
| T27 | Transforms and proxies-as-features: accuracy, non-inferiority | table | results/v0.4/invariant/table_invariant.md | 20261106_225913_v04_invariant_analyse | final | main |
| F10 | Transforms: Δ score under perturbations (v0.4) | figure | results/v0.4/invariant/fig_robustness_delta_score.png | 20261106_225913_v04_invariant_analyse | final | supplement |
| T28 | Item-9 hypotheses table (bottleneck vs CLR and SG derivative) | table | results/v0.5/robustness/table_hypotheses.md | 20261107_222100_v05_robustness_analyse | final | main |
| F11 | Robustness, Cu + Zn, paper names, mean ± SD over 5 folds | figure | results/v0.5.3/A3_cuzn_error_bars/20261109_104429/fig_robustness_v05_cuzn.png | 20261109_104429_v053_A3 | final | main |
| F11b | Robustness, six-element score version | figure | results/v0.5.2/checks/C6_robustness_figure/20261109_102948/fig_robustness_v05_score.png | 20261109_102948_v052_C6 | final | supplement |
| T29 | MARMIT levels m1–m7: parameters, reflectance drop, SMC mapping | table | results/v0.5.2/checks/C3_moisture_levels/20261109_102935/table.md | 20261109_102935_v052_C3 | final | supplement |
| T30 | Kubelka–Munk levels k1–k4 matched to m1–m4 | table | results/v0.6/prep/C_km_levels/20261109_172003/table.md | 20261109_172004_v06_prep_KM | final | supplement |

## 6. Amendment A2 runs (outcome note in PREREGISTRATION.md, "A2 outcome")

| ID | Item | Type | File | Source run | Status | Place |
|---|---|---|---|---|---|---|
| T31 | PRISMA exact-zero bands and winner band picks | table | results/v0.5.2/checks/C4_prisma_zeros/20261109_103027/table.md | 20261109_103028_v052_C4 | final | supplement |
| T32 | A2.3 zero-band sensitivity (mean d Cu −0.004, Zn +0.003), overall and per S2 group | table | results/v0.6/a2/analysis/20261110_232124/summary.md (a23_folds.csv, a23_groups_folds.csv) | 20261110_232116_v06_a2_analyse | final | supplement (fixed by A2.3) |
| T33 | A2.5 MARMIT-EPO pilot (repeat 0): accuracy, held-out moisture loss per part and level; NOT SUCCESS, descriptive | table | results/v0.6/a2/analysis/20261110_232124/summary.md (pilot_summary.csv, pilot_folds.csv, pilot_k.csv) | 20261110_232116_v06_a2_analyse | final | main (descriptive) |
| T34 | A2.8 learning curve (flattened) | table | results/v0.6/a2/analysis/20261110_232124/summary.md (a28_folds.csv) | 20261110_232116_v06_a2_analyse | final | supplement |
| F12 | A2.8 learning curve | figure | results/v0.6/a2/analysis/20261110_232124/a28_learning_curve.png | 20261110_232116_v06_a2_analyse | final | supplement |

Fits behind T32–T34 and F12: runs 20261110_163210_v06_a2_fit_w1, 20261110_163230_v06_a2_fit_w2,
20261110_163250_v06_a2_fit_w3, 20261110_163311_v06_a2_fit_w4 (units in results/v0.6/a2/units/).

## 7. Interpretability (v0.7)

| ID | Item | Type | File | Source run | Status | Place |
|---|---|---|---|---|---|---|
| T35 | **Raw bands picked for Cu and Zn in the in-fold winner fits, mapped to known features; picks by spectral zone** | table | results/v0.7/interpretability/20261111_115548/table.md (table_frequent_picks.csv, zone_summary.csv, band_frequency.csv) | 20261111_115549_v07_BANDS | final | main |
| F13 | **Pick frequency vs wavelength, Cu and Zn** | figure | results/v0.7/interpretability/20261111_115548/fig_band_picks.png (.svg) | 20261111_115549_v07_BANDS | final | main |

## 8. External data inventories (context, no model)

| ID | Item | Type | File | Source run | Status | Place |
|---|---|---|---|---|---|---|
| T36 | OSSL: VisNIR and Mehlich-3 Cu/Zn per dataset (0 samples with both) | table | results/v0.6/prep/D_inventory_ossl/20261110_153549/table.md | 20261110_153549_v06_inventory_OSSL | final | supplement |
| T37 | USGS DS 801, 0–5 cm: sites, Cu/Zn, land cover | table | results/v0.6/prep/D_inventory_ds801/20261110_153543/table.md | 20261110_153544_v06_inventory_DS801 | final | supplement |
| F14 | Cu/Zn distributions: OSSL and DS 801 next to HYPERVIEW2 published quantiles | figure | results/v0.6/prep/D_distributions/20261110_161050/cuzn_distributions.png | 20261110_161050_v06_inventory_PLOT | final | supplement |

## 9. Pending (planned, not run)

| ID | Item | Type | Needs first | Time estimate | Status |
|---|---|---|---|---|---|
| P1 | Cross-sensor test: PRISMA resampled to EnMAP, Sentinel-2 and Landsat-9 bands, refit on repeat 0 (A2.6 design) | table + figure | user approval and an amendment (A2.6 runs only on SUCCESS); the three spectral response functions (HANDOFF open item 3); resampling code; a rule for Landsat-9 (too few bands for the winner's PCA and band picks) | 1.4 h (winner only) to 7.9 h (winner + CLR + SG derivative + augmentation only), wall clock, 4 workers | pending |
| P2 | A2 pilot design on repeats 1–2 (10 more folds per model) | table (T33 with 15 folds) | user approval and an amendment (not covered by A2.5; A2.6 runs only on SUCCESS) | 4.3 h (augmentation only + comparator + winner + CLR) to 10.2 h (all seven models), wall clock, 4 workers | pending |
| P3 | A2.9 LUCAS lab ceiling (PLSR and tuned ExtraTrees on lab VisNIR at PRISMA / S2 bands) | table | LUCAS Heavy Metals file (ESDAC) and the written licence confirmation (A1.2); S2 spectral response functions | ≈ 0.2–1.3 h (results/v0.6/prep/C_estimate_a28_a29/20261110_153654/table.md) | pending |
| P4 | Lobell & Asner (2002) extra moisture test (A2.4, conditional) | table | written data permission | not estimated | pending (optional) |
| P5 | E1 wavelength-aware encoder (A2.7, as in the approved research plan) | table | user's go-ahead; not started | not estimated | pending |
| – | A2.6 full run of MARMIT-EPO | – | – | – | **not planned**: runs only on SUCCESS, and the pilot was NOT SUCCESS |

Time estimates for P1 and P2: results/v0.7/estimates/20261111_115553/table.md (run 20261111_115553_v07_EST), from the
unit times saved by the A2 runs.
