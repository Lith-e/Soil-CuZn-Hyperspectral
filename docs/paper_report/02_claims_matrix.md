# 02 Claims–evidence matrix (v0.14 paper report)

Wording strength: **confirmatory** = registered rule with a recorded verdict (PREREGISTRATION.md); verdict words allowed
(MET / NOT MET / PARTIAL). **Registered, descriptive** = registered analysis without a pass/fail rule, or a registered comparator
that was not ruled: estimates, no verdict words. **Descriptive (post hoc)** = v0.12 / v0.13 / other unregistered analyses: estimates
with CIs, no pass/fail, success or "fixes" wording. **Exploratory** = registered as exploratory (A3.3/A3.4, A4).

| # | Claim (PAPER_REPORT.md section) | Figure / table | Source file | Registered or post hoc | Wording allowed |
|---|---|---|---|---|---|
| C1 | Reference CI fully below 0.90 in 35/108 level rows, all full-mask; one-pixel 0.939–0.989; min 0.792 (2.2-1, R3) | refcheck table (Table S-x) | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | post hoc (read of registered intervals) | descriptive |
| C2 | Under-covered copies mostly lie inside the real I_S2 range (2.2-2) | refcheck table | same, col frac_inside_real_1_99 | post hoc | descriptive |
| C3 | Wet-copy predictions stay in the normal range (≤ 0.78% outside); test vs train KS D 0.016 / 0.044 (2.2-3, R4) | shift table / Fig. S | results/v0.12/shift/20261121_141427/{shift_outside_real_range, shift_ks}.csv | post hoc | descriptive |
| C4 | The flag finds out-of-range inputs, not under-covered cases (inside < outside 11/12; flagged > unflagged 10/12) (2.2-4, 2.8) | flag figure (Fig. S-y) | results/v0.13/flags/20261123_101123/{coverage_inside_outside, coverage_flagged_unflagged, false_flag_real_plots}.csv | post hoc (rule chosen after v0.12) | descriptive; counts are DERIVED from saved rows |
| C5 | Full-mask has better accuracy yet its intervals fail (2.2-5) | M-T1 + M-T2 | results/v0.12/metrics/20261121_141336/metrics_summary.csv; results/v0.11/paper/mt2/20261119_230052/table_mt2.csv | metrics post hoc; coverage registered comparator | descriptive |
| C6 | "Silent failure" as the main message (2.2) | M-F3 + C1–C5 | combination of C1–C5 | mostly post hoc | descriptive framing; avoid "proves"; say "we observed" |
| C7 | B accuracy, benchmark ranks (R1) | M-T1 | results/v0.11/paper/mt1/20261119_230050/table_mt1.csv; runs/20261031_150634_phase0_final/tables/table1_significance.csv | benchmark registered (prereg-v1); B's band rule post hoc; Friedman post hoc | confirmatory for the registered NB/Wilcoxon marks; descriptive for ranks and for B |
| C8 | R², RMSE, RPIQ per group (R1) | M-T1 (extra columns) | metrics_summary.csv | post hoc | descriptive |
| C9 | Group R² below pooled R² (except Cu full-mask) (R1) | M-T1 | metrics_summary.csv | post hoc | descriptive; state the exception |
| C10 | Under moisture plain CV+ under-covers everywhere; reference under-covers full-mask, over-covers one-pixel (R2) | M-T2, M-F3 | table_mt2.csv; results/v0.11/paper/mf3/20261119_231413/fig_mf3_data.csv; results/v0.8/a3/analysis/coverage/20261112_155404 | registered runs (A3.1, A7); comparators not ruled | registered, descriptive |
| C11 | Hero caption: full-mask Zn below target across the range; full-mask Cu below target at mild moisture (R2) | M-F3 | fig_mf3_data.csv (point means; no CI in the hero) | registered run; comparator not ruled | descriptive; never "coverage falls at the wet end" |
| C12 | Moisture audit = extrapolation test of a model trained on as-observed imagery (R2) | – | docs/paper/methods.tex 287–290; PREREGISTRATION.md 2269 | design statement | plain statement |
| C13 | σ̂-scaled reference covers ≈0.90 on the top-σ̂ quintile where plain CV+ covers 0.73–0.80 (2.3-3, R5) | conditional-coverage table | results/v0.12/condcov/20261121_140946/condcov_summary.csv; results/v0.13/bins/20261123_101154/ | post hoc | descriptive; not "fixes" |
| C14 | A7a / A7b partial (2 of 4 cells each) (2.3-4, R6) | M-T2, M-T3 | results/v0.10/a7/analysis/rule/20261119_103025/pass_map.csv; PREREGISTRATION.md 2371 | registered (A7.6) | confirmatory: "partial"; name over-covered cells and the interval score (reporting note, PREREGISTRATION.md 2362) |
| C15 | Trade-off effect sizes (coverage diff, width ratio, IS ratio with CIs) (R6) | M-F4 (new) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | post hoc | descriptive; "trade-off", no pass/fail |
| C16 | Worst held-out fold soil 3 in 7 of 8 cells (R6, 2.8) | M-T2 note | pass_map.csv col worst_fold | registered output ("worst fold named after the run", A7.6) | descriptive |
| C17 | Zn full-mask highest I_S2 quintile 0.848 [0.803, 0.887] (R7) | M-F5 | results/v0.10/a7/analysis/rule/20261119_103025/secondary_is2_quintiles.csv | registered secondary, direction stated in advance (A7.7) | registered, descriptive ("in the predicted direction") |
| C18 | SWIR-1 carries 48–72% of the moisture effect (R8, 2.4) | M-T4 | results/v0.11/paper/mt4/20261119_231302/table_mt4.csv | registered exploratory (A4) | exploratory |
| C19 | No registered improvement met its rule (R9) | M-T3 | results/v0.11/paper/mt3/20261119_231259/table_mt3.csv | registered (A2, A5, A6, A7; items 2, 7, 9) | confirmatory verdicts as recorded |
| C20 | Top 20% by σ̂ removes 37% / 44% of squared log error vs 20% random (2.3-5, R10) | M-F6 | results/v0.8/a3/analysis/budget/20261113_094430/table.md | registered (A3.0 h), no threshold | registered, descriptive; say "log scale" |
| C21 | M-F2 copies reproduce B's saved predictions (1.8e-15 mg/kg) (R11) | M-F2 | results/v0.11/paper/mf2/20261119_231307/check_repredict.csv | check | plain statement |
| C22 | Dataset sizes; README swaps train/test counts (2.5) | – | data/HYPERVIEW2/train_gt.csv; test/ file counts; README.md 19–21 | verified from files | plain statement |
| C23 | LUCAS registered analysis not run (no join key) (2.5) | – | results/v0.8/a36/analysis/join/20261113_161315/table.md | registered rule (A3.6: ≥ 1,000 joined) | confirmatory ("not run by the registered rule") |
| C24 | Lobell SMCv is volumetric; ReadMe swaps labels (2.5) | – | PREREGISTRATION.md 2399–2403 | note | plain statement |
| C25 | I_S2 mixes soil type and moisture (2.6, 2.9) | – | results/v0.8/a3/analysis/lobfit/20261113_094438/table.md line 49 | registered (A3.2 V3) | descriptive |
| C26 | Deployment needs moisture information or A7a's width (2.8) | – | follows from C10–C15 | interpretation | discussion wording ("suggests") |
| C27 | 21 Nov "when to trust" correction (2.8) | – | the 21 Nov idea: [UNTRACED]; the correction: C4 | post hoc | descriptive; source of the original idea needed |
| C28 | Organisers refused dates/coordinates on 10 Nov (2.9) | – | [UNTRACED] | – | do not state until a record exists |
| C29 | Abstract numbers | – | as C1, C7, C13, C14/C15, C20 | mixed | as the row each comes from |
