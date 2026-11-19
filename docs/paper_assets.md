# Paper assets: tables and figures produced so far (hv2bench v0.7, 2026-11-11; extended 2026-11-17)

**Update of 2026-11-17:** sections 10 (A3, A4, post-hoc, A5, A6 and the S2 mask-zero check; IDs T38–T60, F15), 11 (map of
the proposed main-text list to these assets) and 12 (proposed place of every other asset) were added. The **Place**
column of sections 1–8 is the v0.7 suggestion of 11 Nov 2026 and is **superseded by sections 11 and 12** (a proposal; the
user decides). Section 9 rows P3 and P4 were brought up to date. Nothing was run for this update.

**Update of 2026-11-19:** section 13 records the user's decisions on the four open items (docs/HANDOFF.md §6 item 6),
the **updated main-text map (it supersedes section 11)**, the items moved to the supplement, and the new tables and
figures made from saved outputs (hv2bench/scripts/paper_v11.py; results/v0.11/paper/). A7 assets added as T61–T62.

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
| P3 | A2.9 LUCAS lab ceiling (PLSR and tuned ExtraTrees on lab VisNIR at PRISMA / S2 bands) | table | LUCAS Heavy Metals file (ESDAC) and the written licence confirmation (A1.2); S2 spectral response functions | ≈ 0.2–1.3 h (results/v0.6/prep/C_estimate_a28_a29/20261110_153654/table.md) | **not run by the registered rule** (2026-11-13: the LUCAS file has no point identifier or coordinates; 0 joined samples; A3.6 / T53) |
| P4 | Lobell & Asner (2002) extra moisture test (A2.4, conditional) | table | written data permission | not estimated | **done as A3.5** (permission 10 Nov 2026; T43–T45, T48) |
| P5 | E1 wavelength-aware encoder (A2.7, as in the approved research plan) | table | user's go-ahead; not started | not estimated | pending |
| – | A2.6 full run of MARMIT-EPO | – | – | – | **not planned**: runs only on SUCCESS, and the pilot was NOT SUCCESS |

Time estimates for P1 and P2: results/v0.7/estimates/20261111_115553/table.md (run 20261111_115553_v07_EST), from the
unit times saved by the A2 runs.

## 10. Assets added 2026-11-17: A3, A4, post-hoc, A5, A6 (model B unless stated)

Paths are under `results/v0.8/a3/analysis/` unless the row gives another. Each output folder is pinned to the run that
wrote it. The deviation-6 re-runs of 13 Nov 2026 (17:30–17:34) left byte-identical second folders for budget, lobfit,
lobell and top3 (runs 20261113_173034, _173044, _173100, _173416); they are **not** the pinned source.

| ID | Item | Type | File | Source run | Status |
|---|---|---|---|---|---|
| T38 | A3.0 (f) accuracy of B per fold (Cu 0.534 ± 0.032, Zn 0.372 ± 0.029) and A3.8 (a) moisture table of B and the repeat-0 models | table | tables/20261112_155401/table.md (accuracy_folds.csv, moisture_table.csv) | 20261112_155359_v08_a3_tables | final |
| T39 | A3.1 coverage and width under simulated moisture (MARMIT m1–m7, K-M k1–k4), 4 conformal methods × S2 group, 80% and 90% | table | coverage/20261112_155404/table.md (coverage_mean.csv) | 20261112_155402_v08_a3_coverage | final |
| T40 | A3.2 index validation (I_P not validated, I_P2 fails, I_S2 holds) | table | index/20261112_155439/table.md | 20261112_155437_v08_a3_index | final |
| T41 | A3.3 / A3.4 on Kubelka–Munk (exploratory: Cu met, Zn not met at 90%; no flag set) | table | calib/20261112_155821/table.md | 20261112_155820_v08_a3_calib | final, exploratory |
| T42 | A3.0 (h) sampling-budget curve of B and AUSE | table | budget/20261113_094430/table.md (budget.csv, ause.csv) | 20261113_094429_v08_a3_budget | final |
| F15 | A3.0 (h) sampling-budget curve of B | figure | budget/20261113_094430/fig_budget.png | 20261113_094429_v08_a3_budget | final |
| T43 | A3.5 (a) MARMIT and K-M fits to measured wet Lobell spectra; transfer factors; V3 index values | table | lobfit/20261113_094438/table.md (a_fit_per_spectrum.csv, transfer_factors.npz) | 20261113_094436_v08_a3_lobfit | final |
| T44 | A3.5 (b), (c) prediction drift and interval width on Lobell spectra (direct and transfer) | table | lobell/20261113_095915/table.md | 20261113_095914_v08_a3_lobell | final |
| T45 | A3.5 follow-up: per-plot change and coverage / width by S2 group on the transfer copies | table | lobdesc/20261113_102420/table.md | 20261113_102418_v08_a3_lobdesc | final, descriptive |
| T46 | A3.3 / A3.4 on E_Lob (exploratory; rule not met) and coverage by Lobell moisture level for 5 methods | table | elob/20261113_102254/table.md (coverage_by_level.csv) | 20261113_102253_v08_a3_elob | final, exploratory |
| T47 | Band check for the direct route (bands 227–229 reach no model) | table | bands/20261113_102615/table.md | 20261113_102614_v08_a3_bands | final |
| T48 | E_Lob coverage by S2 group with plot bootstrap (reference method and plain CV+, 5 / 9 / 16 / 23 vol%) | table | lobboot/20261113_105619/table.md (table_bootstrap.csv, bootstrap_coverage.csv) | 20261113_105617_v08_a3_lobboot | final, descriptive |
| T49 | A3.7 reliance analysis (15 zones; thresholds single out no zone) | table | reliance/20261113_110119/table.md | 20261113_110117_v08_a37_reliance | final |
| T50 | A3.7 follow-up: top-3 zone counts | table | top3/20261113_111513/table.md | 20261113_111511_v08_a37_top3 | final, descriptive |
| T51 | A4 Shapley split of the whole-spectrum moisture effect over six band groups (exploratory) | table | results/v0.8/a4/analysis/shapley/20261113_115607/table.md (shapley_mean.csv, table_m4.csv, table_lob23.csv) | 20261113_115605_v08_a4_shapley | final, exploratory |
| T52 | Post-hoc tail diagnostic, not registered: residual vs scale growth per S2 group and condition (reference method) | table | diag/20261113_120445/table.md (diag_by_condition.csv, per_plot.parquet) | 20261113_120444_v08_a3_diag | final, post hoc |
| T53 | A3.6 / A2.9 LUCAS join check (0 joined; not run by the rule) | table | results/v0.8/a36/analysis/join/20261113_161315/table.md (+ hash/20261113_161249, inventory/20261113_161254) | 20261113_161315_v08_a36_join (+ 20261113_161249_v08_a36_hash, 20261113_161254_v08_a36_inventory) | final |
| T54 | Post-hoc Friedman test on T1 (not registered; winner row = v0.2 in-fold run) | table | runs/20261114_104813_posthoc_friedman_phase0/results/table.md | 20261114_104813_posthoc_friedman_phase0 | final, post hoc |
| T55 | Multi-element diagnostic (unregistered, exploratory): label correlations, oracle on true B/Fe/S/Mn labels, residual correlations | table | results/v0.9/diag_multielement/20261114_152615/table.md (step2_oracle_summary.csv) | 20261114_152613_v09_diag_multielement | final, exploratory |
| T56 | A5.3 rule: F1 "no SWIR-1" and F2 "block PCA" NOT MET | table | results/v0.9/a5/analysis/rule/20261116_144952/table.md (rule_table.csv) | 20261116_144941_v09_a5_rule | final |
| T57 | A5.4 descriptive: coverage by S2 group (B, F1, F2; E_KM, E_Lob, bootstrap) and MARMIT damage | table | results/v0.9/a5/analysis/secondary/20261116_145004/table.md | 20261116_145001_v09_a5_secondary | final, descriptive |
| T58 | A6.2 rule (G1, G2 NOT MET), A6.3 per S2 group, RFE new columns | table | results/v0.9/a6/analysis/rule/20261116_181942/table.md (rule_table.csv, group_nmse.csv, rfe_table.csv) | 20261116_181940_v09_a6_rule | final |
| T59 | S2 masked-pixel zero check (inputs only): every masked S2 pixel is 0 (29,096 / 29,096); PRISMA keeps values | table | runs/20261117_094825_a6_s2_mask_zero_check/results/table.md (check.json) | 20261117_094825_a6_s2_mask_zero_check | final |
| T60 | Deviation-6 check: re-runs byte-identical to the originals | table | results/v0.8/dev6/analysis/compare/20261113_173537/table.md | 20261113_173537_v08_dev6_compare | final |

Outcome notes for all of these are in PREREGISTRATION.md (A3 outcome parts 1 and 2, A5 outcome, A6 outcome); T52, T54
and T55 are described in docs/HANDOFF.md §5 (no outcome note).

## 11. Proposed main text (user's list of 2026-11-17) mapped to assets

"To make" means new table or figure code that reads only the saved outputs named here (no fit, no prediction, no
change to any analysis). Main-text IDs carry the prefix M- to avoid clashing with the asset IDs above.

| Item | Source assets | Pinned run folder(s) | Exists / to make |
|---|---|---|---|
| M-T1 Benchmark, condensed, + model B row | T1 (+ T54 ranks); B row from T38 | 20261031_150634_phase0_final; 20261112_155359_v08_a3_tables (+ 20261114_104813_posthoc_friedman_phase0) | **to make** (condense table1_main_benchmark.csv; add B from accuracy_folds.csv). Caveat: T1's winner row is the **v0.2** in-fold run (Cu 0.536), not the v0.4.1 winner (T7, Cu 0.538) nor B (Cu 0.534); the caption must say which rows are which. B has no six-element score. |
| M-T2 Coverage under moisture by method × S2 group | T39 (MARMIT, K-M; 4 methods), T48 (E_Lob bootstrap; reference and plain CV+) | 20261112_155402_v08_a3_coverage; 20261113_105617_v08_a3_lobboot | **to make** (condensed table from coverage_mean.csv and table_bootstrap.csv; both exist as long tables) |
| M-T3 All improvement attempts and ceiling tests, with registered status | T33 (A2 pilot), T34 (A2.8), T55 (multi-element oracle), T56 (A5), T58 (A6); T59 for the G2 footnote | 20261110_232116_v06_a2_analyse; 20261114_152613_v09_diag_multielement; 20261116_144941_v09_a5_rule; 20261116_181940_v09_a6_rule; 20261117_094825_a6_s2_mask_zero_check | **to make** (one row per attempt from the saved CSVs; status column: registered NOT SUCCESS / NOT MET / exploratory). Not in the proposed list but also improvement attempts: T24 (E4 bottleneck, NI failed) and T27 / T28 (transforms); **user's call** whether they become rows. |
| M-T4 Shapley split (A4) | T51 | 20261113_115605_v08_a4_shapley | **exists** (table.md, table_m4.csv, table_lob23.csv); may need condensing |
| M-F1 Study overview diagram | none (design figure) | none | **to make** (drawn; no data) |
| M-F2 Dry vs wet spectra (MARMIT, K-M, Lobell transfer) + MARMIT fit to measured spectra | T29, T30 (levels), T43 (fit parameters, transfer factors) | 20261109_102935_v052_C3; 20261109_172004_v06_prep_KM; 20261113_094436_v08_a3_lobfit | **to make; not purely from saved outputs.** The wet copies are not saved, only their predictions: panel (a) needs the registered MARMIT / K-M transform re-applied to a saved dry spectrum (deterministic, no fit), and panel (b) the saved fit parameters evaluated on the raw Lobell spectra. Two decisions for the user: (1) is that allowed under "saved outputs only"; (2) does showing Lobell spectra in a figure fit the permission ("do not redistribute"; docs/HANDOFF.md §9); *unverified*, ask S. Jacquemoud |
| M-F3 Coverage vs moisture level per S2 group and method | T39 (m/k levels × 4 methods × group), T48 (E_Lob by group) | 20261112_155402_v08_a3_coverage; 20261113_105617_v08_a3_lobboot | **to make** (line plot from coverage_mean.csv and bootstrap_coverage.csv) |
| M-F4 Tail diagnostic (post hoc) | T52 | 20261113_120444_v08_a3_diag | **to make** (from diag_by_condition.csv / per_plot.parquet); labelled post hoc, not registered |
| M-F5 Shapley bars | T51 | 20261113_115605_v08_a4_shapley | **to make** (bars from shapley_mean.csv) |
| M-F6 Sampling-budget curve | F15 (T42) | 20261113_094429_v08_a3_budget | **exists** (fig_budget.png; restyle only if needed). Not F5 (v0.5, winner) |

## 12. Proposed place of every other asset (2026-11-17; user decides)

| ID | Place | Reason |
|---|---|---|
| T1b | supplement | significance of T1; M-T1 carries the ranks |
| T2 | supplement | input ablation; one sentence in the text |
| T3, F4 | supplement | leakage decomposition; protocol point cited in Methods |
| T4 | supplement | winner-era subgroups; B's per-group results are in M-T2 / T58 |
| T5 | supplement | full leaderboard behind M-T1 |
| T6 | supplement | deep-model tuning detail |
| F1 | supplement | same numbers as M-T1 |
| F2, F3 | supplement | perturbation robustness of the benchmark, not the moisture story |
| T7 | supplement | v0.4.1 winner accuracy; B replaces it as main model |
| T8 | supplement | conformal methods under the winner; T39 does this for B |
| T9 | supplement | winner per-S2-group coverage; superseded for the main text by T39 under B |
| T9b | drop | user decision of 2026-11-11 (not cited) |
| T10, F5 | drop | winner budget curve; superseded by B's curve (F15 / T42) |
| T11, F6 | supplement | S2-group shift with local recalibration; the main text carries the group split via M-T2 / M-F3 |
| F7 | supplement | mean spectra of the S2 groups |
| T12 | supplement | shift classifier (AUC 1.000 from mask artefacts); context for T59 |
| T13, T14 | supplement | error and interval decomposition under the shift |
| T15, T16 | supplement | metadata and test composition checks |
| T17, T18 | supplement | group-mean baseline and between / within skill |
| T19 | supplement | proxy–Cu/Zn signal check |
| T20 | supplement | OSSL proxy validation; proxy route closed after A2 |
| T21 | drop | endmember selection, method detail of the closed proxy route |
| T22, F8 | supplement | proxy failure limits under cover and moisture |
| T23 | drop | repeats T19 within subgroups; closed route |
| T24 | supplement | bottleneck NI failed (E4 v1); or a row in M-T3 (user's call) |
| T25, F9 | drop | OM_vis under moisture; closed route |
| T26 | supplement | moisture attribution, supports the simulation method |
| T27 | supplement | simple-fix transforms NI; or a row in M-T3 (user's call) |
| F10 | drop | v0.4 version superseded by F11 |
| T28 | supplement | item-9 hypotheses table |
| F11 | supplement | robustness Cu + Zn |
| F11b | drop | six-element score version; the paper uses Cu and Zn |
| T29, T30 | supplement | MARMIT and K-M level definitions (also feed M-F2) |
| T31 | supplement | zero bands; defines B's dropped bands |
| T32 | supplement | fixed by A2.3 |
| T33 | supplement (full) | condensed in M-T3 |
| T34, F12 | supplement | learning curve; condensed in M-T3 |
| T35, F13 | supplement | winner band picks; B's interpretability is A3.7 / A4 |
| T36 | supplement | OSSL has 0 samples with VisNIR and Cu/Zn (why no external lab test) |
| T37, F14 | drop | DS 801 inventory and distributions; not used in any analysis |
| T38 | supplement (moisture table) | accuracy part feeds M-T1 |
| T39 | supplement (full) | condensed in M-T2 / M-F3 |
| T40 | supplement | I_P not validated, which makes A3.3 / A3.4 exploratory |
| T41 | supplement | exploratory A3.3 / A3.4 on K-M |
| T42 | supplement (table) | figure is M-F6 |
| T43 | supplement (table) | feeds M-F2 |
| T44, T45 | supplement | Lobell drift / width and S2-group follow-up |
| T46 | supplement | exploratory E_Lob rule; coverage by level |
| T47 | supplement | band check, one line in Methods |
| T48 | supplement (full) | condensed in M-T2 / M-F3 |
| T49, T50 | supplement | A3.7 reliance and top-3 counts |
| T51 | main (M-T4, M-F5) | the A4 Shapley split itself |
| T52 | supplement (table) | figure is M-F4 |
| T53 | supplement | why A3.6 / A2.9 was not run |
| T54 | supplement | Friedman ranks behind M-T1 |
| T55 | supplement (full) | condensed in M-T3 |
| T56 | supplement (full) | condensed in M-T3 |
| T57 | supplement | A5.4 descriptive coverage and MARMIT damage |
| T58 | supplement (full) | condensed in M-T3 |
| T59 | supplement | explains why G2 was not evaluable as intended |
| T60 | drop | process check; recorded in PREREGISTRATION.md (deviation 6) |
| P1, P2, P5 | drop | not run (P1, P2 need amendments; P5 not started) |
| P3 | drop | not run by the registered rule; reported via T53 |
| P4 | n/a | done as A3.5 (T43–T45, T48) |

## 13. Writing phase, 19 Nov 2026: decisions, main-text map, new assets

### 13.1 Decisions on the open items of docs/HANDOFF.md §6 item 6 (user, 19 Nov 2026)

| # | Item | Decision | Applied |
|---|---|---|---|
| 1 | M-F2 wet copies | Regenerate the wet copies from the saved transform / fit parameters, **figure only**. The plot is chosen by a fixed rule: the full-mask plot with the median dry mean reflectance (repeat 0). Check: re-predict the recomputed copies with B and match the saved predictions to ≤ 1e-12 mg/kg; stop if not. | Rule as coded (paper_v11.py docstring, stage mf2): mean of the as-observed PRISMA spectrum over B's 180 input bands; the plot closest to the median over the 1,502 full-mask plots (ties: lowest index) = **sample 1141**, repeat-0 fold 1. Check **passed**: 28 conditions (as observed, MARMIT m1–m7, K-M k1–k4, 16 Lobell-transfer levels), Cu and Zn, largest difference **1.8e-15 mg/kg** (check_repredict.csv). |
| 2 | Lobell spectra in a figure | Until the permission holder confirms, panel (b) shows the MARMIT fit error by moisture level, **not raw spectra**. | Panel (b) = MARMIT fit RMSE (400–2490 nm) against SMCv per soil (a_fit_per_spectrum.csv). Panel (a), third part, shows the HYPERVIEW2 plot multiplied by the saved Lobell transfer factors (derived, not raw Lobell spectra); **open question for the user** whether that is within the permission too. |
| 3 | T24, T27, T28 in M-T3 | Rows only if PREREGISTRATION.md gives them a rule **and** a verdict; otherwise one "exploratory" row pointing to the supplement. | **T24: row** (rule: items 2 and 7; verdict: A2.1, PREREGISTRATION.md lines 249–254: no κ non-inferior). **T28: row** (rule: item 9, tie band 0.02; verdict: A2.1, lines 255–267). **T27: exploratory row** (parameters fixed in item 8, lines 68–72, but no verdict is written anywhere in PREREGISTRATION.md; checked by search for the transform and proxies-as-features names). |
| 4 | M-T1 rows | B row = "Model B (used in all moisture analyses)", Cu 0.534 / Zn 0.372; winner row = "best benchmark configuration (v0.2 in-fold run)", Cu 0.536; v0.4.1 (0.538) to the supplement. | As decided; the v0.4.1 numbers are named in the table note only. |

### 13.2 Main text (supersedes section 11)

| Item | Content | Source (pinned) | State |
|---|---|---|---|
| M-T1 | Benchmark, condensed: B row + 15 configurations; Cu, Zn nMSE, score, significance marks, Friedman mean ranks | runs/20261031_150634_phase0_final (T1); runs/20261114_104813_posthoc_friedman_phase0 (T54); results/v0.8/a3/analysis/tables/20261112_155401 (T38) | **made**: results/v0.11/paper/mt1/20261119_230050 (run 20261119_230041_v11_paper_mt1) |
| M-T2 | Coverage under moisture, 90%, element × S2 group × {plain CV+, reference, M1 with I_S2 on W_s, registered M1, A7a, A7b}: as observed; held-out-soil fold range; K-M range; width / ref; interval score / ref; over-covered marks; A7.6 cell verdict | results/v0.10/a7/analysis/report/20261119_103419 (T62); results/v0.10/a7/analysis/rule/20261119_103025 (T61) | **made**: results/v0.11/paper/mt2/20261119_230052 (run 20261119_230050_v11_paper_mt2) |
| M-T3 | Registered improvement attempts and ceiling tests, incl. A7a / A7b "partial"; T24 and T28 rows, T27 exploratory row, T55 not registered; descriptive row names, internal ID in the last column, status legend | T24, T28, T33, T34, T56, T58 (+ T59), T61, T55, T27 | **made**: results/v0.11/paper/mt3/20261119_231259 (run 20261119_231258_v11_paper_mt3; earlier runs 20261119_230053, 20261119_230227 superseded) |
| M-T4 | A4 Shapley split, condensed: shares of VIS, SWIR-1, S2-VNIR (share ≥ 10% in any column) + "other three" + whole-spectrum Δ nMSE; Cu, Zn × MARMIT m4, Lobell 23 vol%; all test plots | T51 | **made**: results/v0.11/paper/mt4/20261119_231302 (run 20261119_231300_v11_paper_mt4); full table T51 to the supplement |
| M-F1 | Study overview diagram: Data → Model B → Moisture copies → Intervals → Evaluation → Outputs; pre-registration strip (9 tags, names and dates from git) | none (design figure) | **made**: results/v0.11/paper/mf1/20261119_231410 (run 20261119_231409_v11_paper_mf1; first run 20261119_231302 superseded) |
| M-F2 | (a) dry vs wet spectra of one plot: MARMIT m1–m7, K-M k1–k4, Lobell transfer (16 copies); (b) MARMIT fit error by moisture level | T29, T30, T43; models / units of B r0f1 | **made**: results/v0.11/paper/mf2/20261119_231307 (run 20261119_231305_v11_paper_mf2; earlier runs 20261119_230111, 20261119_230229 superseded, layout only) |
| M-F3 | Hero: coverage vs held-out moisture level, by S2 group and method (plain CV+, reference, M1 with I_S2, A7a, A7b) | T61 (coverage_cells.csv; aggregation of analysis_v10_a7.hero) | **made** (restyled, 7.16 in, no title, colours / markers as M-F4): results/v0.11/paper/mf3/20261119_231413 (run 20261119_231412_v11_paper_mf3; first run 20261119_231338 superseded) |
| M-F4 | Coverage vs relative width per method × S2 group (× element), held-out soil; median and fold range | T62 (fold_table.csv) | **made**: results/v0.11/paper/mf4/20261119_230304 (run 20261119_230302_v11_paper_mf4; first run 20261119_230103 superseded: line labels added) |
| M-F5 | Reference coverage by I_S2 quintile per S2 group (A7.7, descriptive) | T61 (secondary_is2_quintiles.csv) | **made**: results/v0.11/paper/mf5/20261119_231342 (run 20261119_231341_v11_paper_mf5; earlier runs 20261119_230108, 20261119_230305 superseded, layout only) |
| M-F6 | Sampling-budget curve of B | F15 (T42) | exists |

Figure format: vector PDF + PNG 300 dpi, 7.16 in (M-F2, M-F4) and 3.5 in (M-F5) wide, 8 pt, no titles inside.

### 13.3 Moved to the supplement (19 Nov 2026)

| Asset | Was | Now |
|---|---|---|
| T52 tail diagnostic (post hoc) | M-F4 in section 11 | supplement (table and any figure) |
| T51 Shapley bars | M-F5 in section 11 | supplement (the table stays in the main text as M-T4) |
| A7 MARMIT-only check (A7a_M, A7b_M; in T61 / T62) | – | supplement |
| Per-fold A7 tables (fold_coverage.csv, fold_table.csv, coverage_cells.csv) | – | supplement |

### 13.4 Assets added

| ID | Item | Type | File | Source run | Status |
|---|---|---|---|---|---|
| T61 | A7 rule: coverage per cell, fold and level; pass map; width ratio; I_S2 quintiles; hero figure | table + figure | results/v0.10/a7/analysis/rule/20261119_103025/table.md (pass_map.csv, fold_coverage.csv, coverage_cells.csv, secondary_is2_quintiles.csv, hero_coverage_vs_level.png) | 20261119_103021_v10_a7_rule | final |
| T62 | A7 reporting-note items: interval score / ref, width / as-observed ref, over-covered folds, worst fold | table | results/v0.10/a7/analysis/report/20261119_103419/report.md (cell_summary.csv, fold_table.csv) | 20261119_103417_v10_a7_report | final |

### 13.5 Second round (19 Nov 2026, user's instruction "Fixes and the remaining main-text items")

- M-T3: rows renamed descriptively (e.g. "Concept-bottleneck model", "MARMIT augmentation pilot", "Remove SWIR-1",
  "Within-plot S2 statistics", "Moisture-robust conformal: max score over states / spread in the scale"); the
  internal ID (E4 v1, A2.8, A5 F1, A6 G1, A7a, ...) with the asset ID is the last column; registered status words kept;
  legend: NOT MET / NOT SUPPORTED / NOT SUCCESS = registered rule not met; FLATTENED = learning-curve criterion;
  PARTIAL = rule met in some cells only; EXPLORATORY = no registered rule or verdict.
- M-T4 rule for "top zones" (set before looking at the table output, fixed in code): a band group is shown if its share
  is ≥ 10% in at least one of the four columns (Cu / Zn × MARMIT m4 / Lobell 23 vol%), the rest pooled. Result: VIS,
  SWIR-1, S2-VNIR shown; NIR, SWIR-2, S2-SWIR pooled. Full A4 table (T51; per S2 group, per soil) to the supplement.
- M-F1, M-F3 made; M-F2 and M-F5 layout fixed. All main-text items of §13.2 now exist.
