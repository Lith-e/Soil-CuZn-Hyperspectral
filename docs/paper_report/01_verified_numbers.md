# 01 Verified numbers (v0.14 paper report, step 1)

Every number the report uses was looked up in a saved output by `code/report_v14.py --stage verify`
(run runs/20261124_163828_v14_report_verify; output results/v0.14/report/20261124_163607/verified_numbers.csv). Nothing was
recomputed from predictions. **MATCH** = the stored value, rounded to the decimals of the expected value, equals it.
**DERIVED** = a count over saved rows (the count itself is not stored as a number; e.g. "11 of 12"); the rows it counts are named.
**STORED** = no expected value was given; the stored value is recorded for the report.

## Result: 122 checks, 1 MISMATCH, 0 in an accuracy or coverage headline number

### MISMATCH (reported, not fixed)

| ID | Quantity | Expected | Stored | File, location | Run |
|---|---|---|---|---|---|
| 2.out.s2_full.min | lowest share of wet copies outside the real 1–99% I_S2 range, full-mask | 60% | **59.47%** (Lobell-transfer set; MARMIT 70.8%, K-M 98.0%) | results/v0.12/shift/20261121_141427/shift_outside_real_range.csv, row I_S2 / s2_full / lobell, col frac_outside_real_1_99 = 0.5946654 | 20261121_141426_v12_shift |

Reading: rounding (0.595 → "60%" when rounded half-up at 0.5; 59% at integer precision). This is a covariate-shift number, not an
accuracy or coverage headline, so the stop rule does not apply. **The report uses "59–98%"** (or 59.5–98.0%).

### Notes on matches that need care in the text

- **R² pooled vs group.** Zn: both groups below pooled (0.608 and 0.545 < 0.629); Cu one-pixel below (0.235 < 0.466); **Cu
  full-mask is above pooled (0.505 > 0.466)**. "Group R² < pooled R²" is therefore not true for every cell (see gaps list).
- **Two nMSE definitions.** M-T1 gives the mean over the 15 fold nMSEs (B: Cu 0.534, Zn 0.372). metrics_summary.csv gives nMSE
  pooled over the 5 folds of a repeat, mean of 3 repeats (B: Cu 0.534, Zn 0.371). The paper should use M-T1's for the benchmark and
  say which one the group rows use.
- **RMSE units.** RMSE is in mg/kg (Cu 0.332, Zn 1.238 pooled): the labels are small (Mehlich-3 extractable values,
  docs/HANDOFF.md §2). RPIQ = IQR / RMSE.
- **Full-mask Zn minimum (refcheck).** 0.7918 at s3v16; s3v9 is 0.7925, so both print as 0.792. Name s3v16 only with 4 decimals or
  say "0.792 (soil 3, 9 and 16 vol%)".
- **Budget numbers are in log space** (squared error of the log prediction; table.md header,
  results/v0.8/a3/analysis/budget/20261113_094430/table.md line 3). 37% / 44% = 1 − 0.628 / 1 − 0.560 (σ̂ ranking, k = 20%,
  mean of 3 repeats); random 20% removes 20.0% / 19.9%.
- **"11 of 12" and "10 of 12"** (v0.13 flags, reference method) are DERIVED counts over the saved rows of
  coverage_inside_outside.csv and coverage_flagged_unflagged.csv (pairs by element × S2 group × copy type). They are not stated in
  the saved report.md.
- **One-pixel refcheck range** 0.9385–0.9893 → "0.939–0.989" (MATCH at 3 dp).

## Summary by block (values as stored)

| Block | Values | Source | Status |
|---|---|---|---|
| Model B accuracy | R² Cu 0.466 / 0.505 / 0.235, Zn 0.629 / 0.608 / 0.545 (pooled / full-mask / one-pixel); RMSE mg/kg Cu 0.332 / 0.329 / 0.343, Zn 1.238 / 1.232 / 1.259; RPIQ Cu 1.51 / 1.52 / 1.16, Zn 2.02 / 1.70 / 2.22; nMSE (pooled per repeat) Cu 0.534 / 0.494 / 0.759, Zn 0.371 / 0.383 / 0.328; n 1,876 / 1,502 / 374 | results/v0.12/metrics/20261121_141336/metrics_summary.csv | R², n MATCH; others STORED |
| M-T1 nMSE | B Cu 0.534 ± 0.032, Zn 0.372 ± 0.029; best configuration (v0.2) Cu 0.536 ± 0.034, Zn 0.375 ± 0.031; v0.4.1 Cu 0.538 (mean of 15 rows of results/v0.4/conformal/accuracy.csv) | results/v0.11/paper/mt1/20261119_230050/table_mt1.csv | MATCH |
| Covariate shift | KS D (test vs train, I_S2) 0.016 full-mask, 0.044 one-pixel (p 0.99, 0.83); wet copies outside real I_S2 1–99%: full-mask 59.5–98.0%, one-pixel 41.0–69.7%; predictions outside the real range ≤ 0.78% | results/v0.12/shift/20261121_141427/{shift_ks, shift_outside_real_range}.csv | MATCH except 59.5 (above) |
| Reference by level | 35 of 108 rows with CP 95% CI fully below 0.90, all full-mask; one-pixel 0.939–0.989; full-mask Zn min 0.792 (s3v16); width ratio (least vs most in-range level) > 1 in 23 of 24 series, 1.01–1.43; exception full-mask Cu, Lobell soil 2, 0.97 | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | MATCH (ratios DERIVED, equal to sentences.md) |
| M-F5 | Zn full-mask highest I_S2 quintile 0.848 [0.803, 0.887] | results/v0.10/a7/analysis/rule/20261119_103025/secondary_is2_quintiles.csv | MATCH |
| A7 registered | A7a 2 of 4 cells pass; A7b 2 of 4 → both "partial"; worst held-out fold soil 3 in 7 of 8 cells | pass_map.csv (same folder) | MATCH |
| A7a/A7b vs reference (post hoc, 95% plot bootstrap) | see table below | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | STORED (point values equal the A7 report, 6.7e-16) |
| v0.13 flags | P99: full-mask I_S2 0.0858, σ̂ Cu 0.2278, Zn 0.5040; one-pixel I_S2 −0.0891, σ̂ Cu 0.2207, Zn 0.3596. Real-plot flag rate train 1.96–2.13%, test 1.89–2.15%. Wet-copy flag rate MARMIT 8.7–100%, K-M 12.1–100%, Lobell 0.8–100%. Reference coverage inside real range 0.725–0.975, outside 0.855–0.985; outside > inside in 11/12; flagged > unflagged in 10/12 | results/v0.13/flags/20261123_101123/ | MATCH (counts DERIVED) |
| Conditional coverage | 156 bins; Table A 5 bins (CI fully below 0.90); Table B 31 bins; minimum per method: plain CV+ 0.734 [0.686, 0.779] (Zn full-mask, top σ̂ quintile), reference 0.835 [0.707, 0.923] (Cu one-pixel, top σ̂ quintile), A7a 0.861 [0.771, 0.925], A7b 0.816 [0.685, 0.910]; empty bin: Zn lowest predicted-value quintile edge 3.6217 mg/kg vs lowest one-pixel Zn prediction 3.7351 | results/v0.12/condcov/20261121_140946/condcov_summary.csv; results/v0.13/bins/20261123_101154/ | MATCH |
| Top σ̂ quintile, as observed (contribution 3) | full-mask Cu: plain CV+ 0.796 [0.748, 0.839] vs reference 0.900 [0.862, 0.930] (n ≈ 322); full-mask Zn: 0.734 [0.686, 0.779] vs 0.894 [0.858, 0.924] (n ≈ 370); one-pixel Cu: 0.770 [0.633, 0.875] vs 0.835 [0.707, 0.923] (n ≈ 53) | condcov_summary.csv, by sigma_hat, quintile 5 | STORED |
| Sampling budget | top 20% by σ̂ removes 37.2% (Cu) / 44.0% (Zn) of the squared log error; random 20.0% / 19.9% | results/v0.8/a3/analysis/budget/20261113_094430/table.md | MATCH |
| Dataset | 1,876 training plots (train_gt.csv rows), 1,888 test plots (PRISMA and S2 files); train full-mask 1,502 / one-pixel 374; test 1,507 / 381 | data/HYPERVIEW2/; results/v0.12/shift/20261121_141427/report.md | MATCH. The README states the reverse (1,888 training, 1,876 test; data/HYPERVIEW2/README.md lines 19–21): the README swaps them |

### A7a / A7b against the reference (post hoc, descriptive; 95% plot-bootstrap CI)

| Element | S2 group | Copies | Method | Coverage diff | Width ratio | Interval-score ratio |
|---|---|---|---|---|---|---|
| Cu | full-mask | held-out soil | A7a | +0.092 [+0.081, +0.102] | 1.424 [1.423, 1.426] | 1.191 [1.151, 1.228] |
| Cu | full-mask | held-out soil | A7b | −0.036 [−0.040, −0.032] | 0.907 [0.906, 0.908] | 1.006 [0.995, 1.016] |
| Cu | one-pixel | held-out soil | A7a | +0.023 [+0.016, +0.030] | 1.144 [1.141, 1.147] | 1.097 [1.079, 1.118] |
| Cu | one-pixel | held-out soil | A7b | −0.015 [−0.019, −0.011] | 0.933 [0.932, 0.935] | 0.966 [0.954, 0.978] |
| Zn | full-mask | held-out soil | A7a | +0.130 [+0.118, +0.142] | 1.701 [1.699, 1.703] | 1.172 [1.121, 1.234] |
| Zn | full-mask | held-out soil | A7b | −0.043 [−0.047, −0.038] | 0.886 [0.885, 0.887] | 1.029 [1.018, 1.041] |
| Zn | one-pixel | held-out soil | A7a | +0.008 [+0.005, +0.012] | 1.089 [1.086, 1.091] | 1.062 [1.045, 1.079] |
| Zn | one-pixel | held-out soil | A7b | −0.036 [−0.046, −0.028] | 0.823 [0.820, 0.825] | 0.923 [0.882, 0.968] |

K-M rows: tradeoff_effect_sizes.csv (same pattern). MARMIT caveats: MARMIT copies are part of the A7a/A7b calibration set
(A7.3), so MARMIT test copies are not held out for A7a/A7b, and A7b on MARMIT test copies was never predicted (PREREGISTRATION.md
line 2429). The MARMIT-only sensitivity (A7a_M, A7b_M) is in the A7 outcome (line 2382) and goes to the supplement.

## All checks

Generated from verified_numbers.csv (`code/append_tables.py`).

| id | quantity | expected | stored | status | file | where | run |
|---|---|---|---|---|---|---|---|
| 1.R2.Cu.all | Model B R2 Cu all | 0.466 | 0.465753 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/all, col R2_mean | 20261121_141335_v12_metrics |
| 1.RMSE.Cu.all | Model B RMSE_mgkg_mean Cu all (pooled per repeat) |  | 0.3321 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/all, col RMSE_mgkg_mean | 20261121_141335_v12_metrics |
| 1.RPIQ.Cu.all | Model B RPIQ_mean Cu all (pooled per repeat) |  | 1.5058 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/all, col RPIQ_mean | 20261121_141335_v12_metrics |
| 1.nMSE.Cu.all | Model B nMSE_mean Cu all (pooled per repeat) |  | 0.5338 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/all, col nMSE_mean | 20261121_141335_v12_metrics |
| 1.n.Cu.all | n plots Cu all | 1876 | 1876 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | col n | 20261121_141335_v12_metrics |
| 1.R2.Cu.s2_full | Model B R2 Cu s2_full | 0.505 | 0.50543 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/s2_full, col R2_mean | 20261121_141335_v12_metrics |
| 1.RMSE.Cu.s2_full | Model B RMSE_mgkg_mean Cu s2_full (pooled per repeat) |  | 0.3291 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/s2_full, col RMSE_mgkg_mean | 20261121_141335_v12_metrics |
| 1.RPIQ.Cu.s2_full | Model B RPIQ_mean Cu s2_full (pooled per repeat) |  | 1.5191 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/s2_full, col RPIQ_mean | 20261121_141335_v12_metrics |
| 1.nMSE.Cu.s2_full | Model B nMSE_mean Cu s2_full (pooled per repeat) |  | 0.4941 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/s2_full, col nMSE_mean | 20261121_141335_v12_metrics |
| 1.n.Cu.s2_full | n plots Cu s2_full | 1502 | 1502 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | col n | 20261121_141335_v12_metrics |
| 1.R2.Cu.s2_1px | Model B R2 Cu s2_1px | 0.235 | 0.235384 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/s2_1px, col R2_mean | 20261121_141335_v12_metrics |
| 1.RMSE.Cu.s2_1px | Model B RMSE_mgkg_mean Cu s2_1px (pooled per repeat) |  | 0.3435 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/s2_1px, col RMSE_mgkg_mean | 20261121_141335_v12_metrics |
| 1.RPIQ.Cu.s2_1px | Model B RPIQ_mean Cu s2_1px (pooled per repeat) |  | 1.1646 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/s2_1px, col RPIQ_mean | 20261121_141335_v12_metrics |
| 1.nMSE.Cu.s2_1px | Model B nMSE_mean Cu s2_1px (pooled per repeat) |  | 0.7588 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Cu/s2_1px, col nMSE_mean | 20261121_141335_v12_metrics |
| 1.n.Cu.s2_1px | n plots Cu s2_1px | 374 | 374 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | col n | 20261121_141335_v12_metrics |
| 1.R2.Zn.all | Model B R2 Zn all | 0.629 | 0.628766 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/all, col R2_mean | 20261121_141335_v12_metrics |
| 1.RMSE.Zn.all | Model B RMSE_mgkg_mean Zn all (pooled per repeat) |  | 1.2378 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/all, col RMSE_mgkg_mean | 20261121_141335_v12_metrics |
| 1.RPIQ.Zn.all | Model B RPIQ_mean Zn all (pooled per repeat) |  | 2.0198 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/all, col RPIQ_mean | 20261121_141335_v12_metrics |
| 1.nMSE.Zn.all | Model B nMSE_mean Zn all (pooled per repeat) |  | 0.3706 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/all, col nMSE_mean | 20261121_141335_v12_metrics |
| 1.n.Zn.all | n plots Zn all | 1876 | 1876 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | col n | 20261121_141335_v12_metrics |
| 1.R2.Zn.s2_full | Model B R2 Zn s2_full | 0.608 | 0.607607 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/s2_full, col R2_mean | 20261121_141335_v12_metrics |
| 1.RMSE.Zn.s2_full | Model B RMSE_mgkg_mean Zn s2_full (pooled per repeat) |  | 1.2324 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/s2_full, col RMSE_mgkg_mean | 20261121_141335_v12_metrics |
| 1.RPIQ.Zn.s2_full | Model B RPIQ_mean Zn s2_full (pooled per repeat) |  | 1.7042 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/s2_full, col RPIQ_mean | 20261121_141335_v12_metrics |
| 1.nMSE.Zn.s2_full | Model B nMSE_mean Zn s2_full (pooled per repeat) |  | 0.3834 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/s2_full, col nMSE_mean | 20261121_141335_v12_metrics |
| 1.n.Zn.s2_full | n plots Zn s2_full | 1502 | 1502 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | col n | 20261121_141335_v12_metrics |
| 1.R2.Zn.s2_1px | Model B R2 Zn s2_1px | 0.545 | 0.545136 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/s2_1px, col R2_mean | 20261121_141335_v12_metrics |
| 1.RMSE.Zn.s2_1px | Model B RMSE_mgkg_mean Zn s2_1px (pooled per repeat) |  | 1.2589 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/s2_1px, col RMSE_mgkg_mean | 20261121_141335_v12_metrics |
| 1.RPIQ.Zn.s2_1px | Model B RPIQ_mean Zn s2_1px (pooled per repeat) |  | 2.225 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/s2_1px, col RPIQ_mean | 20261121_141335_v12_metrics |
| 1.nMSE.Zn.s2_1px | Model B nMSE_mean Zn s2_1px (pooled per repeat) |  | 0.3283 | STORED (no expected value given) | results/v0.12/metrics/20261121_141336/metrics_summary.csv | row Model B/Zn/s2_1px, col nMSE_mean | 20261121_141335_v12_metrics |
| 1.n.Zn.s2_1px | n plots Zn s2_1px | 374 | 374 | MATCH | results/v0.12/metrics/20261121_141336/metrics_summary.csv | col n | 20261121_141335_v12_metrics |
| 1.nMSE.B.Cu | M-T1 Model B Cu nMSE (15-fold mean) | 0.534 | 0.533778 | MATCH | results/v0.11/paper/mt1/20261119_230050/table_mt1.csv | row 1, col _cu | 20261119_230041_v11_paper_mt1 |
| 1.nMSE.B.Zn | M-T1 Model B Zn nMSE (15-fold mean) | 0.372 | 0.372058 | MATCH | results/v0.11/paper/mt1/20261119_230050/table_mt1.csv | row 1, col _zn | 20261119_230041_v11_paper_mt1 |
| 1.nMSE.v02.Cu | M-T1 best config (v0.2) Cu nMSE | 0.536 | 0.536448 | MATCH | results/v0.11/paper/mt1/20261119_230050/table_mt1.csv | row 2, col _cu | 20261119_230041_v11_paper_mt1 |
| 1.nMSE.v041.Cu | v0.4.1 winner Cu nMSE (mean of 15 saved fold rows; = T7) | 0.538 | 0.537933 | MATCH | results/v0.4/conformal/accuracy.csv | subset all, target Cu, mean of nmse over 15 rows | 20261105_201707_v04_conformal_winner_assemble |
| 2.KS.s2_full | KS D test vs train, I_S2, s2_full | 0.016 | 0.016173 | MATCH | results/v0.12/shift/20261121_141427/shift_ks.csv | I_S2/s2_full, col D_median | 20261121_141426_v12_shift |
| 2.KS.s2_1px | KS D test vs train, I_S2, s2_1px | 0.044 | 0.044283 | MATCH | results/v0.12/shift/20261121_141427/shift_ks.csv | I_S2/s2_1px, col D_median | 20261121_141426_v12_shift |
| 2.out.s2_full.min | % wet copies outside real I_S2 1-99%, s2_full, min over MARMIT/K-M/Lobell | 60 | 59.47 | MISMATCH | results/v0.12/shift/20261121_141427/shift_outside_real_range.csv | I_S2/s2_full rows, col frac_outside_real_1_99 | 20261121_141426_v12_shift |
| 2.out.s2_full.max | % wet copies outside real I_S2 1-99%, s2_full, max | 98 | 98.0 | MATCH | results/v0.12/shift/20261121_141427/shift_outside_real_range.csv | I_S2/s2_full rows | 20261121_141426_v12_shift |
| 2.out.s2_1px.min | % wet copies outside real I_S2 1-99%, s2_1px, min over MARMIT/K-M/Lobell | 41 | 41.03 | MATCH | results/v0.12/shift/20261121_141427/shift_outside_real_range.csv | I_S2/s2_1px rows, col frac_outside_real_1_99 | 20261121_141426_v12_shift |
| 2.out.s2_1px.max | % wet copies outside real I_S2 1-99%, s2_1px, max | 70 | 69.75 | MATCH | results/v0.12/shift/20261121_141427/shift_outside_real_range.csv | I_S2/s2_1px rows | 20261121_141426_v12_shift |
| 2.pred.max | max % of wet-copy predictions outside real 1-99% (<= 0.8) | 0.8 | 0.78 | MATCH | results/v0.12/shift/20261121_141427/shift_outside_real_range.csv | predicted_mgkg rows, max of frac_outside_real_1_99 | 20261121_141426_v12_shift |
| 3.rows | reference rows | 108 | 108 | MATCH | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | all rows | 20261123_105007_v13_refcheck |
| 3.below | rows with CP CI fully below 0.90 | 35 | 35 | MATCH | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | col ci_entirely_below_090 | 20261123_105007_v13_refcheck |
| 3.below.fullmask | of these, rows in full-mask | 35 | 35 | MATCH | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | g_s2 | 20261123_105007_v13_refcheck |
| 3.onepx.min | one-pixel coverage min | 0.939 | 0.938503 | MATCH | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | s2_1px rows, col coverage | 20261123_105007_v13_refcheck |
| 3.onepx.max | one-pixel coverage max | 0.989 | 0.989305 | MATCH | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | s2_1px rows | 20261123_105007_v13_refcheck |
| 3.zn.min | full-mask Zn minimum coverage | 0.792 | 0.791833 | MATCH | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | row lobell/s3v16 | 20261123_105007_v13_refcheck |
| 3.zn.min.level | level of that minimum | s3v16 | s3v16 | MATCH | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | col level | 20261123_105007_v13_refcheck |
| 3.zn.s3v9 | full-mask Zn coverage at s3v9 (tie check at 3 dp) |  | 0.792499 | STORED (no expected value given) | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | row lobell/s3v9 | 20261123_105007_v13_refcheck |
| 3.series | number of series | 24 | 24 | MATCH (DERIVED count of saved rows) | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | groupby | 20261123_105007_v13_refcheck |
| 3.ratio.n | series with width ratio > 1 | 23 | 23 | MATCH (DERIVED count of saved rows) | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | median_width_mgkg, frac_inside_real_1_99 | 20261123_105007_v13_refcheck |
| 3.ratio.min | ratio min over those | 1.01 | 1.0124 | MATCH (DERIVED count of saved rows) | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | derived | 20261123_105007_v13_refcheck |
| 3.ratio.max | ratio max over those | 1.43 | 1.4254 | MATCH (DERIVED count of saved rows) | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | derived | 20261123_105007_v13_refcheck |
| 3.ratio.exc | exception series | s2_full/Cu/s2 | s2_full/Cu/s2 | MATCH (DERIVED count of saved rows) | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | derived | 20261123_105007_v13_refcheck |
| 3.ratio.exc.val | exception ratio | 0.97 | 0.97 | MATCH (DERIVED count of saved rows) | results/v0.13/refcheck/20261123_105009/reference_by_level.csv | derived | 20261123_105007_v13_refcheck |
| 4.q5 | Zn full-mask highest I_S2 quintile coverage | 0.848 | 0.848283 | MATCH | results/v0.10/a7/analysis/rule/20261119_103025/secondary_is2_quintiles.csv | Zn/s2_full/q5 | 20261119_103021_v10_a7_rule |
| 4.q5.lo | CI low | 0.803 | 0.80273 | MATCH | results/v0.10/a7/analysis/rule/20261119_103025/secondary_is2_quintiles.csv | col ci_lo | 20261119_103021_v10_a7_rule |
| 4.q5.hi | CI high | 0.887 | 0.886817 | MATCH | results/v0.10/a7/analysis/rule/20261119_103025/secondary_is2_quintiles.csv | col ci_hi | 20261119_103021_v10_a7_rule |
| 5.A7a.Cu.s2_full.heldout | A7a vs ref Cu s2_full heldout: cov diff / width ratio / IS ratio |  | +0.092 [+0.081,+0.102] / 1.424 [1.423,1.426] / 1.191 [1.151,1.228] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7b.Cu.s2_full.heldout | A7b vs ref Cu s2_full heldout: cov diff / width ratio / IS ratio |  | -0.036 [-0.040,-0.032] / 0.907 [0.906,0.908] / 1.006 [0.995,1.016] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7a.Cu.s2_full.km | A7a vs ref Cu s2_full km: cov diff / width ratio / IS ratio |  | +0.089 [+0.077,+0.101] / 1.426 [1.425,1.428] / 1.128 [1.087,1.169] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7b.Cu.s2_full.km | A7b vs ref Cu s2_full km: cov diff / width ratio / IS ratio |  | -0.037 [-0.042,-0.031] / 0.902 [0.901,0.903] / 1.023 [1.012,1.034] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7a.Cu.s2_1px.heldout | A7a vs ref Cu s2_1px heldout: cov diff / width ratio / IS ratio |  | +0.023 [+0.016,+0.030] / 1.144 [1.141,1.147] / 1.097 [1.079,1.118] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7b.Cu.s2_1px.heldout | A7b vs ref Cu s2_1px heldout: cov diff / width ratio / IS ratio |  | -0.015 [-0.019,-0.011] / 0.933 [0.932,0.935] / 0.966 [0.954,0.978] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7a.Cu.s2_1px.km | A7a vs ref Cu s2_1px km: cov diff / width ratio / IS ratio |  | +0.019 [+0.009,+0.032] / 1.143 [1.139,1.147] / 1.077 [1.046,1.107] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7b.Cu.s2_1px.km | A7b vs ref Cu s2_1px km: cov diff / width ratio / IS ratio |  | -0.006 [-0.010,-0.002] / 0.944 [0.941,0.946] / 0.971 [0.959,0.983] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7a.Zn.s2_full.heldout | A7a vs ref Zn s2_full heldout: cov diff / width ratio / IS ratio |  | +0.130 [+0.118,+0.142] / 1.701 [1.699,1.703] / 1.172 [1.121,1.234] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7b.Zn.s2_full.heldout | A7b vs ref Zn s2_full heldout: cov diff / width ratio / IS ratio |  | -0.043 [-0.047,-0.038] / 0.886 [0.885,0.887] / 1.029 [1.018,1.041] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7a.Zn.s2_full.km | A7a vs ref Zn s2_full km: cov diff / width ratio / IS ratio |  | +0.104 [+0.092,+0.117] / 1.692 [1.687,1.695] / 1.132 [1.071,1.197] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7b.Zn.s2_full.km | A7b vs ref Zn s2_full km: cov diff / width ratio / IS ratio |  | -0.037 [-0.042,-0.032] / 0.889 [0.888,0.890] / 1.033 [1.022,1.043] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7a.Zn.s2_1px.heldout | A7a vs ref Zn s2_1px heldout: cov diff / width ratio / IS ratio |  | +0.008 [+0.005,+0.012] / 1.089 [1.086,1.091] / 1.062 [1.045,1.079] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7b.Zn.s2_1px.heldout | A7b vs ref Zn s2_1px heldout: cov diff / width ratio / IS ratio |  | -0.036 [-0.046,-0.028] / 0.823 [0.820,0.825] / 0.923 [0.882,0.968] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7a.Zn.s2_1px.km | A7a vs ref Zn s2_1px km: cov diff / width ratio / IS ratio |  | +0.012 [+0.007,+0.018] / 1.099 [1.094,1.103] / 1.065 [1.048,1.082] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7b.Zn.s2_1px.km | A7b vs ref Zn s2_1px km: cov diff / width ratio / IS ratio |  | -0.019 [-0.027,-0.011] / 0.878 [0.871,0.885] / 0.940 [0.918,0.961] | STORED (no expected value given) | results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv | row | 20261121_141451_v12_tradeoff |
| 5.A7a.cells | A7a cells passing A7.6 (registered: partial = 2 of 4) | 2 | 2 | MATCH | results/v0.10/a7/analysis/rule/20261119_103025/pass_map.csv | col cell_pass | 20261119_103021_v10_a7_rule |
| 5.A7b.cells | A7b cells passing A7.6 (registered: partial = 2 of 4) | 2 | 2 | MATCH | results/v0.10/a7/analysis/rule/20261119_103025/pass_map.csv | col cell_pass | 20261119_103021_v10_a7_rule |
| 9.soil3 | worst held-out fold = soil 3 (cells of 8) | 7 | 7 | MATCH (DERIVED count of saved rows) | results/v0.10/a7/analysis/rule/20261119_103025/pass_map.csv | col worst_fold | 20261119_103021_v10_a7_rule |
| 6.P99.I_S2.-.s2_full | P99 I_S2 - s2_full | 0.0858 | 0.085819 | MATCH | results/v0.13/flags/20261123_101123/p99_thresholds.csv | I_S2/-/s2_full, col P99 | 20261123_101122_v13_flags |
| 6.P99.sigma_hat.Cu.s2_full | P99 sigma_hat Cu s2_full | 0.2278 | 0.227765 | MATCH | results/v0.13/flags/20261123_101123/p99_thresholds.csv | sigma_hat/Cu/s2_full, col P99 | 20261123_101122_v13_flags |
| 6.P99.sigma_hat.Zn.s2_full | P99 sigma_hat Zn s2_full | 0.504 | 0.503997 | MATCH | results/v0.13/flags/20261123_101123/p99_thresholds.csv | sigma_hat/Zn/s2_full, col P99 | 20261123_101122_v13_flags |
| 6.P99.I_S2.-.s2_1px | P99 I_S2 - s2_1px | -0.0891 | -0.089098 | MATCH | results/v0.13/flags/20261123_101123/p99_thresholds.csv | I_S2/-/s2_1px, col P99 | 20261123_101122_v13_flags |
| 6.P99.sigma_hat.Cu.s2_1px | P99 sigma_hat Cu s2_1px | 0.2207 | 0.220717 | MATCH | results/v0.13/flags/20261123_101123/p99_thresholds.csv | sigma_hat/Cu/s2_1px, col P99 | 20261123_101122_v13_flags |
| 6.P99.sigma_hat.Zn.s2_1px | P99 sigma_hat Zn s2_1px | 0.3596 | 0.359561 | MATCH | results/v0.13/flags/20261123_101123/p99_thresholds.csv | sigma_hat/Zn/s2_1px, col P99 | 20261123_101122_v13_flags |
| 6.ff.train.min | real-plot flag rate train min (%) | 2.0 | 1.961 | MATCH | results/v0.13/flags/20261123_101123/false_flag_real_plots.csv | set train, col flag_rate | 20261123_101122_v13_flags |
| 6.ff.train.max | real-plot flag rate train max (%) | 2.1 | 2.13 | MATCH | results/v0.13/flags/20261123_101123/false_flag_real_plots.csv | set train, col flag_rate | 20261123_101122_v13_flags |
| 6.ff.test.min | real-plot flag rate test min (%) | 1.9 | 1.889 | MATCH | results/v0.13/flags/20261123_101123/false_flag_real_plots.csv | set test, col flag_rate | 20261123_101122_v13_flags |
| 6.ff.test.max | real-plot flag rate test max (%) | 2.2 | 2.152 | MATCH | results/v0.13/flags/20261123_101123/false_flag_real_plots.csv | set test, col flag_rate | 20261123_101122_v13_flags |
| 6.wet.km | wet-copy flag rate range km (%) |  | 12.1-100.0 | STORED (no expected value given) | results/v0.13/flags/20261123_101123/flag_rates_by_level.csv | copy_type km, col flag_rate | 20261123_101122_v13_flags |
| 6.wet.lobell | wet-copy flag rate range lobell (%) |  | 0.8-100.0 | STORED (no expected value given) | results/v0.13/flags/20261123_101123/flag_rates_by_level.csv | copy_type lobell, col flag_rate | 20261123_101122_v13_flags |
| 6.wet.lobell_pooled_soils | wet-copy flag rate range lobell_pooled_soils (%) |  | 25.8-100.0 | STORED (no expected value given) | results/v0.13/flags/20261123_101123/flag_rates_by_level.csv | copy_type lobell_pooled_soils, col flag_rate | 20261123_101122_v13_flags |
| 6.wet.marmit | wet-copy flag rate range marmit (%) |  | 8.7-100.0 | STORED (no expected value given) | results/v0.13/flags/20261123_101123/flag_rates_by_level.csv | copy_type marmit, col flag_rate | 20261123_101122_v13_flags |
| 6.in.min | ref coverage inside real range, min | 0.725 | 0.725 | MATCH | results/v0.13/flags/20261123_101123/coverage_inside_outside.csv | method ref, inside | 20261123_101122_v13_flags |
| 6.in.max | ref coverage inside, max | 0.975 | 0.975364 | MATCH | results/v0.13/flags/20261123_101123/coverage_inside_outside.csv | method ref, inside | 20261123_101122_v13_flags |
| 6.out.min | ref coverage outside, min | 0.855 | 0.855405 | MATCH | results/v0.13/flags/20261123_101123/coverage_inside_outside.csv | method ref, outside | 20261123_101122_v13_flags |
| 6.out.max | ref coverage outside, max | 0.985 | 0.985077 | MATCH | results/v0.13/flags/20261123_101123/coverage_inside_outside.csv | method ref, outside | 20261123_101122_v13_flags |
| 6.out_gt_in | cells with outside > inside (ref) | 11 | 11 | MATCH (DERIVED count of saved rows) | results/v0.13/flags/20261123_101123/coverage_inside_outside.csv | method ref, paired by element x group x copy type | 20261123_101122_v13_flags |
| 6.cells | paired cells | 12 | 12 | MATCH (DERIVED count of saved rows) | results/v0.13/flags/20261123_101123/coverage_inside_outside.csv |  | 20261123_101122_v13_flags |
| 6.flag_gt_un | cells with flagged coverage > unflagged (ref) | 10 | 10 | MATCH (DERIVED count of saved rows) | results/v0.13/flags/20261123_101123/coverage_flagged_unflagged.csv | method ref, paired | 20261123_101122_v13_flags |
| 6.flag.cells | paired cells | 12 | 12 | MATCH (DERIVED count of saved rows) | results/v0.13/flags/20261123_101123/coverage_flagged_unflagged.csv |  | 20261123_101122_v13_flags |
| 7.bins | conditional-coverage bins | 156 | 156 | MATCH | results/v0.12/condcov/20261121_140946/condcov_summary.csv | rows | 20261121_140944_v12_condcov |
| 7.A | Table A bins (CI fully below 0.90) | 5 | 5 | MATCH | results/v0.13/bins/20261123_101154/table_A_ci_below_090.csv | rows | 20261123_101152_v13_bins |
| 7.B | Table B bins | 31 | 31 | MATCH | results/v0.13/bins/20261123_101154/table_B_point_below_ci_includes_090.csv | rows | 20261123_101152_v13_bins |
| 7.min.A7a | minimum bin coverage A7a (Zn s2_1px sigma-hat q2) |  | 0.861 [0.771, 0.925] | STORED (no expected value given) | results/v0.13/bins/20261123_101154/minimum_coverage_per_method.csv | row | 20261123_101152_v13_bins |
| 7.min.A7b | minimum bin coverage A7b (Cu s2_1px sigma-hat q5) |  | 0.816 [0.685, 0.910] | STORED (no expected value given) | results/v0.13/bins/20261123_101154/minimum_coverage_per_method.csv | row | 20261123_101152_v13_bins |
| 7.min.cvplus | minimum bin coverage cvplus (Zn s2_full sigma-hat q5) |  | 0.734 [0.686, 0.779] | STORED (no expected value given) | results/v0.13/bins/20261123_101154/minimum_coverage_per_method.csv | row | 20261123_101152_v13_bins |
| 7.min.ref | minimum bin coverage ref (Cu s2_1px sigma-hat q5) |  | 0.835 [0.707, 0.923] | STORED (no expected value given) | results/v0.13/bins/20261123_101154/minimum_coverage_per_method.csv | row | 20261123_101152_v13_bins |
| 7.empty.edge | Zn lowest predicted quintile upper edge | 3.622 | 3.6217 | MATCH | results/v0.13/bins/20261123_101154/report.md | section Empty bin | 20261123_101152_v13_bins |
| 7.empty.min | lowest one-pixel Zn prediction | 3.735 | 3.7351 | MATCH | results/v0.13/bins/20261123_101154/report.md | section Empty bin | 20261123_101152_v13_bins |
| 7.q5sig.cvplus.Cu.s2_full | highest-sigma-hat quintile coverage cvplus Cu s2_full |  | 0.796 [0.748, 0.839] n=322 | STORED (no expected value given) | results/v0.12/condcov/20261121_140946/condcov_summary.csv | by sigma_hat, q5 | 20261121_140944_v12_condcov |
| 7.q5sig.ref.Cu.s2_full | highest-sigma-hat quintile coverage ref Cu s2_full |  | 0.900 [0.862, 0.930] n=322 | STORED (no expected value given) | results/v0.12/condcov/20261121_140946/condcov_summary.csv | by sigma_hat, q5 | 20261121_140944_v12_condcov |
| 7.q5sig.cvplus.Zn.s2_full | highest-sigma-hat quintile coverage cvplus Zn s2_full |  | 0.734 [0.686, 0.779] n=370 | STORED (no expected value given) | results/v0.12/condcov/20261121_140946/condcov_summary.csv | by sigma_hat, q5 | 20261121_140944_v12_condcov |
| 7.q5sig.ref.Zn.s2_full | highest-sigma-hat quintile coverage ref Zn s2_full |  | 0.894 [0.858, 0.924] n=370 | STORED (no expected value given) | results/v0.12/condcov/20261121_140946/condcov_summary.csv | by sigma_hat, q5 | 20261121_140944_v12_condcov |
| 7.q5sig.cvplus.Cu.s2_1px | highest-sigma-hat quintile coverage cvplus Cu s2_1px |  | 0.770 [0.633, 0.875] n=53 | STORED (no expected value given) | results/v0.12/condcov/20261121_140946/condcov_summary.csv | by sigma_hat, q5 | 20261121_140944_v12_condcov |
| 7.q5sig.ref.Cu.s2_1px | highest-sigma-hat quintile coverage ref Cu s2_1px |  | 0.835 [0.707, 0.923] n=53 | STORED (no expected value given) | results/v0.12/condcov/20261121_140946/condcov_summary.csv | by sigma_hat, q5 | 20261121_140944_v12_condcov |
| 8.Cu | % of squared (log) error removed by testing top 20% by sigma-hat (Cu) | 37 | 37.2 | MATCH | results/v0.8/a3/analysis/budget/20261113_094430/table.md | row B/Cu/σ̂, col 'error left after testing 20%' = 0.628 | 20261113_094429_v08_a3_budget |
| 8.Cu.random | % removed by random 20% (Cu) | 20 | 20.0 | MATCH | results/v0.8/a3/analysis/budget/20261113_094430/table.md | row random | 20261113_094429_v08_a3_budget |
| 8.Zn | % of squared (log) error removed by testing top 20% by sigma-hat (Zn) | 44 | 44.0 | MATCH | results/v0.8/a3/analysis/budget/20261113_094430/table.md | row B/Zn/σ̂, col 'error left after testing 20%' = 0.56 | 20261113_094429_v08_a3_budget |
| 8.Zn.random | % removed by random 20% (Zn) | 20 | 19.9 | MATCH | results/v0.8/a3/analysis/budget/20261113_094430/table.md | row random | 20261113_094429_v08_a3_budget |
| 10.train | training plots (train_gt.csv rows) | 1876 | 1876 | MATCH | data/HYPERVIEW2/train_gt.csv | rows - header | - |
| 10.test | test plots (PRISMA files) | 1888 | 1888 | MATCH | data/HYPERVIEW2/test/hsi_satellite | file count | - |
| 10.test.s2 | test plots (S2 files) | 1888 | 1888 | MATCH | data/HYPERVIEW2/test/msi_satellite | file count | - |
| 10.test.groups | test S2 groups (full-mask / one-pixel) | 1507/381 | 1507/381 | MATCH | results/v0.12/shift/20261121_141427/report.md | line 'Group sizes' | 20261121_141426_v12_shift |
