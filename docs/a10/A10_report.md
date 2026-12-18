# Amendment A10: results (v0.16-a10run)

Registered analysis: PREREGISTRATION.md, Amendment A10 (tag `prereg-v1-a10`). Elements Cu and Zn, 90% intervals, model B and its saved units. No definition was changed. Every number below was recomputed by an independent re-check (19/19 checks passed, max |difference| 4.4e-13, tolerance 1e-12). Tables are printed with 3 decimals; the CSVs in the results folder hold the unrounded values.

## Summary items

- **R4 summary word (A10.4 b, full-mask, 5 vol%, median over the 32 laboratory soils):** **detected** (median share detected 0.887).
- **"No better than label-only" (A10.1: 95% interval of the interval-score ratio contains or lies above 1):** 55 of 96 method x cell x test-set rows.

| element   | g_s2      | set     | method    | is_ratio_label_only   | ratio_lo   | ratio_hi   |
|:----------|:----------|:--------|:----------|:----------------------|:-----------|:-----------|
| Cu        | full-mask | heldout | cvplus    | 1.228                 | 1.188      | 1.270      |
| Cu        | one-pixel | heldout | cvplus    | 1.133                 | 1.068      | 1.207      |
| Cu        | full-mask | heldout | ref       | 1.053                 | 1.029      | 1.076      |
| Cu        | one-pixel | heldout | ref       | 1.135                 | 1.036      | 1.247      |
| Cu        | full-mask | heldout | A7a       | 1.236                 | 1.187      | 1.283      |
| Cu        | one-pixel | heldout | A7a       | 1.247                 | 1.122      | 1.390      |
| Cu        | full-mask | heldout | A7b       | 1.060                 | 1.036      | 1.085      |
| Cu        | one-pixel | heldout | A7b       | 1.098                 | 1.011      | 1.197      |
| Cu        | full-mask | heldout | A7a_M     | 1.119                 | 1.082      | 1.154      |
| Cu        | one-pixel | heldout | A7a_M     | 1.185                 | 1.072      | 1.314      |
| Cu        | full-mask | heldout | A7b_M     | 1.053                 | 1.029      | 1.075      |
| Cu        | one-pixel | heldout | A7b_M     | 1.123                 | 1.027      | 1.233      |
| Cu        | full-mask | heldout | M1_IS2_W  | 1.056                 | 1.030      | 1.079      |
| Cu        | one-pixel | heldout | M1_IS2_W  | 1.069                 | 0.996      | 1.154      |
| Cu        | full-mask | heldout | M1_IP_reg | 1.054                 | 1.028      | 1.077      |
| Cu        | one-pixel | heldout | M1_IP_reg | 1.078                 | 0.999      | 1.168      |
| Cu        | full-mask | km      | cvplus    | 1.137                 | 1.099      | 1.176      |
| Cu        | full-mask | km      | ref       | 0.998                 | 0.985      | 1.011      |
| Cu        | one-pixel | km      | ref       | 1.014                 | 0.958      | 1.074      |
| Cu        | full-mask | km      | A7a       | 1.119                 | 1.084      | 1.154      |
| Cu        | one-pixel | km      | A7a       | 1.092                 | 1.011      | 1.183      |
| Cu        | full-mask | km      | A7b       | 1.019                 | 1.000      | 1.040      |
| Cu        | one-pixel | km      | A7b       | 0.986                 | 0.940      | 1.033      |
| Cu        | full-mask | km      | A7a_M     | 1.031                 | 1.011      | 1.051      |
| Cu        | one-pixel | km      | A7a_M     | 1.049                 | 0.979      | 1.127      |
| Cu        | full-mask | km      | A7b_M     | 1.001                 | 0.987      | 1.017      |
| Cu        | one-pixel | km      | A7b_M     | 1.005                 | 0.954      | 1.061      |
| Cu        | full-mask | km      | M1_IS2_W  | 0.999                 | 0.986      | 1.013      |
| Cu        | full-mask | km      | M1_IP_reg | 0.991                 | 0.981      | 1.003      |
| Zn        | full-mask | heldout | cvplus    | 1.271                 | 1.228      | 1.310      |
| Zn        | one-pixel | heldout | cvplus    | 1.107                 | 1.065      | 1.150      |
| Zn        | full-mask | heldout | ref       | 1.032                 | 1.018      | 1.047      |
| Zn        | one-pixel | heldout | ref       | 1.108                 | 1.016      | 1.219      |
| Zn        | full-mask | heldout | A7a       | 1.227                 | 1.161      | 1.296      |
| Zn        | one-pixel | heldout | A7a       | 1.176                 | 1.066      | 1.308      |
| Zn        | full-mask | heldout | A7b       | 1.062                 | 1.044      | 1.080      |
| Zn        | one-pixel | heldout | A7b       | 1.030                 | 0.980      | 1.090      |
| Zn        | full-mask | heldout | A7a_M     | 1.083                 | 1.041      | 1.126      |
| Zn        | one-pixel | heldout | A7a_M     | 1.141                 | 1.039      | 1.262      |
| Zn        | full-mask | heldout | A7b_M     | 1.044                 | 1.029      | 1.060      |
| Zn        | one-pixel | heldout | A7b_M     | 1.069                 | 0.992      | 1.158      |
| Zn        | full-mask | heldout | M1_IS2_W  | 1.034                 | 1.011      | 1.059      |
| Zn        | one-pixel | heldout | M1_IS2_W  | 1.025                 | 0.990      | 1.064      |
| Zn        | full-mask | heldout | M1_IP_reg | 1.032                 | 1.008      | 1.056      |
| Zn        | one-pixel | heldout | M1_IP_reg | 1.040                 | 1.000      | 1.083      |
| Zn        | full-mask | km      | cvplus    | 1.258                 | 1.190      | 1.332      |
| Zn        | full-mask | km      | ref       | 1.051                 | 1.005      | 1.097      |
| Zn        | full-mask | km      | A7a       | 1.176                 | 1.129      | 1.225      |
| Zn        | one-pixel | km      | A7a       | 0.954                 | 0.864      | 1.054      |
| Zn        | full-mask | km      | A7b       | 1.084                 | 1.032      | 1.137      |
| Zn        | full-mask | km      | A7a_M     | 1.072                 | 1.036      | 1.105      |
| Zn        | one-pixel | km      | A7a_M     | 0.921                 | 0.839      | 1.016      |
| Zn        | full-mask | km      | A7b_M     | 1.064                 | 1.015      | 1.114      |
| Zn        | full-mask | km      | M1_IS2_W  | 1.046                 | 1.009      | 1.080      |
| Zn        | full-mask | km      | M1_IP_reg | 1.042                 | 1.003      | 1.078      |


- **Not available.** R4 (a), split unflagged vs flagged (the v0.13 flag rule): the rule needs the outer models' sigma-hat on each copy. The saved units hold it for MARMIT, K-M and Lobell copies only; Hick copies (A9 units: inner models only, plus repeat-0 full models on the lab spectra) and SWIR-only K-M copies (R2: inner models only) have no outer-model prediction, and A10 makes no new prediction. These strata are listed with the note "not available":

| copy_type   | strata   |
|:------------|:---------|
| hick        | 428      |
| kmswir      | 16       |

- Columns: coverage = share of 90% intervals that contain the label; widths and interval scores in mg/kg; `_lo` / `_hi` = 95% percentile bootstrap interval (plots within S2 group, 2,000 resamples, seed 200000; R6 over soils, seed 200002). Interval-score ratio = method / comparator, summed over the same rows.

## Run folders and commits

- Registration: commit 27f774c "Register Amendment A10"; annotated tag prereg-v1-a10 (tag object c7d588a)
- Code (tested, before any A10 output): commit 4a4af25 (run_v16_a10.py, analysis_v16_a10.py, test_a10.py; unit tests 21/21, run runs/20261218_114457_v16_a10_unit_test)
- Output change before the runs: commit 9622d7c (each table also written as its own .md; launcher modes r2, analysis)
- Re-check and report code: commit 74185a0; comparison fix b496b80 (a text cell missing on both sides counts as equal)
- R2 predictions: runs/20261218_141319_v16_a10_r2 -> results/v0.16/a10/kmswir_units (75 files, 0 non-finite, as-observed reload worst 4.4e-15; r0f0k0 from the timing run runs/20261218_114958_v16_a10_r2_timing)
- Analysis (order R1, R3, R4, R2, R5, R6, R7): runs/20261218_141907_v16_a10_analysis -> results/v0.16/a10/20261218_141906 (7/7 internal checks)
- Re-check, try 1 (failed: comparison bug; every number matched): runs/20261218_143248_v16_a10_recheck -> results/v0.16/a10/20261218_141906_recheck
- Re-check, try 2: runs/20261218_144324_v16_a10_recheck -> results/v0.16/a10/20261218_141906_recheck2 (19/19 checks, 16/16 tables, 4,467,108 values, worst 4.4e-13)
- Report: a10_report_v16.py; results/v0.16/a10/20261218_141906_report (failed try 1: runs/20261218_145357_v16_a10_report, input list missing, nothing written)
- Permuted-label smoke (code check, v0.16-a10reg): runs/20261218_115027_v16_a10_analysis_smoke -> results/v0.16/a10/smoke/20261218_114456

## Tables

### R1 (A10.1). Every A7 method vs the label-only interval (`r1_methods_vs_label_only`, 96 rows)

| element   | g_s2    | set     | method    | rows   | coverage   | cov_lo   | cov_hi   | median_width_mgkg   | mean_iscore_mgkg   | label_only_median_width_mgkg   | label_only_mean_iscore_mgkg   | is_ratio_label_only   | ratio_lo   | ratio_hi   | no_better_than_label_only   | width_share_label_range_minmax   | width_share_label_range_p1_p99   |
|:----------|:--------|:--------|:----------|:-------|:-----------|:---------|:---------|:--------------------|:-------------------|:-------------------------------|:------------------------------|:----------------------|:-----------|:-----------|:----------------------------|:---------------------------------|:---------------------------------|
| Cu        | s2_full | heldout | cvplus    | 72096  | 0.723      | 0.704    | 0.742    | 1.139               | 2.402              | 1.600                          | 1.956                         | 1.228                 | 1.188      | 1.270      | True                        | 0.422                            | 0.496                            |
| Cu        | s2_1px  | heldout | cvplus    | 17952  | 0.785      | 0.749    | 0.818    | 1.133               | 1.999              | 1.300                          | 1.765                         | 1.133                 | 1.068      | 1.207      | True                        | 0.472                            | 0.580                            |
| Cu        | s2_full | heldout | ref       | 72096  | 0.886      | 0.872    | 0.899    | 1.667               | 2.059              | 1.600                          | 1.956                         | 1.053                 | 1.029      | 1.076      | True                        | 0.618                            | 0.726                            |
| Cu        | s2_1px  | heldout | ref       | 17952  | 0.956      | 0.938    | 0.971    | 1.884               | 2.003              | 1.300                          | 1.765                         | 1.135                 | 1.036      | 1.247      | True                        | 0.785                            | 0.964                            |
| Cu        | s2_full | heldout | A7a       | 72096  | 0.977      | 0.971    | 0.983    | 2.356               | 2.417              | 1.600                          | 1.956                         | 1.236                 | 1.187      | 1.283      | True                        | 0.873                            | 1.025                            |
| Cu        | s2_1px  | heldout | A7a       | 17952  | 0.978      | 0.967    | 0.988    | 2.157               | 2.200              | 1.300                          | 1.765                         | 1.247                 | 1.122      | 1.390      | True                        | 0.899                            | 1.104                            |
| Cu        | s2_full | heldout | A7b       | 72096  | 0.849      | 0.834    | 0.864    | 1.519               | 2.074              | 1.600                          | 1.956                         | 1.060                 | 1.036      | 1.085      | True                        | 0.563                            | 0.661                            |
| Cu        | s2_1px  | heldout | A7b       | 17952  | 0.941      | 0.921    | 0.959    | 1.767               | 1.939              | 1.300                          | 1.765                         | 1.098                 | 1.011      | 1.197      | True                        | 0.736                            | 0.904                            |
| Cu        | s2_full | heldout | A7a_M     | 72096  | 0.950      | 0.941    | 0.959    | 2.038               | 2.188              | 1.600                          | 1.956                         | 1.119                 | 1.082      | 1.154      | True                        | 0.755                            | 0.887                            |
| Cu        | s2_1px  | heldout | A7a_M     | 17952  | 0.967      | 0.952    | 0.979    | 2.017               | 2.091              | 1.300                          | 1.765                         | 1.185                 | 1.072      | 1.314      | True                        | 0.840                            | 1.032                            |
| Cu        | s2_full | heldout | A7b_M     | 72096  | 0.877      | 0.863    | 0.890    | 1.625               | 2.059              | 1.600                          | 1.956                         | 1.053                 | 1.029      | 1.075      | True                        | 0.602                            | 0.707                            |
| Cu        | s2_1px  | heldout | A7b_M     | 17952  | 0.953      | 0.935    | 0.969    | 1.853               | 1.983              | 1.300                          | 1.765                         | 1.123                 | 1.027      | 1.233      | True                        | 0.772                            | 0.948                            |
| Cu        | s2_full | heldout | M1_IS2_W  | 72096  | 0.896      | 0.884    | 0.908    | 1.695               | 2.065              | 1.600                          | 1.956                         | 1.056                 | 1.030      | 1.079      | True                        | 0.628                            | 0.737                            |
| Cu        | s2_1px  | heldout | M1_IS2_W  | 17952  | 0.897      | 0.872    | 0.919    | 1.553               | 1.888              | 1.300                          | 1.765                         | 1.069                 | 0.996      | 1.154      | True                        | 0.647                            | 0.795                            |
| Cu        | s2_full | heldout | M1_IP_reg | 72096  | 0.901      | 0.889    | 0.913    | 1.728               | 2.061              | 1.600                          | 1.956                         | 1.054                 | 1.028      | 1.077      | True                        | 0.640                            | 0.752                            |
| Cu        | s2_1px  | heldout | M1_IP_reg | 17952  | 0.872      | 0.846    | 0.895    | 1.345               | 1.903              | 1.300                          | 1.765                         | 1.078                 | 0.999      | 1.168      | True                        | 0.561                            | 0.689                            |
| Cu        | s2_full | km      | cvplus    | 72096  | 0.763      | 0.742    | 0.782    | 1.093               | 2.224              | 1.600                          | 1.956                         | 1.137                 | 1.099      | 1.176      | True                        | 0.405                            | 0.475                            |
| Cu        | s2_1px  | km      | cvplus    | 17952  | 0.877      | 0.846    | 0.907    | 1.058               | 1.678              | 1.300                          | 1.765                         | 0.951                 | 0.906      | 0.994      | False                       | 0.441                            | 0.541                            |
| Cu        | s2_full | km      | ref       | 72096  | 0.882      | 0.867    | 0.897    | 1.472               | 1.952              | 1.600                          | 1.956                         | 0.998                 | 0.985      | 1.011      | True                        | 0.545                            | 0.641                            |
| Cu        | s2_1px  | km      | ref       | 17952  | 0.956      | 0.935    | 0.974    | 1.595               | 1.790              | 1.300                          | 1.765                         | 1.014                 | 0.958      | 1.074      | True                        | 0.665                            | 0.816                            |
| Cu        | s2_full | km      | A7a       | 72096  | 0.971      | 0.963    | 0.978    | 2.084               | 2.189              | 1.600                          | 1.956                         | 1.119                 | 1.084      | 1.154      | True                        | 0.772                            | 0.907                            |
| Cu        | s2_1px  | km      | A7a       | 17952  | 0.975      | 0.959    | 0.988    | 1.824               | 1.928              | 1.300                          | 1.765                         | 1.092                 | 1.011      | 1.183      | True                        | 0.760                            | 0.934                            |
| Cu        | s2_full | km      | A7b       | 72096  | 0.846      | 0.829    | 0.862    | 1.334               | 1.994              | 1.600                          | 1.956                         | 1.019                 | 1.000      | 1.040      | True                        | 0.494                            | 0.580                            |
| Cu        | s2_1px  | km      | A7b       | 17952  | 0.950      | 0.928    | 0.969    | 1.507               | 1.740              | 1.300                          | 1.765                         | 0.986                 | 0.940      | 1.033      | True                        | 0.628                            | 0.771                            |
| Cu        | s2_full | km      | A7a_M     | 72096  | 0.945      | 0.934    | 0.955    | 1.816               | 2.017              | 1.600                          | 1.956                         | 1.031                 | 1.011      | 1.051      | True                        | 0.673                            | 0.790                            |
| Cu        | s2_1px  | km      | A7a_M     | 17952  | 0.968      | 0.951    | 0.984    | 1.712               | 1.852              | 1.300                          | 1.765                         | 1.049                 | 0.979      | 1.127      | True                        | 0.713                            | 0.876                            |
| Cu        | s2_full | km      | A7b_M     | 72096  | 0.872      | 0.856    | 0.887    | 1.429               | 1.958              | 1.600                          | 1.956                         | 1.001                 | 0.987      | 1.017      | True                        | 0.529                            | 0.622                            |
| Cu        | s2_1px  | km      | A7b_M     | 17952  | 0.954      | 0.933    | 0.973    | 1.566               | 1.774              | 1.300                          | 1.765                         | 1.005                 | 0.954      | 1.061      | True                        | 0.652                            | 0.801                            |
| Cu        | s2_full | km      | M1_IS2_W  | 72096  | 0.878      | 0.863    | 0.892    | 1.443               | 1.954              | 1.600                          | 1.956                         | 0.999                 | 0.986      | 1.013      | True                        | 0.534                            | 0.628                            |
| Cu        | s2_1px  | km      | M1_IS2_W  | 17952  | 0.918      | 0.891    | 0.942    | 1.264               | 1.667              | 1.300                          | 1.765                         | 0.945                 | 0.916      | 0.975      | False                       | 0.527                            | 0.647                            |
| Cu        | s2_full | km      | M1_IP_reg | 72096  | 0.897      | 0.883    | 0.911    | 1.541               | 1.939              | 1.600                          | 1.956                         | 0.991                 | 0.981      | 1.003      | True                        | 0.571                            | 0.671                            |
| Cu        | s2_1px  | km      | M1_IP_reg | 17952  | 0.934      | 0.910    | 0.956    | 1.351               | 1.625              | 1.300                          | 1.765                         | 0.921                 | 0.877      | 0.970      | False                       | 0.563                            | 0.691                            |
| Cu        | s2_full | obs     | cvplus    | 18024  | 0.913      | 0.899    | 0.926    | 1.065               | 1.475              | 1.600                          | 1.956                         | 0.754                 | 0.720      | 0.792      | False                       | 0.395                            | 0.464                            |
| Cu        | s2_1px  | obs     | cvplus    | 4488   | 0.895      | 0.863    | 0.924    | 1.048               | 1.502              | 1.300                          | 1.765                         | 0.851                 | 0.798      | 0.907      | False                       | 0.437                            | 0.536                            |
| Cu        | s2_full | obs     | ref       | 18024  | 0.909      | 0.895    | 0.922    | 0.972               | 1.384              | 1.600                          | 1.956                         | 0.708                 | 0.672      | 0.747      | False                       | 0.360                            | 0.423                            |
| Cu        | s2_1px  | obs     | ref       | 4488   | 0.914      | 0.885    | 0.939    | 1.050               | 1.401              | 1.300                          | 1.765                         | 0.794                 | 0.746      | 0.844      | False                       | 0.438                            | 0.537                            |
| Cu        | s2_full | obs     | A7a       | 18024  | 0.971      | 0.963    | 0.978    | 1.376               | 1.570              | 1.600                          | 1.956                         | 0.803                 | 0.771      | 0.835      | False                       | 0.510                            | 0.599                            |
| Cu        | s2_1px  | obs     | A7a       | 4488   | 0.944      | 0.920    | 0.966    | 1.207               | 1.448              | 1.300                          | 1.765                         | 0.820                 | 0.766      | 0.880      | False                       | 0.503                            | 0.618                            |
| Cu        | s2_full | obs     | A7b       | 18024  | 0.911      | 0.897    | 0.923    | 0.955               | 1.386              | 1.600                          | 1.956                         | 0.709                 | 0.673      | 0.749      | False                       | 0.354                            | 0.415                            |
| Cu        | s2_1px  | obs     | A7b       | 4488   | 0.911      | 0.882    | 0.937    | 1.053               | 1.417              | 1.300                          | 1.765                         | 0.803                 | 0.757      | 0.851      | False                       | 0.439                            | 0.539                            |
| Cu        | s2_full | obs     | A7a_M     | 18024  | 0.954      | 0.944    | 0.964    | 1.195               | 1.456              | 1.600                          | 1.956                         | 0.744                 | 0.712      | 0.778      | False                       | 0.443                            | 0.520                            |
| Cu        | s2_1px  | obs     | A7a_M     | 4488   | 0.928      | 0.900    | 0.953    | 1.121               | 1.422              | 1.300                          | 1.765                         | 0.806                 | 0.755      | 0.858      | False                       | 0.467                            | 0.573                            |
| Cu        | s2_full | obs     | A7b_M     | 18024  | 0.908      | 0.894    | 0.921    | 0.972               | 1.388              | 1.600                          | 1.956                         | 0.710                 | 0.675      | 0.749      | False                       | 0.360                            | 0.423                            |
| Cu        | s2_1px  | obs     | A7b_M     | 4488   | 0.914      | 0.884    | 0.939    | 1.031               | 1.399              | 1.300                          | 1.765                         | 0.793                 | 0.744      | 0.844      | False                       | 0.430                            | 0.528                            |
| Cu        | s2_full | obs     | M1_IS2_W  | 18024  | 0.937      | 0.925    | 0.948    | 1.098               | 1.419              | 1.600                          | 1.956                         | 0.726                 | 0.693      | 0.761      | False                       | 0.407                            | 0.478                            |
| Cu        | s2_1px  | obs     | M1_IS2_W  | 4488   | 0.891      | 0.861    | 0.920    | 0.981               | 1.390              | 1.300                          | 1.765                         | 0.788                 | 0.739      | 0.838      | False                       | 0.409                            | 0.502                            |
| Cu        | s2_full | obs     | M1_IP_reg | 18024  | 0.917      | 0.904    | 0.930    | 1.003               | 1.386              | 1.600                          | 1.956                         | 0.709                 | 0.675      | 0.747      | False                       | 0.372                            | 0.437                            |
| Cu        | s2_1px  | obs     | M1_IP_reg | 4488   | 0.886      | 0.854    | 0.915    | 0.999               | 1.374              | 1.300                          | 1.765                         | 0.779                 | 0.725      | 0.838      | False                       | 0.416                            | 0.511                            |
| Zn        | s2_full | heldout | cvplus    | 72096  | 0.669      | 0.649    | 0.689    | 3.764               | 10.645             | 6.300                          | 8.374                         | 1.271                 | 1.228      | 1.310      | True                        | 0.292                            | 0.384                            |
| Zn        | s2_1px  | heldout | cvplus    | 17952  | 0.785      | 0.755    | 0.815    | 4.637               | 8.480              | 5.300                          | 7.660                         | 1.107                 | 1.065      | 1.150      | True                        | 0.429                            | 0.558                            |
| Zn        | s2_full | heldout | ref       | 72096  | 0.842      | 0.827    | 0.857    | 5.830               | 8.644              | 6.300                          | 8.374                         | 1.032                 | 1.018      | 1.047      | True                        | 0.452                            | 0.595                            |
| Zn        | s2_1px  | heldout | ref       | 17952  | 0.976      | 0.963    | 0.987    | 7.898               | 8.490              | 5.300                          | 7.660                         | 1.108                 | 1.016      | 1.219      | True                        | 0.731                            | 0.951                            |
| Zn        | s2_full | heldout | A7a       | 72096  | 0.972      | 0.966    | 0.977    | 9.692               | 10.279             | 6.300                          | 8.374                         | 1.227                 | 1.161      | 1.296      | True                        | 0.751                            | 0.989                            |
| Zn        | s2_1px  | heldout | A7a       | 17952  | 0.984      | 0.973    | 0.993    | 8.616               | 9.006              | 5.300                          | 7.660                         | 1.176                 | 1.066      | 1.308      | True                        | 0.798                            | 1.037                            |
| Zn        | s2_full | heldout | A7b       | 72096  | 0.800      | 0.782    | 0.817    | 5.188               | 8.898              | 6.300                          | 8.374                         | 1.062                 | 1.044      | 1.080      | True                        | 0.402                            | 0.530                            |
| Zn        | s2_1px  | heldout | A7b       | 17952  | 0.940      | 0.920    | 0.957    | 6.497               | 7.888              | 5.300                          | 7.660                         | 1.030                 | 0.980      | 1.090      | True                        | 0.602                            | 0.782                            |
| Zn        | s2_full | heldout | A7a_M     | 72096  | 0.936      | 0.926    | 0.945    | 7.961               | 9.070              | 6.300                          | 8.374                         | 1.083                 | 1.041      | 1.126      | True                        | 0.617                            | 0.813                            |
| Zn        | s2_1px  | heldout | A7a_M     | 17952  | 0.981      | 0.969    | 0.991    | 8.246               | 8.737              | 5.300                          | 7.660                         | 1.141                 | 1.039      | 1.262      | True                        | 0.764                            | 0.993                            |
| Zn        | s2_full | heldout | A7b_M     | 72096  | 0.822      | 0.805    | 0.838    | 5.511               | 8.746              | 6.300                          | 8.374                         | 1.044                 | 1.029      | 1.060      | True                        | 0.427                            | 0.562                            |
| Zn        | s2_1px  | heldout | A7b_M     | 17952  | 0.964      | 0.949    | 0.977    | 7.338               | 8.185              | 5.300                          | 7.660                         | 1.069                 | 0.992      | 1.158      | True                        | 0.679                            | 0.883                            |
| Zn        | s2_full | heldout | M1_IS2_W  | 72096  | 0.894      | 0.881    | 0.906    | 6.847               | 8.661              | 6.300                          | 8.374                         | 1.034                 | 1.011      | 1.059      | True                        | 0.531                            | 0.699                            |
| Zn        | s2_1px  | heldout | M1_IS2_W  | 17952  | 0.894      | 0.872    | 0.915    | 5.806               | 7.852              | 5.300                          | 7.660                         | 1.025                 | 0.990      | 1.064      | True                        | 0.538                            | 0.699                            |
| Zn        | s2_full | heldout | M1_IP_reg | 72096  | 0.895      | 0.882    | 0.908    | 6.828               | 8.642              | 6.300                          | 8.374                         | 1.032                 | 1.008      | 1.056      | True                        | 0.529                            | 0.697                            |
| Zn        | s2_1px  | heldout | M1_IP_reg | 17952  | 0.843      | 0.817    | 0.868    | 5.274               | 7.964              | 5.300                          | 7.660                         | 1.040                 | 1.000      | 1.083      | True                        | 0.488                            | 0.635                            |
| Zn        | s2_full | km      | cvplus    | 72096  | 0.712      | 0.690    | 0.733    | 3.186               | 10.535             | 6.300                          | 8.374                         | 1.258                 | 1.190      | 1.332      | True                        | 0.247                            | 0.325                            |
| Zn        | s2_1px  | km      | cvplus    | 17952  | 0.923      | 0.900    | 0.944    | 5.476               | 6.293              | 5.300                          | 7.660                         | 0.822                 | 0.756      | 0.900      | False                       | 0.507                            | 0.659                            |
| Zn        | s2_full | km      | ref       | 72096  | 0.868      | 0.852    | 0.884    | 4.997               | 8.799              | 6.300                          | 8.374                         | 1.051                 | 1.005      | 1.097      | True                        | 0.387                            | 0.510                            |
| Zn        | s2_1px  | km      | ref       | 17952  | 0.964      | 0.947    | 0.979    | 6.033               | 6.882              | 5.300                          | 7.660                         | 0.898                 | 0.819      | 0.989      | False                       | 0.559                            | 0.726                            |
| Zn        | s2_full | km      | A7a       | 72096  | 0.973      | 0.965    | 0.979    | 8.290               | 9.850              | 6.300                          | 8.374                         | 1.176                 | 1.129      | 1.225      | True                        | 0.643                            | 0.846                            |
| Zn        | s2_1px  | km      | A7a       | 17952  | 0.976      | 0.962    | 0.988    | 6.609               | 7.310              | 5.300                          | 7.660                         | 0.954                 | 0.864      | 1.054      | True                        | 0.612                            | 0.795                            |
| Zn        | s2_full | km      | A7b       | 72096  | 0.831      | 0.813    | 0.848    | 4.455               | 9.081              | 6.300                          | 8.374                         | 1.084                 | 1.032      | 1.137      | True                        | 0.345                            | 0.455                            |
| Zn        | s2_1px  | km      | A7b       | 17952  | 0.945      | 0.924    | 0.964    | 5.299               | 6.466              | 5.300                          | 7.660                         | 0.844                 | 0.777      | 0.920      | False                       | 0.491                            | 0.638                            |
| Zn        | s2_full | km      | A7a_M     | 72096  | 0.946      | 0.936    | 0.955    | 6.820               | 8.976              | 6.300                          | 8.374                         | 1.072                 | 1.036      | 1.105      | True                        | 0.529                            | 0.696                            |
| Zn        | s2_1px  | km      | A7a_M     | 17952  | 0.969      | 0.954    | 0.982    | 6.274               | 7.058              | 5.300                          | 7.660                         | 0.921                 | 0.839      | 1.016      | True                        | 0.581                            | 0.755                            |
| Zn        | s2_full | km      | A7b_M     | 72096  | 0.851      | 0.834    | 0.867    | 4.736               | 8.909              | 6.300                          | 8.374                         | 1.064                 | 1.015      | 1.114      | True                        | 0.367                            | 0.483                            |
| Zn        | s2_1px  | km      | A7b_M     | 17952  | 0.962      | 0.944    | 0.977    | 5.720               | 6.673              | 5.300                          | 7.660                         | 0.871                 | 0.797      | 0.956      | False                       | 0.530                            | 0.689                            |
| Zn        | s2_full | km      | M1_IS2_W  | 72096  | 0.923      | 0.911    | 0.934    | 5.988               | 8.756              | 6.300                          | 8.374                         | 1.046                 | 1.009      | 1.080      | True                        | 0.464                            | 0.611                            |
| Zn        | s2_1px  | km      | M1_IS2_W  | 17952  | 0.910      | 0.884    | 0.933    | 4.661               | 6.261              | 5.300                          | 7.660                         | 0.817                 | 0.758      | 0.887      | False                       | 0.432                            | 0.561                            |
| Zn        | s2_full | km      | M1_IP_reg | 72096  | 0.919      | 0.906    | 0.930    | 5.860               | 8.724              | 6.300                          | 8.374                         | 1.042                 | 1.003      | 1.078      | True                        | 0.454                            | 0.598                            |
| Zn        | s2_1px  | km      | M1_IP_reg | 17952  | 0.883      | 0.854    | 0.912    | 4.396               | 6.192              | 5.300                          | 7.660                         | 0.808                 | 0.747      | 0.879      | False                       | 0.407                            | 0.529                            |
| Zn        | s2_full | obs     | cvplus    | 18024  | 0.891      | 0.876    | 0.905    | 3.646               | 5.191              | 6.300                          | 8.374                         | 0.620                 | 0.583      | 0.662      | False                       | 0.283                            | 0.372                            |
| Zn        | s2_1px  | obs     | cvplus    | 4488   | 0.961      | 0.942    | 0.978    | 5.347               | 5.678              | 5.300                          | 7.660                         | 0.741                 | 0.673      | 0.817      | False                       | 0.495                            | 0.644                            |
| Zn        | s2_full | obs     | ref       | 18024  | 0.911      | 0.898    | 0.924    | 3.458               | 4.671              | 6.300                          | 8.374                         | 0.558                 | 0.522      | 0.597      | False                       | 0.268                            | 0.353                            |
| Zn        | s2_1px  | obs     | ref       | 4488   | 0.907      | 0.881    | 0.932    | 3.355               | 4.965              | 5.300                          | 7.660                         | 0.648                 | 0.583      | 0.718      | False                       | 0.311                            | 0.404                            |
| Zn        | s2_full | obs     | A7a       | 18024  | 0.988      | 0.983    | 0.993    | 5.519               | 6.239              | 6.300                          | 8.374                         | 0.745                 | 0.706      | 0.787      | False                       | 0.428                            | 0.563                            |
| Zn        | s2_1px  | obs     | A7a       | 4488   | 0.925      | 0.900    | 0.948    | 3.706               | 4.971              | 5.300                          | 7.660                         | 0.649                 | 0.586      | 0.717      | False                       | 0.343                            | 0.446                            |
| Zn        | s2_full | obs     | A7b       | 18024  | 0.910      | 0.896    | 0.923    | 3.517               | 4.716              | 6.300                          | 8.374                         | 0.563                 | 0.527      | 0.603      | False                       | 0.273                            | 0.359                            |
| Zn        | s2_1px  | obs     | A7b       | 4488   | 0.909      | 0.881    | 0.934    | 3.366               | 5.038              | 5.300                          | 7.660                         | 0.658                 | 0.592      | 0.727      | False                       | 0.312                            | 0.405                            |
| Zn        | s2_full | obs     | A7a_M     | 18024  | 0.976      | 0.969    | 0.983    | 4.642               | 5.411              | 6.300                          | 8.374                         | 0.646                 | 0.611      | 0.684      | False                       | 0.360                            | 0.474                            |
| Zn        | s2_1px  | obs     | A7a_M     | 4488   | 0.916      | 0.890    | 0.939    | 3.498               | 4.972              | 5.300                          | 7.660                         | 0.649                 | 0.584      | 0.717      | False                       | 0.324                            | 0.421                            |
| Zn        | s2_full | obs     | A7b_M     | 18024  | 0.911      | 0.898    | 0.924    | 3.470               | 4.714              | 6.300                          | 8.374                         | 0.563                 | 0.526      | 0.603      | False                       | 0.269                            | 0.354                            |
| Zn        | s2_1px  | obs     | A7b_M     | 4488   | 0.909      | 0.884    | 0.933    | 3.291               | 4.997              | 5.300                          | 7.660                         | 0.652                 | 0.587      | 0.722      | False                       | 0.305                            | 0.396                            |
| Zn        | s2_full | obs     | M1_IS2_W  | 18024  | 0.956      | 0.947    | 0.965    | 4.049               | 4.929              | 6.300                          | 8.374                         | 0.589                 | 0.554      | 0.626      | False                       | 0.314                            | 0.413                            |
| Zn        | s2_1px  | obs     | M1_IS2_W  | 4488   | 0.853      | 0.820    | 0.885    | 2.816               | 5.169              | 5.300                          | 7.660                         | 0.675                 | 0.601      | 0.751      | False                       | 0.261                            | 0.339                            |
| Zn        | s2_full | obs     | M1_IP_reg | 18024  | 0.918      | 0.905    | 0.930    | 3.568               | 4.702              | 6.300                          | 8.374                         | 0.561                 | 0.525      | 0.601      | False                       | 0.277                            | 0.364                            |
| Zn        | s2_1px  | obs     | M1_IP_reg | 4488   | 0.840      | 0.807    | 0.873    | 2.985               | 4.984              | 5.300                          | 7.660                         | 0.651                 | 0.576      | 0.728      | False                       | 0.276                            | 0.359                            |

### R1 (A10.1). The label-only interval itself (as-observed plots) (`r1_label_only_interval`, 4 rows)

| element   | g_s2    | coverage   | cov_lo   | cov_hi   | median_width_mgkg   | mean_iscore_mgkg   | width_share_label_range_minmax   | width_share_label_range_p1_p99   |
|:----------|:--------|:-----------|:---------|:---------|:--------------------|:-------------------|:---------------------------------|:---------------------------------|
| Cu        | s2_full | 0.931      | 0.917    | 0.944    | 1.600               | 1.956              | 0.593                            | 0.696                            |
| Cu        | s2_1px  | 0.925      | 0.897    | 0.951    | 1.300               | 1.765              | 0.542                            | 0.665                            |
| Zn        | s2_full | 0.909      | 0.894    | 0.923    | 6.300               | 8.374              | 0.488                            | 0.643                            |
| Zn        | s2_1px  | 0.924      | 0.899    | 0.948    | 5.300               | 7.660              | 0.491                            | 0.638                            |

### R2 (A10.2). K-M in the SWIR only (>= 1273 nm) next to full-spectrum K-M (reference method) (`r2_km_swir_only`, 16 rows)

| element   | g_s2    | level   | swir_only_coverage   | swir_only_cov_lo   | swir_only_cov_hi   | swir_only_median_width_mgkg   | full_spectrum_coverage   | full_spectrum_cov_lo   | full_spectrum_cov_hi   | full_spectrum_median_width_mgkg   |
|:----------|:--------|:--------|:---------------------|:-------------------|:-------------------|:------------------------------|:-------------------------|:-----------------------|:-----------------------|:----------------------------------|
| Cu        | s2_full | k1      | 0.881                | 0.865              | 0.897              | 1.384                         | 0.881                    | 0.865                  | 0.897                  | 1.383                             |
| Cu        | s2_full | k2      | 0.886                | 0.871              | 0.901              | 1.477                         | 0.888                    | 0.873                  | 0.903                  | 1.476                             |
| Cu        | s2_full | k3      | 0.879                | 0.864              | 0.895              | 1.514                         | 0.882                    | 0.867                  | 0.897                  | 1.509                             |
| Cu        | s2_full | k4      | 0.880                | 0.865              | 0.895              | 1.547                         | 0.878                    | 0.863                  | 0.894                  | 1.525                             |
| Cu        | s2_1px  | k1      | 0.948                | 0.925              | 0.969              | 1.469                         | 0.947                    | 0.923                  | 0.967                  | 1.444                             |
| Cu        | s2_1px  | k2      | 0.957                | 0.937              | 0.976              | 1.620                         | 0.957                    | 0.936                  | 0.977                  | 1.581                             |
| Cu        | s2_1px  | k3      | 0.963                | 0.944              | 0.981              | 1.707                         | 0.958                    | 0.938                  | 0.978                  | 1.656                             |
| Cu        | s2_1px  | k4      | 0.967                | 0.949              | 0.983              | 1.758                         | 0.961                    | 0.941                  | 0.980                  | 1.703                             |
| Zn        | s2_full | k1      | 0.854                | 0.836              | 0.871              | 4.010                         | 0.855                    | 0.837                  | 0.872                  | 3.970                             |
| Zn        | s2_full | k2      | 0.862                | 0.845              | 0.878              | 4.552                         | 0.859                    | 0.841                  | 0.875                  | 4.455                             |
| Zn        | s2_full | k3      | 0.876                | 0.860              | 0.891              | 5.347                         | 0.875                    | 0.859                  | 0.891                  | 5.198                             |
| Zn        | s2_full | k4      | 0.886                | 0.870              | 0.901              | 5.846                         | 0.885                    | 0.869                  | 0.900                  | 5.722                             |
| Zn        | s2_1px  | k1      | 0.946                | 0.924              | 0.965              | 5.015                         | 0.947                    | 0.925                  | 0.966                  | 5.011                             |
| Zn        | s2_1px  | k2      | 0.963                | 0.946              | 0.978              | 5.920                         | 0.961                    | 0.942                  | 0.977                  | 5.850                             |
| Zn        | s2_1px  | k3      | 0.968                | 0.951              | 0.981              | 6.400                         | 0.971                    | 0.956                  | 0.985                  | 6.351                             |
| Zn        | s2_1px  | k4      | 0.971                | 0.955              | 0.984              | 6.733                         | 0.977                    | 0.963                  | 0.988                  | 6.700                             |

### R3 (A10.3). Known moisture level: (a) leave-one-Lobell-soil-out, (b) Lobell -> 28 Hick soils (`r3_known_level`, 32 rows)

| part   | element   | g_s2    | smc   | n_soils   | coverage   | cov_lo   | cov_hi   | reference_coverage   | median_width_mgkg   | reference_median_width_mgkg   | is_ratio_reference   | is_ratio_reference_lo   | is_ratio_reference_hi   | is_ratio_label_only   | is_ratio_label_only_lo   | is_ratio_label_only_hi   |
|:-------|:----------|:--------|:------|:----------|:-----------|:---------|:---------|:---------------------|:--------------------|:------------------------------|:---------------------|:------------------------|:------------------------|:----------------------|:-------------------------|:-------------------------|
| a      | Cu        | s2_full | 5     | 4         | 0.900      | 0.888    | 0.912    | 0.859                | 1.781               | 1.599                         | 1.008                | 0.998                   | 1.019                   | 1.065                 | 1.028                    | 1.098                    |
| a      | Cu        | s2_full | 9     | 4         | 0.902      | 0.890    | 0.914    | 0.878                | 1.799               | 1.684                         | 1.011                | 1.004                   | 1.018                   | 1.079                 | 1.046                    | 1.110                    |
| a      | Cu        | s2_full | 16    | 4         | 0.903      | 0.890    | 0.916    | 0.901                | 1.724               | 1.709                         | 1.003                | 1.001                   | 1.005                   | 1.052                 | 1.031                    | 1.071                    |
| a      | Cu        | s2_full | 23    | 4         | 0.904      | 0.891    | 0.916    | 0.905                | 1.678               | 1.682                         | 0.999                | 0.997                   | 1.001                   | 1.041                 | 1.026                    | 1.054                    |
| a      | Cu        | s2_1px  | 5     | 4         | 0.904      | 0.877    | 0.928    | 0.949                | 1.551               | 1.773                         | 0.952                | 0.928                   | 0.977                   | 1.029                 | 0.951                    | 1.119                    |
| a      | Cu        | s2_1px  | 9     | 4         | 0.899      | 0.874    | 0.922    | 0.951                | 1.646               | 1.904                         | 0.949                | 0.924                   | 0.975                   | 1.086                 | 0.997                    | 1.188                    |
| a      | Cu        | s2_1px  | 16    | 4         | 0.902      | 0.877    | 0.925    | 0.959                | 1.567               | 1.940                         | 0.929                | 0.894                   | 0.965                   | 1.077                 | 1.011                    | 1.155                    |
| a      | Cu        | s2_1px  | 23    | 4         | 0.900      | 0.875    | 0.923    | 0.963                | 1.503               | 1.913                         | 0.919                | 0.878                   | 0.961                   | 1.060                 | 1.010                    | 1.117                    |
| a      | Zn        | s2_full | 5     | 4         | 0.903      | 0.891    | 0.915    | 0.831                | 6.793               | 5.472                         | 1.008                | 0.986                   | 1.031                   | 1.037                 | 1.002                    | 1.073                    |
| a      | Zn        | s2_full | 9     | 4         | 0.904      | 0.891    | 0.916    | 0.829                | 7.210               | 5.758                         | 1.006                | 0.984                   | 1.031                   | 1.056                 | 1.025                    | 1.087                    |
| a      | Zn        | s2_full | 16    | 4         | 0.904      | 0.892    | 0.916    | 0.852                | 7.104               | 6.016                         | 1.010                | 0.991                   | 1.030                   | 1.036                 | 1.010                    | 1.064                    |
| a      | Zn        | s2_full | 23    | 4         | 0.906      | 0.892    | 0.917    | 0.857                | 6.867               | 5.933                         | 1.004                | 0.987                   | 1.021                   | 1.031                 | 1.012                    | 1.050                    |
| a      | Zn        | s2_1px  | 5     | 4         | 0.904      | 0.879    | 0.929    | 0.978                | 5.049               | 6.975                         | 0.893                | 0.830                   | 0.955                   | 0.881                 | 0.851                    | 0.912                    |
| a      | Zn        | s2_1px  | 9     | 4         | 0.905      | 0.883    | 0.927    | 0.980                | 6.061               | 7.972                         | 0.904                | 0.853                   | 0.957                   | 1.008                 | 0.962                    | 1.061                    |
| a      | Zn        | s2_1px  | 16    | 4         | 0.908      | 0.885    | 0.929    | 0.975                | 6.218               | 8.332                         | 0.919                | 0.859                   | 0.978                   | 1.070                 | 1.032                    | 1.112                    |
| a      | Zn        | s2_1px  | 23    | 4         | 0.907      | 0.883    | 0.930    | 0.971                | 6.399               | 8.231                         | 0.941                | 0.884                   | 0.998                   | 1.100                 | 1.064                    | 1.140                    |
| b      | Cu        | s2_full | 5     | 28        | 0.926      | 0.914    | 0.936    | 0.888                | 1.661               | 1.480                         | 1.016                | 1.005                   | 1.028                   | 0.968                 | 0.943                    | 0.992                    |
| b      | Cu        | s2_full | 9     | 28        | 0.916      | 0.904    | 0.927    | 0.891                | 1.677               | 1.562                         | 1.008                | 1.000                   | 1.015                   | 1.005                 | 0.985                    | 1.024                    |
| b      | Cu        | s2_full | 16    | 26        | 0.904      | 0.891    | 0.917    | 0.900                | 1.621               | 1.606                         | 1.000                | 0.998                   | 1.002                   | 1.022                 | 1.010                    | 1.034                    |
| b      | Cu        | s2_full | 23    | 25        | 0.905      | 0.892    | 0.918    | 0.905                | 1.616               | 1.625                         | 0.997                | 0.995                   | 0.999                   | 1.025                 | 1.016                    | 1.033                    |
| b      | Cu        | s2_1px  | 5     | 28        | 0.920      | 0.892    | 0.945    | 0.947                | 1.416               | 1.608                         | 0.955                | 0.929                   | 0.983                   | 0.949                 | 0.899                    | 1.006                    |
| b      | Cu        | s2_1px  | 9     | 28        | 0.922      | 0.896    | 0.946    | 0.953                | 1.519               | 1.750                         | 0.945                | 0.917                   | 0.974                   | 1.011                 | 0.955                    | 1.075                    |
| b      | Cu        | s2_1px  | 16    | 26        | 0.909      | 0.883    | 0.934    | 0.957                | 1.509               | 1.857                         | 0.929                | 0.889                   | 0.970                   | 1.046                 | 0.996                    | 1.103                    |
| b      | Cu        | s2_1px  | 23    | 25        | 0.906      | 0.879    | 0.930    | 0.960                | 1.488               | 1.898                         | 0.920                | 0.874                   | 0.967                   | 1.056                 | 1.013                    | 1.101                    |
| b      | Zn        | s2_full | 5     | 28        | 0.918      | 0.906    | 0.929    | 0.849                | 6.239               | 5.008                         | 1.003                | 0.980                   | 1.027                   | 0.958                 | 0.931                    | 0.985                    |
| b      | Zn        | s2_full | 9     | 28        | 0.908      | 0.895    | 0.921    | 0.836                | 6.538               | 5.204                         | 0.988                | 0.966                   | 1.012                   | 1.011                 | 0.995                    | 1.026                    |
| b      | Zn        | s2_full | 16    | 26        | 0.909      | 0.895    | 0.922    | 0.852                | 6.595               | 5.549                         | 0.995                | 0.977                   | 1.015                   | 1.000                 | 0.988                    | 1.013                    |
| b      | Zn        | s2_full | 23    | 25        | 0.912      | 0.898    | 0.924    | 0.861                | 6.577               | 5.636                         | 0.998                | 0.980                   | 1.016                   | 1.007                 | 0.997                    | 1.018                    |
| b      | Zn        | s2_1px  | 5     | 28        | 0.926      | 0.903    | 0.947    | 0.969                | 4.768               | 6.522                         | 0.919                | 0.845                   | 0.991                   | 0.867                 | 0.840                    | 0.895                    |
| b      | Zn        | s2_1px  | 9     | 28        | 0.925      | 0.902    | 0.946    | 0.971                | 5.660               | 7.372                         | 0.932                | 0.869                   | 0.993                   | 1.001                 | 0.975                    | 1.030                    |
| b      | Zn        | s2_1px  | 16    | 26        | 0.902      | 0.877    | 0.926    | 0.964                | 5.795               | 7.680                         | 0.956                | 0.888                   | 1.020                   | 1.097                 | 1.069                    | 1.128                    |
| b      | Zn        | s2_1px  | 23    | 25        | 0.892      | 0.866    | 0.918    | 0.956                | 5.978               | 7.682                         | 0.984                | 0.924                   | 1.041                   | 1.166                 | 1.133                    | 1.200                    |

### R3 (A10.3). Per soil (`r3_known_level_per_soil`, 492 rows)

| part   | element   | g_s2    | smc   | soil   | coverage   | reference_coverage   | median_width_mgkg   |
|:-------|:----------|:--------|:------|:-------|:-----------|:---------------------|:--------------------|
| a      | Cu        | s2_full | 5     | 1      | 0.939      | 0.901                | 1.763               |
| a      | Cu        | s2_full | 5     | 2      | 0.918      | 0.868                | 1.766               |
| a      | Cu        | s2_full | 5     | 3      | 0.838      | 0.806                | 1.773               |
| a      | Cu        | s2_full | 5     | 4      | 0.907      | 0.861                | 1.828               |
| a      | Cu        | s2_full | 9     | 1      | 0.939      | 0.914                | 1.794               |
| a      | Cu        | s2_full | 9     | 2      | 0.925      | 0.892                | 1.781               |
| a      | Cu        | s2_full | 9     | 3      | 0.842      | 0.829                | 1.760               |
| a      | Cu        | s2_full | 9     | 4      | 0.903      | 0.878                | 1.875               |
| a      | Cu        | s2_full | 16    | 1      | 0.912      | 0.907                | 1.643               |
| a      | Cu        | s2_full | 16    | 2      | 0.917      | 0.910                | 1.659               |
| a      | Cu        | s2_full | 16    | 3      | 0.864      | 0.871                | 1.766               |
| a      | Cu        | s2_full | 16    | 4      | 0.920      | 0.915                | 1.829               |
| a      | Cu        | s2_full | 23    | 1      | 0.902      | 0.904                | 1.603               |
| a      | Cu        | s2_full | 23    | 2      | 0.909      | 0.904                | 1.595               |
| a      | Cu        | s2_full | 23    | 3      | 0.882      | 0.892                | 1.818               |
| a      | Cu        | s2_full | 23    | 4      | 0.923      | 0.919                | 1.752               |
| a      | Cu        | s2_1px  | 5     | 1      | 0.921      | 0.956                | 1.535               |
| a      | Cu        | s2_1px  | 5     | 2      | 0.931      | 0.957                | 1.524               |
| a      | Cu        | s2_1px  | 5     | 3      | 0.889      | 0.943                | 1.592               |
| a      | Cu        | s2_1px  | 5     | 4      | 0.873      | 0.940                | 1.555               |
| a      | Cu        | s2_1px  | 9     | 1      | 0.938      | 0.967                | 1.636               |
| a      | Cu        | s2_1px  | 9     | 2      | 0.928      | 0.954                | 1.630               |
| a      | Cu        | s2_1px  | 9     | 3      | 0.852      | 0.939                | 1.649               |
| a      | Cu        | s2_1px  | 9     | 4      | 0.878      | 0.947                | 1.671               |
| a      | Cu        | s2_1px  | 16    | 1      | 0.939      | 0.966                | 1.525               |
| a      | Cu        | s2_1px  | 16    | 2      | 0.930      | 0.961                | 1.549               |
| a      | Cu        | s2_1px  | 16    | 3      | 0.816      | 0.940                | 1.557               |
| a      | Cu        | s2_1px  | 16    | 4      | 0.925      | 0.971                | 1.640               |
| a      | Cu        | s2_1px  | 23    | 1      | 0.927      | 0.967                | 1.443               |
| a      | Cu        | s2_1px  | 23    | 2      | 0.923      | 0.962                | 1.480               |
| a      | Cu        | s2_1px  | 23    | 3      | 0.819      | 0.951                | 1.521               |
| a      | Cu        | s2_1px  | 23    | 4      | 0.930      | 0.973                | 1.554               |
| a      | Zn        | s2_full | 5     | 1      | 0.927      | 0.858                | 6.206               |
| a      | Zn        | s2_full | 5     | 2      | 0.881      | 0.802                | 6.431               |
| a      | Zn        | s2_full | 5     | 3      | 0.870      | 0.802                | 7.215               |
| a      | Zn        | s2_full | 5     | 4      | 0.935      | 0.861                | 7.181               |
| a      | Zn        | s2_full | 9     | 1      | 0.931      | 0.861                | 7.003               |
| a      | Zn        | s2_full | 9     | 2      | 0.897      | 0.816                | 6.998               |
| a      | Zn        | s2_full | 9     | 3      | 0.862      | 0.792                | 7.068               |
| a      | Zn        | s2_full | 9     | 4      | 0.925      | 0.847                | 7.787               |
| a      | Zn        | s2_full | 16    | 1      | 0.925      | 0.870                | 6.576               |
| a      | Zn        | s2_full | 16    | 2      | 0.921      | 0.865                | 7.234               |
| a      | Zn        | s2_full | 16    | 3      | 0.835      | 0.792                | 6.965               |
| a      | Zn        | s2_full | 16    | 4      | 0.935      | 0.881                | 7.642               |
| a      | Zn        | s2_full | 23    | 1      | 0.922      | 0.872                | 6.580               |
| a      | Zn        | s2_full | 23    | 2      | 0.923      | 0.870                | 6.685               |
| a      | Zn        | s2_full | 23    | 3      | 0.845      | 0.803                | 7.224               |
| a      | Zn        | s2_full | 23    | 4      | 0.932      | 0.884                | 7.035               |
| a      | Zn        | s2_1px  | 5     | 1      | 0.952      | 0.985                | 5.543               |
| a      | Zn        | s2_1px  | 5     | 2      | 0.893      | 0.971                | 4.928               |
| a      | Zn        | s2_1px  | 5     | 3      | 0.848      | 0.979                | 4.758               |
| a      | Zn        | s2_1px  | 5     | 4      | 0.924      | 0.980                | 5.194               |
| a      | Zn        | s2_1px  | 9     | 1      | 0.973      | 0.989                | 6.806               |
| a      | Zn        | s2_1px  | 9     | 2      | 0.877      | 0.972                | 5.533               |
| a      | Zn        | s2_1px  | 9     | 3      | 0.836      | 0.973                | 5.868               |
| a      | Zn        | s2_1px  | 9     | 4      | 0.935      | 0.984                | 6.343               |
| a      | Zn        | s2_1px  | 16    | 1      | 0.950      | 0.980                | 6.485               |
| a      | Zn        | s2_1px  | 16    | 2      | 0.918      | 0.966                | 5.902               |
| a      | Zn        | s2_1px  | 16    | 3      | 0.827      | 0.976                | 6.148               |
| a      | Zn        | s2_1px  | 16    | 4      | 0.937      | 0.976                | 6.426               |
| a      | Zn        | s2_1px  | 23    | 1      | 0.930      | 0.973                | 6.430               |
| a      | Zn        | s2_1px  | 23    | 2      | 0.910      | 0.960                | 6.080               |
| a      | Zn        | s2_1px  | 23    | 3      | 0.869      | 0.981                | 6.516               |
| a      | Zn        | s2_1px  | 23    | 4      | 0.918      | 0.969                | 6.437               |
| b      | Cu        | s2_full | 5     | 1      | 0.924      | 0.886                | 1.755               |
| b      | Cu        | s2_full | 5     | 2      | 0.929      | 0.893                | 1.823               |
| b      | Cu        | s2_full | 5     | 3      | 0.936      | 0.905                | 1.603               |
| b      | Cu        | s2_full | 5     | 4      | 0.908      | 0.856                | 1.734               |
| b      | Cu        | s2_full | 5     | 5      | 0.946      | 0.917                | 1.552               |
| b      | Cu        | s2_full | 5     | 6      | 0.947      | 0.918                | 1.543               |
| b      | Cu        | s2_full | 5     | 7      | 0.940      | 0.907                | 1.644               |
| b      | Cu        | s2_full | 5     | 8      | 0.869      | 0.810                | 1.736               |
| b      | Cu        | s2_full | 5     | 9      | 0.945      | 0.914                | 1.553               |
| b      | Cu        | s2_full | 5     | 10     | 0.908      | 0.862                | 1.748               |
| b      | Cu        | s2_full | 5     | 11     | 0.946      | 0.915                | 1.613               |
| b      | Cu        | s2_full | 5     | 12     | 0.928      | 0.884                | 1.747               |
| b      | Cu        | s2_full | 5     | 13     | 0.930      | 0.892                | 1.633               |
| b      | Cu        | s2_full | 5     | 14     | 0.927      | 0.884                | 1.710               |
| b      | Cu        | s2_full | 5     | 15     | 0.943      | 0.916                | 1.512               |
| b      | Cu        | s2_full | 5     | 16     | 0.853      | 0.800                | 1.757               |
| b      | Cu        | s2_full | 5     | 17     | 0.936      | 0.901                | 1.645               |
| b      | Cu        | s2_full | 5     | 18     | 0.937      | 0.906                | 1.641               |
| b      | Cu        | s2_full | 5     | 19     | 0.940      | 0.906                | 1.655               |
| b      | Cu        | s2_full | 5     | 20     | 0.938      | 0.904                | 1.611               |
| b      | Cu        | s2_full | 5     | 21     | 0.928      | 0.887                | 1.678               |
| b      | Cu        | s2_full | 5     | 22     | 0.942      | 0.910                | 1.635               |
| b      | Cu        | s2_full | 5     | 23     | 0.945      | 0.915                | 1.512               |
| b      | Cu        | s2_full | 5     | 24     | 0.850      | 0.786                | 1.715               |
| b      | Cu        | s2_full | 5     | 25     | 0.934      | 0.907                | 1.472               |
| b      | Cu        | s2_full | 5     | 26     | 0.927      | 0.884                | 1.683               |
| b      | Cu        | s2_full | 5     | 27     | 0.933      | 0.896                | 1.636               |
| b      | Cu        | s2_full | 5     | 28     | 0.934      | 0.897                | 1.492               |
| b      | Cu        | s2_full | 9     | 1      | 0.924      | 0.901                | 1.807               |
| b      | Cu        | s2_full | 9     | 2      | 0.932      | 0.907                | 1.687               |
| b      | Cu        | s2_full | 9     | 3      | 0.925      | 0.904                | 1.623               |
| b      | Cu        | s2_full | 9     | 4      | 0.917      | 0.896                | 1.744               |
| b      | Cu        | s2_full | 9     | 5      | 0.924      | 0.905                | 1.611               |
| b      | Cu        | s2_full | 9     | 6      | 0.933      | 0.910                | 1.598               |
| b      | Cu        | s2_full | 9     | 7      | 0.926      | 0.901                | 1.707               |
| b      | Cu        | s2_full | 9     | 8      | 0.855      | 0.817                | 1.753               |
| b      | Cu        | s2_full | 9     | 9      | 0.934      | 0.908                | 1.609               |
| b      | Cu        | s2_full | 9     | 10     | 0.929      | 0.906                | 1.737               |
| b      | Cu        | s2_full | 9     | 11     | 0.930      | 0.910                | 1.648               |
| b      | Cu        | s2_full | 9     | 12     | 0.927      | 0.908                | 1.727               |
| b      | Cu        | s2_full | 9     | 13     | 0.910      | 0.882                | 1.704               |
| b      | Cu        | s2_full | 9     | 14     | 0.925      | 0.905                | 1.711               |
| b      | Cu        | s2_full | 9     | 15     | 0.929      | 0.905                | 1.563               |
| b      | Cu        | s2_full | 9     | 16     | 0.913      | 0.884                | 1.757               |
| b      | Cu        | s2_full | 9     | 17     | 0.928      | 0.902                | 1.683               |
| b      | Cu        | s2_full | 9     | 18     | 0.933      | 0.907                | 1.654               |
| b      | Cu        | s2_full | 9     | 19     | 0.924      | 0.902                | 1.650               |
| b      | Cu        | s2_full | 9     | 20     | 0.920      | 0.897                | 1.679               |
| b      | Cu        | s2_full | 9     | 21     | 0.920      | 0.892                | 1.704               |
| b      | Cu        | s2_full | 9     | 22     | 0.934      | 0.911                | 1.619               |
| b      | Cu        | s2_full | 9     | 23     | 0.930      | 0.907                | 1.565               |
| b      | Cu        | s2_full | 9     | 24     | 0.790      | 0.755                | 1.693               |
| b      | Cu        | s2_full | 9     | 25     | 0.923      | 0.901                | 1.518               |
| b      | Cu        | s2_full | 9     | 26     | 0.901      | 0.872                | 1.719               |
| b      | Cu        | s2_full | 9     | 27     | 0.909      | 0.878                | 1.686               |
| b      | Cu        | s2_full | 9     | 28     | 0.904      | 0.873                | 1.605               |
| b      | Cu        | s2_full | 16    | 1      | 0.914      | 0.913                | 1.716               |
| b      | Cu        | s2_full | 16    | 3      | 0.907      | 0.902                | 1.578               |
| b      | Cu        | s2_full | 16    | 4      | 0.912      | 0.910                | 1.647               |
| b      | Cu        | s2_full | 16    | 5      | 0.909      | 0.906                | 1.615               |
| b      | Cu        | s2_full | 16    | 6      | 0.905      | 0.902                | 1.562               |
| b      | Cu        | s2_full | 16    | 7      | 0.913      | 0.909                | 1.662               |
| b      | Cu        | s2_full | 16    | 8      | 0.908      | 0.903                | 1.696               |
| b      | Cu        | s2_full | 16    | 9      | 0.913      | 0.910                | 1.561               |
| b      | Cu        | s2_full | 16    | 10     | 0.915      | 0.910                | 1.600               |
| b      | Cu        | s2_full | 16    | 11     | 0.906      | 0.902                | 1.592               |
| b      | Cu        | s2_full | 16    | 12     | 0.905      | 0.902                | 1.613               |
| b      | Cu        | s2_full | 16    | 13     | 0.904      | 0.901                | 1.728               |
| b      | Cu        | s2_full | 16    | 14     | 0.910      | 0.909                | 1.619               |
| b      | Cu        | s2_full | 16    | 15     | 0.904      | 0.899                | 1.548               |
| b      | Cu        | s2_full | 16    | 16     | 0.917      | 0.913                | 1.686               |
| b      | Cu        | s2_full | 16    | 17     | 0.916      | 0.913                | 1.622               |
| b      | Cu        | s2_full | 16    | 18     | 0.908      | 0.904                | 1.562               |
| b      | Cu        | s2_full | 16    | 20     | 0.914      | 0.911                | 1.688               |
| b      | Cu        | s2_full | 16    | 21     | 0.919      | 0.915                | 1.625               |
| b      | Cu        | s2_full | 16    | 22     | 0.907      | 0.901                | 1.521               |
| b      | Cu        | s2_full | 16    | 23     | 0.912      | 0.910                | 1.583               |
| b      | Cu        | s2_full | 16    | 24     | 0.814      | 0.805                | 1.660               |
| b      | Cu        | s2_full | 16    | 25     | 0.907      | 0.899                | 1.513               |
| b      | Cu        | s2_full | 16    | 26     | 0.907      | 0.903                | 1.690               |
| b      | Cu        | s2_full | 16    | 27     | 0.912      | 0.908                | 1.643               |
| b      | Cu        | s2_full | 16    | 28     | 0.854      | 0.847                | 1.615               |
| b      | Cu        | s2_full | 23    | 1      | 0.915      | 0.915                | 1.674               |
| b      | Cu        | s2_full | 23    | 3      | 0.901      | 0.900                | 1.578               |
| b      | Cu        | s2_full | 23    | 4      | 0.910      | 0.909                | 1.628               |
| b      | Cu        | s2_full | 23    | 5      | 0.905      | 0.908                | 1.627               |
| b      | Cu        | s2_full | 23    | 6      | 0.907      | 0.903                | 1.579               |
| b      | Cu        | s2_full | 23    | 7      | 0.905      | 0.907                | 1.628               |
| b      | Cu        | s2_full | 23    | 8      | 0.905      | 0.908                | 1.640               |
| b      | Cu        | s2_full | 23    | 9      | 0.905      | 0.902                | 1.547               |
| b      | Cu        | s2_full | 23    | 10     | 0.909      | 0.908                | 1.589               |
| b      | Cu        | s2_full | 23    | 11     | 0.904      | 0.905                | 1.605               |
| b      | Cu        | s2_full | 23    | 12     | 0.906      | 0.905                | 1.609               |
| b      | Cu        | s2_full | 23    | 13     | 0.917      | 0.919                | 1.737               |
| b      | Cu        | s2_full | 23    | 15     | 0.907      | 0.902                | 1.567               |
| b      | Cu        | s2_full | 23    | 16     | 0.917      | 0.916                | 1.678               |
| b      | Cu        | s2_full | 23    | 17     | 0.909      | 0.908                | 1.598               |
| b      | Cu        | s2_full | 23    | 18     | 0.903      | 0.901                | 1.552               |
| b      | Cu        | s2_full | 23    | 20     | 0.911      | 0.913                | 1.667               |
| b      | Cu        | s2_full | 23    | 21     | 0.913      | 0.911                | 1.605               |
| b      | Cu        | s2_full | 23    | 22     | 0.904      | 0.904                | 1.553               |
| b      | Cu        | s2_full | 23    | 23     | 0.909      | 0.907                | 1.593               |
| b      | Cu        | s2_full | 23    | 24     | 0.873      | 0.871                | 1.689               |
| b      | Cu        | s2_full | 23    | 25     | 0.906      | 0.904                | 1.543               |
| b      | Cu        | s2_full | 23    | 26     | 0.910      | 0.913                | 1.699               |
| b      | Cu        | s2_full | 23    | 27     | 0.916      | 0.916                | 1.631               |
| b      | Cu        | s2_full | 23    | 28     | 0.867      | 0.866                | 1.663               |
| b      | Cu        | s2_1px  | 5     | 1      | 0.907      | 0.942                | 1.514               |
| b      | Cu        | s2_1px  | 5     | 2      | 0.924      | 0.952                | 1.649               |
| b      | Cu        | s2_1px  | 5     | 3      | 0.922      | 0.942                | 1.339               |
| b      | Cu        | s2_1px  | 5     | 4      | 0.926      | 0.953                | 1.455               |
| b      | Cu        | s2_1px  | 5     | 5      | 0.914      | 0.947                | 1.319               |
| b      | Cu        | s2_1px  | 5     | 6      | 0.922      | 0.947                | 1.329               |
| b      | Cu        | s2_1px  | 5     | 7      | 0.914      | 0.943                | 1.395               |
| b      | Cu        | s2_1px  | 5     | 8      | 0.916      | 0.947                | 1.530               |
| b      | Cu        | s2_1px  | 5     | 9      | 0.922      | 0.947                | 1.312               |
| b      | Cu        | s2_1px  | 5     | 10     | 0.929      | 0.957                | 1.549               |
| b      | Cu        | s2_1px  | 5     | 11     | 0.920      | 0.950                | 1.371               |
| b      | Cu        | s2_1px  | 5     | 12     | 0.925      | 0.953                | 1.503               |
| b      | Cu        | s2_1px  | 5     | 13     | 0.907      | 0.940                | 1.355               |
| b      | Cu        | s2_1px  | 5     | 14     | 0.926      | 0.953                | 1.454               |
| b      | Cu        | s2_1px  | 5     | 15     | 0.926      | 0.946                | 1.311               |
| b      | Cu        | s2_1px  | 5     | 16     | 0.917      | 0.952                | 1.596               |
| b      | Cu        | s2_1px  | 5     | 17     | 0.922      | 0.949                | 1.365               |
| b      | Cu        | s2_1px  | 5     | 18     | 0.922      | 0.950                | 1.374               |
| b      | Cu        | s2_1px  | 5     | 19     | 0.920      | 0.950                | 1.461               |
| b      | Cu        | s2_1px  | 5     | 20     | 0.918      | 0.943                | 1.328               |
| b      | Cu        | s2_1px  | 5     | 21     | 0.923      | 0.946                | 1.364               |
| b      | Cu        | s2_1px  | 5     | 22     | 0.928      | 0.953                | 1.404               |
| b      | Cu        | s2_1px  | 5     | 23     | 0.921      | 0.934                | 1.264               |
| b      | Cu        | s2_1px  | 5     | 24     | 0.914      | 0.947                | 1.489               |
| b      | Cu        | s2_1px  | 5     | 25     | 0.926      | 0.948                | 1.307               |
| b      | Cu        | s2_1px  | 5     | 26     | 0.916      | 0.953                | 1.437               |
| b      | Cu        | s2_1px  | 5     | 27     | 0.922      | 0.949                | 1.323               |
| b      | Cu        | s2_1px  | 5     | 28     | 0.913      | 0.935                | 1.235               |
| b      | Cu        | s2_1px  | 9     | 1      | 0.909      | 0.948                | 1.650               |
| b      | Cu        | s2_1px  | 9     | 2      | 0.926      | 0.955                | 1.604               |
| b      | Cu        | s2_1px  | 9     | 3      | 0.914      | 0.950                | 1.477               |
| b      | Cu        | s2_1px  | 9     | 4      | 0.923      | 0.956                | 1.566               |
| b      | Cu        | s2_1px  | 9     | 5      | 0.917      | 0.951                | 1.459               |
| b      | Cu        | s2_1px  | 9     | 6      | 0.921      | 0.952                | 1.445               |
| b      | Cu        | s2_1px  | 9     | 7      | 0.922      | 0.951                | 1.547               |
| b      | Cu        | s2_1px  | 9     | 8      | 0.911      | 0.944                | 1.626               |
| b      | Cu        | s2_1px  | 9     | 9      | 0.929      | 0.953                | 1.437               |
| b      | Cu        | s2_1px  | 9     | 10     | 0.930      | 0.964                | 1.607               |
| b      | Cu        | s2_1px  | 9     | 11     | 0.923      | 0.955                | 1.483               |
| b      | Cu        | s2_1px  | 9     | 12     | 0.923      | 0.958                | 1.568               |
| b      | Cu        | s2_1px  | 9     | 13     | 0.900      | 0.944                | 1.522               |
| b      | Cu        | s2_1px  | 9     | 14     | 0.930      | 0.962                | 1.580               |
| b      | Cu        | s2_1px  | 9     | 15     | 0.930      | 0.953                | 1.423               |
| b      | Cu        | s2_1px  | 9     | 16     | 0.928      | 0.960                | 1.674               |
| b      | Cu        | s2_1px  | 9     | 17     | 0.930      | 0.956                | 1.494               |
| b      | Cu        | s2_1px  | 9     | 18     | 0.925      | 0.952                | 1.478               |
| b      | Cu        | s2_1px  | 9     | 19     | 0.922      | 0.956                | 1.542               |
| b      | Cu        | s2_1px  | 9     | 20     | 0.918      | 0.950                | 1.491               |
| b      | Cu        | s2_1px  | 9     | 21     | 0.931      | 0.960                | 1.486               |
| b      | Cu        | s2_1px  | 9     | 22     | 0.932      | 0.956                | 1.488               |
| b      | Cu        | s2_1px  | 9     | 23     | 0.912      | 0.943                | 1.420               |
| b      | Cu        | s2_1px  | 9     | 24     | 0.915      | 0.953                | 1.620               |
| b      | Cu        | s2_1px  | 9     | 25     | 0.930      | 0.951                | 1.388               |
| b      | Cu        | s2_1px  | 9     | 26     | 0.920      | 0.955                | 1.601               |
| b      | Cu        | s2_1px  | 9     | 27     | 0.931      | 0.956                | 1.479               |
| b      | Cu        | s2_1px  | 9     | 28     | 0.913      | 0.945                | 1.402               |
| b      | Cu        | s2_1px  | 16    | 1      | 0.912      | 0.961                | 1.624               |
| b      | Cu        | s2_1px  | 16    | 3      | 0.925      | 0.962                | 1.458               |
| b      | Cu        | s2_1px  | 16    | 4      | 0.916      | 0.963                | 1.524               |
| b      | Cu        | s2_1px  | 16    | 5      | 0.914      | 0.957                | 1.498               |
| b      | Cu        | s2_1px  | 16    | 6      | 0.910      | 0.957                | 1.453               |
| b      | Cu        | s2_1px  | 16    | 7      | 0.901      | 0.953                | 1.555               |
| b      | Cu        | s2_1px  | 16    | 8      | 0.889      | 0.947                | 1.560               |
| b      | Cu        | s2_1px  | 16    | 9      | 0.915      | 0.956                | 1.452               |
| b      | Cu        | s2_1px  | 16    | 10     | 0.922      | 0.962                | 1.519               |
| b      | Cu        | s2_1px  | 16    | 11     | 0.914      | 0.958                | 1.483               |
| b      | Cu        | s2_1px  | 16    | 12     | 0.913      | 0.958                | 1.500               |
| b      | Cu        | s2_1px  | 16    | 13     | 0.873      | 0.947                | 1.586               |
| b      | Cu        | s2_1px  | 16    | 14     | 0.915      | 0.962                | 1.556               |
| b      | Cu        | s2_1px  | 16    | 15     | 0.915      | 0.955                | 1.439               |
| b      | Cu        | s2_1px  | 16    | 16     | 0.922      | 0.963                | 1.614               |
| b      | Cu        | s2_1px  | 16    | 17     | 0.913      | 0.961                | 1.506               |
| b      | Cu        | s2_1px  | 16    | 18     | 0.913      | 0.956                | 1.452               |
| b      | Cu        | s2_1px  | 16    | 20     | 0.905      | 0.954                | 1.550               |
| b      | Cu        | s2_1px  | 16    | 21     | 0.928      | 0.965                | 1.502               |
| b      | Cu        | s2_1px  | 16    | 22     | 0.922      | 0.955                | 1.411               |
| b      | Cu        | s2_1px  | 16    | 23     | 0.905      | 0.951                | 1.465               |
| b      | Cu        | s2_1px  | 16    | 24     | 0.860      | 0.947                | 1.611               |
| b      | Cu        | s2_1px  | 16    | 25     | 0.918      | 0.955                | 1.392               |
| b      | Cu        | s2_1px  | 16    | 26     | 0.912      | 0.963                | 1.620               |
| b      | Cu        | s2_1px  | 16    | 27     | 0.922      | 0.964                | 1.526               |
| b      | Cu        | s2_1px  | 16    | 28     | 0.890      | 0.946                | 1.488               |
| b      | Cu        | s2_1px  | 23    | 1      | 0.914      | 0.969                | 1.560               |
| b      | Cu        | s2_1px  | 23    | 3      | 0.924      | 0.964                | 1.424               |
| b      | Cu        | s2_1px  | 23    | 4      | 0.917      | 0.967                | 1.494               |
| b      | Cu        | s2_1px  | 23    | 5      | 0.915      | 0.964                | 1.494               |
| b      | Cu        | s2_1px  | 23    | 6      | 0.917      | 0.962                | 1.443               |
| b      | Cu        | s2_1px  | 23    | 7      | 0.899      | 0.955                | 1.527               |
| b      | Cu        | s2_1px  | 23    | 8      | 0.915      | 0.963                | 1.512               |
| b      | Cu        | s2_1px  | 23    | 9      | 0.911      | 0.959                | 1.443               |
| b      | Cu        | s2_1px  | 23    | 10     | 0.920      | 0.961                | 1.463               |
| b      | Cu        | s2_1px  | 23    | 11     | 0.912      | 0.963                | 1.469               |
| b      | Cu        | s2_1px  | 23    | 12     | 0.919      | 0.964                | 1.449               |
| b      | Cu        | s2_1px  | 23    | 13     | 0.891      | 0.959                | 1.593               |
| b      | Cu        | s2_1px  | 23    | 15     | 0.915      | 0.960                | 1.435               |
| b      | Cu        | s2_1px  | 23    | 16     | 0.921      | 0.970                | 1.562               |
| b      | Cu        | s2_1px  | 23    | 17     | 0.907      | 0.955                | 1.488               |
| b      | Cu        | s2_1px  | 23    | 18     | 0.906      | 0.958                | 1.438               |
| b      | Cu        | s2_1px  | 23    | 20     | 0.903      | 0.956                | 1.555               |
| b      | Cu        | s2_1px  | 23    | 21     | 0.919      | 0.965                | 1.497               |
| b      | Cu        | s2_1px  | 23    | 22     | 0.913      | 0.957                | 1.371               |
| b      | Cu        | s2_1px  | 23    | 23     | 0.900      | 0.955                | 1.478               |
| b      | Cu        | s2_1px  | 23    | 24     | 0.825      | 0.943                | 1.598               |
| b      | Cu        | s2_1px  | 23    | 25     | 0.920      | 0.958                | 1.384               |
| b      | Cu        | s2_1px  | 23    | 26     | 0.893      | 0.959                | 1.599               |
| b      | Cu        | s2_1px  | 23    | 27     | 0.914      | 0.966                | 1.527               |
| b      | Cu        | s2_1px  | 23    | 28     | 0.861      | 0.947                | 1.528               |
| b      | Zn        | s2_full | 5     | 1      | 0.924      | 0.853                | 6.478               |
| b      | Zn        | s2_full | 5     | 2      | 0.911      | 0.834                | 7.136               |
| b      | Zn        | s2_full | 5     | 3      | 0.936      | 0.877                | 6.011               |
| b      | Zn        | s2_full | 5     | 4      | 0.902      | 0.813                | 6.677               |
| b      | Zn        | s2_full | 5     | 5      | 0.941      | 0.879                | 5.708               |
| b      | Zn        | s2_full | 5     | 6      | 0.933      | 0.875                | 5.685               |
| b      | Zn        | s2_full | 5     | 7      | 0.931      | 0.874                | 6.138               |
| b      | Zn        | s2_full | 5     | 8      | 0.883      | 0.803                | 6.937               |
| b      | Zn        | s2_full | 5     | 9      | 0.934      | 0.874                | 5.750               |
| b      | Zn        | s2_full | 5     | 10     | 0.885      | 0.804                | 6.408               |
| b      | Zn        | s2_full | 5     | 11     | 0.927      | 0.867                | 5.983               |
| b      | Zn        | s2_full | 5     | 12     | 0.910      | 0.836                | 6.462               |
| b      | Zn        | s2_full | 5     | 13     | 0.948      | 0.895                | 6.318               |
| b      | Zn        | s2_full | 5     | 14     | 0.906      | 0.828                | 6.223               |
| b      | Zn        | s2_full | 5     | 15     | 0.930      | 0.866                | 5.495               |
| b      | Zn        | s2_full | 5     | 16     | 0.835      | 0.752                | 6.797               |
| b      | Zn        | s2_full | 5     | 17     | 0.926      | 0.854                | 6.087               |
| b      | Zn        | s2_full | 5     | 18     | 0.924      | 0.854                | 6.042               |
| b      | Zn        | s2_full | 5     | 19     | 0.915      | 0.848                | 6.082               |
| b      | Zn        | s2_full | 5     | 20     | 0.943      | 0.887                | 6.166               |
| b      | Zn        | s2_full | 5     | 21     | 0.916      | 0.836                | 6.155               |
| b      | Zn        | s2_full | 5     | 22     | 0.924      | 0.857                | 5.884               |
| b      | Zn        | s2_full | 5     | 23     | 0.947      | 0.891                | 5.706               |
| b      | Zn        | s2_full | 5     | 24     | 0.864      | 0.782                | 6.878               |
| b      | Zn        | s2_full | 5     | 25     | 0.918      | 0.855                | 5.462               |
| b      | Zn        | s2_full | 5     | 26     | 0.917      | 0.843                | 6.404               |
| b      | Zn        | s2_full | 5     | 27     | 0.929      | 0.853                | 6.186               |
| b      | Zn        | s2_full | 5     | 28     | 0.947      | 0.890                | 6.203               |
| b      | Zn        | s2_full | 9     | 1      | 0.919      | 0.848                | 7.297               |
| b      | Zn        | s2_full | 9     | 2      | 0.935      | 0.869                | 7.040               |
| b      | Zn        | s2_full | 9     | 3      | 0.910      | 0.846                | 6.087               |
| b      | Zn        | s2_full | 9     | 4      | 0.912      | 0.837                | 6.842               |
| b      | Zn        | s2_full | 9     | 5      | 0.912      | 0.846                | 6.115               |
| b      | Zn        | s2_full | 9     | 6      | 0.911      | 0.843                | 6.112               |
| b      | Zn        | s2_full | 9     | 7      | 0.912      | 0.844                | 6.635               |
| b      | Zn        | s2_full | 9     | 8      | 0.887      | 0.802                | 7.271               |
| b      | Zn        | s2_full | 9     | 9      | 0.912      | 0.843                | 6.068               |
| b      | Zn        | s2_full | 9     | 10     | 0.906      | 0.826                | 6.633               |
| b      | Zn        | s2_full | 9     | 11     | 0.913      | 0.850                | 6.464               |
| b      | Zn        | s2_full | 9     | 12     | 0.923      | 0.854                | 6.810               |
| b      | Zn        | s2_full | 9     | 13     | 0.925      | 0.859                | 6.518               |
| b      | Zn        | s2_full | 9     | 14     | 0.911      | 0.837                | 6.752               |
| b      | Zn        | s2_full | 9     | 15     | 0.908      | 0.836                | 5.998               |
| b      | Zn        | s2_full | 9     | 16     | 0.878      | 0.796                | 6.993               |
| b      | Zn        | s2_full | 9     | 17     | 0.912      | 0.837                | 6.432               |
| b      | Zn        | s2_full | 9     | 18     | 0.915      | 0.840                | 6.383               |
| b      | Zn        | s2_full | 9     | 19     | 0.917      | 0.848                | 6.938               |
| b      | Zn        | s2_full | 9     | 20     | 0.919      | 0.851                | 6.431               |
| b      | Zn        | s2_full | 9     | 21     | 0.892      | 0.808                | 6.356               |
| b      | Zn        | s2_full | 9     | 22     | 0.914      | 0.845                | 6.259               |
| b      | Zn        | s2_full | 9     | 23     | 0.921      | 0.856                | 5.915               |
| b      | Zn        | s2_full | 9     | 24     | 0.849      | 0.771                | 6.666               |
| b      | Zn        | s2_full | 9     | 25     | 0.902      | 0.829                | 6.085               |
| b      | Zn        | s2_full | 9     | 26     | 0.894      | 0.812                | 6.730               |
| b      | Zn        | s2_full | 9     | 27     | 0.897      | 0.814                | 6.338               |
| b      | Zn        | s2_full | 9     | 28     | 0.929      | 0.852                | 6.565               |
| b      | Zn        | s2_full | 16    | 1      | 0.927      | 0.879                | 7.140               |
| b      | Zn        | s2_full | 16    | 3      | 0.907      | 0.852                | 6.356               |
| b      | Zn        | s2_full | 16    | 4      | 0.921      | 0.870                | 6.690               |
| b      | Zn        | s2_full | 16    | 5      | 0.918      | 0.861                | 6.574               |
| b      | Zn        | s2_full | 16    | 6      | 0.919      | 0.859                | 6.385               |
| b      | Zn        | s2_full | 16    | 7      | 0.923      | 0.871                | 7.003               |
| b      | Zn        | s2_full | 16    | 8      | 0.916      | 0.862                | 7.101               |
| b      | Zn        | s2_full | 16    | 9      | 0.909      | 0.853                | 6.214               |
| b      | Zn        | s2_full | 16    | 10     | 0.923      | 0.872                | 6.751               |
| b      | Zn        | s2_full | 16    | 11     | 0.922      | 0.864                | 6.601               |
| b      | Zn        | s2_full | 16    | 12     | 0.918      | 0.859                | 6.356               |
| b      | Zn        | s2_full | 16    | 13     | 0.902      | 0.847                | 6.952               |
| b      | Zn        | s2_full | 16    | 14     | 0.921      | 0.871                | 6.782               |
| b      | Zn        | s2_full | 16    | 15     | 0.916      | 0.855                | 6.286               |
| b      | Zn        | s2_full | 16    | 16     | 0.927      | 0.877                | 7.314               |
| b      | Zn        | s2_full | 16    | 17     | 0.917      | 0.861                | 6.568               |
| b      | Zn        | s2_full | 16    | 18     | 0.918      | 0.860                | 6.569               |
| b      | Zn        | s2_full | 16    | 20     | 0.911      | 0.857                | 6.951               |
| b      | Zn        | s2_full | 16    | 21     | 0.894      | 0.835                | 6.201               |
| b      | Zn        | s2_full | 16    | 22     | 0.912      | 0.853                | 6.076               |
| b      | Zn        | s2_full | 16    | 23     | 0.903      | 0.847                | 6.344               |
| b      | Zn        | s2_full | 16    | 24     | 0.830      | 0.764                | 6.581               |
| b      | Zn        | s2_full | 16    | 25     | 0.909      | 0.847                | 6.330               |
| b      | Zn        | s2_full | 16    | 26     | 0.895      | 0.830                | 6.930               |
| b      | Zn        | s2_full | 16    | 27     | 0.889      | 0.828                | 6.296               |
| b      | Zn        | s2_full | 16    | 28     | 0.887      | 0.822                | 6.416               |
| b      | Zn        | s2_full | 23    | 1      | 0.923      | 0.879                | 6.942               |
| b      | Zn        | s2_full | 23    | 3      | 0.913      | 0.855                | 6.262               |
| b      | Zn        | s2_full | 23    | 4      | 0.918      | 0.871                | 6.575               |
| b      | Zn        | s2_full | 23    | 5      | 0.918      | 0.869                | 6.622               |
| b      | Zn        | s2_full | 23    | 6      | 0.914      | 0.866                | 6.425               |
| b      | Zn        | s2_full | 23    | 7      | 0.921      | 0.874                | 6.769               |
| b      | Zn        | s2_full | 23    | 8      | 0.918      | 0.870                | 6.676               |
| b      | Zn        | s2_full | 23    | 9      | 0.909      | 0.859                | 6.088               |
| b      | Zn        | s2_full | 23    | 10     | 0.918      | 0.871                | 6.615               |
| b      | Zn        | s2_full | 23    | 11     | 0.916      | 0.868                | 6.547               |
| b      | Zn        | s2_full | 23    | 12     | 0.914      | 0.861                | 6.350               |
| b      | Zn        | s2_full | 23    | 13     | 0.922      | 0.875                | 7.144               |
| b      | Zn        | s2_full | 23    | 15     | 0.913      | 0.862                | 6.330               |
| b      | Zn        | s2_full | 23    | 16     | 0.927      | 0.881                | 7.238               |
| b      | Zn        | s2_full | 23    | 17     | 0.918      | 0.872                | 6.603               |
| b      | Zn        | s2_full | 23    | 18     | 0.916      | 0.865                | 6.455               |
| b      | Zn        | s2_full | 23    | 20     | 0.924      | 0.878                | 7.016               |
| b      | Zn        | s2_full | 23    | 21     | 0.905      | 0.851                | 6.260               |
| b      | Zn        | s2_full | 23    | 22     | 0.913      | 0.860                | 6.108               |
| b      | Zn        | s2_full | 23    | 23     | 0.917      | 0.866                | 6.667               |
| b      | Zn        | s2_full | 23    | 24     | 0.851      | 0.788                | 6.723               |
| b      | Zn        | s2_full | 23    | 25     | 0.906      | 0.852                | 6.314               |
| b      | Zn        | s2_full | 23    | 26     | 0.914      | 0.865                | 7.205               |
| b      | Zn        | s2_full | 23    | 27     | 0.911      | 0.857                | 6.282               |
| b      | Zn        | s2_full | 23    | 28     | 0.877      | 0.816                | 6.582               |
| b      | Zn        | s2_1px  | 5     | 1      | 0.926      | 0.980                | 5.214               |
| b      | Zn        | s2_1px  | 5     | 2      | 0.879      | 0.965                | 5.434               |
| b      | Zn        | s2_1px  | 5     | 3      | 0.945      | 0.971                | 4.419               |
| b      | Zn        | s2_1px  | 5     | 4      | 0.925      | 0.974                | 5.003               |
| b      | Zn        | s2_1px  | 5     | 5      | 0.943      | 0.971                | 4.465               |
| b      | Zn        | s2_1px  | 5     | 6      | 0.945      | 0.971                | 4.570               |
| b      | Zn        | s2_1px  | 5     | 7      | 0.940      | 0.971                | 4.677               |
| b      | Zn        | s2_1px  | 5     | 8      | 0.922      | 0.974                | 5.042               |
| b      | Zn        | s2_1px  | 5     | 9      | 0.945      | 0.964                | 4.431               |
| b      | Zn        | s2_1px  | 5     | 10     | 0.882      | 0.971                | 5.203               |
| b      | Zn        | s2_1px  | 5     | 11     | 0.944      | 0.974                | 4.873               |
| b      | Zn        | s2_1px  | 5     | 12     | 0.906      | 0.969                | 5.195               |
| b      | Zn        | s2_1px  | 5     | 13     | 0.930      | 0.961                | 4.158               |
| b      | Zn        | s2_1px  | 5     | 14     | 0.925      | 0.974                | 5.110               |
| b      | Zn        | s2_1px  | 5     | 15     | 0.944      | 0.972                | 4.638               |
| b      | Zn        | s2_1px  | 5     | 16     | 0.810      | 0.963                | 5.178               |
| b      | Zn        | s2_1px  | 5     | 17     | 0.939      | 0.969                | 4.745               |
| b      | Zn        | s2_1px  | 5     | 18     | 0.939      | 0.969                | 4.753               |
| b      | Zn        | s2_1px  | 5     | 19     | 0.934      | 0.978                | 5.060               |
| b      | Zn        | s2_1px  | 5     | 20     | 0.938      | 0.966                | 4.293               |
| b      | Zn        | s2_1px  | 5     | 21     | 0.937      | 0.968                | 4.625               |
| b      | Zn        | s2_1px  | 5     | 22     | 0.939      | 0.974                | 4.892               |
| b      | Zn        | s2_1px  | 5     | 23     | 0.935      | 0.955                | 4.015               |
| b      | Zn        | s2_1px  | 5     | 24     | 0.911      | 0.968                | 4.538               |
| b      | Zn        | s2_1px  | 5     | 25     | 0.947      | 0.974                | 4.772               |
| b      | Zn        | s2_1px  | 5     | 26     | 0.929      | 0.971                | 4.716               |
| b      | Zn        | s2_1px  | 5     | 27     | 0.938      | 0.960                | 4.223               |
| b      | Zn        | s2_1px  | 5     | 28     | 0.922      | 0.947                | 3.643               |
| b      | Zn        | s2_1px  | 9     | 1      | 0.910      | 0.980                | 6.148               |
| b      | Zn        | s2_1px  | 9     | 2      | 0.876      | 0.954                | 5.583               |
| b      | Zn        | s2_1px  | 9     | 3      | 0.955      | 0.980                | 5.688               |
| b      | Zn        | s2_1px  | 9     | 4      | 0.919      | 0.969                | 5.787               |
| b      | Zn        | s2_1px  | 9     | 5      | 0.955      | 0.980                | 5.789               |
| b      | Zn        | s2_1px  | 9     | 6      | 0.939      | 0.971                | 5.643               |
| b      | Zn        | s2_1px  | 9     | 7      | 0.946      | 0.980                | 5.837               |
| b      | Zn        | s2_1px  | 9     | 8      | 0.904      | 0.971                | 5.776               |
| b      | Zn        | s2_1px  | 9     | 9      | 0.939      | 0.969                | 5.507               |
| b      | Zn        | s2_1px  | 9     | 10     | 0.914      | 0.967                | 5.742               |
| b      | Zn        | s2_1px  | 9     | 11     | 0.931      | 0.970                | 5.674               |
| b      | Zn        | s2_1px  | 9     | 12     | 0.928      | 0.963                | 5.624               |
| b      | Zn        | s2_1px  | 9     | 13     | 0.937      | 0.983                | 5.563               |
| b      | Zn        | s2_1px  | 9     | 14     | 0.930      | 0.966                | 5.788               |
| b      | Zn        | s2_1px  | 9     | 15     | 0.937      | 0.972                | 5.669               |
| b      | Zn        | s2_1px  | 9     | 16     | 0.842      | 0.961                | 5.834               |
| b      | Zn        | s2_1px  | 9     | 17     | 0.927      | 0.968                | 5.583               |
| b      | Zn        | s2_1px  | 9     | 18     | 0.930      | 0.968                | 5.572               |
| b      | Zn        | s2_1px  | 9     | 19     | 0.947      | 0.979                | 5.962               |
| b      | Zn        | s2_1px  | 9     | 20     | 0.951      | 0.980                | 5.674               |
| b      | Zn        | s2_1px  | 9     | 21     | 0.916      | 0.966                | 5.426               |
| b      | Zn        | s2_1px  | 9     | 22     | 0.922      | 0.965                | 5.767               |
| b      | Zn        | s2_1px  | 9     | 23     | 0.955      | 0.976                | 5.311               |
| b      | Zn        | s2_1px  | 9     | 24     | 0.866      | 0.971                | 5.590               |
| b      | Zn        | s2_1px  | 9     | 25     | 0.927      | 0.966                | 5.599               |
| b      | Zn        | s2_1px  | 9     | 26     | 0.915      | 0.978                | 5.826               |
| b      | Zn        | s2_1px  | 9     | 27     | 0.934      | 0.970                | 5.414               |
| b      | Zn        | s2_1px  | 9     | 28     | 0.943      | 0.969                | 4.683               |
| b      | Zn        | s2_1px  | 16    | 1      | 0.917      | 0.964                | 6.090               |
| b      | Zn        | s2_1px  | 16    | 3      | 0.928      | 0.974                | 6.098               |
| b      | Zn        | s2_1px  | 16    | 4      | 0.901      | 0.959                | 5.871               |
| b      | Zn        | s2_1px  | 16    | 5      | 0.914      | 0.968                | 6.041               |
| b      | Zn        | s2_1px  | 16    | 6      | 0.893      | 0.956                | 5.676               |
| b      | Zn        | s2_1px  | 16    | 7      | 0.920      | 0.965                | 5.928               |
| b      | Zn        | s2_1px  | 16    | 8      | 0.919      | 0.967                | 5.907               |
| b      | Zn        | s2_1px  | 16    | 9      | 0.904      | 0.956                | 5.515               |
| b      | Zn        | s2_1px  | 16    | 10     | 0.904      | 0.958                | 5.805               |
| b      | Zn        | s2_1px  | 16    | 11     | 0.905      | 0.959                | 5.747               |
| b      | Zn        | s2_1px  | 16    | 12     | 0.854      | 0.947                | 5.441               |
| b      | Zn        | s2_1px  | 16    | 13     | 0.906      | 0.983                | 6.294               |
| b      | Zn        | s2_1px  | 16    | 14     | 0.909      | 0.957                | 5.725               |
| b      | Zn        | s2_1px  | 16    | 15     | 0.886      | 0.955                | 5.666               |
| b      | Zn        | s2_1px  | 16    | 16     | 0.915      | 0.964                | 6.082               |
| b      | Zn        | s2_1px  | 16    | 17     | 0.917      | 0.959                | 5.612               |
| b      | Zn        | s2_1px  | 16    | 18     | 0.908      | 0.958                | 5.641               |
| b      | Zn        | s2_1px  | 16    | 20     | 0.912      | 0.975                | 6.023               |
| b      | Zn        | s2_1px  | 16    | 21     | 0.888      | 0.962                | 5.563               |
| b      | Zn        | s2_1px  | 16    | 22     | 0.870      | 0.952                | 5.654               |
| b      | Zn        | s2_1px  | 16    | 23     | 0.922      | 0.971                | 5.816               |
| b      | Zn        | s2_1px  | 16    | 24     | 0.838      | 0.972                | 5.899               |
| b      | Zn        | s2_1px  | 16    | 25     | 0.873      | 0.953                | 5.483               |
| b      | Zn        | s2_1px  | 16    | 26     | 0.905      | 0.972                | 6.054               |
| b      | Zn        | s2_1px  | 16    | 27     | 0.925      | 0.963                | 5.624               |
| b      | Zn        | s2_1px  | 16    | 28     | 0.926      | 0.980                | 5.651               |
| b      | Zn        | s2_1px  | 23    | 1      | 0.880      | 0.953                | 5.897               |
| b      | Zn        | s2_1px  | 23    | 3      | 0.915      | 0.963                | 6.287               |
| b      | Zn        | s2_1px  | 23    | 4      | 0.885      | 0.954                | 5.962               |
| b      | Zn        | s2_1px  | 23    | 5      | 0.913      | 0.958                | 6.213               |
| b      | Zn        | s2_1px  | 23    | 6      | 0.864      | 0.946                | 5.608               |
| b      | Zn        | s2_1px  | 23    | 7      | 0.905      | 0.957                | 5.927               |
| b      | Zn        | s2_1px  | 23    | 8      | 0.911      | 0.959                | 6.127               |
| b      | Zn        | s2_1px  | 23    | 9      | 0.863      | 0.947                | 5.505               |
| b      | Zn        | s2_1px  | 23    | 10     | 0.875      | 0.951                | 5.890               |
| b      | Zn        | s2_1px  | 23    | 11     | 0.884      | 0.952                | 5.855               |
| b      | Zn        | s2_1px  | 23    | 12     | 0.825      | 0.934                | 5.419               |
| b      | Zn        | s2_1px  | 23    | 13     | 0.930      | 0.973                | 6.504               |
| b      | Zn        | s2_1px  | 23    | 15     | 0.863      | 0.947                | 5.597               |
| b      | Zn        | s2_1px  | 23    | 16     | 0.904      | 0.959                | 6.196               |
| b      | Zn        | s2_1px  | 23    | 17     | 0.889      | 0.953                | 5.721               |
| b      | Zn        | s2_1px  | 23    | 18     | 0.889      | 0.955                | 5.844               |
| b      | Zn        | s2_1px  | 23    | 20     | 0.932      | 0.965                | 6.239               |
| b      | Zn        | s2_1px  | 23    | 21     | 0.899      | 0.954                | 5.669               |
| b      | Zn        | s2_1px  | 23    | 22     | 0.847      | 0.939                | 5.637               |
| b      | Zn        | s2_1px  | 23    | 23     | 0.933      | 0.963                | 6.036               |
| b      | Zn        | s2_1px  | 23    | 24     | 0.881      | 0.981                | 6.344               |
| b      | Zn        | s2_1px  | 23    | 25     | 0.846      | 0.944                | 5.364               |
| b      | Zn        | s2_1px  | 23    | 26     | 0.938      | 0.970                | 6.312               |
| b      | Zn        | s2_1px  | 23    | 27     | 0.920      | 0.957                | 5.828               |
| b      | Zn        | s2_1px  | 23    | 28     | 0.905      | 0.979                | 6.183               |

### R4 (a) (A10.4 a). Strata with >= 100 copies on both sides, and how many have lower coverage inside / unflagged (`r4a_summary`, 10 rows)

| split                | copy_type   | strata   | compared   | lower_coverage_in   |
|:---------------------|:------------|:---------|:-----------|:--------------------|
| inside_vs_outside    | hick        | 428      | 314        | 251                 |
| inside_vs_outside    | km          | 16       | 10         | 8                   |
| inside_vs_outside    | kmswir      | 16       | 10         | 8                   |
| inside_vs_outside    | lobell      | 64       | 44         | 34                  |
| inside_vs_outside    | marmit      | 28       | 16         | 12                  |
| unflagged_vs_flagged | hick        | 428      | 0          | 0                   |
| unflagged_vs_flagged | km          | 16       | 8          | 7                   |
| unflagged_vs_flagged | kmswir      | 16       | 0          | 0                   |
| unflagged_vs_flagged | lobell      | 64       | 39         | 30                  |
| unflagged_vs_flagged | marmit      | 28       | 13         | 10                  |

### R4 (a). All strata (`r4a_strata`, 1104 rows)

| split                | copy_type   | family   | level   | soil   | smc    | element   | g_s2    | rows_in   | rows_out   | coverage_in   | coverage_out   | compared   | lower_coverage_in   | note                                                    |
|:---------------------|:------------|:---------|:--------|:-------|:-------|:----------|:--------|:----------|:-----------|:--------------|:---------------|:-----------|:--------------------|:--------------------------------------------------------|
| inside_vs_outside    | marmit      | moisture | m1      | -      | nan    | Cu        | s2_full | 4185      | 321        | 0.876         | 0.925          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m1      | -      | nan    | Cu        | s2_full | 4111      | 395        | 0.876         | 0.911          | True       | True                | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m1      | -      | nan    | Cu        | s2_1px  | 939       | 183        | 0.929         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m1      | -      | nan    | Cu        | s2_1px  | 932       | 190        | 0.929         | 0.995          | True       | True                | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m1      | -      | nan    | Zn        | s2_full | 4185      | 321        | 0.861         | 0.888          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m1      | -      | nan    | Zn        | s2_full | 4116      | 390        | 0.861         | 0.887          | True       | True                | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m1      | -      | nan    | Zn        | s2_1px  | 939       | 183        | 0.965         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m1      | -      | nan    | Zn        | s2_1px  | 719       | 403        | 0.960         | 0.990          | True       | True                | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m2      | -      | nan    | Cu        | s2_full | 3093      | 1413       | 0.855         | 0.945          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m2      | -      | nan    | Cu        | s2_full | 2965      | 1541       | 0.854         | 0.938          | True       | True                | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m2      | -      | nan    | Cu        | s2_1px  | 774       | 348        | 0.911         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m2      | -      | nan    | Cu        | s2_1px  | 756       | 366        | 0.909         | 1.000          | True       | True                | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m2      | -      | nan    | Zn        | s2_full | 3093      | 1413       | 0.830         | 0.898          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m2      | -      | nan    | Zn        | s2_full | 2842      | 1664       | 0.816         | 0.911          | True       | True                | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m2      | -      | nan    | Zn        | s2_1px  | 774       | 348        | 0.968         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m2      | -      | nan    | Zn        | s2_1px  | 54        | 1068       | 0.963         | 0.978          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m3      | -      | nan    | Cu        | s2_full | 1578      | 2928       | 0.826         | 0.933          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m3      | -      | nan    | Cu        | s2_full | 1448      | 3058       | 0.820         | 0.931          | True       | True                | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m3      | -      | nan    | Cu        | s2_1px  | 453       | 669        | 0.940         | 0.942          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m3      | -      | nan    | Cu        | s2_1px  | 401       | 721        | 0.943         | 0.940          | True       | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m3      | -      | nan    | Zn        | s2_full | 1578      | 2928       | 0.851         | 0.874          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m3      | -      | nan    | Zn        | s2_full | 1515      | 2991       | 0.846         | 0.876          | True       | True                | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m3      | -      | nan    | Zn        | s2_1px  | 453       | 669        | 0.980         | 0.976          | True       | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m3      | -      | nan    | Zn        | s2_1px  | 0         | 1122       | nan           | 0.978          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m4      | -      | nan    | Cu        | s2_full | 357       | 4149       | 0.821         | 0.907          | True       | True                | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m4      | -      | nan    | Cu        | s2_full | 313       | 4193       | 0.815         | 0.907          | True       | True                | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m4      | -      | nan    | Cu        | s2_1px  | 210       | 912        | 0.971         | 0.939          | True       | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m4      | -      | nan    | Cu        | s2_1px  | 177       | 945        | 0.972         | 0.940          | True       | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m4      | -      | nan    | Zn        | s2_full | 357       | 4149       | 0.986         | 0.862          | True       | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m4      | -      | nan    | Zn        | s2_full | 334       | 4172       | 0.985         | 0.863          | True       | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m4      | -      | nan    | Zn        | s2_1px  | 210       | 912        | 1.000         | 0.967          | True       | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m4      | -      | nan    | Zn        | s2_1px  | 0         | 1122       | nan           | 0.973          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m5      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.909          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m5      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.909          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m5      | -      | nan    | Cu        | s2_1px  | 0         | 1122       | nan           | 0.956          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m5      | -      | nan    | Cu        | s2_1px  | 0         | 1122       | nan           | 0.956          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m5      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.883          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m5      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.883          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m5      | -      | nan    | Zn        | s2_1px  | 0         | 1122       | nan           | 0.977          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m5      | -      | nan    | Zn        | s2_1px  | 0         | 1122       | nan           | 0.977          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m6      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.911          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m6      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.911          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m6      | -      | nan    | Cu        | s2_1px  | 0         | 1122       | nan           | 0.960          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m6      | -      | nan    | Cu        | s2_1px  | 0         | 1122       | nan           | 0.960          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m6      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.887          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m6      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.887          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m6      | -      | nan    | Zn        | s2_1px  | 0         | 1122       | nan           | 0.977          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m6      | -      | nan    | Zn        | s2_1px  | 0         | 1122       | nan           | 0.977          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m7      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.913          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m7      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.913          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m7      | -      | nan    | Cu        | s2_1px  | 0         | 1122       | nan           | 0.963          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m7      | -      | nan    | Cu        | s2_1px  | 0         | 1122       | nan           | 0.963          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m7      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.890          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m7      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.890          | False      | False               | nan                                                     |
| inside_vs_outside    | marmit      | moisture | m7      | -      | nan    | Zn        | s2_1px  | 0         | 1122       | nan           | 0.975          | False      | False               | nan                                                     |
| unflagged_vs_flagged | marmit      | moisture | m7      | -      | nan    | Zn        | s2_1px  | 0         | 1122       | nan           | 0.975          | False      | False               | nan                                                     |
| inside_vs_outside    | km          | km       | k1      | -      | nan    | Cu        | s2_full | 360       | 4146       | 0.725         | 0.895          | True       | True                | nan                                                     |
| unflagged_vs_flagged | km          | km       | k1      | -      | nan    | Cu        | s2_full | 350       | 4156       | 0.717         | 0.895          | True       | True                | nan                                                     |
| inside_vs_outside    | km          | km       | k1      | -      | nan    | Cu        | s2_1px  | 1005      | 117        | 0.943         | 0.974          | True       | True                | nan                                                     |
| unflagged_vs_flagged | km          | km       | k1      | -      | nan    | Cu        | s2_1px  | 986       | 136        | 0.942         | 0.978          | True       | True                | nan                                                     |
| inside_vs_outside    | km          | km       | k1      | -      | nan    | Zn        | s2_full | 360       | 4146       | 0.967         | 0.845          | True       | False               | nan                                                     |
| unflagged_vs_flagged | km          | km       | k1      | -      | nan    | Zn        | s2_full | 360       | 4146       | 0.967         | 0.845          | True       | False               | nan                                                     |
| inside_vs_outside    | km          | km       | k1      | -      | nan    | Zn        | s2_1px  | 1005      | 117        | 0.940         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | km          | km       | k1      | -      | nan    | Zn        | s2_1px  | 852       | 270        | 0.930         | 1.000          | True       | True                | nan                                                     |
| inside_vs_outside    | km          | km       | k2      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.888          | False      | False               | nan                                                     |
| unflagged_vs_flagged | km          | km       | k2      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.888          | False      | False               | nan                                                     |
| inside_vs_outside    | km          | km       | k2      | -      | nan    | Cu        | s2_1px  | 663       | 459        | 0.950         | 0.967          | True       | True                | nan                                                     |
| unflagged_vs_flagged | km          | km       | k2      | -      | nan    | Cu        | s2_1px  | 610       | 512        | 0.948         | 0.969          | True       | True                | nan                                                     |
| inside_vs_outside    | km          | km       | k2      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.859          | False      | False               | nan                                                     |
| unflagged_vs_flagged | km          | km       | k2      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.859          | False      | False               | nan                                                     |
| inside_vs_outside    | km          | km       | k2      | -      | nan    | Zn        | s2_1px  | 663       | 459        | 0.946         | 0.983          | True       | True                | nan                                                     |
| unflagged_vs_flagged | km          | km       | k2      | -      | nan    | Zn        | s2_1px  | 558       | 564        | 0.939         | 0.982          | True       | True                | nan                                                     |
| inside_vs_outside    | km          | km       | k3      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.882          | False      | False               | nan                                                     |
| unflagged_vs_flagged | km          | km       | k3      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.882          | False      | False               | nan                                                     |
| inside_vs_outside    | km          | km       | k3      | -      | nan    | Cu        | s2_1px  | 213       | 909        | 0.939         | 0.963          | True       | True                | nan                                                     |
| unflagged_vs_flagged | km          | km       | k3      | -      | nan    | Cu        | s2_1px  | 163       | 959        | 0.933         | 0.962          | True       | True                | nan                                                     |
| inside_vs_outside    | km          | km       | k3      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.875          | False      | False               | nan                                                     |
| unflagged_vs_flagged | km          | km       | k3      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.875          | False      | False               | nan                                                     |
| inside_vs_outside    | km          | km       | k3      | -      | nan    | Zn        | s2_1px  | 213       | 909        | 0.944         | 0.978          | True       | True                | nan                                                     |
| unflagged_vs_flagged | km          | km       | k3      | -      | nan    | Zn        | s2_1px  | 144       | 978        | 0.931         | 0.978          | True       | True                | nan                                                     |
| inside_vs_outside    | km          | km       | k4      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.878          | False      | False               | nan                                                     |
| unflagged_vs_flagged | km          | km       | k4      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.878          | False      | False               | nan                                                     |
| inside_vs_outside    | km          | km       | k4      | -      | nan    | Cu        | s2_1px  | 105       | 1017       | 0.933         | 0.964          | True       | True                | nan                                                     |
| unflagged_vs_flagged | km          | km       | k4      | -      | nan    | Cu        | s2_1px  | 64        | 1058       | 0.922         | 0.963          | False      | False               | nan                                                     |
| inside_vs_outside    | km          | km       | k4      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.885          | False      | False               | nan                                                     |
| unflagged_vs_flagged | km          | km       | k4      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.885          | False      | False               | nan                                                     |
| inside_vs_outside    | km          | km       | k4      | -      | nan    | Zn        | s2_1px  | 105       | 1017       | 0.990         | 0.975          | True       | False               | nan                                                     |
| unflagged_vs_flagged | km          | km       | k4      | -      | nan    | Zn        | s2_1px  | 42        | 1080       | 0.976         | 0.977          | False      | False               | nan                                                     |
| inside_vs_outside    | kmswir      | kmswir   | k1      | -      | nan    | Cu        | s2_full | 360       | 4146       | 0.711         | 0.896          | True       | True                | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k1      | -      | nan    | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k1      | -      | nan    | Cu        | s2_1px  | 1005      | 117        | 0.944         | 0.983          | True       | True                | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k1      | -      | nan    | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k1      | -      | nan    | Zn        | s2_full | 360       | 4146       | 0.969         | 0.844          | True       | False               | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k1      | -      | nan    | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k1      | -      | nan    | Zn        | s2_1px  | 1005      | 117        | 0.939         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k1      | -      | nan    | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k2      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.886          | False      | False               | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k2      | -      | nan    | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k2      | -      | nan    | Cu        | s2_1px  | 663       | 459        | 0.949         | 0.969          | True       | True                | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k2      | -      | nan    | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k2      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.862          | False      | False               | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k2      | -      | nan    | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k2      | -      | nan    | Zn        | s2_1px  | 663       | 459        | 0.947         | 0.987          | True       | True                | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k2      | -      | nan    | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k3      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.879          | False      | False               | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k3      | -      | nan    | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k3      | -      | nan    | Cu        | s2_1px  | 213       | 909        | 0.934         | 0.970          | True       | True                | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k3      | -      | nan    | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k3      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.876          | False      | False               | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k3      | -      | nan    | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k3      | -      | nan    | Zn        | s2_1px  | 213       | 909        | 0.944         | 0.974          | True       | True                | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k3      | -      | nan    | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k4      | -      | nan    | Cu        | s2_full | 0         | 4506       | nan           | 0.880          | False      | False               | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k4      | -      | nan    | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k4      | -      | nan    | Cu        | s2_1px  | 105       | 1017       | 0.933         | 0.971          | True       | True                | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k4      | -      | nan    | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k4      | -      | nan    | Zn        | s2_full | 0         | 4506       | nan           | 0.886          | False      | False               | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k4      | -      | nan    | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | kmswir      | kmswir   | k4      | -      | nan    | Zn        | s2_1px  | 105       | 1017       | 0.990         | 0.969          | True       | False               | nan                                                     |
| unflagged_vs_flagged | kmswir      | kmswir   | k4      | -      | nan    | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | s2_full | 2160      | 2346       | 0.853         | 0.945          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | s2_full | 1869      | 2637       | 0.848         | 0.938          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | s2_1px  | 852       | 270        | 0.942         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | s2_1px  | 748       | 374        | 0.944         | 0.981          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | s2_full | 2160      | 2346       | 0.849         | 0.866          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | s2_full | 1982      | 2524       | 0.837         | 0.874          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | s2_1px  | 852       | 270        | 0.980         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | s2_1px  | 239       | 883        | 0.979         | 0.986          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | s2_full | 312       | 4194       | 0.676         | 0.932          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | s2_full | 235       | 4271       | 0.638         | 0.929          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | s2_1px  | 558       | 564        | 0.944         | 0.989          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | s2_1px  | 205       | 917        | 0.927         | 0.976          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | s2_full | 312       | 4194       | 1.000         | 0.851          | True       | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | s2_full | 290       | 4216       | 1.000         | 0.852          | True       | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | s2_1px  | 558       | 564        | 0.984         | 0.995          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | s2_1px  | 5         | 1117       | 0.800         | 0.990          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.907          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.907          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | s2_1px  | 102       | 1020       | 0.941         | 0.969          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | s2_1px  | 39        | 1083       | 1.000         | 0.965          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.870          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.870          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | s2_1px  | 102       | 1020       | 1.000         | 0.978          | True       | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | s2_1px  | 0         | 1122       | nan           | 0.980          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.904          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.904          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | s2_1px  | 21        | 1101       | 0.857         | 0.969          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | s2_1px  | 10        | 1112       | 0.900         | 0.968          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.872          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.872          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | s2_1px  | 21        | 1101       | 1.000         | 0.973          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | s2_1px  | 0         | 1122       | nan           | 0.973          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | s2_full | 4374      | 132        | 0.872         | 0.742          | True       | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | s2_full | 4193      | 313        | 0.870         | 0.843          | True       | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | s2_1px  | 1113      | 9          | 0.959         | 0.778          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | s2_1px  | 950       | 172        | 0.954         | 0.977          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | s2_full | 4374      | 132        | 0.798         | 0.932          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | s2_full | 4405      | 101        | 0.802         | 0.802          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | s2_1px  | 1113      | 9          | 0.970         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | s2_1px  | 146       | 976        | 0.979         | 0.969          | True       | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | s2_full | 4395      | 111        | 0.900         | 0.604          | True       | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | s2_full | 3639      | 867        | 0.902         | 0.851          | True       | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | s2_1px  | 1113      | 9          | 0.956         | 0.667          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | s2_1px  | 677       | 445        | 0.942         | 0.971          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | s2_full | 4395      | 111        | 0.816         | 0.838          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | s2_full | 4472      | 34         | 0.819         | 0.529          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | s2_1px  | 1113      | 9          | 0.972         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | s2_1px  | 0         | 1122       | nan           | 0.972          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | s2_full | 4203      | 303        | 0.906         | 0.964          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | s2_full | 2575      | 1931       | 0.899         | 0.925          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | s2_1px  | 1089      | 33         | 0.962         | 0.909          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | s2_1px  | 406       | 716        | 0.943         | 0.971          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | s2_full | 4203      | 303        | 0.868         | 0.818          | True       | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | s2_full | 3932      | 574        | 0.867         | 0.850          | True       | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | s2_1px  | 1089      | 33         | 0.965         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | s2_1px  | 0         | 1122       | nan           | 0.966          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | s2_full | 3171      | 1335       | 0.882         | 0.957          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | s2_full | 2056      | 2450       | 0.868         | 0.935          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | s2_1px  | 957       | 165        | 0.958         | 0.982          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | s2_1px  | 336       | 786        | 0.938         | 0.972          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | s2_full | 3171      | 1335       | 0.858         | 0.896          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | s2_full | 2970      | 1536       | 0.856         | 0.895          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | s2_1px  | 957       | 165        | 0.953         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | s2_1px  | 0         | 1122       | nan           | 0.960          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | s2_full | 2244      | 2262       | 0.764         | 0.848          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | s2_full | 2078      | 2428       | 0.767         | 0.840          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | s2_1px  | 858       | 264        | 0.931         | 0.981          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | s2_1px  | 669       | 453        | 0.919         | 0.978          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | s2_full | 2244      | 2262       | 0.770         | 0.834          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | s2_full | 2045      | 2461       | 0.751         | 0.845          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | s2_1px  | 858       | 264        | 0.972         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | s2_1px  | 539       | 583        | 0.972         | 0.985          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | s2_full | 336       | 4170       | 0.458         | 0.859          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | s2_full | 185       | 4321       | 0.351         | 0.849          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | s2_1px  | 597       | 525        | 0.920         | 0.960          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | s2_1px  | 257       | 865        | 0.899         | 0.950          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | s2_full | 336       | 4170       | 0.970         | 0.778          | True       | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | s2_full | 335       | 4171       | 0.970         | 0.778          | True       | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | s2_1px  | 597       | 525        | 0.980         | 0.966          | True       | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | s2_1px  | 70        | 1052       | 0.971         | 0.973          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.871          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.871          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | s2_1px  | 147       | 975        | 0.905         | 0.946          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | s2_1px  | 37        | 1085       | 0.892         | 0.942          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.792          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.792          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | s2_1px  | 147       | 975        | 1.000         | 0.972          | True       | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | s2_1px  | 0         | 1122       | nan           | 0.976          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.892          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.892          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | s2_1px  | 24        | 1098       | 0.833         | 0.954          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | s2_1px  | 7         | 1115       | 0.714         | 0.952          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.803          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.803          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | s2_1px  | 24        | 1098       | 1.000         | 0.981          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | s2_1px  | 0         | 1122       | nan           | 0.981          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | s2_full | 3942      | 564        | 0.850         | 0.941          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | s2_full | 3468      | 1038       | 0.854         | 0.885          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | s2_1px  | 1071      | 51         | 0.937         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | s2_1px  | 961       | 161        | 0.943         | 0.925          | True       | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | s2_full | 3942      | 564        | 0.860         | 0.871          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | s2_full | 3485      | 1021       | 0.850         | 0.898          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | s2_1px  | 1071      | 51         | 0.979         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | s2_1px  | 313       | 809        | 0.974         | 0.981          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | s2_full | 3126      | 1380       | 0.850         | 0.941          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | s2_full | 1714      | 2792       | 0.847         | 0.897          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | s2_1px  | 954       | 168        | 0.944         | 0.958          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | s2_1px  | 392       | 730        | 0.934         | 0.953          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | s2_full | 3126      | 1380       | 0.841         | 0.860          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | s2_full | 2736      | 1770       | 0.842         | 0.854          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | s2_1px  | 954       | 168        | 0.981         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | s2_1px  | 0         | 1122       | nan           | 0.984          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | s2_full | 681       | 3825       | 0.777         | 0.939          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | s2_full | 191       | 4315       | 0.775         | 0.921          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | s2_1px  | 729       | 393        | 0.960         | 0.990          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | s2_1px  | 147       | 975        | 0.946         | 0.974          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | s2_full | 681       | 3825       | 0.868         | 0.883          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | s2_full | 476       | 4030       | 0.849         | 0.885          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | s2_1px  | 729       | 393        | 0.963         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | s2_1px  | 0         | 1122       | nan           | 0.976          | False      | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | s2_full | 279       | 4227       | 0.703         | 0.933          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | s2_full | 110       | 4396       | 0.682         | 0.925          | True       | True                | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | s2_1px  | 402       | 720        | 0.960         | 0.981          | True       | True                | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | s2_1px  | 102       | 1020       | 0.980         | 0.973          | True       | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | s2_full | 279       | 4227       | 1.000         | 0.877          | True       | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | s2_full | 186       | 4320       | 1.000         | 0.879          | True       | False               | nan                                                     |
| inside_vs_outside    | lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | s2_1px  | 402       | 720        | 0.973         | 0.967          | True       | False               | nan                                                     |
| unflagged_vs_flagged | lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | s2_1px  | 0         | 1122       | nan           | 0.969          | False      | False               | nan                                                     |
| inside_vs_outside    | hick        | hick     | s1v5    | H1     | 5.000  | Cu        | s2_full | 3039      | 1467       | 0.854         | 0.951          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v5    | H1     | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v5    | H1     | 5.000  | Cu        | s2_1px  | 939       | 183        | 0.936         | 0.973          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v5    | H1     | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v5    | H1     | 5.000  | Zn        | s2_full | 3039      | 1467       | 0.838         | 0.884          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v5    | H1     | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v5    | H1     | 5.000  | Zn        | s2_1px  | 939       | 183        | 0.976         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v5    | H1     | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v9    | H1     | 9.000  | Cu        | s2_full | 660       | 3846       | 0.726         | 0.931          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v9    | H1     | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v9    | H1     | 9.000  | Cu        | s2_1px  | 729       | 393        | 0.938         | 0.967          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v9    | H1     | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v9    | H1     | 9.000  | Zn        | s2_full | 660       | 3846       | 0.847         | 0.848          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v9    | H1     | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v9    | H1     | 9.000  | Zn        | s2_1px  | 729       | 393        | 0.970         | 0.997          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v9    | H1     | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v16   | H1     | 16.000 | Cu        | s2_full | 3         | 4503       | 0.000         | 0.913          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v16   | H1     | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v16   | H1     | 16.000 | Cu        | s2_1px  | 177       | 945        | 0.938         | 0.965          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v16   | H1     | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v16   | H1     | 16.000 | Zn        | s2_full | 3         | 4503       | 1.000         | 0.879          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v16   | H1     | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v16   | H1     | 16.000 | Zn        | s2_1px  | 177       | 945        | 0.983         | 0.961          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v16   | H1     | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v23   | H1     | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.915          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v23   | H1     | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v23   | H1     | 23.000 | Cu        | s2_1px  | 9         | 1113       | 0.667         | 0.971          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v23   | H1     | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v23   | H1     | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.879          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v23   | H1     | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s1v23   | H1     | 23.000 | Zn        | s2_1px  | 9         | 1113       | 1.000         | 0.952          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s1v23   | H1     | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s2v5    | H2     | 5.000  | Cu        | s2_full | 1257      | 3249       | 0.805         | 0.927          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s2v5    | H2     | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s2v5    | H2     | 5.000  | Cu        | s2_1px  | 795       | 327        | 0.950         | 0.957          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s2v5    | H2     | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s2v5    | H2     | 5.000  | Zn        | s2_full | 1257      | 3249       | 0.797         | 0.849          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s2v5    | H2     | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s2v5    | H2     | 5.000  | Zn        | s2_1px  | 795       | 327        | 0.951         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s2v5    | H2     | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s2v9    | H2     | 9.000  | Cu        | s2_full | 99        | 4407       | 0.687         | 0.912          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s2v9    | H2     | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s2v9    | H2     | 9.000  | Cu        | s2_1px  | 273       | 849        | 0.930         | 0.962          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s2v9    | H2     | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s2v9    | H2     | 9.000  | Zn        | s2_full | 99        | 4407       | 1.000         | 0.866          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s2v9    | H2     | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s2v9    | H2     | 9.000  | Zn        | s2_1px  | 273       | 849        | 0.963         | 0.951          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s2v9    | H2     | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v5    | H3     | 5.000  | Cu        | s2_full | 3480      | 1026       | 0.886         | 0.967          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v5    | H3     | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v5    | H3     | 5.000  | Cu        | s2_1px  | 990       | 132        | 0.940         | 0.955          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v5    | H3     | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v5    | H3     | 5.000  | Zn        | s2_full | 3480      | 1026       | 0.872         | 0.895          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v5    | H3     | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v5    | H3     | 5.000  | Zn        | s2_1px  | 990       | 132        | 0.967         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v5    | H3     | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v9    | H3     | 9.000  | Cu        | s2_full | 1962      | 2544       | 0.857         | 0.940          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v9    | H3     | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v9    | H3     | 9.000  | Cu        | s2_1px  | 840       | 282        | 0.946         | 0.961          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v9    | H3     | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v9    | H3     | 9.000  | Zn        | s2_full | 1962      | 2544       | 0.846         | 0.846          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v9    | H3     | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v9    | H3     | 9.000  | Zn        | s2_1px  | 840       | 282        | 0.974         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v9    | H3     | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v16   | H3     | 16.000 | Cu        | s2_full | 294       | 4212       | 0.673         | 0.918          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v16   | H3     | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v16   | H3     | 16.000 | Cu        | s2_1px  | 447       | 675        | 0.957         | 0.964          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v16   | H3     | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v16   | H3     | 16.000 | Zn        | s2_full | 294       | 4212       | 1.000         | 0.842          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v16   | H3     | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v16   | H3     | 16.000 | Zn        | s2_1px  | 447       | 675        | 0.975         | 0.973          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v16   | H3     | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v23   | H3     | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.900          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v23   | H3     | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v23   | H3     | 23.000 | Cu        | s2_1px  | 111       | 1011       | 0.955         | 0.965          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v23   | H3     | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v23   | H3     | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.855          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v23   | H3     | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s3v23   | H3     | 23.000 | Zn        | s2_1px  | 111       | 1011       | 0.973         | 0.961          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s3v23   | H3     | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v5    | H4     | 5.000  | Cu        | s2_full | 4077      | 429        | 0.847         | 0.946          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v5    | H4     | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v5    | H4     | 5.000  | Cu        | s2_1px  | 1080      | 42         | 0.953         | 0.952          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v5    | H4     | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v5    | H4     | 5.000  | Zn        | s2_full | 4077      | 429        | 0.812         | 0.816          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v5    | H4     | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v5    | H4     | 5.000  | Zn        | s2_1px  | 1080      | 42         | 0.973         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v5    | H4     | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v9    | H4     | 9.000  | Cu        | s2_full | 3222      | 1284       | 0.868         | 0.966          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v9    | H4     | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v9    | H4     | 9.000  | Cu        | s2_1px  | 966       | 156        | 0.953         | 0.974          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v9    | H4     | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v9    | H4     | 9.000  | Zn        | s2_full | 3222      | 1284       | 0.831         | 0.851          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v9    | H4     | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v9    | H4     | 9.000  | Zn        | s2_1px  | 966       | 156        | 0.964         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v9    | H4     | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v16   | H4     | 16.000 | Cu        | s2_full | 357       | 4149       | 0.725         | 0.926          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v16   | H4     | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v16   | H4     | 16.000 | Cu        | s2_1px  | 639       | 483        | 0.958         | 0.969          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v16   | H4     | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v16   | H4     | 16.000 | Zn        | s2_full | 357       | 4149       | 0.972         | 0.861          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v16   | H4     | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v16   | H4     | 16.000 | Zn        | s2_1px  | 639       | 483        | 0.942         | 0.981          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v16   | H4     | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v23   | H4     | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.909          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v23   | H4     | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v23   | H4     | 23.000 | Cu        | s2_1px  | 144       | 978        | 0.965         | 0.967          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v23   | H4     | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v23   | H4     | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.871          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v23   | H4     | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s4v23   | H4     | 23.000 | Zn        | s2_1px  | 144       | 978        | 0.979         | 0.950          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s4v23   | H4     | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v5    | H5     | 5.000  | Cu        | s2_full | 3603      | 903        | 0.903         | 0.973          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v5    | H5     | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v5    | H5     | 5.000  | Cu        | s2_1px  | 1026      | 96         | 0.944         | 0.969          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v5    | H5     | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v5    | H5     | 5.000  | Zn        | s2_full | 3603      | 903        | 0.873         | 0.904          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v5    | H5     | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v5    | H5     | 5.000  | Zn        | s2_1px  | 1026      | 96         | 0.969         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v5    | H5     | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v9    | H5     | 9.000  | Cu        | s2_full | 2196      | 2310       | 0.863         | 0.945          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v9    | H5     | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v9    | H5     | 9.000  | Cu        | s2_1px  | 858       | 264        | 0.943         | 0.977          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v9    | H5     | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v9    | H5     | 9.000  | Zn        | s2_full | 2196      | 2310       | 0.854         | 0.837          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v9    | H5     | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v9    | H5     | 9.000  | Zn        | s2_1px  | 858       | 264        | 0.974         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v9    | H5     | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v16   | H5     | 16.000 | Cu        | s2_full | 294       | 4212       | 0.663         | 0.923          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v16   | H5     | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v16   | H5     | 16.000 | Cu        | s2_1px  | 462       | 660        | 0.948         | 0.964          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v16   | H5     | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v16   | H5     | 16.000 | Zn        | s2_full | 294       | 4212       | 1.000         | 0.851          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v16   | H5     | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v16   | H5     | 16.000 | Zn        | s2_1px  | 462       | 660        | 0.970         | 0.967          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v16   | H5     | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v23   | H5     | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.908          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v23   | H5     | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v23   | H5     | 23.000 | Cu        | s2_1px  | 81        | 1041       | 0.926         | 0.967          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v23   | H5     | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v23   | H5     | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.869          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v23   | H5     | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s5v23   | H5     | 23.000 | Zn        | s2_1px  | 81        | 1041       | 1.000         | 0.955          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s5v23   | H5     | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v5    | H6     | 5.000  | Cu        | s2_full | 3984      | 522        | 0.911         | 0.967          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v5    | H6     | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v5    | H6     | 5.000  | Cu        | s2_1px  | 1077      | 45         | 0.948         | 0.933          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v5    | H6     | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v5    | H6     | 5.000  | Zn        | s2_full | 3984      | 522        | 0.874         | 0.885          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v5    | H6     | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v5    | H6     | 5.000  | Zn        | s2_1px  | 1077      | 45         | 0.969         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v5    | H6     | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v9    | H6     | 9.000  | Cu        | s2_full | 3183      | 1323       | 0.887         | 0.964          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v9    | H6     | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v9    | H6     | 9.000  | Cu        | s2_1px  | 963       | 159        | 0.947         | 0.981          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v9    | H6     | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v9    | H6     | 9.000  | Zn        | s2_full | 3183      | 1323       | 0.832         | 0.869          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v9    | H6     | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v9    | H6     | 9.000  | Zn        | s2_1px  | 963       | 159        | 0.967         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v9    | H6     | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v16   | H6     | 16.000 | Cu        | s2_full | 492       | 4014       | 0.762         | 0.919          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v16   | H6     | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v16   | H6     | 16.000 | Cu        | s2_1px  | 708       | 414        | 0.949         | 0.971          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v16   | H6     | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v16   | H6     | 16.000 | Zn        | s2_full | 492       | 4014       | 0.896         | 0.855          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v16   | H6     | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v16   | H6     | 16.000 | Zn        | s2_1px  | 708       | 414        | 0.935         | 0.993          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v16   | H6     | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v23   | H6     | 23.000 | Cu        | s2_full | 99        | 4407       | 0.697         | 0.908          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v23   | H6     | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v23   | H6     | 23.000 | Cu        | s2_1px  | 270       | 852        | 0.948         | 0.966          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v23   | H6     | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v23   | H6     | 23.000 | Zn        | s2_full | 99        | 4407       | 1.000         | 0.863          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v23   | H6     | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s6v23   | H6     | 23.000 | Zn        | s2_1px  | 270       | 852        | 0.952         | 0.944          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s6v23   | H6     | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v5    | H7     | 5.000  | Cu        | s2_full | 3552      | 954        | 0.892         | 0.966          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v5    | H7     | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v5    | H7     | 5.000  | Cu        | s2_1px  | 1011      | 111        | 0.941         | 0.964          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v5    | H7     | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v5    | H7     | 5.000  | Zn        | s2_full | 3552      | 954        | 0.869         | 0.895          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v5    | H7     | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v5    | H7     | 5.000  | Zn        | s2_1px  | 1011      | 111        | 0.968         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v5    | H7     | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v9    | H7     | 9.000  | Cu        | s2_full | 2109      | 2397       | 0.856         | 0.941          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v9    | H7     | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v9    | H7     | 9.000  | Cu        | s2_1px  | 849       | 273        | 0.947         | 0.963          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v9    | H7     | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v9    | H7     | 9.000  | Zn        | s2_full | 2109      | 2397       | 0.843         | 0.844          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v9    | H7     | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v9    | H7     | 9.000  | Zn        | s2_1px  | 849       | 273        | 0.974         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v9    | H7     | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v16   | H7     | 16.000 | Cu        | s2_full | 291       | 4215       | 0.646         | 0.927          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v16   | H7     | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v16   | H7     | 16.000 | Cu        | s2_1px  | 426       | 696        | 0.941         | 0.960          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v16   | H7     | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v16   | H7     | 16.000 | Zn        | s2_full | 291       | 4215       | 0.993         | 0.862          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v16   | H7     | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v16   | H7     | 16.000 | Zn        | s2_1px  | 426       | 696        | 0.965         | 0.966          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v16   | H7     | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v23   | H7     | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.907          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v23   | H7     | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v23   | H7     | 23.000 | Cu        | s2_1px  | 60        | 1062       | 0.867         | 0.960          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v23   | H7     | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v23   | H7     | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.874          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v23   | H7     | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s7v23   | H7     | 23.000 | Zn        | s2_1px  | 60        | 1062       | 1.000         | 0.955          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s7v23   | H7     | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v5    | H8     | 5.000  | Cu        | s2_full | 4158      | 348        | 0.803         | 0.888          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v5    | H8     | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v5    | H8     | 5.000  | Cu        | s2_1px  | 1083      | 39         | 0.946         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v5    | H8     | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v5    | H8     | 5.000  | Zn        | s2_full | 4158      | 348        | 0.807         | 0.759          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v5    | H8     | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v5    | H8     | 5.000  | Zn        | s2_1px  | 1083      | 39         | 0.973         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v5    | H8     | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v9    | H8     | 9.000  | Cu        | s2_full | 3408      | 1098       | 0.793         | 0.893          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v9    | H8     | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v9    | H8     | 9.000  | Cu        | s2_1px  | 984       | 138        | 0.943         | 0.949          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v9    | H8     | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v9    | H8     | 9.000  | Zn        | s2_full | 3408      | 1098       | 0.799         | 0.812          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v9    | H8     | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v9    | H8     | 9.000  | Zn        | s2_1px  | 984       | 138        | 0.967         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v9    | H8     | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v16   | H8     | 16.000 | Cu        | s2_full | 369       | 4137       | 0.623         | 0.928          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v16   | H8     | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v16   | H8     | 16.000 | Cu        | s2_1px  | 642       | 480        | 0.941         | 0.956          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v16   | H8     | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v16   | H8     | 16.000 | Zn        | s2_full | 369       | 4137       | 0.932         | 0.855          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v16   | H8     | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v16   | H8     | 16.000 | Zn        | s2_1px  | 642       | 480        | 0.953         | 0.985          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v16   | H8     | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v23   | H8     | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.908          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v23   | H8     | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v23   | H8     | 23.000 | Cu        | s2_1px  | 78        | 1044       | 0.910         | 0.967          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v23   | H8     | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v23   | H8     | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.870          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v23   | H8     | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s8v23   | H8     | 23.000 | Zn        | s2_1px  | 78        | 1044       | 1.000         | 0.956          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s8v23   | H8     | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v5    | H9     | 5.000  | Cu        | s2_full | 4278      | 228        | 0.911         | 0.956          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v5    | H9     | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v5    | H9     | 5.000  | Cu        | s2_1px  | 1089      | 33         | 0.948         | 0.909          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v5    | H9     | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v5    | H9     | 5.000  | Zn        | s2_full | 4278      | 228        | 0.875         | 0.855          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v5    | H9     | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v5    | H9     | 5.000  | Zn        | s2_1px  | 1089      | 33         | 0.963         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v5    | H9     | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v9    | H9     | 9.000  | Cu        | s2_full | 3852      | 654        | 0.898         | 0.963          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v9    | H9     | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v9    | H9     | 9.000  | Cu        | s2_1px  | 1059      | 63         | 0.953         | 0.952          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v9    | H9     | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v9    | H9     | 9.000  | Zn        | s2_full | 3852      | 654        | 0.836         | 0.881          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v9    | H9     | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v9    | H9     | 9.000  | Zn        | s2_1px  | 1059      | 63         | 0.967         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v9    | H9     | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v16   | H9     | 16.000 | Cu        | s2_full | 2718      | 1788       | 0.880         | 0.955          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v16   | H9     | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v16   | H9     | 16.000 | Cu        | s2_1px  | 915       | 207        | 0.950         | 0.986          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v16   | H9     | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v16   | H9     | 16.000 | Zn        | s2_full | 2718      | 1788       | 0.841         | 0.872          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v16   | H9     | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v16   | H9     | 16.000 | Zn        | s2_1px  | 915       | 207        | 0.946         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v16   | H9     | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v23   | H9     | 23.000 | Cu        | s2_full | 714       | 3792       | 0.811         | 0.919          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v23   | H9     | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v23   | H9     | 23.000 | Cu        | s2_1px  | 729       | 393        | 0.949         | 0.977          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v23   | H9     | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v23   | H9     | 23.000 | Zn        | s2_full | 714       | 3792       | 0.856         | 0.859          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v23   | H9     | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s9v23   | H9     | 23.000 | Zn        | s2_1px  | 729       | 393        | 0.919         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s9v23   | H9     | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v5   | H10    | 5.000  | Cu        | s2_full | 3660      | 846        | 0.841         | 0.954          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v5   | H10    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v5   | H10    | 5.000  | Cu        | s2_1px  | 1029      | 93         | 0.955         | 0.978          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v5   | H10    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v5   | H10    | 5.000  | Zn        | s2_full | 3660      | 846        | 0.798         | 0.832          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v5   | H10    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v5   | H10    | 5.000  | Zn        | s2_1px  | 1029      | 93         | 0.969         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v5   | H10    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v9   | H10    | 9.000  | Cu        | s2_full | 2157      | 2349       | 0.871         | 0.939          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v9   | H10    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v9   | H10    | 9.000  | Cu        | s2_1px  | 849       | 273        | 0.956         | 0.989          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v9   | H10    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v9   | H10    | 9.000  | Zn        | s2_full | 2157      | 2349       | 0.816         | 0.836          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v9   | H10    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v9   | H10    | 9.000  | Zn        | s2_1px  | 849       | 273        | 0.956         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v9   | H10    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v16  | H10    | 16.000 | Cu        | s2_full | 276       | 4230       | 0.750         | 0.920          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v16  | H10    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v16  | H10    | 16.000 | Cu        | s2_1px  | 399       | 723        | 0.962         | 0.961          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v16  | H10    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v16  | H10    | 16.000 | Zn        | s2_full | 276       | 4230       | 1.000         | 0.864          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v16  | H10    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v16  | H10    | 16.000 | Zn        | s2_1px  | 399       | 723        | 0.972         | 0.950          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v16  | H10    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v23  | H10    | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.908          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v23  | H10    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v23  | H10    | 23.000 | Cu        | s2_1px  | 57        | 1065       | 0.930         | 0.962          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v23  | H10    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v23  | H10    | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.871          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v23  | H10    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s10v23  | H10    | 23.000 | Zn        | s2_1px  | 57        | 1065       | 0.982         | 0.949          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s10v23  | H10    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v5   | H11    | 5.000  | Cu        | s2_full | 4002      | 504        | 0.908         | 0.966          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v5   | H11    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v5   | H11    | 5.000  | Cu        | s2_1px  | 1077      | 45         | 0.951         | 0.933          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v5   | H11    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v5   | H11    | 5.000  | Zn        | s2_full | 4002      | 504        | 0.867         | 0.869          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v5   | H11    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v5   | H11    | 5.000  | Zn        | s2_1px  | 1077      | 45         | 0.973         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v5   | H11    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v9   | H11    | 9.000  | Cu        | s2_full | 3054      | 1452       | 0.886         | 0.960          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v9   | H11    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v9   | H11    | 9.000  | Cu        | s2_1px  | 942       | 180        | 0.949         | 0.983          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v9   | H11    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v9   | H11    | 9.000  | Zn        | s2_full | 3054      | 1452       | 0.836         | 0.878          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v9   | H11    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v9   | H11    | 9.000  | Zn        | s2_1px  | 942       | 180        | 0.964         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v9   | H11    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v16  | H11    | 16.000 | Cu        | s2_full | 333       | 4173       | 0.703         | 0.918          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v16  | H11    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v16  | H11    | 16.000 | Cu        | s2_1px  | 594       | 528        | 0.948         | 0.970          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v16  | H11    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v16  | H11    | 16.000 | Zn        | s2_full | 333       | 4173       | 0.991         | 0.854          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v16  | H11    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v16  | H11    | 16.000 | Zn        | s2_1px  | 594       | 528        | 0.938         | 0.983          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v16  | H11    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v23  | H11    | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.905          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v23  | H11    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v23  | H11    | 23.000 | Cu        | s2_1px  | 126       | 996        | 0.960         | 0.964          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v23  | H11    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v23  | H11    | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.868          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v23  | H11    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s11v23  | H11    | 23.000 | Zn        | s2_1px  | 126       | 996        | 0.976         | 0.949          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s11v23  | H11    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v5   | H12    | 5.000  | Cu        | s2_full | 3906      | 600        | 0.871         | 0.972          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v5   | H12    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v5   | H12    | 5.000  | Cu        | s2_1px  | 1065      | 57         | 0.953         | 0.947          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v5   | H12    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v5   | H12    | 5.000  | Zn        | s2_full | 3906      | 600        | 0.834         | 0.848          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v5   | H12    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v5   | H12    | 5.000  | Zn        | s2_1px  | 1065      | 57         | 0.967         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v5   | H12    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v9   | H12    | 9.000  | Cu        | s2_full | 2463      | 2043       | 0.873         | 0.950          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v9   | H12    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v9   | H12    | 9.000  | Cu        | s2_1px  | 882       | 240        | 0.950         | 0.988          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v9   | H12    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v9   | H12    | 9.000  | Zn        | s2_full | 2463      | 2043       | 0.844         | 0.866          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v9   | H12    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v9   | H12    | 9.000  | Zn        | s2_1px  | 882       | 240        | 0.952         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v9   | H12    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v16  | H12    | 16.000 | Cu        | s2_full | 261       | 4245       | 0.682         | 0.916          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v16  | H12    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v16  | H12    | 16.000 | Cu        | s2_1px  | 396       | 726        | 0.960         | 0.957          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v16  | H12    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v16  | H12    | 16.000 | Zn        | s2_full | 261       | 4245       | 1.000         | 0.850          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v16  | H12    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v16  | H12    | 16.000 | Zn        | s2_1px  | 396       | 726        | 0.957         | 0.942          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v16  | H12    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v23  | H12    | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.905          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v23  | H12    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v23  | H12    | 23.000 | Cu        | s2_1px  | 33        | 1089       | 0.848         | 0.968          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v23  | H12    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v23  | H12    | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.861          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v23  | H12    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s12v23  | H12    | 23.000 | Zn        | s2_1px  | 33        | 1089       | 0.939         | 0.934          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s12v23  | H12    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v5   | H13    | 5.000  | Cu        | s2_full | 3234      | 1272       | 0.865         | 0.960          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v5   | H13    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v5   | H13    | 5.000  | Cu        | s2_1px  | 966       | 156        | 0.937         | 0.962          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v5   | H13    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v5   | H13    | 5.000  | Zn        | s2_full | 3234      | 1272       | 0.892         | 0.903          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v5   | H13    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v5   | H13    | 5.000  | Zn        | s2_1px  | 966       | 156        | 0.954         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v5   | H13    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v9   | H13    | 9.000  | Cu        | s2_full | 1455      | 3051       | 0.786         | 0.928          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v9   | H13    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v9   | H13    | 9.000  | Cu        | s2_1px  | 816       | 306        | 0.933         | 0.974          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v9   | H13    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v9   | H13    | 9.000  | Zn        | s2_full | 1455      | 3051       | 0.827         | 0.874          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v9   | H13    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v9   | H13    | 9.000  | Zn        | s2_1px  | 816       | 306        | 0.977         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v9   | H13    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v16  | H13    | 16.000 | Cu        | s2_full | 282       | 4224       | 0.543         | 0.924          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v16  | H13    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v16  | H13    | 16.000 | Cu        | s2_1px  | 402       | 720        | 0.915         | 0.965          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v16  | H13    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v16  | H13    | 16.000 | Zn        | s2_full | 282       | 4224       | 0.993         | 0.837          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v16  | H13    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v16  | H13    | 16.000 | Zn        | s2_1px  | 402       | 720        | 0.988         | 0.981          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v16  | H13    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v23  | H13    | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.919          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v23  | H13    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v23  | H13    | 23.000 | Cu        | s2_1px  | 93        | 1029       | 0.935         | 0.961          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v23  | H13    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v23  | H13    | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.875          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v23  | H13    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s13v23  | H13    | 23.000 | Zn        | s2_1px  | 93        | 1029       | 0.989         | 0.972          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s13v23  | H13    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v5   | H14    | 5.000  | Cu        | s2_full | 2910      | 1596       | 0.854         | 0.939          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v5   | H14    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v5   | H14    | 5.000  | Cu        | s2_1px  | 933       | 189        | 0.946         | 0.984          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v5   | H14    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v5   | H14    | 5.000  | Zn        | s2_full | 2910      | 1596       | 0.806         | 0.869          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v5   | H14    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v5   | H14    | 5.000  | Zn        | s2_1px  | 933       | 189        | 0.969         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v5   | H14    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v9   | H14    | 9.000  | Cu        | s2_full | 378       | 4128       | 0.704         | 0.924          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v9   | H14    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v9   | H14    | 9.000  | Cu        | s2_1px  | 651       | 471        | 0.955         | 0.970          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v9   | H14    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v9   | H14    | 9.000  | Zn        | s2_full | 378       | 4128       | 0.918         | 0.829          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v9   | H14    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v9   | H14    | 9.000  | Zn        | s2_1px  | 651       | 471        | 0.952         | 0.985          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v9   | H14    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v16  | H14    | 16.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.909          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v16  | H14    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v16  | H14    | 16.000 | Cu        | s2_1px  | 42        | 1080       | 0.833         | 0.967          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v16  | H14    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v16  | H14    | 16.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.871          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v16  | H14    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s14v16  | H14    | 16.000 | Zn        | s2_1px  | 42        | 1080       | 1.000         | 0.956          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s14v16  | H14    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v5   | H15    | 5.000  | Cu        | s2_full | 3954      | 552        | 0.910         | 0.960          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v5   | H15    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v5   | H15    | 5.000  | Cu        | s2_1px  | 1071      | 51         | 0.946         | 0.941          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v5   | H15    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v5   | H15    | 5.000  | Zn        | s2_full | 3954      | 552        | 0.862         | 0.891          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v5   | H15    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v5   | H15    | 5.000  | Zn        | s2_1px  | 1071      | 51         | 0.971         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v5   | H15    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v9   | H15    | 9.000  | Cu        | s2_full | 3132      | 1374       | 0.880         | 0.961          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v9   | H15    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v9   | H15    | 9.000  | Cu        | s2_1px  | 954       | 168        | 0.948         | 0.982          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v9   | H15    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v9   | H15    | 9.000  | Zn        | s2_full | 3132      | 1374       | 0.824         | 0.863          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v9   | H15    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v9   | H15    | 9.000  | Zn        | s2_1px  | 954       | 168        | 0.968         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v9   | H15    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v16  | H15    | 16.000 | Cu        | s2_full | 564       | 3942       | 0.784         | 0.916          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v16  | H15    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v16  | H15    | 16.000 | Cu        | s2_1px  | 714       | 408        | 0.945         | 0.971          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v16  | H15    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v16  | H15    | 16.000 | Zn        | s2_full | 564       | 3942       | 0.892         | 0.850          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v16  | H15    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v16  | H15    | 16.000 | Zn        | s2_1px  | 714       | 408        | 0.934         | 0.990          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v16  | H15    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v23  | H15    | 23.000 | Cu        | s2_full | 207       | 4299       | 0.696         | 0.912          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v23  | H15    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v23  | H15    | 23.000 | Cu        | s2_1px  | 354       | 768        | 0.958         | 0.961          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v23  | H15    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v23  | H15    | 23.000 | Zn        | s2_full | 207       | 4299       | 1.000         | 0.856          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v23  | H15    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s15v23  | H15    | 23.000 | Zn        | s2_1px  | 354       | 768        | 0.955         | 0.943          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s15v23  | H15    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v5   | H16    | 5.000  | Cu        | s2_full | 4284      | 222        | 0.795         | 0.887          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v5   | H16    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v5   | H16    | 5.000  | Cu        | s2_1px  | 1089      | 33         | 0.951         | 0.970          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v5   | H16    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v5   | H16    | 5.000  | Zn        | s2_full | 4284      | 222        | 0.760         | 0.604          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v5   | H16    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v5   | H16    | 5.000  | Zn        | s2_1px  | 1089      | 33         | 0.961         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v5   | H16    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v9   | H16    | 9.000  | Cu        | s2_full | 2844      | 1662       | 0.851         | 0.942          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v9   | H16    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v9   | H16    | 9.000  | Cu        | s2_1px  | 927       | 195        | 0.957         | 0.974          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v9   | H16    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v9   | H16    | 9.000  | Zn        | s2_full | 2844      | 1662       | 0.783         | 0.819          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v9   | H16    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v9   | H16    | 9.000  | Zn        | s2_1px  | 927       | 195        | 0.955         | 0.990          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v9   | H16    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v16  | H16    | 16.000 | Cu        | s2_full | 84        | 4422       | 0.690         | 0.917          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v16  | H16    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v16  | H16    | 16.000 | Cu        | s2_1px  | 261       | 861        | 0.943         | 0.970          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v16  | H16    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v16  | H16    | 16.000 | Zn        | s2_full | 84        | 4422       | 1.000         | 0.875          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v16  | H16    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v16  | H16    | 16.000 | Zn        | s2_1px  | 261       | 861        | 0.981         | 0.959          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v16  | H16    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v23  | H16    | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.916          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v23  | H16    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v23  | H16    | 23.000 | Cu        | s2_1px  | 9         | 1113       | 0.667         | 0.972          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v23  | H16    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v23  | H16    | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.881          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v23  | H16    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s16v23  | H16    | 23.000 | Zn        | s2_1px  | 9         | 1113       | 1.000         | 0.959          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s16v23  | H16    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v5   | H17    | 5.000  | Cu        | s2_full | 4260      | 246        | 0.899         | 0.939          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v5   | H17    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v5   | H17    | 5.000  | Cu        | s2_1px  | 1089      | 33         | 0.950         | 0.909          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v5   | H17    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v5   | H17    | 5.000  | Zn        | s2_full | 4260      | 246        | 0.856         | 0.821          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v5   | H17    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v5   | H17    | 5.000  | Zn        | s2_1px  | 1089      | 33         | 0.968         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v5   | H17    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v9   | H17    | 9.000  | Cu        | s2_full | 3660      | 846        | 0.886         | 0.973          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v9   | H17    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v9   | H17    | 9.000  | Cu        | s2_1px  | 1029      | 93         | 0.955         | 0.968          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v9   | H17    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v9   | H17    | 9.000  | Zn        | s2_full | 3660      | 846        | 0.831         | 0.865          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v9   | H17    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v9   | H17    | 9.000  | Zn        | s2_1px  | 1029      | 93         | 0.965         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v9   | H17    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v16  | H17    | 16.000 | Cu        | s2_full | 1371      | 3135       | 0.843         | 0.943          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v16  | H17    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v16  | H17    | 16.000 | Cu        | s2_1px  | 810       | 312        | 0.953         | 0.981          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v16  | H17    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v16  | H17    | 16.000 | Zn        | s2_full | 1371      | 3135       | 0.846         | 0.868          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v16  | H17    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v16  | H17    | 16.000 | Zn        | s2_1px  | 810       | 312        | 0.943         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v16  | H17    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v23  | H17    | 23.000 | Cu        | s2_full | 279       | 4227       | 0.724         | 0.920          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v23  | H17    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v23  | H17    | 23.000 | Cu        | s2_1px  | 399       | 723        | 0.955         | 0.956          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v23  | H17    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v23  | H17    | 23.000 | Zn        | s2_full | 279       | 4227       | 1.000         | 0.864          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v23  | H17    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s17v23  | H17    | 23.000 | Zn        | s2_1px  | 399       | 723        | 0.967         | 0.945          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s17v23  | H17    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v5   | H18    | 5.000  | Cu        | s2_full | 4227      | 279        | 0.903         | 0.946          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v5   | H18    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v5   | H18    | 5.000  | Cu        | s2_1px  | 1089      | 33         | 0.950         | 0.939          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v5   | H18    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v5   | H18    | 5.000  | Zn        | s2_full | 4227      | 279        | 0.856         | 0.824          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v5   | H18    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v5   | H18    | 5.000  | Zn        | s2_1px  | 1089      | 33         | 0.968         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v5   | H18    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v9   | H18    | 9.000  | Cu        | s2_full | 3498      | 1008       | 0.889         | 0.967          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v9   | H18    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v9   | H18    | 9.000  | Cu        | s2_1px  | 990       | 132        | 0.948         | 0.977          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v9   | H18    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v9   | H18    | 9.000  | Zn        | s2_full | 3498      | 1008       | 0.832         | 0.866          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v9   | H18    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v9   | H18    | 9.000  | Zn        | s2_1px  | 990       | 132        | 0.964         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v9   | H18    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v16  | H18    | 16.000 | Cu        | s2_full | 582       | 3924       | 0.773         | 0.923          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v16  | H18    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v16  | H18    | 16.000 | Cu        | s2_1px  | 717       | 405        | 0.946         | 0.975          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v16  | H18    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v16  | H18    | 16.000 | Zn        | s2_full | 582       | 3924       | 0.883         | 0.857          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v16  | H18    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v16  | H18    | 16.000 | Zn        | s2_1px  | 717       | 405        | 0.939         | 0.993          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v16  | H18    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v23  | H18    | 23.000 | Cu        | s2_full | 114       | 4392       | 0.702         | 0.906          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v23  | H18    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v23  | H18    | 23.000 | Cu        | s2_1px  | 288       | 834        | 0.944         | 0.963          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v23  | H18    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v23  | H18    | 23.000 | Zn        | s2_full | 114       | 4392       | 1.000         | 0.861          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v23  | H18    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s18v23  | H18    | 23.000 | Zn        | s2_1px  | 288       | 834        | 0.965         | 0.951          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s18v23  | H18    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s19v5   | H19    | 5.000  | Cu        | s2_full | 2583      | 1923       | 0.871         | 0.953          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s19v5   | H19    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s19v5   | H19    | 5.000  | Cu        | s2_1px  | 888       | 234        | 0.943         | 0.979          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s19v5   | H19    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s19v5   | H19    | 5.000  | Zn        | s2_full | 2583      | 1923       | 0.834         | 0.868          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s19v5   | H19    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s19v5   | H19    | 5.000  | Zn        | s2_1px  | 888       | 234        | 0.972         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s19v5   | H19    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s19v9   | H19    | 9.000  | Cu        | s2_full | 354       | 4152       | 0.701         | 0.920          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s19v9   | H19    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s19v9   | H19    | 9.000  | Cu        | s2_1px  | 636       | 486        | 0.947         | 0.969          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s19v9   | H19    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s19v9   | H19    | 9.000  | Zn        | s2_full | 354       | 4152       | 0.960         | 0.838          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s19v9   | H19    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s19v9   | H19    | 9.000  | Zn        | s2_1px  | 636       | 486        | 0.970         | 0.990          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s19v9   | H19    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v5   | H20    | 5.000  | Cu        | s2_full | 3600      | 906        | 0.887         | 0.971          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v5   | H20    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v5   | H20    | 5.000  | Cu        | s2_1px  | 1026      | 96         | 0.942         | 0.958          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v5   | H20    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v5   | H20    | 5.000  | Zn        | s2_full | 3600      | 906        | 0.884         | 0.900          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v5   | H20    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v5   | H20    | 5.000  | Zn        | s2_1px  | 1026      | 96         | 0.963         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v5   | H20    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v9   | H20    | 9.000  | Cu        | s2_full | 2283      | 2223       | 0.856         | 0.940          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v9   | H20    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v9   | H20    | 9.000  | Cu        | s2_1px  | 864       | 258        | 0.943         | 0.973          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v9   | H20    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v9   | H20    | 9.000  | Zn        | s2_full | 2283      | 2223       | 0.842         | 0.860          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v9   | H20    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v9   | H20    | 9.000  | Zn        | s2_1px  | 864       | 258        | 0.973         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v9   | H20    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v16  | H20    | 16.000 | Cu        | s2_full | 303       | 4203       | 0.637         | 0.931          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v16  | H20    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v16  | H20    | 16.000 | Cu        | s2_1px  | 510       | 612        | 0.943         | 0.962          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v16  | H20    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v16  | H20    | 16.000 | Zn        | s2_full | 303       | 4203       | 0.990         | 0.847          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v16  | H20    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v16  | H20    | 16.000 | Zn        | s2_1px  | 510       | 612        | 0.973         | 0.977          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v16  | H20    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v23  | H20    | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.913          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v23  | H20    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v23  | H20    | 23.000 | Cu        | s2_1px  | 117       | 1005       | 0.932         | 0.959          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v23  | H20    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v23  | H20    | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.878          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v23  | H20    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s20v23  | H20    | 23.000 | Zn        | s2_1px  | 117       | 1005       | 0.974         | 0.964          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s20v23  | H20    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v5   | H21    | 5.000  | Cu        | s2_full | 4404      | 102        | 0.887         | 0.873          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v5   | H21    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v5   | H21    | 5.000  | Cu        | s2_1px  | 1104      | 18         | 0.947         | 0.833          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v5   | H21    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v5   | H21    | 5.000  | Zn        | s2_full | 4404      | 102        | 0.837         | 0.804          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v5   | H21    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v5   | H21    | 5.000  | Zn        | s2_1px  | 1104      | 18         | 0.967         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v5   | H21    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v9   | H21    | 9.000  | Cu        | s2_full | 4257      | 249        | 0.889         | 0.940          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v9   | H21    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v9   | H21    | 9.000  | Cu        | s2_1px  | 1089      | 33         | 0.961         | 0.909          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v9   | H21    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v9   | H21    | 9.000  | Zn        | s2_full | 4257      | 249        | 0.813         | 0.723          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v9   | H21    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v9   | H21    | 9.000  | Zn        | s2_1px  | 1089      | 33         | 0.965         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v9   | H21    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v16  | H21    | 16.000 | Cu        | s2_full | 3099      | 1407       | 0.897         | 0.956          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v16  | H21    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v16  | H21    | 16.000 | Cu        | s2_1px  | 951       | 171        | 0.962         | 0.982          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v16  | H21    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v16  | H21    | 16.000 | Zn        | s2_full | 3099      | 1407       | 0.818         | 0.872          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v16  | H21    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v16  | H21    | 16.000 | Zn        | s2_1px  | 951       | 171        | 0.955         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v16  | H21    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v23  | H21    | 23.000 | Cu        | s2_full | 651       | 3855       | 0.842         | 0.922          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v23  | H21    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v23  | H21    | 23.000 | Cu        | s2_1px  | 729       | 393        | 0.953         | 0.987          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v23  | H21    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v23  | H21    | 23.000 | Zn        | s2_full | 651       | 3855       | 0.859         | 0.849          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v23  | H21    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s21v23  | H21    | 23.000 | Zn        | s2_1px  | 729       | 393        | 0.929         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s21v23  | H21    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v5   | H22    | 5.000  | Cu        | s2_full | 4200      | 306        | 0.906         | 0.964          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v5   | H22    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v5   | H22    | 5.000  | Cu        | s2_1px  | 1089      | 33         | 0.953         | 0.939          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v5   | H22    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v5   | H22    | 5.000  | Zn        | s2_full | 4200      | 306        | 0.857         | 0.856          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v5   | H22    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v5   | H22    | 5.000  | Zn        | s2_1px  | 1089      | 33         | 0.973         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v5   | H22    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v9   | H22    | 9.000  | Cu        | s2_full | 3531      | 975        | 0.897         | 0.963          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v9   | H22    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v9   | H22    | 9.000  | Cu        | s2_1px  | 1002      | 120        | 0.954         | 0.975          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v9   | H22    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v9   | H22    | 9.000  | Zn        | s2_full | 3531      | 975        | 0.834         | 0.884          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v9   | H22    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v9   | H22    | 9.000  | Zn        | s2_1px  | 1002      | 120        | 0.961         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v9   | H22    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v16  | H22    | 16.000 | Cu        | s2_full | 849       | 3657       | 0.819         | 0.920          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v16  | H22    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v16  | H22    | 16.000 | Cu        | s2_1px  | 741       | 381        | 0.941         | 0.984          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v16  | H22    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v16  | H22    | 16.000 | Zn        | s2_full | 849       | 3657       | 0.823         | 0.859          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v16  | H22    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v16  | H22    | 16.000 | Zn        | s2_1px  | 741       | 381        | 0.927         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v16  | H22    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v23  | H22    | 23.000 | Cu        | s2_full | 192       | 4314       | 0.755         | 0.911          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v23  | H22    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v23  | H22    | 23.000 | Cu        | s2_1px  | 330       | 792        | 0.958         | 0.957          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v23  | H22    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v23  | H22    | 23.000 | Zn        | s2_full | 192       | 4314       | 1.000         | 0.854          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v23  | H22    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s22v23  | H22    | 23.000 | Zn        | s2_1px  | 330       | 792        | 0.939         | 0.939          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s22v23  | H22    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v5   | H23    | 5.000  | Cu        | s2_full | 3690      | 816        | 0.903         | 0.971          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v5   | H23    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v5   | H23    | 5.000  | Cu        | s2_1px  | 1035      | 87         | 0.931         | 0.966          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v5   | H23    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v5   | H23    | 5.000  | Zn        | s2_full | 3690      | 816        | 0.888         | 0.909          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v5   | H23    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v5   | H23    | 5.000  | Zn        | s2_1px  | 1035      | 87         | 0.951         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v5   | H23    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v9   | H23    | 9.000  | Cu        | s2_full | 2607      | 1899       | 0.876         | 0.948          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v9   | H23    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v9   | H23    | 9.000  | Cu        | s2_1px  | 891       | 231        | 0.937         | 0.965          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v9   | H23    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v9   | H23    | 9.000  | Zn        | s2_full | 2607      | 1899       | 0.850         | 0.865          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v9   | H23    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v9   | H23    | 9.000  | Zn        | s2_1px  | 891       | 231        | 0.970         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v9   | H23    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v16  | H23    | 16.000 | Cu        | s2_full | 357       | 4149       | 0.706         | 0.927          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v16  | H23    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v16  | H23    | 16.000 | Cu        | s2_1px  | 639       | 483        | 0.948         | 0.954          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v16  | H23    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v16  | H23    | 16.000 | Zn        | s2_full | 357       | 4149       | 0.958         | 0.837          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v16  | H23    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v16  | H23    | 16.000 | Zn        | s2_1px  | 639       | 483        | 0.959         | 0.988          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v16  | H23    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v23  | H23    | 23.000 | Cu        | s2_full | 123       | 4383       | 0.634         | 0.915          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v23  | H23    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v23  | H23    | 23.000 | Cu        | s2_1px  | 300       | 822        | 0.930         | 0.965          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v23  | H23    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v23  | H23    | 23.000 | Zn        | s2_full | 123       | 4383       | 1.000         | 0.862          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v23  | H23    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s23v23  | H23    | 23.000 | Zn        | s2_1px  | 300       | 822        | 0.977         | 0.959          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s23v23  | H23    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v5   | H24    | 5.000  | Cu        | s2_full | 3747      | 759        | 0.773         | 0.851          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v5   | H24    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v5   | H24    | 5.000  | Cu        | s2_1px  | 1041      | 81         | 0.943         | 0.988          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v5   | H24    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v5   | H24    | 5.000  | Zn        | s2_full | 3747      | 759        | 0.785         | 0.768          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v5   | H24    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v5   | H24    | 5.000  | Zn        | s2_1px  | 1041      | 81         | 0.965         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v5   | H24    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v9   | H24    | 9.000  | Cu        | s2_full | 2775      | 1731       | 0.733         | 0.792          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v9   | H24    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v9   | H24    | 9.000  | Cu        | s2_1px  | 915       | 207        | 0.949         | 0.971          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v9   | H24    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v9   | H24    | 9.000  | Zn        | s2_full | 2775      | 1731       | 0.757         | 0.793          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v9   | H24    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v9   | H24    | 9.000  | Zn        | s2_1px  | 915       | 207        | 0.965         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v9   | H24    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v16  | H24    | 16.000 | Cu        | s2_full | 453       | 4053       | 0.532         | 0.835          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v16  | H24    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v16  | H24    | 16.000 | Cu        | s2_1px  | 705       | 417        | 0.938         | 0.964          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v16  | H24    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v16  | H24    | 16.000 | Zn        | s2_full | 453       | 4053       | 0.843         | 0.755          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v16  | H24    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v16  | H24    | 16.000 | Zn        | s2_1px  | 705       | 417        | 0.966         | 0.983          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v16  | H24    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v23  | H24    | 23.000 | Cu        | s2_full | 258       | 4248       | 0.477         | 0.895          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v23  | H24    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v23  | H24    | 23.000 | Cu        | s2_1px  | 393       | 729        | 0.913         | 0.959          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v23  | H24    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v23  | H24    | 23.000 | Zn        | s2_full | 258       | 4248       | 0.988         | 0.776          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v23  | H24    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s24v23  | H24    | 23.000 | Zn        | s2_1px  | 393       | 729        | 0.985         | 0.979          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s24v23  | H24    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v5   | H25    | 5.000  | Cu        | s2_full | 4422      | 84         | 0.906         | 0.929          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v5   | H25    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v5   | H25    | 5.000  | Cu        | s2_1px  | 1107      | 15         | 0.950         | 0.800          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v5   | H25    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v5   | H25    | 5.000  | Zn        | s2_full | 4422      | 84         | 0.855         | 0.869          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v5   | H25    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v5   | H25    | 5.000  | Zn        | s2_1px  | 1107      | 15         | 0.974         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v5   | H25    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v9   | H25    | 9.000  | Cu        | s2_full | 4389      | 117        | 0.900         | 0.949          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v9   | H25    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v9   | H25    | 9.000  | Cu        | s2_1px  | 1104      | 18         | 0.953         | 0.833          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v9   | H25    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v9   | H25    | 9.000  | Zn        | s2_full | 4389      | 117        | 0.829         | 0.846          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v9   | H25    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v9   | H25    | 9.000  | Zn        | s2_1px  | 1104      | 18         | 0.966         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v9   | H25    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v16  | H25    | 16.000 | Cu        | s2_full | 4161      | 345        | 0.894         | 0.957          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v16  | H25    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v16  | H25    | 16.000 | Cu        | s2_1px  | 1083      | 39         | 0.957         | 0.923          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v16  | H25    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v16  | H25    | 16.000 | Zn        | s2_full | 4161      | 345        | 0.847         | 0.849          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v16  | H25    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v16  | H25    | 16.000 | Zn        | s2_1px  | 1083      | 39         | 0.951         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v16  | H25    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v23  | H25    | 23.000 | Cu        | s2_full | 3609      | 897        | 0.887         | 0.972          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v23  | H25    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v23  | H25    | 23.000 | Cu        | s2_1px  | 1026      | 96         | 0.957         | 0.969          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v23  | H25    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v23  | H25    | 23.000 | Zn        | s2_full | 3609      | 897        | 0.841         | 0.894          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v23  | H25    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s25v23  | H25    | 23.000 | Zn        | s2_1px  | 1026      | 96         | 0.939         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s25v23  | H25    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v5   | H26    | 5.000  | Cu        | s2_full | 3414      | 1092       | 0.865         | 0.945          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v5   | H26    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v5   | H26    | 5.000  | Cu        | s2_1px  | 984       | 138        | 0.947         | 0.993          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v5   | H26    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v5   | H26    | 5.000  | Zn        | s2_full | 3414      | 1092       | 0.835         | 0.869          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v5   | H26    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v5   | H26    | 5.000  | Zn        | s2_1px  | 984       | 138        | 0.967         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v5   | H26    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v9   | H26    | 9.000  | Cu        | s2_full | 1683      | 2823       | 0.803         | 0.913          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v9   | H26    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v9   | H26    | 9.000  | Cu        | s2_1px  | 819       | 303        | 0.945         | 0.983          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v9   | H26    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v9   | H26    | 9.000  | Zn        | s2_full | 1683      | 2823       | 0.795         | 0.823          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v9   | H26    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v9   | H26    | 9.000  | Zn        | s2_1px  | 819       | 303        | 0.969         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v9   | H26    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v16  | H26    | 16.000 | Cu        | s2_full | 234       | 4272       | 0.573         | 0.921          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v16  | H26    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v16  | H26    | 16.000 | Cu        | s2_1px  | 372       | 750        | 0.954         | 0.967          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v16  | H26    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v16  | H26    | 16.000 | Zn        | s2_full | 234       | 4272       | 0.987         | 0.822          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v16  | H26    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v16  | H26    | 16.000 | Zn        | s2_1px  | 372       | 750        | 0.976         | 0.971          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v16  | H26    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v23  | H26    | 23.000 | Cu        | s2_full | 0         | 4506       | nan           | 0.913          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v23  | H26    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v23  | H26    | 23.000 | Cu        | s2_1px  | 27        | 1095       | 0.852         | 0.962          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v23  | H26    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v23  | H26    | 23.000 | Zn        | s2_full | 0         | 4506       | nan           | 0.865          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v23  | H26    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s26v23  | H26    | 23.000 | Zn        | s2_1px  | 27        | 1095       | 1.000         | 0.969          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s26v23  | H26    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v5   | H27    | 5.000  | Cu        | s2_full | 4278      | 228        | 0.894         | 0.939          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v5   | H27    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v5   | H27    | 5.000  | Cu        | s2_1px  | 1089      | 33         | 0.949         | 0.939          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v5   | H27    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v5   | H27    | 5.000  | Zn        | s2_full | 4278      | 228        | 0.854         | 0.833          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v5   | H27    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v5   | H27    | 5.000  | Zn        | s2_1px  | 1089      | 33         | 0.959         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v5   | H27    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v9   | H27    | 9.000  | Cu        | s2_full | 3852      | 654        | 0.863         | 0.968          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v9   | H27    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v9   | H27    | 9.000  | Cu        | s2_1px  | 1059      | 63         | 0.957         | 0.952          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v9   | H27    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v9   | H27    | 9.000  | Zn        | s2_full | 3852      | 654        | 0.810         | 0.836          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v9   | H27    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v9   | H27    | 9.000  | Zn        | s2_1px  | 1059      | 63         | 0.968         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v9   | H27    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v16  | H27    | 16.000 | Cu        | s2_full | 2637      | 1869       | 0.878         | 0.951          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v16  | H27    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v16  | H27    | 16.000 | Cu        | s2_1px  | 903       | 219        | 0.959         | 0.986          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v16  | H27    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v16  | H27    | 16.000 | Zn        | s2_full | 2637      | 1869       | 0.810         | 0.854          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v16  | H27    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v16  | H27    | 16.000 | Zn        | s2_1px  | 903       | 219        | 0.955         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v16  | H27    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v23  | H27    | 23.000 | Cu        | s2_full | 417       | 4089       | 0.811         | 0.926          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v23  | H27    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v23  | H27    | 23.000 | Cu        | s2_1px  | 690       | 432        | 0.961         | 0.975          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v23  | H27    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v23  | H27    | 23.000 | Zn        | s2_full | 417       | 4089       | 0.918         | 0.851          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v23  | H27    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s27v23  | H27    | 23.000 | Zn        | s2_1px  | 690       | 432        | 0.941         | 0.984          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s27v23  | H27    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v5   | H28    | 5.000  | Cu        | s2_full | 4140      | 366        | 0.894         | 0.932          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v5   | H28    | 5.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v5   | H28    | 5.000  | Cu        | s2_1px  | 1083      | 39         | 0.934         | 0.974          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v5   | H28    | 5.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v5   | H28    | 5.000  | Zn        | s2_full | 4140      | 366        | 0.893         | 0.866          | True       | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v5   | H28    | 5.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v5   | H28    | 5.000  | Zn        | s2_1px  | 1083      | 39         | 0.946         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v5   | H28    | 5.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v9   | H28    | 9.000  | Cu        | s2_full | 3672      | 834        | 0.856         | 0.950          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v9   | H28    | 9.000  | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v9   | H28    | 9.000  | Cu        | s2_1px  | 1035      | 87         | 0.941         | 0.989          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v9   | H28    | 9.000  | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v9   | H28    | 9.000  | Zn        | s2_full | 3672      | 834        | 0.846         | 0.879          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v9   | H28    | 9.000  | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v9   | H28    | 9.000  | Zn        | s2_1px  | 1035      | 87         | 0.966         | 1.000          | False      | False               | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v9   | H28    | 9.000  | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v16  | H28    | 16.000 | Cu        | s2_full | 2499      | 2007       | 0.817         | 0.884          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v16  | H28    | 16.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v16  | H28    | 16.000 | Cu        | s2_1px  | 882       | 240        | 0.939         | 0.971          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v16  | H28    | 16.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v16  | H28    | 16.000 | Zn        | s2_full | 2499      | 2007       | 0.800         | 0.849          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v16  | H28    | 16.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v16  | H28    | 16.000 | Zn        | s2_1px  | 882       | 240        | 0.974         | 1.000          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v16  | H28    | 16.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v23  | H28    | 23.000 | Cu        | s2_full | 690       | 3816       | 0.691         | 0.897          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v23  | H28    | 23.000 | Cu        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v23  | H28    | 23.000 | Cu        | s2_1px  | 729       | 393        | 0.944         | 0.954          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v23  | H28    | 23.000 | Cu        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v23  | H28    | 23.000 | Zn        | s2_full | 690       | 3816       | 0.799         | 0.819          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v23  | H28    | 23.000 | Zn        | s2_full | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |
| inside_vs_outside    | hick        | hick     | s28v23  | H28    | 23.000 | Zn        | s2_1px  | 729       | 393        | 0.970         | 0.995          | True       | True                | nan                                                     |
| unflagged_vs_flagged | hick        | hick     | s28v23  | H28    | 23.000 | Zn        | s2_1px  | 0         | 0          | nan           | nan            | False      | False               | not available: no outer-model sigma-hat on these copies |

### R4 (b). Pre-specified summary (full-mask, 5 vol%) (`r4b_summary_fullmask_5vol`, 1 rows)

| n_soils   | median_share_detected   | min_share   | max_share   | label    |
|:----------|:------------------------|:------------|:------------|:---------|
| 32        | 0.887                   | 0.052       | 1.000       | detected |

### R4 (b). Detector thresholds per outer fold and S2 group (`r4b_detector_thresholds`, 30 rows)

| repeat   | fold   | g_s2    | n_fit   | threshold   |
|:---------|:-------|:--------|:--------|:------------|
| 0        | 0      | s2_full | 1191    | 11.436      |
| 0        | 0      | s2_1px  | 310     | 9.447       |
| 0        | 1      | s2_full | 1201    | 11.879      |
| 0        | 1      | s2_1px  | 300     | 9.793       |
| 0        | 2      | s2_full | 1196    | 11.482      |
| 0        | 2      | s2_1px  | 305     | 10.164      |
| 0        | 3      | s2_full | 1230    | 11.672      |
| 0        | 3      | s2_1px  | 271     | 9.938       |
| 0        | 4      | s2_full | 1190    | 11.870      |
| 0        | 4      | s2_1px  | 310     | 9.736       |
| 1        | 0      | s2_full | 1199    | 11.790      |
| 1        | 0      | s2_1px  | 301     | 9.703       |
| 1        | 1      | s2_full | 1208    | 11.785      |
| 1        | 1      | s2_1px  | 293     | 9.962       |
| 1        | 2      | s2_full | 1210    | 11.795      |
| 1        | 2      | s2_1px  | 291     | 9.672       |
| 1        | 3      | s2_full | 1193    | 11.709      |
| 1        | 3      | s2_1px  | 308     | 10.244      |
| 1        | 4      | s2_full | 1198    | 11.498      |
| 1        | 4      | s2_1px  | 303     | 10.452      |
| 2        | 0      | s2_full | 1213    | 11.734      |
| 2        | 0      | s2_1px  | 288     | 9.606       |
| 2        | 1      | s2_full | 1211    | 11.627      |
| 2        | 1      | s2_1px  | 290     | 9.364       |
| 2        | 2      | s2_full | 1207    | 11.436      |
| 2        | 2      | s2_1px  | 294     | 9.767       |
| 2        | 3      | s2_full | 1195    | 11.838      |
| 2        | 3      | s2_1px  | 305     | 9.765       |
| 2        | 4      | s2_full | 1182    | 11.456      |
| 2        | 4      | s2_1px  | 319     | 9.610       |

### R4 (b). Detection, false alarms and coverage of undetected copies (`r4b_detection`, 278 rows)

| copy_type   | family   | level   | soil   | smc    | g_s2    | rows   | share_detected   | false_alarm_real   | Cu_coverage_undetected   | Cu_coverage_all   | Zn_coverage_undetected   | Zn_coverage_all   | n_undetected   |
|:------------|:---------|:--------|:-------|:-------|:--------|:-------|:-----------------|:-------------------|:-------------------------|:------------------|:-------------------------|:------------------|:---------------|
| real        | obs      | -       | -      | 0.000  | s2_full | 4506   | 0.055            | 0.055              | 0.909                    | 0.909             | 0.913                    | 0.911             | 4258           |
| real        | obs      | -       | -      | 0.000  | s2_1px  | 1122   | 0.061            | 0.061              | 0.915                    | 0.914             | 0.904                    | 0.907             | 1054           |
| marmit      | moisture | m1      | -      | nan    | s2_full | 4506   | 0.100            | 0.055              | 0.886                    | 0.879             | 0.869                    | 0.863             | 4057           |
| marmit      | moisture | m1      | -      | nan    | s2_1px  | 1122   | 0.106            | 0.061              | 0.943                    | 0.940             | 0.972                    | 0.971             | 1003           |
| marmit      | moisture | m2      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.883             | nan                      | 0.851             | 0              |
| marmit      | moisture | m2      | -      | nan    | s2_1px  | 1122   | 0.966            | 0.061              | 0.921                    | 0.939             | 0.974                    | 0.978             | 38             |
| marmit      | moisture | m3      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.896             | nan                      | 0.866             | 0              |
| marmit      | moisture | m3      | -      | nan    | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.941             | nan                      | 0.978             | 0              |
| marmit      | moisture | m4      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.901             | nan                      | 0.872             | 0              |
| marmit      | moisture | m4      | -      | nan    | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.945             | nan                      | 0.973             | 0              |
| marmit      | moisture | m5      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.909             | nan                      | 0.883             | 0              |
| marmit      | moisture | m5      | -      | nan    | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.956             | nan                      | 0.977             | 0              |
| marmit      | moisture | m6      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.911             | nan                      | 0.887             | 0              |
| marmit      | moisture | m6      | -      | nan    | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.960             | nan                      | 0.977             | 0              |
| marmit      | moisture | m7      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.913             | nan                      | 0.890             | 0              |
| marmit      | moisture | m7      | -      | nan    | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.963             | nan                      | 0.975             | 0              |
| km          | km       | k1      | -      | nan    | s2_full | 4506   | 0.999            | 0.055              | 1.000                    | 0.881             | 1.000                    | 0.855             | 3              |
| km          | km       | k1      | -      | nan    | s2_1px  | 1122   | 0.824            | 0.061              | 0.879                    | 0.947             | 0.904                    | 0.947             | 198            |
| km          | km       | k2      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.888             | nan                      | 0.859             | 0              |
| km          | km       | k2      | -      | nan    | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.957             | nan                      | 0.961             | 0              |
| km          | km       | k3      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.882             | nan                      | 0.875             | 0              |
| km          | km       | k3      | -      | nan    | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.958             | nan                      | 0.971             | 0              |
| km          | km       | k4      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.878             | nan                      | 0.885             | 0              |
| km          | km       | k4      | -      | nan    | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.961             | nan                      | 0.977             | 0              |
| kmswir      | kmswir   | k1      | -      | nan    | s2_full | 4506   | 0.999            | 0.055              | 1.000                    | 0.881             | 1.000                    | 0.854             | 3              |
| kmswir      | kmswir   | k1      | -      | nan    | s2_1px  | 1122   | 0.872            | 0.061              | 0.868                    | 0.948             | 0.875                    | 0.946             | 144            |
| kmswir      | kmswir   | k2      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.886             | nan                      | 0.862             | 0              |
| kmswir      | kmswir   | k2      | -      | nan    | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.957             | nan                      | 0.963             | 0              |
| kmswir      | kmswir   | k3      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.879             | nan                      | 0.876             | 0              |
| kmswir      | kmswir   | k3      | -      | nan    | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.963             | nan                      | 0.968             | 0              |
| kmswir      | kmswir   | k4      | -      | nan    | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.880             | nan                      | 0.886             | 0              |
| kmswir      | kmswir   | k4      | -      | nan    | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.967             | nan                      | 0.971             | 0              |
| lobell      | lob      | s1v5    | L1     | 5.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.901             | nan                      | 0.858             | 0              |
| lobell      | lob      | s1v5    | L1     | 5.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.956             | nan                      | 0.985             | 0              |
| lobell      | lob      | s1v9    | L1     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.914             | nan                      | 0.861             | 0              |
| lobell      | lob      | s1v9    | L1     | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.967             | nan                      | 0.989             | 0              |
| lobell      | lob      | s1v16   | L1     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.907             | nan                      | 0.870             | 0              |
| lobell      | lob      | s1v16   | L1     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.966             | nan                      | 0.980             | 0              |
| lobell      | lob      | s1v23   | L1     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.904             | nan                      | 0.872             | 0              |
| lobell      | lob      | s1v23   | L1     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.967             | nan                      | 0.973             | 0              |
| lobell      | lob      | s2v5    | L2     | 5.000  | s2_full | 4506   | 0.922            | 0.055              | 0.886                    | 0.868             | 0.795                    | 0.802             | 352            |
| lobell      | lob      | s2v5    | L2     | 5.000  | s2_1px  | 1122   | 0.988            | 0.061              | 0.929                    | 0.957             | 0.929                    | 0.971             | 14             |
| lobell      | lob      | s2v9    | L2     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.892             | nan                      | 0.816             | 0              |
| lobell      | lob      | s2v9    | L2     | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.954             | nan                      | 0.972             | 0              |
| lobell      | lob      | s2v16   | L2     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.910             | nan                      | 0.865             | 0              |
| lobell      | lob      | s2v16   | L2     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.961             | nan                      | 0.966             | 0              |
| lobell      | lob      | s2v23   | L2     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.904             | nan                      | 0.870             | 0              |
| lobell      | lob      | s2v23   | L2     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.962             | nan                      | 0.960             | 0              |
| lobell      | lob      | s3v5    | L3     | 5.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.806             | nan                      | 0.802             | 0              |
| lobell      | lob      | s3v5    | L3     | 5.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.943             | nan                      | 0.979             | 0              |
| lobell      | lob      | s3v9    | L3     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.829             | nan                      | 0.792             | 0              |
| lobell      | lob      | s3v9    | L3     | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.939             | nan                      | 0.973             | 0              |
| lobell      | lob      | s3v16   | L3     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.871             | nan                      | 0.792             | 0              |
| lobell      | lob      | s3v16   | L3     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.940             | nan                      | 0.976             | 0              |
| lobell      | lob      | s3v23   | L3     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.892             | nan                      | 0.803             | 0              |
| lobell      | lob      | s3v23   | L3     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.951             | nan                      | 0.981             | 0              |
| lobell      | lob      | s4v5    | L4     | 5.000  | s2_full | 4506   | 0.999            | 0.055              | 1.000                    | 0.861             | 0.250                    | 0.861             | 4              |
| lobell      | lob      | s4v5    | L4     | 5.000  | s2_1px  | 1122   | 0.984            | 0.061              | 0.778                    | 0.940             | 0.944                    | 0.980             | 18             |
| lobell      | lob      | s4v9    | L4     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.878             | nan                      | 0.847             | 0              |
| lobell      | lob      | s4v9    | L4     | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.947             | nan                      | 0.984             | 0              |
| lobell      | lob      | s4v16   | L4     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.915             | nan                      | 0.881             | 0              |
| lobell      | lob      | s4v16   | L4     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.971             | nan                      | 0.976             | 0              |
| lobell      | lob      | s4v23   | L4     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.919             | nan                      | 0.884             | 0              |
| lobell      | lob      | s4v23   | L4     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.973             | nan                      | 0.969             | 0              |
| hick        | hick     | s1v5    | H1     | 5.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.886             | nan                      | 0.853             | 0              |
| hick        | hick     | s1v5    | H1     | 5.000  | s2_1px  | 1122   | 0.987            | 0.061              | 0.733                    | 0.942             | 0.933                    | 0.980             | 15             |
| hick        | hick     | s1v9    | H1     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.901             | nan                      | 0.848             | 0              |
| hick        | hick     | s1v9    | H1     | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.948             | nan                      | 0.980             | 0              |
| hick        | hick     | s1v16   | H1     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.913             | nan                      | 0.879             | 0              |
| hick        | hick     | s1v16   | H1     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.961             | nan                      | 0.964             | 0              |
| hick        | hick     | s1v23   | H1     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.915             | nan                      | 0.879             | 0              |
| hick        | hick     | s1v23   | H1     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.969             | nan                      | 0.953             | 0              |
| hick        | hick     | s2v5    | H2     | 5.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.893             | nan                      | 0.834             | 0              |
| hick        | hick     | s2v5    | H2     | 5.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.952             | nan                      | 0.965             | 0              |
| hick        | hick     | s2v9    | H2     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.907             | nan                      | 0.869             | 0              |
| hick        | hick     | s2v9    | H2     | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.955             | nan                      | 0.954             | 0              |
| hick        | hick     | s3v5    | H3     | 5.000  | s2_full | 4506   | 0.904            | 0.055              | 0.873                    | 0.905             | 0.864                    | 0.877             | 434            |
| hick        | hick     | s3v5    | H3     | 5.000  | s2_1px  | 1122   | 0.263            | 0.061              | 0.949                    | 0.942             | 0.966                    | 0.971             | 827            |
| hick        | hick     | s3v9    | H3     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.904             | nan                      | 0.846             | 0              |
| hick        | hick     | s3v9    | H3     | 9.000  | s2_1px  | 1122   | 0.999            | 0.061              | 1.000                    | 0.950             | 1.000                    | 0.980             | 1              |
| hick        | hick     | s3v16   | H3     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.902             | nan                      | 0.852             | 0              |
| hick        | hick     | s3v16   | H3     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.962             | nan                      | 0.974             | 0              |
| hick        | hick     | s3v23   | H3     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.900             | nan                      | 0.855             | 0              |
| hick        | hick     | s3v23   | H3     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.964             | nan                      | 0.963             | 0              |
| hick        | hick     | s4v5    | H4     | 5.000  | s2_full | 4506   | 0.999            | 0.055              | 1.000                    | 0.856             | 0.333                    | 0.813             | 3              |
| hick        | hick     | s4v5    | H4     | 5.000  | s2_1px  | 1122   | 0.983            | 0.061              | 0.895                    | 0.953             | 0.947                    | 0.974             | 19             |
| hick        | hick     | s4v9    | H4     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.896             | nan                      | 0.837             | 0              |
| hick        | hick     | s4v9    | H4     | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.956             | nan                      | 0.969             | 0              |
| hick        | hick     | s4v16   | H4     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.910             | nan                      | 0.870             | 0              |
| hick        | hick     | s4v16   | H4     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.963             | nan                      | 0.959             | 0              |
| hick        | hick     | s4v23   | H4     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.909             | nan                      | 0.871             | 0              |
| hick        | hick     | s4v23   | H4     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.967             | nan                      | 0.954             | 0              |
| hick        | hick     | s5v5    | H5     | 5.000  | s2_full | 4506   | 0.673            | 0.055              | 0.898                    | 0.917             | 0.879                    | 0.879             | 1474           |
| hick        | hick     | s5v5    | H5     | 5.000  | s2_1px  | 1122   | 0.230            | 0.061              | 0.953                    | 0.947             | 0.969                    | 0.971             | 864            |
| hick        | hick     | s5v9    | H5     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.905             | nan                      | 0.846             | 0              |
| hick        | hick     | s5v9    | H5     | 9.000  | s2_1px  | 1122   | 0.999            | 0.061              | 1.000                    | 0.951             | 1.000                    | 0.980             | 1              |
| hick        | hick     | s5v16   | H5     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.906             | nan                      | 0.861             | 0              |
| hick        | hick     | s5v16   | H5     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.957             | nan                      | 0.968             | 0              |
| hick        | hick     | s5v23   | H5     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.908             | nan                      | 0.869             | 0              |
| hick        | hick     | s5v23   | H5     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.964             | nan                      | 0.958             | 0              |
| hick        | hick     | s6v5    | H6     | 5.000  | s2_full | 4506   | 0.120            | 0.055              | 0.921                    | 0.918             | 0.883                    | 0.875             | 3965           |
| hick        | hick     | s6v5    | H6     | 5.000  | s2_1px  | 1122   | 0.234            | 0.061              | 0.957                    | 0.947             | 0.969                    | 0.971             | 859            |
| hick        | hick     | s6v9    | H6     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.910             | nan                      | 0.843             | 0              |
| hick        | hick     | s6v9    | H6     | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.952             | nan                      | 0.971             | 0              |
| hick        | hick     | s6v16   | H6     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.902             | nan                      | 0.859             | 0              |
| hick        | hick     | s6v16   | H6     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.957             | nan                      | 0.956             | 0              |
| hick        | hick     | s6v23   | H6     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.903             | nan                      | 0.866             | 0              |
| hick        | hick     | s6v23   | H6     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.962             | nan                      | 0.946             | 0              |
| hick        | hick     | s7v5    | H7     | 5.000  | s2_full | 4506   | 0.801            | 0.055              | 0.873                    | 0.907             | 0.868                    | 0.874             | 896            |
| hick        | hick     | s7v5    | H7     | 5.000  | s2_1px  | 1122   | 0.619            | 0.061              | 0.939                    | 0.943             | 0.948                    | 0.971             | 427            |
| hick        | hick     | s7v9    | H7     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.901             | nan                      | 0.844             | 0              |
| hick        | hick     | s7v9    | H7     | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.951             | nan                      | 0.980             | 0              |
| hick        | hick     | s7v16   | H7     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.909             | nan                      | 0.871             | 0              |
| hick        | hick     | s7v16   | H7     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.953             | nan                      | 0.965             | 0              |
| hick        | hick     | s7v23   | H7     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.907             | nan                      | 0.874             | 0              |
| hick        | hick     | s7v23   | H7     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.955             | nan                      | 0.957             | 0              |
| hick        | hick     | s8v5    | H8     | 5.000  | s2_full | 4506   | 0.994            | 0.055              | 1.000                    | 0.810             | 0.862                    | 0.803             | 29             |
| hick        | hick     | s8v5    | H8     | 5.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.947             | nan                      | 0.974             | 0              |
| hick        | hick     | s8v9    | H8     | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.817             | nan                      | 0.802             | 0              |
| hick        | hick     | s8v9    | H8     | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.944             | nan                      | 0.971             | 0              |
| hick        | hick     | s8v16   | H8     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.903             | nan                      | 0.862             | 0              |
| hick        | hick     | s8v16   | H8     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.947             | nan                      | 0.967             | 0              |
| hick        | hick     | s8v23   | H8     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.908             | nan                      | 0.870             | 0              |
| hick        | hick     | s8v23   | H8     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.963             | nan                      | 0.959             | 0              |
| hick        | hick     | s9v5    | H9     | 5.000  | s2_full | 4506   | 0.062            | 0.055              | 0.917                    | 0.914             | 0.880                    | 0.874             | 4227           |
| hick        | hick     | s9v5    | H9     | 5.000  | s2_1px  | 1122   | 0.187            | 0.061              | 0.957                    | 0.947             | 0.964                    | 0.964             | 912            |
| hick        | hick     | s9v9    | H9     | 9.000  | s2_full | 4506   | 0.970            | 0.055              | 0.941                    | 0.908             | 0.846                    | 0.843             | 136            |
| hick        | hick     | s9v9    | H9     | 9.000  | s2_1px  | 1122   | 0.997            | 0.061              | 1.000                    | 0.953             | 1.000                    | 0.969             | 3              |
| hick        | hick     | s9v16   | H9     | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.910             | nan                      | 0.853             | 0              |
| hick        | hick     | s9v16   | H9     | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.956             | nan                      | 0.956             | 0              |
| hick        | hick     | s9v23   | H9     | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.902             | nan                      | 0.859             | 0              |
| hick        | hick     | s9v23   | H9     | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.959             | nan                      | 0.947             | 0              |
| hick        | hick     | s10v5   | H10    | 5.000  | s2_full | 4506   | 0.998            | 0.055              | 1.000                    | 0.862             | 1.000                    | 0.804             | 11             |
| hick        | hick     | s10v5   | H10    | 5.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.957             | nan                      | 0.971             | 0              |
| hick        | hick     | s10v9   | H10    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.906             | nan                      | 0.826             | 0              |
| hick        | hick     | s10v9   | H10    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.964             | nan                      | 0.967             | 0              |
| hick        | hick     | s10v16  | H10    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.910             | nan                      | 0.872             | 0              |
| hick        | hick     | s10v16  | H10    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.962             | nan                      | 0.958             | 0              |
| hick        | hick     | s10v23  | H10    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.908             | nan                      | 0.871             | 0              |
| hick        | hick     | s10v23  | H10    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.961             | nan                      | 0.951             | 0              |
| hick        | hick     | s11v5   | H11    | 5.000  | s2_full | 4506   | 0.464            | 0.055              | 0.905                    | 0.915             | 0.875                    | 0.867             | 2416           |
| hick        | hick     | s11v5   | H11    | 5.000  | s2_1px  | 1122   | 0.586            | 0.061              | 0.944                    | 0.950             | 0.966                    | 0.974             | 464            |
| hick        | hick     | s11v9   | H11    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.910             | nan                      | 0.850             | 0              |
| hick        | hick     | s11v9   | H11    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.955             | nan                      | 0.970             | 0              |
| hick        | hick     | s11v16  | H11    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.902             | nan                      | 0.864             | 0              |
| hick        | hick     | s11v16  | H11    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.958             | nan                      | 0.959             | 0              |
| hick        | hick     | s11v23  | H11    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.905             | nan                      | 0.868             | 0              |
| hick        | hick     | s11v23  | H11    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.963             | nan                      | 0.952             | 0              |
| hick        | hick     | s12v5   | H12    | 5.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.884             | nan                      | 0.836             | 0              |
| hick        | hick     | s12v5   | H12    | 5.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.953             | nan                      | 0.969             | 0              |
| hick        | hick     | s12v9   | H12    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.908             | nan                      | 0.854             | 0              |
| hick        | hick     | s12v9   | H12    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.958             | nan                      | 0.963             | 0              |
| hick        | hick     | s12v16  | H12    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.902             | nan                      | 0.859             | 0              |
| hick        | hick     | s12v16  | H12    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.958             | nan                      | 0.947             | 0              |
| hick        | hick     | s12v23  | H12    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.905             | nan                      | 0.861             | 0              |
| hick        | hick     | s12v23  | H12    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.964             | nan                      | 0.934             | 0              |
| hick        | hick     | s13v5   | H13    | 5.000  | s2_full | 4506   | 0.870            | 0.055              | 0.826                    | 0.892             | 0.897                    | 0.895             | 585            |
| hick        | hick     | s13v5   | H13    | 5.000  | s2_1px  | 1122   | 0.381            | 0.061              | 0.935                    | 0.940             | 0.948                    | 0.961             | 695            |
| hick        | hick     | s13v9   | H13    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.882             | nan                      | 0.859             | 0              |
| hick        | hick     | s13v9   | H13    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.944             | nan                      | 0.983             | 0              |
| hick        | hick     | s13v16  | H13    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.901             | nan                      | 0.847             | 0              |
| hick        | hick     | s13v16  | H13    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.947             | nan                      | 0.983             | 0              |
| hick        | hick     | s13v23  | H13    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.919             | nan                      | 0.875             | 0              |
| hick        | hick     | s13v23  | H13    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.959             | nan                      | 0.973             | 0              |
| hick        | hick     | s14v5   | H14    | 5.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.884             | nan                      | 0.828             | 0              |
| hick        | hick     | s14v5   | H14    | 5.000  | s2_1px  | 1122   | 0.998            | 0.061              | 1.000                    | 0.953             | 1.000                    | 0.974             | 2              |
| hick        | hick     | s14v9   | H14    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.905             | nan                      | 0.837             | 0              |
| hick        | hick     | s14v9   | H14    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.962             | nan                      | 0.966             | 0              |
| hick        | hick     | s14v16  | H14    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.909             | nan                      | 0.871             | 0              |
| hick        | hick     | s14v16  | H14    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.962             | nan                      | 0.957             | 0              |
| hick        | hick     | s15v5   | H15    | 5.000  | s2_full | 4506   | 0.119            | 0.055              | 0.920                    | 0.916             | 0.874                    | 0.866             | 3972           |
| hick        | hick     | s15v5   | H15    | 5.000  | s2_1px  | 1122   | 0.175            | 0.061              | 0.955                    | 0.946             | 0.971                    | 0.972             | 926            |
| hick        | hick     | s15v9   | H15    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | 1.000                    | 0.905             | 0.000                    | 0.836             | 1              |
| hick        | hick     | s15v9   | H15    | 9.000  | s2_1px  | 1122   | 0.999            | 0.061              | 1.000                    | 0.953             | 1.000                    | 0.972             | 1              |
| hick        | hick     | s15v16  | H15    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.899             | nan                      | 0.855             | 0              |
| hick        | hick     | s15v16  | H15    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.955             | nan                      | 0.955             | 0              |
| hick        | hick     | s15v23  | H15    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.902             | nan                      | 0.862             | 0              |
| hick        | hick     | s15v23  | H15    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.960             | nan                      | 0.947             | 0              |
| hick        | hick     | s16v5   | H16    | 5.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.800             | nan                      | 0.752             | 0              |
| hick        | hick     | s16v5   | H16    | 5.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.952             | nan                      | 0.963             | 0              |
| hick        | hick     | s16v9   | H16    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.884             | nan                      | 0.796             | 0              |
| hick        | hick     | s16v9   | H16    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.960             | nan                      | 0.961             | 0              |
| hick        | hick     | s16v16  | H16    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.913             | nan                      | 0.877             | 0              |
| hick        | hick     | s16v16  | H16    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.963             | nan                      | 0.964             | 0              |
| hick        | hick     | s16v23  | H16    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.916             | nan                      | 0.881             | 0              |
| hick        | hick     | s16v23  | H16    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.970             | nan                      | 0.959             | 0              |
| hick        | hick     | s17v5   | H17    | 5.000  | s2_full | 4506   | 0.265            | 0.055              | 0.903                    | 0.901             | 0.867                    | 0.854             | 3311           |
| hick        | hick     | s17v5   | H17    | 5.000  | s2_1px  | 1122   | 0.502            | 0.061              | 0.955                    | 0.949             | 0.964                    | 0.969             | 559            |
| hick        | hick     | s17v9   | H17    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.902             | nan                      | 0.837             | 0              |
| hick        | hick     | s17v9   | H17    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.956             | nan                      | 0.968             | 0              |
| hick        | hick     | s17v16  | H17    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.913             | nan                      | 0.861             | 0              |
| hick        | hick     | s17v16  | H17    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.961             | nan                      | 0.959             | 0              |
| hick        | hick     | s17v23  | H17    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.908             | nan                      | 0.872             | 0              |
| hick        | hick     | s17v23  | H17    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.955             | nan                      | 0.953             | 0              |
| hick        | hick     | s18v5   | H18    | 5.000  | s2_full | 4506   | 0.219            | 0.055              | 0.907                    | 0.906             | 0.865                    | 0.854             | 3521           |
| hick        | hick     | s18v5   | H18    | 5.000  | s2_1px  | 1122   | 0.676            | 0.061              | 0.939                    | 0.950             | 0.953                    | 0.969             | 363            |
| hick        | hick     | s18v9   | H18    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.907             | nan                      | 0.840             | 0              |
| hick        | hick     | s18v9   | H18    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.952             | nan                      | 0.968             | 0              |
| hick        | hick     | s18v16  | H18    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.904             | nan                      | 0.860             | 0              |
| hick        | hick     | s18v16  | H18    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.956             | nan                      | 0.958             | 0              |
| hick        | hick     | s18v23  | H18    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.901             | nan                      | 0.865             | 0              |
| hick        | hick     | s18v23  | H18    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.958             | nan                      | 0.955             | 0              |
| hick        | hick     | s19v5   | H19    | 5.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.906             | nan                      | 0.848             | 0              |
| hick        | hick     | s19v5   | H19    | 5.000  | s2_1px  | 1122   | 0.929            | 0.061              | 0.900                    | 0.950             | 0.988                    | 0.978             | 80             |
| hick        | hick     | s19v9   | H19    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.902             | nan                      | 0.848             | 0              |
| hick        | hick     | s19v9   | H19    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.956             | nan                      | 0.979             | 0              |
| hick        | hick     | s20v5   | H20    | 5.000  | s2_full | 4506   | 0.700            | 0.055              | 0.865                    | 0.904             | 0.891                    | 0.887             | 1353           |
| hick        | hick     | s20v5   | H20    | 5.000  | s2_1px  | 1122   | 0.253            | 0.061              | 0.945                    | 0.943             | 0.963                    | 0.966             | 838            |
| hick        | hick     | s20v9   | H20    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.897             | nan                      | 0.851             | 0              |
| hick        | hick     | s20v9   | H20    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.950             | nan                      | 0.980             | 0              |
| hick        | hick     | s20v16  | H20    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.911             | nan                      | 0.857             | 0              |
| hick        | hick     | s20v16  | H20    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.954             | nan                      | 0.975             | 0              |
| hick        | hick     | s20v23  | H20    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.913             | nan                      | 0.878             | 0              |
| hick        | hick     | s20v23  | H20    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.956             | nan                      | 0.965             | 0              |
| hick        | hick     | s21v5   | H21    | 5.000  | s2_full | 4506   | 0.109            | 0.055              | 0.889                    | 0.887             | 0.846                    | 0.836             | 4013           |
| hick        | hick     | s21v5   | H21    | 5.000  | s2_1px  | 1122   | 0.537            | 0.061              | 0.954                    | 0.946             | 0.967                    | 0.968             | 520            |
| hick        | hick     | s21v9   | H21    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.892             | nan                      | 0.808             | 0              |
| hick        | hick     | s21v9   | H21    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.960             | nan                      | 0.966             | 0              |
| hick        | hick     | s21v16  | H21    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.915             | nan                      | 0.835             | 0              |
| hick        | hick     | s21v16  | H21    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.965             | nan                      | 0.962             | 0              |
| hick        | hick     | s21v23  | H21    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.911             | nan                      | 0.851             | 0              |
| hick        | hick     | s21v23  | H21    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.965             | nan                      | 0.954             | 0              |
| hick        | hick     | s22v5   | H22    | 5.000  | s2_full | 4506   | 0.409            | 0.055              | 0.905                    | 0.910             | 0.876                    | 0.857             | 2664           |
| hick        | hick     | s22v5   | H22    | 5.000  | s2_1px  | 1122   | 0.590            | 0.061              | 0.959                    | 0.953             | 0.972                    | 0.974             | 460            |
| hick        | hick     | s22v9   | H22    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.911             | nan                      | 0.845             | 0              |
| hick        | hick     | s22v9   | H22    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.956             | nan                      | 0.965             | 0              |
| hick        | hick     | s22v16  | H22    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.901             | nan                      | 0.853             | 0              |
| hick        | hick     | s22v16  | H22    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.955             | nan                      | 0.952             | 0              |
| hick        | hick     | s22v23  | H22    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.904             | nan                      | 0.860             | 0              |
| hick        | hick     | s22v23  | H22    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.957             | nan                      | 0.939             | 0              |
| hick        | hick     | s23v5   | H23    | 5.000  | s2_full | 4506   | 0.093            | 0.055              | 0.919                    | 0.915             | 0.898                    | 0.891             | 4085           |
| hick        | hick     | s23v5   | H23    | 5.000  | s2_1px  | 1122   | 0.098            | 0.061              | 0.939                    | 0.934             | 0.956                    | 0.955             | 1012           |
| hick        | hick     | s23v9   | H23    | 9.000  | s2_full | 4506   | 0.992            | 0.055              | 0.941                    | 0.907             | 0.824                    | 0.856             | 34             |
| hick        | hick     | s23v9   | H23    | 9.000  | s2_1px  | 1122   | 0.896            | 0.061              | 0.897                    | 0.943             | 0.966                    | 0.976             | 117            |
| hick        | hick     | s23v16  | H23    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.910             | nan                      | 0.847             | 0              |
| hick        | hick     | s23v16  | H23    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.951             | nan                      | 0.971             | 0              |
| hick        | hick     | s23v23  | H23    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.907             | nan                      | 0.866             | 0              |
| hick        | hick     | s23v23  | H23    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.955             | nan                      | 0.963             | 0              |
| hick        | hick     | s24v5   | H24    | 5.000  | s2_full | 4506   | 0.999            | 0.055              | 1.000                    | 0.786             | 0.500                    | 0.782             | 4              |
| hick        | hick     | s24v5   | H24    | 5.000  | s2_1px  | 1122   | 0.993            | 0.061              | 0.875                    | 0.947             | 0.875                    | 0.968             | 8              |
| hick        | hick     | s24v9   | H24    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.755             | nan                      | 0.771             | 0              |
| hick        | hick     | s24v9   | H24    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.953             | nan                      | 0.971             | 0              |
| hick        | hick     | s24v16  | H24    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.805             | nan                      | 0.764             | 0              |
| hick        | hick     | s24v16  | H24    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.947             | nan                      | 0.972             | 0              |
| hick        | hick     | s24v23  | H24    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.871             | nan                      | 0.788             | 0              |
| hick        | hick     | s24v23  | H24    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.943             | nan                      | 0.981             | 0              |
| hick        | hick     | s25v5   | H25    | 5.000  | s2_full | 4506   | 0.052            | 0.055              | 0.911                    | 0.907             | 0.860                    | 0.855             | 4271           |
| hick        | hick     | s25v5   | H25    | 5.000  | s2_1px  | 1122   | 0.257            | 0.061              | 0.957                    | 0.948             | 0.972                    | 0.974             | 834            |
| hick        | hick     | s25v9   | H25    | 9.000  | s2_full | 4506   | 0.829            | 0.055              | 0.943                    | 0.901             | 0.887                    | 0.829             | 772            |
| hick        | hick     | s25v9   | H25    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.951             | nan                      | 0.966             | 0              |
| hick        | hick     | s25v16  | H25    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.899             | nan                      | 0.847             | 0              |
| hick        | hick     | s25v16  | H25    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.955             | nan                      | 0.953             | 0              |
| hick        | hick     | s25v23  | H25    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.904             | nan                      | 0.852             | 0              |
| hick        | hick     | s25v23  | H25    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.958             | nan                      | 0.944             | 0              |
| hick        | hick     | s26v5   | H26    | 5.000  | s2_full | 4506   | 0.979            | 0.055              | 0.832                    | 0.884             | 0.863                    | 0.843             | 95             |
| hick        | hick     | s26v5   | H26    | 5.000  | s2_1px  | 1122   | 0.937            | 0.061              | 0.930                    | 0.953             | 0.944                    | 0.971             | 71             |
| hick        | hick     | s26v9   | H26    | 9.000  | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.872             | nan                      | 0.812             | 0              |
| hick        | hick     | s26v9   | H26    | 9.000  | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.955             | nan                      | 0.978             | 0              |
| hick        | hick     | s26v16  | H26    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.903             | nan                      | 0.830             | 0              |
| hick        | hick     | s26v16  | H26    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.963             | nan                      | 0.972             | 0              |
| hick        | hick     | s26v23  | H26    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.913             | nan                      | 0.865             | 0              |
| hick        | hick     | s26v23  | H26    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.959             | nan                      | 0.970             | 0              |
| hick        | hick     | s27v5   | H27    | 5.000  | s2_full | 4506   | 0.084            | 0.055              | 0.898                    | 0.896             | 0.862                    | 0.853             | 4127           |
| hick        | hick     | s27v5   | H27    | 5.000  | s2_1px  | 1122   | 0.177            | 0.061              | 0.957                    | 0.949             | 0.959                    | 0.960             | 923            |
| hick        | hick     | s27v9   | H27    | 9.000  | s2_full | 4506   | 0.998            | 0.055              | 0.857                    | 0.878             | 0.571                    | 0.814             | 7              |
| hick        | hick     | s27v9   | H27    | 9.000  | s2_1px  | 1122   | 0.998            | 0.061              | 1.000                    | 0.956             | 1.000                    | 0.970             | 2              |
| hick        | hick     | s27v16  | H27    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.908             | nan                      | 0.828             | 0              |
| hick        | hick     | s27v16  | H27    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.964             | nan                      | 0.963             | 0              |
| hick        | hick     | s27v23  | H27    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.916             | nan                      | 0.857             | 0              |
| hick        | hick     | s27v23  | H27    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.966             | nan                      | 0.957             | 0              |
| hick        | hick     | s28v5   | H28    | 5.000  | s2_full | 4506   | 0.068            | 0.055              | 0.899                    | 0.897             | 0.898                    | 0.890             | 4200           |
| hick        | hick     | s28v5   | H28    | 5.000  | s2_1px  | 1122   | 0.114            | 0.061              | 0.937                    | 0.935             | 0.947                    | 0.947             | 994            |
| hick        | hick     | s28v9   | H28    | 9.000  | s2_full | 4506   | 0.754            | 0.055              | 0.827                    | 0.873             | 0.839                    | 0.852             | 1110           |
| hick        | hick     | s28v9   | H28    | 9.000  | s2_1px  | 1122   | 0.742            | 0.061              | 0.938                    | 0.945             | 0.924                    | 0.969             | 290            |
| hick        | hick     | s28v16  | H28    | 16.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.847             | nan                      | 0.822             | 0              |
| hick        | hick     | s28v16  | H28    | 16.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.946             | nan                      | 0.980             | 0              |
| hick        | hick     | s28v23  | H28    | 23.000 | s2_full | 4506   | 1.000            | 0.055              | nan                      | 0.866             | nan                      | 0.816             | 0              |
| hick        | hick     | s28v23  | H28    | 23.000 | s2_1px  | 1122   | 1.000            | 0.061              | nan                      | 0.947             | nan                      | 0.979             | 0              |

### R4 (c). Scene level (2,000 scenes of 50 plots, seed 200001) (`r4c_scenes`, 278 rows)

| copy_type   | family   | level   | soil   | smc    | g_s2    | scene_threshold   | share_scenes_flagged   | mean_detected_per_scene   |
|:------------|:---------|:--------|:-------|:-------|:--------|:------------------|:-----------------------|:--------------------------|
| real        | obs      | -       | -      | 0.000  | s2_full | 5.000             | 0.046                  | 2.737                     |
| marmit      | moisture | m1      | -      | nan    | s2_full | 5.000             | 0.400                  | 5.006                     |
| marmit      | moisture | m2      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| marmit      | moisture | m3      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| marmit      | moisture | m4      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| marmit      | moisture | m5      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| marmit      | moisture | m6      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| marmit      | moisture | m7      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| km          | km       | k1      | -      | nan    | s2_full | 5.000             | 1.000                  | 49.965                    |
| km          | km       | k2      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| km          | km       | k3      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| km          | km       | k4      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| kmswir      | kmswir   | k1      | -      | nan    | s2_full | 5.000             | 1.000                  | 49.965                    |
| kmswir      | kmswir   | k2      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| kmswir      | kmswir   | k3      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| kmswir      | kmswir   | k4      | -      | nan    | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s1v5    | L1     | 5.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s1v9    | L1     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s1v16   | L1     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s1v23   | L1     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s2v5    | L2     | 5.000  | s2_full | 5.000             | 1.000                  | 46.194                    |
| lobell      | lob      | s2v9    | L2     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s2v16   | L2     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s2v23   | L2     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s3v5    | L3     | 5.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s3v9    | L3     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s3v16   | L3     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s3v23   | L3     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s4v5    | L4     | 5.000  | s2_full | 5.000             | 1.000                  | 49.965                    |
| lobell      | lob      | s4v9    | L4     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s4v16   | L4     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s4v23   | L4     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s1v5    | H1     | 5.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s1v9    | H1     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s1v16   | H1     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s1v23   | H1     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s2v5    | H2     | 5.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s2v9    | H2     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s3v5    | H3     | 5.000  | s2_full | 5.000             | 1.000                  | 45.275                    |
| hick        | hick     | s3v9    | H3     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s3v16   | H3     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s3v23   | H3     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s4v5    | H4     | 5.000  | s2_full | 5.000             | 1.000                  | 49.971                    |
| hick        | hick     | s4v9    | H4     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s4v16   | H4     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s4v23   | H4     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s5v5    | H5     | 5.000  | s2_full | 5.000             | 1.000                  | 33.743                    |
| hick        | hick     | s5v9    | H5     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s5v16   | H5     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s5v23   | H5     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s6v5    | H6     | 5.000  | s2_full | 5.000             | 0.522                  | 6.061                     |
| hick        | hick     | s6v9    | H6     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s6v16   | H6     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s6v23   | H6     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s7v5    | H7     | 5.000  | s2_full | 5.000             | 1.000                  | 40.192                    |
| hick        | hick     | s7v9    | H7     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s7v16   | H7     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s7v23   | H7     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s8v5    | H8     | 5.000  | s2_full | 5.000             | 1.000                  | 49.684                    |
| hick        | hick     | s8v9    | H8     | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s8v16   | H8     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s8v23   | H8     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s9v5    | H9     | 5.000  | s2_full | 5.000             | 0.102                  | 3.082                     |
| hick        | hick     | s9v9    | H9     | 9.000  | s2_full | 5.000             | 1.000                  | 48.495                    |
| hick        | hick     | s9v16   | H9     | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s9v23   | H9     | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s10v5   | H10    | 5.000  | s2_full | 5.000             | 1.000                  | 49.883                    |
| hick        | hick     | s10v9   | H10    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s10v16  | H10    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s10v23  | H10    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s11v5   | H11    | 5.000  | s2_full | 5.000             | 1.000                  | 23.449                    |
| hick        | hick     | s11v9   | H11    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s11v16  | H11    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s11v23  | H11    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s12v5   | H12    | 5.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s12v9   | H12    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s12v16  | H12    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s12v23  | H12    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s13v5   | H13    | 5.000  | s2_full | 5.000             | 1.000                  | 43.593                    |
| hick        | hick     | s13v9   | H13    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s13v16  | H13    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s13v23  | H13    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s14v5   | H14    | 5.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s14v9   | H14    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s14v16  | H14    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s15v5   | H15    | 5.000  | s2_full | 5.000             | 0.509                  | 5.987                     |
| hick        | hick     | s15v9   | H15    | 9.000  | s2_full | 5.000             | 1.000                  | 49.991                    |
| hick        | hick     | s15v16  | H15    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s15v23  | H15    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s16v5   | H16    | 5.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s16v9   | H16    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s16v16  | H16    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s16v23  | H16    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s17v5   | H17    | 5.000  | s2_full | 5.000             | 0.956                  | 13.436                    |
| hick        | hick     | s17v9   | H17    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s17v16  | H17    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s17v23  | H17    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s18v5   | H18    | 5.000  | s2_full | 5.000             | 0.904                  | 11.088                    |
| hick        | hick     | s18v9   | H18    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s18v16  | H18    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s18v23  | H18    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s19v5   | H19    | 5.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s19v9   | H19    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s20v5   | H20    | 5.000  | s2_full | 5.000             | 1.000                  | 35.105                    |
| hick        | hick     | s20v9   | H20    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s20v16  | H20    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s20v23  | H20    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s21v5   | H21    | 5.000  | s2_full | 5.000             | 0.445                  | 5.505                     |
| hick        | hick     | s21v9   | H21    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s21v16  | H21    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s21v23  | H21    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s22v5   | H22    | 5.000  | s2_full | 5.000             | 0.999                  | 20.688                    |
| hick        | hick     | s22v9   | H22    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s22v16  | H22    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s22v23  | H22    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s23v5   | H23    | 5.000  | s2_full | 5.000             | 0.357                  | 4.733                     |
| hick        | hick     | s23v9   | H23    | 9.000  | s2_full | 5.000             | 1.000                  | 49.645                    |
| hick        | hick     | s23v16  | H23    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s23v23  | H23    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s24v5   | H24    | 5.000  | s2_full | 5.000             | 1.000                  | 49.962                    |
| hick        | hick     | s24v9   | H24    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s24v16  | H24    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s24v23  | H24    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s25v5   | H25    | 5.000  | s2_full | 5.000             | 0.038                  | 2.593                     |
| hick        | hick     | s25v9   | H25    | 9.000  | s2_full | 5.000             | 1.000                  | 41.474                    |
| hick        | hick     | s25v16  | H25    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s25v23  | H25    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s26v5   | H26    | 5.000  | s2_full | 5.000             | 1.000                  | 48.951                    |
| hick        | hick     | s26v9   | H26    | 9.000  | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s26v16  | H26    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s26v23  | H26    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s27v5   | H27    | 5.000  | s2_full | 5.000             | 0.274                  | 4.220                     |
| hick        | hick     | s27v9   | H27    | 9.000  | s2_full | 5.000             | 1.000                  | 49.932                    |
| hick        | hick     | s27v16  | H27    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s27v23  | H27    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s28v5   | H28    | 5.000  | s2_full | 5.000             | 0.124                  | 3.370                     |
| hick        | hick     | s28v9   | H28    | 9.000  | s2_full | 5.000             | 1.000                  | 37.796                    |
| hick        | hick     | s28v16  | H28    | 16.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| hick        | hick     | s28v23  | H28    | 23.000 | s2_full | 5.000             | 1.000                  | 50.000                    |
| real        | obs      | -       | -      | 0.000  | s2_1px  | 6.000             | 0.019                  | 3.068                     |
| marmit      | moisture | m1      | -      | nan    | s2_1px  | 6.000             | 0.384                  | 5.385                     |
| marmit      | moisture | m2      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 48.386                    |
| marmit      | moisture | m3      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| marmit      | moisture | m4      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| marmit      | moisture | m5      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| marmit      | moisture | m6      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| marmit      | moisture | m7      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| km          | km       | k1      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 41.258                    |
| km          | km       | k2      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| km          | km       | k3      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| km          | km       | k4      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| kmswir      | kmswir   | k1      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 43.636                    |
| kmswir      | kmswir   | k2      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| kmswir      | kmswir   | k3      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| kmswir      | kmswir   | k4      | -      | nan    | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s1v5    | L1     | 5.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s1v9    | L1     | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s1v16   | L1     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s1v23   | L1     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s2v5    | L2     | 5.000  | s2_1px  | 6.000             | 1.000                  | 49.408                    |
| lobell      | lob      | s2v9    | L2     | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s2v16   | L2     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s2v23   | L2     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s3v5    | L3     | 5.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s3v9    | L3     | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s3v16   | L3     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s3v23   | L3     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s4v5    | L4     | 5.000  | s2_1px  | 6.000             | 1.000                  | 49.243                    |
| lobell      | lob      | s4v9    | L4     | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s4v16   | L4     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| lobell      | lob      | s4v23   | L4     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s1v5    | H1     | 5.000  | s2_1px  | 6.000             | 1.000                  | 49.361                    |
| hick        | hick     | s1v9    | H1     | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s1v16   | H1     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s1v23   | H1     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s2v5    | H2     | 5.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s2v9    | H2     | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s3v5    | H3     | 5.000  | s2_1px  | 6.000             | 0.883                  | 13.482                    |
| hick        | hick     | s3v9    | H3     | 9.000  | s2_1px  | 6.000             | 1.000                  | 49.959                    |
| hick        | hick     | s3v16   | H3     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s3v23   | H3     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s4v5    | H4     | 5.000  | s2_1px  | 6.000             | 1.000                  | 49.212                    |
| hick        | hick     | s4v9    | H4     | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s4v16   | H4     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s4v23   | H4     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s5v5    | H5     | 5.000  | s2_1px  | 6.000             | 0.859                  | 11.785                    |
| hick        | hick     | s5v9    | H5     | 9.000  | s2_1px  | 6.000             | 1.000                  | 49.959                    |
| hick        | hick     | s5v16   | H5     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s5v23   | H5     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s6v5    | H6     | 5.000  | s2_1px  | 6.000             | 0.853                  | 11.934                    |
| hick        | hick     | s6v9    | H6     | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s6v16   | H6     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s6v23   | H6     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s7v5    | H7     | 5.000  | s2_1px  | 6.000             | 1.000                  | 31.134                    |
| hick        | hick     | s7v9    | H7     | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s7v16   | H7     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s7v23   | H7     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s8v5    | H8     | 5.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s8v9    | H8     | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s8v16   | H8     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s8v23   | H8     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s9v5    | H9     | 5.000  | s2_1px  | 6.000             | 0.755                  | 9.566                     |
| hick        | hick     | s9v9    | H9     | 9.000  | s2_1px  | 6.000             | 1.000                  | 49.878                    |
| hick        | hick     | s9v16   | H9     | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s9v23   | H9     | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s10v5   | H10    | 5.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s10v9   | H10    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s10v16  | H10    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s10v23  | H10    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s11v5   | H11    | 5.000  | s2_1px  | 6.000             | 1.000                  | 29.526                    |
| hick        | hick     | s11v9   | H11    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s11v16  | H11    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s11v23  | H11    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s12v5   | H12    | 5.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s12v9   | H12    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s12v16  | H12    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s12v23  | H12    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s13v5   | H13    | 5.000  | s2_1px  | 6.000             | 0.966                  | 19.320                    |
| hick        | hick     | s13v9   | H13    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s13v16  | H13    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s13v23  | H13    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s14v5   | H14    | 5.000  | s2_1px  | 6.000             | 1.000                  | 49.915                    |
| hick        | hick     | s14v9   | H14    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s14v16  | H14    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s15v5   | H15    | 5.000  | s2_1px  | 6.000             | 0.710                  | 8.918                     |
| hick        | hick     | s15v9   | H15    | 9.000  | s2_1px  | 6.000             | 1.000                  | 49.963                    |
| hick        | hick     | s15v16  | H15    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s15v23  | H15    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s16v5   | H16    | 5.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s16v9   | H16    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s16v16  | H16    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s16v23  | H16    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s17v5   | H17    | 5.000  | s2_1px  | 6.000             | 0.998                  | 25.393                    |
| hick        | hick     | s17v9   | H17    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s17v16  | H17    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s17v23  | H17    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s18v5   | H18    | 5.000  | s2_1px  | 6.000             | 1.000                  | 34.084                    |
| hick        | hick     | s18v9   | H18    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s18v16  | H18    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s18v23  | H18    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s19v5   | H19    | 5.000  | s2_1px  | 6.000             | 1.000                  | 46.632                    |
| hick        | hick     | s19v9   | H19    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s20v5   | H20    | 5.000  | s2_1px  | 6.000             | 0.896                  | 12.882                    |
| hick        | hick     | s20v9   | H20    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s20v16  | H20    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s20v23  | H20    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s21v5   | H21    | 5.000  | s2_1px  | 6.000             | 1.000                  | 27.075                    |
| hick        | hick     | s21v9   | H21    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s21v16  | H21    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s21v23  | H21    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s22v5   | H22    | 5.000  | s2_1px  | 6.000             | 1.000                  | 29.848                    |
| hick        | hick     | s22v9   | H22    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s22v16  | H22    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s22v23  | H22    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s23v5   | H23    | 5.000  | s2_1px  | 6.000             | 0.260                  | 4.986                     |
| hick        | hick     | s23v9   | H23    | 9.000  | s2_1px  | 6.000             | 1.000                  | 45.007                    |
| hick        | hick     | s23v16  | H23    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s23v23  | H23    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s24v5   | H24    | 5.000  | s2_1px  | 6.000             | 1.000                  | 49.670                    |
| hick        | hick     | s24v9   | H24    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s24v16  | H24    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s24v23  | H24    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s25v5   | H25    | 5.000  | s2_1px  | 6.000             | 0.800                  | 13.095                    |
| hick        | hick     | s25v9   | H25    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s25v16  | H25    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s25v23  | H25    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s26v5   | H26    | 5.000  | s2_1px  | 6.000             | 1.000                  | 46.959                    |
| hick        | hick     | s26v9   | H26    | 9.000  | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s26v16  | H26    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s26v23  | H26    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s27v5   | H27    | 5.000  | s2_1px  | 6.000             | 0.697                  | 9.104                     |
| hick        | hick     | s27v9   | H27    | 9.000  | s2_1px  | 6.000             | 1.000                  | 49.915                    |
| hick        | hick     | s27v16  | H27    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s27v23  | H27    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s28v5   | H28    | 5.000  | s2_1px  | 6.000             | 0.393                  | 5.839                     |
| hick        | hick     | s28v9   | H28    | 9.000  | s2_1px  | 6.000             | 1.000                  | 37.271                    |
| hick        | hick     | s28v16  | H28    | 16.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |
| hick        | hick     | s28v23  | H28    | 23.000 | s2_1px  | 6.000             | 1.000                  | 50.000                    |

### R4 (d). Exploratory: gradient boosting classifier (real vs MARMIT copies) (`r4d_classifier_exploratory`, 248 rows)

| copy_type   | family   | level   | soil   | smc   | g_s2    | share_detected   | false_alarm_real   |
|:------------|:---------|:--------|:-------|:------|:--------|:-----------------|:-------------------|
| real        | obs      | -       | -      | 0     | s2_full | 0.099            | 0.099              |
| real        | obs      | -       | -      | 0     | s2_1px  | 0.112            | 0.112              |
| lobell      | lob      | s1v5    | L1     | 5     | s2_full | 0.995            | 0.099              |
| lobell      | lob      | s1v5    | L1     | 5     | s2_1px  | 0.999            | 0.112              |
| lobell      | lob      | s1v9    | L1     | 9     | s2_full | 0.999            | 0.099              |
| lobell      | lob      | s1v9    | L1     | 9     | s2_1px  | 1.000            | 0.112              |
| lobell      | lob      | s1v16   | L1     | 16    | s2_full | 1.000            | 0.099              |
| lobell      | lob      | s1v16   | L1     | 16    | s2_1px  | 1.000            | 0.112              |
| lobell      | lob      | s1v23   | L1     | 23    | s2_full | 1.000            | 0.099              |
| lobell      | lob      | s1v23   | L1     | 23    | s2_1px  | 1.000            | 0.112              |
| lobell      | lob      | s2v5    | L2     | 5     | s2_full | 0.976            | 0.099              |
| lobell      | lob      | s2v5    | L2     | 5     | s2_1px  | 0.998            | 0.112              |
| lobell      | lob      | s2v9    | L2     | 9     | s2_full | 1.000            | 0.099              |
| lobell      | lob      | s2v9    | L2     | 9     | s2_1px  | 1.000            | 0.112              |
| lobell      | lob      | s2v16   | L2     | 16    | s2_full | 1.000            | 0.099              |
| lobell      | lob      | s2v16   | L2     | 16    | s2_1px  | 1.000            | 0.112              |
| lobell      | lob      | s2v23   | L2     | 23    | s2_full | 1.000            | 0.099              |
| lobell      | lob      | s2v23   | L2     | 23    | s2_1px  | 1.000            | 0.112              |
| lobell      | lob      | s3v5    | L3     | 5     | s2_full | 0.990            | 0.099              |
| lobell      | lob      | s3v5    | L3     | 5     | s2_1px  | 0.994            | 0.112              |
| lobell      | lob      | s3v9    | L3     | 9     | s2_full | 0.998            | 0.099              |
| lobell      | lob      | s3v9    | L3     | 9     | s2_1px  | 0.996            | 0.112              |
| lobell      | lob      | s3v16   | L3     | 16    | s2_full | 1.000            | 0.099              |
| lobell      | lob      | s3v16   | L3     | 16    | s2_1px  | 1.000            | 0.112              |
| lobell      | lob      | s3v23   | L3     | 23    | s2_full | 1.000            | 0.099              |
| lobell      | lob      | s3v23   | L3     | 23    | s2_1px  | 1.000            | 0.112              |
| lobell      | lob      | s4v5    | L4     | 5     | s2_full | 0.987            | 0.099              |
| lobell      | lob      | s4v5    | L4     | 5     | s2_1px  | 0.995            | 0.112              |
| lobell      | lob      | s4v9    | L4     | 9     | s2_full | 1.000            | 0.099              |
| lobell      | lob      | s4v9    | L4     | 9     | s2_1px  | 1.000            | 0.112              |
| lobell      | lob      | s4v16   | L4     | 16    | s2_full | 1.000            | 0.099              |
| lobell      | lob      | s4v16   | L4     | 16    | s2_1px  | 1.000            | 0.112              |
| lobell      | lob      | s4v23   | L4     | 23    | s2_full | 1.000            | 0.099              |
| lobell      | lob      | s4v23   | L4     | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s1v5    | H1     | 5     | s2_full | 0.994            | 0.099              |
| hick        | hick     | s1v5    | H1     | 5     | s2_1px  | 0.998            | 0.112              |
| hick        | hick     | s1v9    | H1     | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s1v9    | H1     | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s1v16   | H1     | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s1v16   | H1     | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s1v23   | H1     | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s1v23   | H1     | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s2v5    | H2     | 5     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s2v5    | H2     | 5     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s2v9    | H2     | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s2v9    | H2     | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s3v5    | H3     | 5     | s2_full | 0.990            | 0.099              |
| hick        | hick     | s3v5    | H3     | 5     | s2_1px  | 0.996            | 0.112              |
| hick        | hick     | s3v9    | H3     | 9     | s2_full | 0.998            | 0.099              |
| hick        | hick     | s3v9    | H3     | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s3v16   | H3     | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s3v16   | H3     | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s3v23   | H3     | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s3v23   | H3     | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s4v5    | H4     | 5     | s2_full | 0.987            | 0.099              |
| hick        | hick     | s4v5    | H4     | 5     | s2_1px  | 0.997            | 0.112              |
| hick        | hick     | s4v9    | H4     | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s4v9    | H4     | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s4v16   | H4     | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s4v16   | H4     | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s4v23   | H4     | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s4v23   | H4     | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s5v5    | H5     | 5     | s2_full | 0.987            | 0.099              |
| hick        | hick     | s5v5    | H5     | 5     | s2_1px  | 0.996            | 0.112              |
| hick        | hick     | s5v9    | H5     | 9     | s2_full | 0.998            | 0.099              |
| hick        | hick     | s5v9    | H5     | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s5v16   | H5     | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s5v16   | H5     | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s5v23   | H5     | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s5v23   | H5     | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s6v5    | H6     | 5     | s2_full | 0.986            | 0.099              |
| hick        | hick     | s6v5    | H6     | 5     | s2_1px  | 0.999            | 0.112              |
| hick        | hick     | s6v9    | H6     | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s6v9    | H6     | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s6v16   | H6     | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s6v16   | H6     | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s6v23   | H6     | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s6v23   | H6     | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s7v5    | H7     | 5     | s2_full | 0.985            | 0.099              |
| hick        | hick     | s7v5    | H7     | 5     | s2_1px  | 0.996            | 0.112              |
| hick        | hick     | s7v9    | H7     | 9     | s2_full | 0.999            | 0.099              |
| hick        | hick     | s7v9    | H7     | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s7v16   | H7     | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s7v16   | H7     | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s7v23   | H7     | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s7v23   | H7     | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s8v5    | H8     | 5     | s2_full | 0.923            | 0.099              |
| hick        | hick     | s8v5    | H8     | 5     | s2_1px  | 0.989            | 0.112              |
| hick        | hick     | s8v9    | H8     | 9     | s2_full | 0.997            | 0.099              |
| hick        | hick     | s8v9    | H8     | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s8v16   | H8     | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s8v16   | H8     | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s8v23   | H8     | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s8v23   | H8     | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s9v5    | H9     | 5     | s2_full | 0.969            | 0.099              |
| hick        | hick     | s9v5    | H9     | 5     | s2_1px  | 0.998            | 0.112              |
| hick        | hick     | s9v9    | H9     | 9     | s2_full | 0.999            | 0.099              |
| hick        | hick     | s9v9    | H9     | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s9v16   | H9     | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s9v16   | H9     | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s9v23   | H9     | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s9v23   | H9     | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s10v5   | H10    | 5     | s2_full | 0.983            | 0.099              |
| hick        | hick     | s10v5   | H10    | 5     | s2_1px  | 0.997            | 0.112              |
| hick        | hick     | s10v9   | H10    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s10v9   | H10    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s10v16  | H10    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s10v16  | H10    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s10v23  | H10    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s10v23  | H10    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s11v5   | H11    | 5     | s2_full | 0.987            | 0.099              |
| hick        | hick     | s11v5   | H11    | 5     | s2_1px  | 0.998            | 0.112              |
| hick        | hick     | s11v9   | H11    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s11v9   | H11    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s11v16  | H11    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s11v16  | H11    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s11v23  | H11    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s11v23  | H11    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s12v5   | H12    | 5     | s2_full | 0.996            | 0.099              |
| hick        | hick     | s12v5   | H12    | 5     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s12v9   | H12    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s12v9   | H12    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s12v16  | H12    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s12v16  | H12    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s12v23  | H12    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s12v23  | H12    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s13v5   | H13    | 5     | s2_full | 0.980            | 0.099              |
| hick        | hick     | s13v5   | H13    | 5     | s2_1px  | 0.989            | 0.112              |
| hick        | hick     | s13v9   | H13    | 9     | s2_full | 0.994            | 0.099              |
| hick        | hick     | s13v9   | H13    | 9     | s2_1px  | 0.995            | 0.112              |
| hick        | hick     | s13v16  | H13    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s13v16  | H13    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s13v23  | H13    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s13v23  | H13    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s14v5   | H14    | 5     | s2_full | 0.992            | 0.099              |
| hick        | hick     | s14v5   | H14    | 5     | s2_1px  | 0.998            | 0.112              |
| hick        | hick     | s14v9   | H14    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s14v9   | H14    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s14v16  | H14    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s14v16  | H14    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s15v5   | H15    | 5     | s2_full | 0.989            | 0.099              |
| hick        | hick     | s15v5   | H15    | 5     | s2_1px  | 0.999            | 0.112              |
| hick        | hick     | s15v9   | H15    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s15v9   | H15    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s15v16  | H15    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s15v16  | H15    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s15v23  | H15    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s15v23  | H15    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s16v5   | H16    | 5     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s16v5   | H16    | 5     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s16v9   | H16    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s16v9   | H16    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s16v16  | H16    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s16v16  | H16    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s16v23  | H16    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s16v23  | H16    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s17v5   | H17    | 5     | s2_full | 0.982            | 0.099              |
| hick        | hick     | s17v5   | H17    | 5     | s2_1px  | 0.997            | 0.112              |
| hick        | hick     | s17v9   | H17    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s17v9   | H17    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s17v16  | H17    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s17v16  | H17    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s17v23  | H17    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s17v23  | H17    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s18v5   | H18    | 5     | s2_full | 0.981            | 0.099              |
| hick        | hick     | s18v5   | H18    | 5     | s2_1px  | 0.997            | 0.112              |
| hick        | hick     | s18v9   | H18    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s18v9   | H18    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s18v16  | H18    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s18v16  | H18    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s18v23  | H18    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s18v23  | H18    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s19v5   | H19    | 5     | s2_full | 0.997            | 0.099              |
| hick        | hick     | s19v5   | H19    | 5     | s2_1px  | 0.999            | 0.112              |
| hick        | hick     | s19v9   | H19    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s19v9   | H19    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s20v5   | H20    | 5     | s2_full | 0.976            | 0.099              |
| hick        | hick     | s20v5   | H20    | 5     | s2_1px  | 0.993            | 0.112              |
| hick        | hick     | s20v9   | H20    | 9     | s2_full | 0.994            | 0.099              |
| hick        | hick     | s20v9   | H20    | 9     | s2_1px  | 0.999            | 0.112              |
| hick        | hick     | s20v16  | H20    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s20v16  | H20    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s20v23  | H20    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s20v23  | H20    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s21v5   | H21    | 5     | s2_full | 0.964            | 0.099              |
| hick        | hick     | s21v5   | H21    | 5     | s2_1px  | 0.998            | 0.112              |
| hick        | hick     | s21v9   | H21    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s21v9   | H21    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s21v16  | H21    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s21v16  | H21    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s21v23  | H21    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s21v23  | H21    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s22v5   | H22    | 5     | s2_full | 0.995            | 0.099              |
| hick        | hick     | s22v5   | H22    | 5     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s22v9   | H22    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s22v9   | H22    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s22v16  | H22    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s22v16  | H22    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s22v23  | H22    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s22v23  | H22    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s23v5   | H23    | 5     | s2_full | 0.979            | 0.099              |
| hick        | hick     | s23v5   | H23    | 5     | s2_1px  | 0.989            | 0.112              |
| hick        | hick     | s23v9   | H23    | 9     | s2_full | 0.993            | 0.099              |
| hick        | hick     | s23v9   | H23    | 9     | s2_1px  | 0.997            | 0.112              |
| hick        | hick     | s23v16  | H23    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s23v16  | H23    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s23v23  | H23    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s23v23  | H23    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s24v5   | H24    | 5     | s2_full | 0.942            | 0.099              |
| hick        | hick     | s24v5   | H24    | 5     | s2_1px  | 0.974            | 0.112              |
| hick        | hick     | s24v9   | H24    | 9     | s2_full | 0.982            | 0.099              |
| hick        | hick     | s24v9   | H24    | 9     | s2_1px  | 0.992            | 0.112              |
| hick        | hick     | s24v16  | H24    | 16    | s2_full | 0.998            | 0.099              |
| hick        | hick     | s24v16  | H24    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s24v23  | H24    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s24v23  | H24    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s25v5   | H25    | 5     | s2_full | 0.991            | 0.099              |
| hick        | hick     | s25v5   | H25    | 5     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s25v9   | H25    | 9     | s2_full | 1.000            | 0.099              |
| hick        | hick     | s25v9   | H25    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s25v16  | H25    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s25v16  | H25    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s25v23  | H25    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s25v23  | H25    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s26v5   | H26    | 5     | s2_full | 0.967            | 0.099              |
| hick        | hick     | s26v5   | H26    | 5     | s2_1px  | 0.994            | 0.112              |
| hick        | hick     | s26v9   | H26    | 9     | s2_full | 0.993            | 0.099              |
| hick        | hick     | s26v9   | H26    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s26v16  | H26    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s26v16  | H26    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s26v23  | H26    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s26v23  | H26    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s27v5   | H27    | 5     | s2_full | 0.966            | 0.099              |
| hick        | hick     | s27v5   | H27    | 5     | s2_1px  | 0.988            | 0.112              |
| hick        | hick     | s27v9   | H27    | 9     | s2_full | 0.996            | 0.099              |
| hick        | hick     | s27v9   | H27    | 9     | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s27v16  | H27    | 16    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s27v16  | H27    | 16    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s27v23  | H27    | 23    | s2_full | 1.000            | 0.099              |
| hick        | hick     | s27v23  | H27    | 23    | s2_1px  | 1.000            | 0.112              |
| hick        | hick     | s28v5   | H28    | 5     | s2_full | 0.853            | 0.099              |
| hick        | hick     | s28v5   | H28    | 5     | s2_1px  | 0.901            | 0.112              |
| hick        | hick     | s28v9   | H28    | 9     | s2_full | 0.947            | 0.099              |
| hick        | hick     | s28v9   | H28    | 9     | s2_1px  | 0.983            | 0.112              |
| hick        | hick     | s28v16  | H28    | 16    | s2_full | 0.987            | 0.099              |
| hick        | hick     | s28v16  | H28    | 16    | s2_1px  | 0.994            | 0.112              |
| hick        | hick     | s28v23  | H28    | 23    | s2_full | 0.999            | 0.099              |
| hick        | hick     | s28v23  | H28    | 23    | s2_1px  | 1.000            | 0.112              |

### R5 (A10.5). Share of squared log error removed by the 20% of plots with the highest sigma-hat (`r5_budget_wet`, 504 rows)

| copy_type   | family   | level   | soil   | smc    | element   | subset   | ranking   | removed_at_20_mean   | removed_at_20_sd   | repeats   |
|:------------|:---------|:--------|:-------|:-------|:----------|:---------|:----------|:---------------------|:-------------------|:----------|
| real        | obs      | -       | -      | 0.000  | Cu        | all      | sigma     | 0.372                | 0.006              | 3         |
| real        | obs      | -       | -      | 0.000  | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| real        | obs      | -       | -      | 0.000  | Cu        | all      | oracle    | 0.724                | 0.001              | 3         |
| real        | obs      | -       | -      | 0.000  | Cu        | s2_full  | sigma     | 0.368                | 0.011              | 3         |
| real        | obs      | -       | -      | 0.000  | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| real        | obs      | -       | -      | 0.000  | Cu        | s2_full  | oracle    | 0.721                | 0.002              | 3         |
| real        | obs      | -       | -      | 0.000  | Cu        | s2_1px   | sigma     | 0.379                | 0.023              | 3         |
| real        | obs      | -       | -      | 0.000  | Cu        | s2_1px   | random    | 0.198                | 0.004              | 3         |
| real        | obs      | -       | -      | 0.000  | Cu        | s2_1px   | oracle    | 0.730                | 0.004              | 3         |
| real        | obs      | -       | -      | 0.000  | Zn        | all      | sigma     | 0.440                | 0.006              | 3         |
| real        | obs      | -       | -      | 0.000  | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| real        | obs      | -       | -      | 0.000  | Zn        | all      | oracle    | 0.729                | 0.003              | 3         |
| real        | obs      | -       | -      | 0.000  | Zn        | s2_full  | sigma     | 0.426                | 0.009              | 3         |
| real        | obs      | -       | -      | 0.000  | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| real        | obs      | -       | -      | 0.000  | Zn        | s2_full  | oracle    | 0.716                | 0.003              | 3         |
| real        | obs      | -       | -      | 0.000  | Zn        | s2_1px   | sigma     | 0.352                | 0.052              | 3         |
| real        | obs      | -       | -      | 0.000  | Zn        | s2_1px   | random    | 0.196                | 0.003              | 3         |
| real        | obs      | -       | -      | 0.000  | Zn        | s2_1px   | oracle    | 0.734                | 0.011              | 3         |
| marmit      | moisture | m1      | -      | nan    | Cu        | all      | sigma     | 0.274                | 0.018              | 3         |
| marmit      | moisture | m1      | -      | nan    | Cu        | all      | random    | 0.200                | 0.000              | 3         |
| marmit      | moisture | m1      | -      | nan    | Cu        | all      | oracle    | 0.707                | 0.001              | 3         |
| marmit      | moisture | m1      | -      | nan    | Cu        | s2_full  | sigma     | 0.279                | 0.024              | 3         |
| marmit      | moisture | m1      | -      | nan    | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m1      | -      | nan    | Cu        | s2_full  | oracle    | 0.702                | 0.001              | 3         |
| marmit      | moisture | m1      | -      | nan    | Cu        | s2_1px   | sigma     | 0.259                | 0.030              | 3         |
| marmit      | moisture | m1      | -      | nan    | Cu        | s2_1px   | random    | 0.198                | 0.004              | 3         |
| marmit      | moisture | m1      | -      | nan    | Cu        | s2_1px   | oracle    | 0.714                | 0.002              | 3         |
| marmit      | moisture | m1      | -      | nan    | Zn        | all      | sigma     | 0.280                | 0.020              | 3         |
| marmit      | moisture | m1      | -      | nan    | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| marmit      | moisture | m1      | -      | nan    | Zn        | all      | oracle    | 0.738                | 0.002              | 3         |
| marmit      | moisture | m1      | -      | nan    | Zn        | s2_full  | sigma     | 0.245                | 0.018              | 3         |
| marmit      | moisture | m1      | -      | nan    | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m1      | -      | nan    | Zn        | s2_full  | oracle    | 0.716                | 0.002              | 3         |
| marmit      | moisture | m1      | -      | nan    | Zn        | s2_1px   | sigma     | 0.238                | 0.026              | 3         |
| marmit      | moisture | m1      | -      | nan    | Zn        | s2_1px   | random    | 0.198                | 0.002              | 3         |
| marmit      | moisture | m1      | -      | nan    | Zn        | s2_1px   | oracle    | 0.703                | 0.010              | 3         |
| marmit      | moisture | m2      | -      | nan    | Cu        | all      | sigma     | 0.201                | 0.010              | 3         |
| marmit      | moisture | m2      | -      | nan    | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| marmit      | moisture | m2      | -      | nan    | Cu        | all      | oracle    | 0.699                | 0.004              | 3         |
| marmit      | moisture | m2      | -      | nan    | Cu        | s2_full  | sigma     | 0.226                | 0.012              | 3         |
| marmit      | moisture | m2      | -      | nan    | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m2      | -      | nan    | Cu        | s2_full  | oracle    | 0.690                | 0.004              | 3         |
| marmit      | moisture | m2      | -      | nan    | Cu        | s2_1px   | sigma     | 0.099                | 0.019              | 3         |
| marmit      | moisture | m2      | -      | nan    | Cu        | s2_1px   | random    | 0.199                | 0.004              | 3         |
| marmit      | moisture | m2      | -      | nan    | Cu        | s2_1px   | oracle    | 0.729                | 0.009              | 3         |
| marmit      | moisture | m2      | -      | nan    | Zn        | all      | sigma     | 0.158                | 0.004              | 3         |
| marmit      | moisture | m2      | -      | nan    | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| marmit      | moisture | m2      | -      | nan    | Zn        | all      | oracle    | 0.699                | 0.003              | 3         |
| marmit      | moisture | m2      | -      | nan    | Zn        | s2_full  | sigma     | 0.182                | 0.005              | 3         |
| marmit      | moisture | m2      | -      | nan    | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m2      | -      | nan    | Zn        | s2_full  | oracle    | 0.676                | 0.003              | 3         |
| marmit      | moisture | m2      | -      | nan    | Zn        | s2_1px   | sigma     | 0.223                | 0.018              | 3         |
| marmit      | moisture | m2      | -      | nan    | Zn        | s2_1px   | random    | 0.197                | 0.002              | 3         |
| marmit      | moisture | m2      | -      | nan    | Zn        | s2_1px   | oracle    | 0.655                | 0.014              | 3         |
| marmit      | moisture | m3      | -      | nan    | Cu        | all      | sigma     | 0.175                | 0.016              | 3         |
| marmit      | moisture | m3      | -      | nan    | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| marmit      | moisture | m3      | -      | nan    | Cu        | all      | oracle    | 0.690                | 0.004              | 3         |
| marmit      | moisture | m3      | -      | nan    | Cu        | s2_full  | sigma     | 0.195                | 0.018              | 3         |
| marmit      | moisture | m3      | -      | nan    | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m3      | -      | nan    | Cu        | s2_full  | oracle    | 0.681                | 0.003              | 3         |
| marmit      | moisture | m3      | -      | nan    | Cu        | s2_1px   | sigma     | 0.083                | 0.013              | 3         |
| marmit      | moisture | m3      | -      | nan    | Cu        | s2_1px   | random    | 0.199                | 0.004              | 3         |
| marmit      | moisture | m3      | -      | nan    | Cu        | s2_1px   | oracle    | 0.721                | 0.009              | 3         |
| marmit      | moisture | m3      | -      | nan    | Zn        | all      | sigma     | 0.134                | 0.003              | 3         |
| marmit      | moisture | m3      | -      | nan    | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| marmit      | moisture | m3      | -      | nan    | Zn        | all      | oracle    | 0.671                | 0.000              | 3         |
| marmit      | moisture | m3      | -      | nan    | Zn        | s2_full  | sigma     | 0.175                | 0.011              | 3         |
| marmit      | moisture | m3      | -      | nan    | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m3      | -      | nan    | Zn        | s2_full  | oracle    | 0.662                | 0.000              | 3         |
| marmit      | moisture | m3      | -      | nan    | Zn        | s2_1px   | sigma     | 0.240                | 0.056              | 3         |
| marmit      | moisture | m3      | -      | nan    | Zn        | s2_1px   | random    | 0.197                | 0.001              | 3         |
| marmit      | moisture | m3      | -      | nan    | Zn        | s2_1px   | oracle    | 0.616                | 0.011              | 3         |
| marmit      | moisture | m4      | -      | nan    | Cu        | all      | sigma     | 0.158                | 0.017              | 3         |
| marmit      | moisture | m4      | -      | nan    | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| marmit      | moisture | m4      | -      | nan    | Cu        | all      | oracle    | 0.681                | 0.004              | 3         |
| marmit      | moisture | m4      | -      | nan    | Cu        | s2_full  | sigma     | 0.171                | 0.015              | 3         |
| marmit      | moisture | m4      | -      | nan    | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m4      | -      | nan    | Cu        | s2_full  | oracle    | 0.672                | 0.003              | 3         |
| marmit      | moisture | m4      | -      | nan    | Cu        | s2_1px   | sigma     | 0.095                | 0.012              | 3         |
| marmit      | moisture | m4      | -      | nan    | Cu        | s2_1px   | random    | 0.199                | 0.004              | 3         |
| marmit      | moisture | m4      | -      | nan    | Cu        | s2_1px   | oracle    | 0.709                | 0.010              | 3         |
| marmit      | moisture | m4      | -      | nan    | Zn        | all      | sigma     | 0.139                | 0.009              | 3         |
| marmit      | moisture | m4      | -      | nan    | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| marmit      | moisture | m4      | -      | nan    | Zn        | all      | oracle    | 0.662                | 0.002              | 3         |
| marmit      | moisture | m4      | -      | nan    | Zn        | s2_full  | sigma     | 0.152                | 0.009              | 3         |
| marmit      | moisture | m4      | -      | nan    | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m4      | -      | nan    | Zn        | s2_full  | oracle    | 0.664                | 0.001              | 3         |
| marmit      | moisture | m4      | -      | nan    | Zn        | s2_1px   | sigma     | 0.206                | 0.038              | 3         |
| marmit      | moisture | m4      | -      | nan    | Zn        | s2_1px   | random    | 0.198                | 0.001              | 3         |
| marmit      | moisture | m4      | -      | nan    | Zn        | s2_1px   | oracle    | 0.590                | 0.014              | 3         |
| marmit      | moisture | m5      | -      | nan    | Cu        | all      | sigma     | 0.162                | 0.018              | 3         |
| marmit      | moisture | m5      | -      | nan    | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| marmit      | moisture | m5      | -      | nan    | Cu        | all      | oracle    | 0.675                | 0.005              | 3         |
| marmit      | moisture | m5      | -      | nan    | Cu        | s2_full  | sigma     | 0.176                | 0.014              | 3         |
| marmit      | moisture | m5      | -      | nan    | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m5      | -      | nan    | Cu        | s2_full  | oracle    | 0.669                | 0.003              | 3         |
| marmit      | moisture | m5      | -      | nan    | Cu        | s2_1px   | sigma     | 0.126                | 0.020              | 3         |
| marmit      | moisture | m5      | -      | nan    | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| marmit      | moisture | m5      | -      | nan    | Cu        | s2_1px   | oracle    | 0.690                | 0.012              | 3         |
| marmit      | moisture | m5      | -      | nan    | Zn        | all      | sigma     | 0.135                | 0.011              | 3         |
| marmit      | moisture | m5      | -      | nan    | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| marmit      | moisture | m5      | -      | nan    | Zn        | all      | oracle    | 0.668                | 0.001              | 3         |
| marmit      | moisture | m5      | -      | nan    | Zn        | s2_full  | sigma     | 0.129                | 0.005              | 3         |
| marmit      | moisture | m5      | -      | nan    | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m5      | -      | nan    | Zn        | s2_full  | oracle    | 0.672                | 0.000              | 3         |
| marmit      | moisture | m5      | -      | nan    | Zn        | s2_1px   | sigma     | 0.226                | 0.066              | 3         |
| marmit      | moisture | m5      | -      | nan    | Zn        | s2_1px   | random    | 0.197                | 0.001              | 3         |
| marmit      | moisture | m5      | -      | nan    | Zn        | s2_1px   | oracle    | 0.592                | 0.013              | 3         |
| marmit      | moisture | m6      | -      | nan    | Cu        | all      | sigma     | 0.188                | 0.021              | 3         |
| marmit      | moisture | m6      | -      | nan    | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| marmit      | moisture | m6      | -      | nan    | Cu        | all      | oracle    | 0.675                | 0.006              | 3         |
| marmit      | moisture | m6      | -      | nan    | Cu        | s2_full  | sigma     | 0.205                | 0.022              | 3         |
| marmit      | moisture | m6      | -      | nan    | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m6      | -      | nan    | Cu        | s2_full  | oracle    | 0.668                | 0.005              | 3         |
| marmit      | moisture | m6      | -      | nan    | Cu        | s2_1px   | sigma     | 0.141                | 0.018              | 3         |
| marmit      | moisture | m6      | -      | nan    | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| marmit      | moisture | m6      | -      | nan    | Cu        | s2_1px   | oracle    | 0.690                | 0.010              | 3         |
| marmit      | moisture | m6      | -      | nan    | Zn        | all      | sigma     | 0.136                | 0.012              | 3         |
| marmit      | moisture | m6      | -      | nan    | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| marmit      | moisture | m6      | -      | nan    | Zn        | all      | oracle    | 0.669                | 0.000              | 3         |
| marmit      | moisture | m6      | -      | nan    | Zn        | s2_full  | sigma     | 0.128                | 0.013              | 3         |
| marmit      | moisture | m6      | -      | nan    | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m6      | -      | nan    | Zn        | s2_full  | oracle    | 0.673                | 0.002              | 3         |
| marmit      | moisture | m6      | -      | nan    | Zn        | s2_1px   | sigma     | 0.223                | 0.063              | 3         |
| marmit      | moisture | m6      | -      | nan    | Zn        | s2_1px   | random    | 0.197                | 0.001              | 3         |
| marmit      | moisture | m6      | -      | nan    | Zn        | s2_1px   | oracle    | 0.593                | 0.013              | 3         |
| marmit      | moisture | m7      | -      | nan    | Cu        | all      | sigma     | 0.207                | 0.024              | 3         |
| marmit      | moisture | m7      | -      | nan    | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| marmit      | moisture | m7      | -      | nan    | Cu        | all      | oracle    | 0.673                | 0.007              | 3         |
| marmit      | moisture | m7      | -      | nan    | Cu        | s2_full  | sigma     | 0.215                | 0.023              | 3         |
| marmit      | moisture | m7      | -      | nan    | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m7      | -      | nan    | Cu        | s2_full  | oracle    | 0.667                | 0.006              | 3         |
| marmit      | moisture | m7      | -      | nan    | Cu        | s2_1px   | sigma     | 0.154                | 0.037              | 3         |
| marmit      | moisture | m7      | -      | nan    | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| marmit      | moisture | m7      | -      | nan    | Cu        | s2_1px   | oracle    | 0.686                | 0.007              | 3         |
| marmit      | moisture | m7      | -      | nan    | Zn        | all      | sigma     | 0.141                | 0.017              | 3         |
| marmit      | moisture | m7      | -      | nan    | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| marmit      | moisture | m7      | -      | nan    | Zn        | all      | oracle    | 0.664                | 0.001              | 3         |
| marmit      | moisture | m7      | -      | nan    | Zn        | s2_full  | sigma     | 0.128                | 0.007              | 3         |
| marmit      | moisture | m7      | -      | nan    | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| marmit      | moisture | m7      | -      | nan    | Zn        | s2_full  | oracle    | 0.668                | 0.001              | 3         |
| marmit      | moisture | m7      | -      | nan    | Zn        | s2_1px   | sigma     | 0.213                | 0.052              | 3         |
| marmit      | moisture | m7      | -      | nan    | Zn        | s2_1px   | random    | 0.197                | 0.001              | 3         |
| marmit      | moisture | m7      | -      | nan    | Zn        | s2_1px   | oracle    | 0.586                | 0.013              | 3         |
| km          | km       | k1      | -      | nan    | Cu        | all      | sigma     | 0.270                | 0.007              | 3         |
| km          | km       | k1      | -      | nan    | Cu        | all      | random    | 0.201                | 0.001              | 3         |
| km          | km       | k1      | -      | nan    | Cu        | all      | oracle    | 0.698                | 0.003              | 3         |
| km          | km       | k1      | -      | nan    | Cu        | s2_full  | sigma     | 0.261                | 0.012              | 3         |
| km          | km       | k1      | -      | nan    | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| km          | km       | k1      | -      | nan    | Cu        | s2_full  | oracle    | 0.687                | 0.003              | 3         |
| km          | km       | k1      | -      | nan    | Cu        | s2_1px   | sigma     | 0.199                | 0.009              | 3         |
| km          | km       | k1      | -      | nan    | Cu        | s2_1px   | random    | 0.198                | 0.004              | 3         |
| km          | km       | k1      | -      | nan    | Cu        | s2_1px   | oracle    | 0.718                | 0.004              | 3         |
| km          | km       | k1      | -      | nan    | Zn        | all      | sigma     | 0.185                | 0.012              | 3         |
| km          | km       | k1      | -      | nan    | Zn        | all      | random    | 0.200                | 0.001              | 3         |
| km          | km       | k1      | -      | nan    | Zn        | all      | oracle    | 0.704                | 0.004              | 3         |
| km          | km       | k1      | -      | nan    | Zn        | s2_full  | sigma     | 0.147                | 0.003              | 3         |
| km          | km       | k1      | -      | nan    | Zn        | s2_full  | random    | 0.198                | 0.001              | 3         |
| km          | km       | k1      | -      | nan    | Zn        | s2_full  | oracle    | 0.676                | 0.004              | 3         |
| km          | km       | k1      | -      | nan    | Zn        | s2_1px   | sigma     | 0.208                | 0.037              | 3         |
| km          | km       | k1      | -      | nan    | Zn        | s2_1px   | random    | 0.197                | 0.002              | 3         |
| km          | km       | k1      | -      | nan    | Zn        | s2_1px   | oracle    | 0.695                | 0.016              | 3         |
| km          | km       | k2      | -      | nan    | Cu        | all      | sigma     | 0.254                | 0.010              | 3         |
| km          | km       | k2      | -      | nan    | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| km          | km       | k2      | -      | nan    | Cu        | all      | oracle    | 0.684                | 0.002              | 3         |
| km          | km       | k2      | -      | nan    | Cu        | s2_full  | sigma     | 0.268                | 0.011              | 3         |
| km          | km       | k2      | -      | nan    | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| km          | km       | k2      | -      | nan    | Cu        | s2_full  | oracle    | 0.669                | 0.003              | 3         |
| km          | km       | k2      | -      | nan    | Cu        | s2_1px   | sigma     | 0.184                | 0.025              | 3         |
| km          | km       | k2      | -      | nan    | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| km          | km       | k2      | -      | nan    | Cu        | s2_1px   | oracle    | 0.716                | 0.002              | 3         |
| km          | km       | k2      | -      | nan    | Zn        | all      | sigma     | 0.186                | 0.018              | 3         |
| km          | km       | k2      | -      | nan    | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| km          | km       | k2      | -      | nan    | Zn        | all      | oracle    | 0.697                | 0.006              | 3         |
| km          | km       | k2      | -      | nan    | Zn        | s2_full  | sigma     | 0.152                | 0.016              | 3         |
| km          | km       | k2      | -      | nan    | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| km          | km       | k2      | -      | nan    | Zn        | s2_full  | oracle    | 0.678                | 0.006              | 3         |
| km          | km       | k2      | -      | nan    | Zn        | s2_1px   | sigma     | 0.244                | 0.050              | 3         |
| km          | km       | k2      | -      | nan    | Zn        | s2_1px   | random    | 0.197                | 0.000              | 3         |
| km          | km       | k2      | -      | nan    | Zn        | s2_1px   | oracle    | 0.637                | 0.020              | 3         |
| km          | km       | k3      | -      | nan    | Cu        | all      | sigma     | 0.226                | 0.011              | 3         |
| km          | km       | k3      | -      | nan    | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| km          | km       | k3      | -      | nan    | Cu        | all      | oracle    | 0.679                | 0.004              | 3         |
| km          | km       | k3      | -      | nan    | Cu        | s2_full  | sigma     | 0.254                | 0.012              | 3         |
| km          | km       | k3      | -      | nan    | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| km          | km       | k3      | -      | nan    | Cu        | s2_full  | oracle    | 0.663                | 0.004              | 3         |
| km          | km       | k3      | -      | nan    | Cu        | s2_1px   | sigma     | 0.172                | 0.017              | 3         |
| km          | km       | k3      | -      | nan    | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| km          | km       | k3      | -      | nan    | Cu        | s2_1px   | oracle    | 0.711                | 0.004              | 3         |
| km          | km       | k3      | -      | nan    | Zn        | all      | sigma     | 0.209                | 0.029              | 3         |
| km          | km       | k3      | -      | nan    | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| km          | km       | k3      | -      | nan    | Zn        | all      | oracle    | 0.689                | 0.007              | 3         |
| km          | km       | k3      | -      | nan    | Zn        | s2_full  | sigma     | 0.188                | 0.033              | 3         |
| km          | km       | k3      | -      | nan    | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| km          | km       | k3      | -      | nan    | Zn        | s2_full  | oracle    | 0.673                | 0.009              | 3         |
| km          | km       | k3      | -      | nan    | Zn        | s2_1px   | sigma     | 0.269                | 0.047              | 3         |
| km          | km       | k3      | -      | nan    | Zn        | s2_1px   | random    | 0.197                | 0.001              | 3         |
| km          | km       | k3      | -      | nan    | Zn        | s2_1px   | oracle    | 0.617                | 0.018              | 3         |
| km          | km       | k4      | -      | nan    | Cu        | all      | sigma     | 0.233                | 0.011              | 3         |
| km          | km       | k4      | -      | nan    | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| km          | km       | k4      | -      | nan    | Cu        | all      | oracle    | 0.675                | 0.004              | 3         |
| km          | km       | k4      | -      | nan    | Cu        | s2_full  | sigma     | 0.265                | 0.006              | 3         |
| km          | km       | k4      | -      | nan    | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| km          | km       | k4      | -      | nan    | Cu        | s2_full  | oracle    | 0.659                | 0.004              | 3         |
| km          | km       | k4      | -      | nan    | Cu        | s2_1px   | sigma     | 0.164                | 0.012              | 3         |
| km          | km       | k4      | -      | nan    | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| km          | km       | k4      | -      | nan    | Cu        | s2_1px   | oracle    | 0.704                | 0.004              | 3         |
| km          | km       | k4      | -      | nan    | Zn        | all      | sigma     | 0.222                | 0.028              | 3         |
| km          | km       | k4      | -      | nan    | Zn        | all      | random    | 0.200                | 0.001              | 3         |
| km          | km       | k4      | -      | nan    | Zn        | all      | oracle    | 0.678                | 0.007              | 3         |
| km          | km       | k4      | -      | nan    | Zn        | s2_full  | sigma     | 0.203                | 0.026              | 3         |
| km          | km       | k4      | -      | nan    | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| km          | km       | k4      | -      | nan    | Zn        | s2_full  | oracle    | 0.664                | 0.008              | 3         |
| km          | km       | k4      | -      | nan    | Zn        | s2_1px   | sigma     | 0.280                | 0.037              | 3         |
| km          | km       | k4      | -      | nan    | Zn        | s2_1px   | random    | 0.198                | 0.000              | 3         |
| km          | km       | k4      | -      | nan    | Zn        | s2_1px   | oracle    | 0.610                | 0.019              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | all      | sigma     | 0.235                | 0.005              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | all      | oracle    | 0.676                | 0.003              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | s2_full  | sigma     | 0.238                | 0.010              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | s2_full  | oracle    | 0.679                | 0.004              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | s2_1px   | sigma     | 0.222                | 0.025              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Cu        | s2_1px   | oracle    | 0.654                | 0.006              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | all      | sigma     | 0.217                | 0.011              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | all      | oracle    | 0.694                | 0.003              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | s2_full  | sigma     | 0.181                | 0.011              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | s2_full  | oracle    | 0.673                | 0.001              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | s2_1px   | sigma     | 0.327                | 0.024              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | s2_1px   | random    | 0.198                | 0.002              | 3         |
| lobell      | lob      | s1v5    | L1     | 5.000  | Zn        | s2_1px   | oracle    | 0.658                | 0.012              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | all      | sigma     | 0.215                | 0.016              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | all      | oracle    | 0.674                | 0.003              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | s2_full  | sigma     | 0.218                | 0.005              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | s2_full  | oracle    | 0.672                | 0.004              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | s2_1px   | sigma     | 0.179                | 0.025              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Cu        | s2_1px   | oracle    | 0.669                | 0.006              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | all      | sigma     | 0.161                | 0.002              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | all      | oracle    | 0.668                | 0.003              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | s2_full  | sigma     | 0.191                | 0.012              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | s2_full  | oracle    | 0.644                | 0.002              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | s2_1px   | sigma     | 0.267                | 0.009              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | s2_1px   | random    | 0.198                | 0.001              | 3         |
| lobell      | lob      | s1v9    | L1     | 9.000  | Zn        | s2_1px   | oracle    | 0.630                | 0.013              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | all      | sigma     | 0.201                | 0.034              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | all      | oracle    | 0.674                | 0.006              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | s2_full  | sigma     | 0.209                | 0.032              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | s2_full  | oracle    | 0.667                | 0.004              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | s2_1px   | sigma     | 0.187                | 0.023              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Cu        | s2_1px   | oracle    | 0.682                | 0.011              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | all      | sigma     | 0.146                | 0.015              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | all      | oracle    | 0.655                | 0.001              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | s2_full  | sigma     | 0.167                | 0.023              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | s2_full  | oracle    | 0.650                | 0.000              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | s2_1px   | sigma     | 0.212                | 0.039              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | s2_1px   | random    | 0.197                | 0.001              | 3         |
| lobell      | lob      | s1v16   | L1     | 16.000 | Zn        | s2_1px   | oracle    | 0.599                | 0.012              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | all      | sigma     | 0.195                | 0.022              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | all      | oracle    | 0.674                | 0.008              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | s2_full  | sigma     | 0.213                | 0.017              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | s2_full  | oracle    | 0.666                | 0.007              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | s2_1px   | sigma     | 0.162                | 0.044              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Cu        | s2_1px   | oracle    | 0.686                | 0.012              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | all      | sigma     | 0.154                | 0.019              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | all      | oracle    | 0.648                | 0.003              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | s2_full  | sigma     | 0.158                | 0.015              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | s2_full  | oracle    | 0.655                | 0.001              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | s2_1px   | sigma     | 0.188                | 0.029              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | s2_1px   | random    | 0.197                | 0.001              | 3         |
| lobell      | lob      | s1v23   | L1     | 23.000 | Zn        | s2_1px   | oracle    | 0.567                | 0.014              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | all      | sigma     | 0.285                | 0.011              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | all      | oracle    | 0.629                | 0.001              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | s2_full  | sigma     | 0.307                | 0.012              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | s2_full  | oracle    | 0.617                | 0.002              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | s2_1px   | sigma     | 0.218                | 0.045              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | s2_1px   | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Cu        | s2_1px   | oracle    | 0.647                | 0.013              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | all      | sigma     | 0.259                | 0.015              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | all      | oracle    | 0.654                | 0.003              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | s2_full  | sigma     | 0.246                | 0.009              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | s2_full  | oracle    | 0.642                | 0.002              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | s2_1px   | sigma     | 0.280                | 0.075              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | s2_1px   | random    | 0.197                | 0.001              | 3         |
| lobell      | lob      | s2v5    | L2     | 5.000  | Zn        | s2_1px   | oracle    | 0.594                | 0.006              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | all      | sigma     | 0.282                | 0.023              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | all      | oracle    | 0.628                | 0.002              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | s2_full  | sigma     | 0.298                | 0.021              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | s2_full  | oracle    | 0.627                | 0.000              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | s2_1px   | sigma     | 0.208                | 0.053              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | s2_1px   | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Cu        | s2_1px   | oracle    | 0.604                | 0.009              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | all      | sigma     | 0.250                | 0.013              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | all      | oracle    | 0.642                | 0.006              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | s2_full  | sigma     | 0.303                | 0.006              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | s2_full  | oracle    | 0.654                | 0.005              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | s2_1px   | sigma     | 0.188                | 0.017              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | s2_1px   | random    | 0.198                | 0.001              | 3         |
| lobell      | lob      | s2v9    | L2     | 9.000  | Zn        | s2_1px   | oracle    | 0.523                | 0.010              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | all      | sigma     | 0.209                | 0.016              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | all      | oracle    | 0.661                | 0.004              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | s2_full  | sigma     | 0.218                | 0.014              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | s2_full  | oracle    | 0.662                | 0.003              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | s2_1px   | sigma     | 0.172                | 0.003              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | s2_1px   | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Cu        | s2_1px   | oracle    | 0.640                | 0.009              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | all      | sigma     | 0.196                | 0.014              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | all      | oracle    | 0.629                | 0.004              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | s2_full  | sigma     | 0.207                | 0.016              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | s2_full  | oracle    | 0.646                | 0.003              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | s2_1px   | sigma     | 0.215                | 0.024              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | s2_1px   | random    | 0.198                | 0.001              | 3         |
| lobell      | lob      | s2v16   | L2     | 16.000 | Zn        | s2_1px   | oracle    | 0.516                | 0.015              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | all      | sigma     | 0.188                | 0.030              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | all      | oracle    | 0.671                | 0.003              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | s2_full  | sigma     | 0.198                | 0.032              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | s2_full  | oracle    | 0.667                | 0.002              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | s2_1px   | sigma     | 0.149                | 0.012              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Cu        | s2_1px   | oracle    | 0.671                | 0.006              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | all      | sigma     | 0.177                | 0.007              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | all      | oracle    | 0.640                | 0.002              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | s2_full  | sigma     | 0.194                | 0.008              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | s2_full  | oracle    | 0.658                | 0.001              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | s2_1px   | sigma     | 0.187                | 0.015              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | s2_1px   | random    | 0.198                | 0.001              | 3         |
| lobell      | lob      | s2v23   | L2     | 23.000 | Zn        | s2_1px   | oracle    | 0.531                | 0.013              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | all      | sigma     | 0.240                | 0.021              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | all      | oracle    | 0.604                | 0.001              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | s2_full  | sigma     | 0.257                | 0.025              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | s2_full  | oracle    | 0.597                | 0.002              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | s2_1px   | sigma     | 0.200                | 0.013              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | s2_1px   | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Cu        | s2_1px   | oracle    | 0.606                | 0.002              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | all      | sigma     | 0.222                | 0.006              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | all      | oracle    | 0.642                | 0.003              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | s2_full  | sigma     | 0.203                | 0.001              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | s2_full  | oracle    | 0.616                | 0.005              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | s2_1px   | sigma     | 0.375                | 0.024              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | s2_1px   | random    | 0.198                | 0.001              | 3         |
| lobell      | lob      | s3v5    | L3     | 5.000  | Zn        | s2_1px   | oracle    | 0.640                | 0.015              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | all      | sigma     | 0.264                | 0.013              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | all      | oracle    | 0.599                | 0.002              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | s2_full  | sigma     | 0.290                | 0.019              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | s2_full  | oracle    | 0.601                | 0.003              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | s2_1px   | sigma     | 0.188                | 0.006              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | s2_1px   | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Cu        | s2_1px   | oracle    | 0.577                | 0.000              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | all      | sigma     | 0.193                | 0.008              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | all      | oracle    | 0.641                | 0.005              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | s2_full  | sigma     | 0.172                | 0.004              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | s2_full  | oracle    | 0.632                | 0.004              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | s2_1px   | sigma     | 0.276                | 0.064              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | s2_1px   | random    | 0.198                | 0.001              | 3         |
| lobell      | lob      | s3v9    | L3     | 9.000  | Zn        | s2_1px   | oracle    | 0.621                | 0.011              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | all      | sigma     | 0.281                | 0.016              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | all      | oracle    | 0.610                | 0.004              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | s2_full  | sigma     | 0.303                | 0.017              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | s2_full  | oracle    | 0.617                | 0.006              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | s2_1px   | sigma     | 0.191                | 0.010              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | s2_1px   | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Cu        | s2_1px   | oracle    | 0.572                | 0.004              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | all      | sigma     | 0.140                | 0.015              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | all      | oracle    | 0.664                | 0.002              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | s2_full  | sigma     | 0.155                | 0.005              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | s2_full  | oracle    | 0.665                | 0.001              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | s2_1px   | sigma     | 0.221                | 0.078              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | s2_1px   | random    | 0.198                | 0.001              | 3         |
| lobell      | lob      | s3v16   | L3     | 16.000 | Zn        | s2_1px   | oracle    | 0.597                | 0.007              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | all      | sigma     | 0.292                | 0.031              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | all      | oracle    | 0.614                | 0.005              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | s2_full  | sigma     | 0.313                | 0.031              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | s2_full  | oracle    | 0.620                | 0.006              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | s2_1px   | sigma     | 0.168                | 0.033              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | s2_1px   | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Cu        | s2_1px   | oracle    | 0.578                | 0.006              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | all      | sigma     | 0.178                | 0.023              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | all      | oracle    | 0.655                | 0.002              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | s2_full  | sigma     | 0.200                | 0.021              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | s2_full  | oracle    | 0.656                | 0.002              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | s2_1px   | sigma     | 0.189                | 0.073              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | s2_1px   | random    | 0.198                | 0.001              | 3         |
| lobell      | lob      | s3v23   | L3     | 23.000 | Zn        | s2_1px   | oracle    | 0.581                | 0.004              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | all      | sigma     | 0.270                | 0.022              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | all      | oracle    | 0.615                | 0.001              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | s2_full  | sigma     | 0.269                | 0.021              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | s2_full  | oracle    | 0.619                | 0.003              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | s2_1px   | sigma     | 0.274                | 0.023              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | s2_1px   | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Cu        | s2_1px   | oracle    | 0.586                | 0.010              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | all      | sigma     | 0.241                | 0.004              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | all      | oracle    | 0.659                | 0.002              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | s2_full  | sigma     | 0.212                | 0.002              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | s2_full  | oracle    | 0.642                | 0.002              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | s2_1px   | sigma     | 0.332                | 0.035              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | s2_1px   | random    | 0.198                | 0.002              | 3         |
| lobell      | lob      | s4v5    | L4     | 5.000  | Zn        | s2_1px   | oracle    | 0.637                | 0.004              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | all      | sigma     | 0.246                | 0.006              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | all      | oracle    | 0.609                | 0.002              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | s2_full  | sigma     | 0.241                | 0.001              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | s2_full  | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | s2_full  | oracle    | 0.615                | 0.003              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | s2_1px   | sigma     | 0.223                | 0.012              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | s2_1px   | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Cu        | s2_1px   | oracle    | 0.571                | 0.007              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | all      | sigma     | 0.219                | 0.025              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | all      | oracle    | 0.654                | 0.003              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | s2_full  | sigma     | 0.233                | 0.028              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | s2_full  | oracle    | 0.658                | 0.003              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | s2_1px   | sigma     | 0.183                | 0.028              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | s2_1px   | random    | 0.198                | 0.000              | 3         |
| lobell      | lob      | s4v9    | L4     | 9.000  | Zn        | s2_1px   | oracle    | 0.562                | 0.007              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | all      | sigma     | 0.212                | 0.012              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | all      | oracle    | 0.637                | 0.002              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | s2_full  | sigma     | 0.206                | 0.009              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | s2_full  | oracle    | 0.635                | 0.002              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | s2_1px   | sigma     | 0.218                | 0.020              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Cu        | s2_1px   | oracle    | 0.632                | 0.008              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | all      | sigma     | 0.187                | 0.001              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | all      | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | all      | oracle    | 0.638                | 0.005              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | s2_full  | sigma     | 0.197                | 0.004              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | s2_full  | oracle    | 0.648                | 0.002              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | s2_1px   | sigma     | 0.193                | 0.025              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | s2_1px   | random    | 0.198                | 0.001              | 3         |
| lobell      | lob      | s4v16   | L4     | 16.000 | Zn        | s2_1px   | oracle    | 0.536                | 0.019              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | all      | sigma     | 0.193                | 0.028              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | all      | random    | 0.200                | 0.001              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | all      | oracle    | 0.660                | 0.005              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | s2_full  | sigma     | 0.189                | 0.022              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | s2_full  | oracle    | 0.654                | 0.004              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | s2_1px   | sigma     | 0.219                | 0.018              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | s2_1px   | random    | 0.199                | 0.003              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Cu        | s2_1px   | oracle    | 0.666                | 0.009              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | all      | sigma     | 0.169                | 0.014              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | all      | random    | 0.199                | 0.002              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | all      | oracle    | 0.646                | 0.004              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | s2_full  | sigma     | 0.176                | 0.008              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | s2_full  | random    | 0.199                | 0.001              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | s2_full  | oracle    | 0.664                | 0.002              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | s2_1px   | sigma     | 0.176                | 0.022              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | s2_1px   | random    | 0.198                | 0.001              | 3         |
| lobell      | lob      | s4v23   | L4     | 23.000 | Zn        | s2_1px   | oracle    | 0.538                | 0.016              | 3         |

### R6 (A10.6). Moisture-aware calibration on the 28 Hick soils: cells (median over soils) (`r6_cells`, 32 rows)

| method     | element   | group   | smc   | n_soils   | median_coverage   | boot_lo   | boot_hi   | label         | reference_median_coverage   | median_width_rel_reference   | median_is_ratio_reference   | median_is_ratio_label_only   |
|:-----------|:----------|:--------|:------|:----------|:------------------|:----------|:----------|:--------------|:----------------------------|:-----------------------------|:----------------------------|:-----------------------------|
| A7a_all    | Cu        | s2_full | 5     | 28        | 0.980             | 0.978     | 0.981     | above         | 0.899                       | 1.434                        | 1.188                       | 1.101                        |
| A7a_all    | Cu        | s2_full | 9     | 28        | 0.981             | 0.979     | 0.982     | above         | 0.902                       | 1.430                        | 1.186                       | 1.174                        |
| A7a_all    | Cu        | s2_full | 16    | 26        | 0.981             | 0.980     | 0.983     | above         | 0.905                       | 1.429                        | 1.183                       | 1.200                        |
| A7a_all    | Cu        | s2_full | 23    | 25        | 0.982             | 0.981     | 0.983     | above         | 0.907                       | 1.427                        | 1.182                       | 1.207                        |
| A7a_all    | Cu        | s2_1px  | 5     | 28        | 0.975             | 0.973     | 0.976     | above         | 0.948                       | 1.150                        | 1.085                       | 1.059                        |
| A7a_all    | Cu        | s2_1px  | 9     | 28        | 0.981             | 0.979     | 0.982     | above         | 0.953                       | 1.151                        | 1.094                       | 1.158                        |
| A7a_all    | Cu        | s2_1px  | 16    | 26        | 0.984             | 0.981     | 0.987     | above         | 0.957                       | 1.151                        | 1.103                       | 1.231                        |
| A7a_all    | Cu        | s2_1px  | 23    | 25        | 0.986             | 0.983     | 0.988     | above         | 0.960                       | 1.150                        | 1.105                       | 1.265                        |
| A7a_all    | Zn        | s2_full | 5     | 28        | 0.980             | 0.976     | 0.982     | above         | 0.854                       | 1.679                        | 1.164                       | 1.097                        |
| A7a_all    | Zn        | s2_full | 9     | 28        | 0.973             | 0.971     | 0.976     | above         | 0.843                       | 1.688                        | 1.124                       | 1.152                        |
| A7a_all    | Zn        | s2_full | 16    | 26        | 0.982             | 0.979     | 0.986     | above         | 0.858                       | 1.713                        | 1.181                       | 1.168                        |
| A7a_all    | Zn        | s2_full | 23    | 25        | 0.984             | 0.980     | 0.986     | above         | 0.866                       | 1.715                        | 1.189                       | 1.203                        |
| A7a_all    | Zn        | s2_1px  | 5     | 28        | 0.978             | 0.976     | 0.979     | above         | 0.971                       | 1.093                        | 1.049                       | 0.983                        |
| A7a_all    | Zn        | s2_1px  | 9     | 28        | 0.980             | 0.978     | 0.984     | above         | 0.970                       | 1.093                        | 1.051                       | 1.141                        |
| A7a_all    | Zn        | s2_1px  | 16    | 26        | 0.973             | 0.969     | 0.980     | above         | 0.963                       | 1.097                        | 1.042                       | 1.206                        |
| A7a_all    | Zn        | s2_1px  | 23    | 25        | 0.966             | 0.960     | 0.975     | above         | 0.955                       | 1.104                        | 1.036                       | 1.236                        |
| M1_IS2_all | Cu        | s2_full | 5     | 28        | 0.934             | 0.919     | 0.937     | above         | 0.899                       | 1.088                        | 1.007                       | 0.934                        |
| M1_IS2_all | Cu        | s2_full | 9     | 28        | 0.923             | 0.914     | 0.926     | above         | 0.902                       | 1.029                        | 0.994                       | 0.978                        |
| M1_IS2_all | Cu        | s2_full | 16    | 26        | 0.909             | 0.905     | 0.915     | above         | 0.905                       | 0.994                        | 0.990                       | 1.007                        |
| M1_IS2_all | Cu        | s2_full | 23    | 25        | 0.899             | 0.897     | 0.904     | contains 0.90 | 0.907                       | 0.967                        | 0.994                       | 1.018                        |
| M1_IS2_all | Cu        | s2_1px  | 5     | 28        | 0.922             | 0.918     | 0.928     | above         | 0.948                       | 0.889                        | 0.951                       | 0.936                        |
| M1_IS2_all | Cu        | s2_1px  | 9     | 28        | 0.922             | 0.915     | 0.926     | above         | 0.953                       | 0.861                        | 0.939                       | 0.995                        |
| M1_IS2_all | Cu        | s2_1px  | 16    | 26        | 0.915             | 0.906     | 0.921     | above         | 0.957                       | 0.813                        | 0.923                       | 1.035                        |
| M1_IS2_all | Cu        | s2_1px  | 23    | 25        | 0.912             | 0.907     | 0.920     | above         | 0.960                       | 0.778                        | 0.914                       | 1.040                        |
| M1_IS2_all | Zn        | s2_full | 5     | 28        | 0.909             | 0.899     | 0.918     | contains 0.90 | 0.854                       | 1.176                        | 0.993                       | 0.940                        |
| M1_IS2_all | Zn        | s2_full | 9     | 28        | 0.896             | 0.892     | 0.900     | contains 0.90 | 0.843                       | 1.187                        | 0.982                       | 1.005                        |
| M1_IS2_all | Zn        | s2_full | 16    | 26        | 0.917             | 0.907     | 0.921     | above         | 0.858                       | 1.194                        | 0.999                       | 0.999                        |
| M1_IS2_all | Zn        | s2_full | 23    | 25        | 0.924             | 0.919     | 0.926     | above         | 0.866                       | 1.199                        | 1.002                       | 1.010                        |
| M1_IS2_all | Zn        | s2_1px  | 5     | 28        | 0.947             | 0.943     | 0.949     | above         | 0.971                       | 0.774                        | 0.925                       | 0.866                        |
| M1_IS2_all | Zn        | s2_1px  | 9     | 28        | 0.923             | 0.914     | 0.933     | above         | 0.970                       | 0.754                        | 0.936                       | 1.010                        |
| M1_IS2_all | Zn        | s2_1px  | 16    | 26        | 0.907             | 0.900     | 0.916     | above         | 0.963                       | 0.748                        | 0.952                       | 1.097                        |
| M1_IS2_all | Zn        | s2_1px  | 23    | 25        | 0.881             | 0.869     | 0.902     | contains 0.90 | 0.955                       | 0.751                        | 0.987                       | 1.167                        |

### R6. Per soil and level (`r6_per_soil_level`, 856 rows)

| method     | element   | group   | soil   | smc   | coverage   | reference_coverage   | width_rel_reference   | is_ratio_reference   | is_ratio_label_only   |
|:-----------|:----------|:--------|:-------|:------|:-----------|:---------------------|:----------------------|:---------------------|:----------------------|
| A7a_all    | Cu        | s2_full | 1      | 5     | 0.980      | 0.886                | 1.438                 | 1.187                | 1.177                 |
| A7a_all    | Cu        | s2_1px  | 1      | 5     | 0.970      | 0.942                | 1.156                 | 1.097                | 1.157                 |
| M1_IS2_all | Cu        | s2_full | 1      | 5     | 0.912      | 0.886                | 1.044                 | 0.990                | 0.982                 |
| M1_IS2_all | Cu        | s2_1px  | 1      | 5     | 0.906      | 0.942                | 0.868                 | 0.954                | 1.007                 |
| A7a_all    | Cu        | s2_full | 1      | 9     | 0.983      | 0.901                | 1.430                 | 1.220                | 1.257                 |
| A7a_all    | Cu        | s2_1px  | 1      | 9     | 0.974      | 0.948                | 1.159                 | 1.105                | 1.260                 |
| M1_IS2_all | Cu        | s2_full | 1      | 9     | 0.912      | 0.901                | 1.004                 | 0.985                | 1.014                 |
| M1_IS2_all | Cu        | s2_1px  | 1      | 9     | 0.881      | 0.948                | 0.826                 | 0.942                | 1.075                 |
| A7a_all    | Cu        | s2_full | 1      | 16    | 0.985      | 0.913                | 1.427                 | 1.222                | 1.265                 |
| A7a_all    | Cu        | s2_1px  | 1      | 16    | 0.988      | 0.961                | 1.156                 | 1.113                | 1.311                 |
| M1_IS2_all | Cu        | s2_full | 1      | 16    | 0.906      | 0.913                | 0.967                 | 0.990                | 1.026                 |
| M1_IS2_all | Cu        | s2_1px  | 1      | 16    | 0.895      | 0.961                | 0.783                 | 0.907                | 1.069                 |
| A7a_all    | Cu        | s2_full | 1      | 23    | 0.984      | 0.915                | 1.421                 | 1.210                | 1.250                 |
| A7a_all    | Cu        | s2_1px  | 1      | 23    | 0.988      | 0.969                | 1.145                 | 1.113                | 1.319                 |
| M1_IS2_all | Cu        | s2_full | 1      | 23    | 0.906      | 0.915                | 0.956                 | 0.994                | 1.027                 |
| M1_IS2_all | Cu        | s2_1px  | 1      | 23    | 0.908      | 0.969                | 0.763                 | 0.896                | 1.062                 |
| A7a_all    | Cu        | s2_full | 2      | 5     | 0.982      | 0.893                | 1.430                 | 1.198                | 1.216                 |
| A7a_all    | Cu        | s2_1px  | 2      | 5     | 0.984      | 0.952                | 1.157                 | 1.101                | 1.244                 |
| M1_IS2_all | Cu        | s2_full | 2      | 5     | 0.907      | 0.893                | 1.011                 | 0.988                | 1.003                 |
| M1_IS2_all | Cu        | s2_1px  | 2      | 5     | 0.914      | 0.952                | 0.843                 | 0.928                | 1.049                 |
| A7a_all    | Cu        | s2_full | 2      | 9     | 0.980      | 0.907                | 1.427                 | 1.170                | 1.199                 |
| A7a_all    | Cu        | s2_1px  | 2      | 9     | 0.985      | 0.955                | 1.149                 | 1.094                | 1.243                 |
| M1_IS2_all | Cu        | s2_full | 2      | 9     | 0.899      | 0.907                | 0.962                 | 0.994                | 1.019                 |
| M1_IS2_all | Cu        | s2_1px  | 2      | 9     | 0.905      | 0.955                | 0.792                 | 0.927                | 1.054                 |
| A7a_all    | Cu        | s2_full | 3      | 5     | 0.983      | 0.905                | 1.436                 | 1.190                | 1.081                 |
| A7a_all    | Cu        | s2_1px  | 3      | 5     | 0.976      | 0.942                | 1.151                 | 1.085                | 1.035                 |
| M1_IS2_all | Cu        | s2_full | 3      | 5     | 0.934      | 0.905                | 1.059                 | 1.006                | 0.914                 |
| M1_IS2_all | Cu        | s2_1px  | 3      | 5     | 0.922      | 0.942                | 0.882                 | 0.951                | 0.907                 |
| A7a_all    | Cu        | s2_full | 3      | 9     | 0.981      | 0.904                | 1.428                 | 1.184                | 1.142                 |
| A7a_all    | Cu        | s2_1px  | 3      | 9     | 0.979      | 0.950                | 1.151                 | 1.096                | 1.137                 |
| M1_IS2_all | Cu        | s2_full | 3      | 9     | 0.920      | 0.904                | 1.016                 | 0.993                | 0.958                 |
| M1_IS2_all | Cu        | s2_1px  | 3      | 9     | 0.915      | 0.950                | 0.838                 | 0.938                | 0.973                 |
| A7a_all    | Cu        | s2_full | 3      | 16    | 0.979      | 0.902                | 1.426                 | 1.173                | 1.178                 |
| A7a_all    | Cu        | s2_1px  | 3      | 16    | 0.985      | 0.962                | 1.147                 | 1.095                | 1.198                 |
| M1_IS2_all | Cu        | s2_full | 3      | 16    | 0.903      | 0.902                | 0.973                 | 0.990                | 0.994                 |
| M1_IS2_all | Cu        | s2_1px  | 3      | 16    | 0.923      | 0.962                | 0.797                 | 0.916                | 1.002                 |
| A7a_all    | Cu        | s2_full | 3      | 23    | 0.981      | 0.900                | 1.424                 | 1.170                | 1.190                 |
| A7a_all    | Cu        | s2_1px  | 3      | 23    | 0.983      | 0.964                | 1.147                 | 1.094                | 1.219                 |
| M1_IS2_all | Cu        | s2_full | 3      | 23    | 0.894      | 0.900                | 0.963                 | 0.996                | 1.012                 |
| M1_IS2_all | Cu        | s2_1px  | 3      | 23    | 0.920      | 0.964                | 0.774                 | 0.901                | 1.004                 |
| A7a_all    | Cu        | s2_full | 4      | 5     | 0.974      | 0.856                | 1.433                 | 1.145                | 1.169                 |
| A7a_all    | Cu        | s2_1px  | 4      | 5     | 0.980      | 0.953                | 1.149                 | 1.091                | 1.113                 |
| M1_IS2_all | Cu        | s2_full | 4      | 5     | 0.905      | 0.856                | 1.110                 | 0.994                | 1.014                 |
| M1_IS2_all | Cu        | s2_1px  | 4      | 5     | 0.929      | 0.953                | 0.888                 | 0.948                | 0.967                 |
| A7a_all    | Cu        | s2_full | 4      | 9     | 0.981      | 0.896                | 1.428                 | 1.202                | 1.211                 |
| A7a_all    | Cu        | s2_1px  | 4      | 9     | 0.982      | 0.956                | 1.151                 | 1.099                | 1.204                 |
| M1_IS2_all | Cu        | s2_full | 4      | 9     | 0.925      | 0.896                | 1.045                 | 0.996                | 1.004                 |
| M1_IS2_all | Cu        | s2_1px  | 4      | 9     | 0.926      | 0.956                | 0.865                 | 0.941                | 1.030                 |
| A7a_all    | Cu        | s2_full | 4      | 16    | 0.983      | 0.910                | 1.430                 | 1.200                | 1.219                 |
| A7a_all    | Cu        | s2_1px  | 4      | 16    | 0.987      | 0.963                | 1.149                 | 1.104                | 1.245                 |
| M1_IS2_all | Cu        | s2_full | 4      | 16    | 0.920      | 0.910                | 0.993                 | 0.989                | 1.004                 |
| M1_IS2_all | Cu        | s2_1px  | 4      | 16    | 0.922      | 0.963                | 0.812                 | 0.915                | 1.032                 |
| A7a_all    | Cu        | s2_full | 4      | 23    | 0.983      | 0.909                | 1.426                 | 1.194                | 1.220                 |
| A7a_all    | Cu        | s2_1px  | 4      | 23    | 0.989      | 0.967                | 1.150                 | 1.106                | 1.269                 |
| M1_IS2_all | Cu        | s2_full | 4      | 23    | 0.903      | 0.909                | 0.967                 | 0.994                | 1.015                 |
| M1_IS2_all | Cu        | s2_1px  | 4      | 23    | 0.921      | 0.967                | 0.778                 | 0.897                | 1.029                 |
| A7a_all    | Cu        | s2_full | 5      | 5     | 0.980      | 0.917                | 1.440                 | 1.193                | 1.054                 |
| A7a_all    | Cu        | s2_1px  | 5      | 5     | 0.976      | 0.947                | 1.144                 | 1.087                | 1.023                 |
| M1_IS2_all | Cu        | s2_full | 5      | 5     | 0.942      | 0.917                | 1.065                 | 1.012                | 0.894                 |
| M1_IS2_all | Cu        | s2_1px  | 5      | 5     | 0.919      | 0.947                | 0.884                 | 0.956                | 0.900                 |
| A7a_all    | Cu        | s2_full | 5      | 9     | 0.980      | 0.905                | 1.431                 | 1.183                | 1.137                 |
| A7a_all    | Cu        | s2_1px  | 5      | 9     | 0.979      | 0.951                | 1.146                 | 1.092                | 1.126                 |
| M1_IS2_all | Cu        | s2_full | 5      | 9     | 0.923      | 0.905                | 1.020                 | 0.993                | 0.954                 |
| M1_IS2_all | Cu        | s2_1px  | 5      | 9     | 0.915      | 0.951                | 0.847                 | 0.941                | 0.970                 |
| A7a_all    | Cu        | s2_full | 5      | 16    | 0.980      | 0.906                | 1.431                 | 1.185                | 1.201                 |
| A7a_all    | Cu        | s2_1px  | 5      | 16    | 0.983      | 0.957                | 1.153                 | 1.103                | 1.227                 |
| M1_IS2_all | Cu        | s2_full | 5      | 16    | 0.905      | 0.906                | 0.978                 | 0.989                | 1.002                 |
| M1_IS2_all | Cu        | s2_1px  | 5      | 16    | 0.913      | 0.957                | 0.797                 | 0.921                | 1.024                 |
| A7a_all    | Cu        | s2_full | 5      | 23    | 0.982      | 0.908                | 1.428                 | 1.193                | 1.220                 |
| A7a_all    | Cu        | s2_1px  | 5      | 23    | 0.988      | 0.964                | 1.143                 | 1.107                | 1.271                 |
| M1_IS2_all | Cu        | s2_full | 5      | 23    | 0.898      | 0.908                | 0.967                 | 0.995                | 1.018                 |
| M1_IS2_all | Cu        | s2_1px  | 5      | 23    | 0.907      | 0.964                | 0.767                 | 0.898                | 1.031                 |
| A7a_all    | Cu        | s2_full | 6      | 5     | 0.981      | 0.918                | 1.434                 | 1.192                | 1.052                 |
| A7a_all    | Cu        | s2_1px  | 6      | 5     | 0.972      | 0.947                | 1.147                 | 1.079                | 1.023                 |
| M1_IS2_all | Cu        | s2_full | 6      | 5     | 0.946      | 0.918                | 1.088                 | 1.017                | 0.897                 |
| M1_IS2_all | Cu        | s2_1px  | 6      | 5     | 0.922      | 0.947                | 0.890                 | 0.956                | 0.907                 |
| A7a_all    | Cu        | s2_full | 6      | 9     | 0.980      | 0.910                | 1.430                 | 1.180                | 1.125                 |
| A7a_all    | Cu        | s2_1px  | 6      | 9     | 0.979      | 0.952                | 1.150                 | 1.084                | 1.121                 |
| M1_IS2_all | Cu        | s2_full | 6      | 9     | 0.932      | 0.910                | 1.044                 | 0.998                | 0.951                 |
| M1_IS2_all | Cu        | s2_1px  | 6      | 9     | 0.922      | 0.952                | 0.868                 | 0.947                | 0.978                 |
| A7a_all    | Cu        | s2_full | 6      | 16    | 0.979      | 0.902                | 1.432                 | 1.158                | 1.171                 |
| A7a_all    | Cu        | s2_1px  | 6      | 16    | 0.982      | 0.957                | 1.142                 | 1.088                | 1.200                 |
| M1_IS2_all | Cu        | s2_full | 6      | 16    | 0.914      | 0.902                | 0.998                 | 0.990                | 1.001                 |
| M1_IS2_all | Cu        | s2_1px  | 6      | 16    | 0.917      | 0.957                | 0.818                 | 0.922                | 1.017                 |
| A7a_all    | Cu        | s2_full | 6      | 23    | 0.981      | 0.903                | 1.433                 | 1.166                | 1.191                 |
| A7a_all    | Cu        | s2_1px  | 6      | 23    | 0.982      | 0.962                | 1.149                 | 1.091                | 1.233                 |
| M1_IS2_all | Cu        | s2_full | 6      | 23    | 0.898      | 0.903                | 0.972                 | 0.996                | 1.016                 |
| M1_IS2_all | Cu        | s2_1px  | 6      | 23    | 0.921      | 0.962                | 0.788                 | 0.914                | 1.032                 |
| A7a_all    | Cu        | s2_full | 7      | 5     | 0.982      | 0.907                | 1.437                 | 1.212                | 1.105                 |
| A7a_all    | Cu        | s2_1px  | 7      | 5     | 0.976      | 0.943                | 1.149                 | 1.090                | 1.069                 |
| M1_IS2_all | Cu        | s2_full | 7      | 5     | 0.935      | 0.907                | 1.061                 | 1.012                | 0.922                 |
| M1_IS2_all | Cu        | s2_1px  | 7      | 5     | 0.914      | 0.943                | 0.883                 | 0.956                | 0.937                 |
| A7a_all    | Cu        | s2_full | 7      | 9     | 0.983      | 0.901                | 1.434                 | 1.211                | 1.190                 |
| A7a_all    | Cu        | s2_1px  | 7      | 9     | 0.980      | 0.951                | 1.158                 | 1.100                | 1.184                 |
| M1_IS2_all | Cu        | s2_full | 7      | 9     | 0.918      | 0.901                | 1.020                 | 0.992                | 0.975                 |
| M1_IS2_all | Cu        | s2_1px  | 7      | 9     | 0.914      | 0.951                | 0.849                 | 0.934                | 1.005                 |
| A7a_all    | Cu        | s2_full | 7      | 16    | 0.984      | 0.909                | 1.427                 | 1.203                | 1.231                 |
| A7a_all    | Cu        | s2_1px  | 7      | 16    | 0.983      | 0.953                | 1.154                 | 1.103                | 1.263                 |
| M1_IS2_all | Cu        | s2_full | 7      | 16    | 0.907      | 0.909                | 0.972                 | 0.989                | 1.013                 |
| M1_IS2_all | Cu        | s2_1px  | 7      | 16    | 0.895      | 0.953                | 0.795                 | 0.924                | 1.057                 |
| A7a_all    | Cu        | s2_full | 7      | 23    | 0.982      | 0.907                | 1.428                 | 1.190                | 1.224                 |
| A7a_all    | Cu        | s2_1px  | 7      | 23    | 0.986      | 0.955                | 1.149                 | 1.105                | 1.290                 |
| M1_IS2_all | Cu        | s2_full | 7      | 23    | 0.897      | 0.907                | 0.964                 | 0.996                | 1.025                 |
| M1_IS2_all | Cu        | s2_1px  | 7      | 23    | 0.894      | 0.955                | 0.770                 | 0.917                | 1.070                 |
| A7a_all    | Cu        | s2_full | 8      | 5     | 0.960      | 0.810                | 1.431                 | 1.070                | 1.190                 |
| A7a_all    | Cu        | s2_1px  | 8      | 5     | 0.976      | 0.947                | 1.161                 | 1.102                | 1.163                 |
| M1_IS2_all | Cu        | s2_full | 8      | 5     | 0.866      | 0.810                | 1.118                 | 0.974                | 1.082                 |
| M1_IS2_all | Cu        | s2_1px  | 8      | 5     | 0.921      | 0.947                | 0.903                 | 0.946                | 0.998                 |
| A7a_all    | Cu        | s2_full | 8      | 9     | 0.964      | 0.817                | 1.428                 | 1.094                | 1.239                 |
| A7a_all    | Cu        | s2_1px  | 8      | 9     | 0.979      | 0.944                | 1.163                 | 1.107                | 1.239                 |
| M1_IS2_all | Cu        | s2_full | 8      | 9     | 0.858      | 0.817                | 1.055                 | 0.974                | 1.103                 |
| M1_IS2_all | Cu        | s2_1px  | 8      | 9     | 0.921      | 0.944                | 0.880                 | 0.946                | 1.059                 |
| A7a_all    | Cu        | s2_full | 8      | 16    | 0.983      | 0.903                | 1.428                 | 1.213                | 1.249                 |
| A7a_all    | Cu        | s2_1px  | 8      | 16    | 0.980      | 0.947                | 1.158                 | 1.103                | 1.267                 |
| M1_IS2_all | Cu        | s2_full | 8      | 16    | 0.911      | 0.903                | 0.996                 | 0.984                | 1.014                 |
| M1_IS2_all | Cu        | s2_1px  | 8      | 16    | 0.881      | 0.947                | 0.814                 | 0.943                | 1.083                 |
| A7a_all    | Cu        | s2_full | 8      | 23    | 0.982      | 0.908                | 1.425                 | 1.197                | 1.229                 |
| A7a_all    | Cu        | s2_1px  | 8      | 23    | 0.988      | 0.963                | 1.149                 | 1.109                | 1.280                 |
| M1_IS2_all | Cu        | s2_full | 8      | 23    | 0.899      | 0.908                | 0.966                 | 0.994                | 1.020                 |
| M1_IS2_all | Cu        | s2_1px  | 8      | 23    | 0.908      | 0.963                | 0.769                 | 0.902                | 1.040                 |
| A7a_all    | Cu        | s2_full | 9      | 5     | 0.981      | 0.914                | 1.438                 | 1.195                | 1.051                 |
| A7a_all    | Cu        | s2_1px  | 9      | 5     | 0.971      | 0.947                | 1.149                 | 1.072                | 1.004                 |
| M1_IS2_all | Cu        | s2_full | 9      | 5     | 0.947      | 0.914                | 1.113                 | 1.020                | 0.897                 |
| M1_IS2_all | Cu        | s2_1px  | 9      | 5     | 0.928      | 0.947                | 0.899                 | 0.955                | 0.895                 |
| A7a_all    | Cu        | s2_full | 9      | 9     | 0.983      | 0.908                | 1.428                 | 1.192                | 1.126                 |
| A7a_all    | Cu        | s2_1px  | 9      | 9     | 0.980      | 0.953                | 1.148                 | 1.079                | 1.114                 |
| M1_IS2_all | Cu        | s2_full | 9      | 9     | 0.938      | 0.908                | 1.084                 | 1.009                | 0.953                 |
| M1_IS2_all | Cu        | s2_1px  | 9      | 9     | 0.930      | 0.953                | 0.880                 | 0.942                | 0.972                 |
| A7a_all    | Cu        | s2_full | 9      | 16    | 0.980      | 0.910                | 1.425                 | 1.174                | 1.162                 |
| A7a_all    | Cu        | s2_1px  | 9      | 16    | 0.980      | 0.956                | 1.149                 | 1.091                | 1.193                 |
| M1_IS2_all | Cu        | s2_full | 9      | 16    | 0.925      | 0.910                | 1.024                 | 0.994                | 0.984                 |
| M1_IS2_all | Cu        | s2_1px  | 9      | 16    | 0.927      | 0.956                | 0.854                 | 0.939                | 1.027                 |
| A7a_all    | Cu        | s2_full | 9      | 23    | 0.978      | 0.902                | 1.429                 | 1.152                | 1.174                 |
| A7a_all    | Cu        | s2_1px  | 9      | 23    | 0.986      | 0.959                | 1.145                 | 1.094                | 1.220                 |
| M1_IS2_all | Cu        | s2_full | 9      | 23    | 0.912      | 0.902                | 0.994                 | 0.991                | 1.011                 |
| M1_IS2_all | Cu        | s2_1px  | 9      | 23    | 0.925      | 0.959                | 0.826                 | 0.925                | 1.032                 |
| A7a_all    | Cu        | s2_full | 10     | 5     | 0.975      | 0.862                | 1.433                 | 1.152                | 1.177                 |
| A7a_all    | Cu        | s2_1px  | 10     | 5     | 0.983      | 0.957                | 1.155                 | 1.096                | 1.181                 |
| M1_IS2_all | Cu        | s2_full | 10     | 5     | 0.901      | 0.862                | 1.077                 | 0.996                | 1.018                 |
| M1_IS2_all | Cu        | s2_1px  | 10     | 5     | 0.930      | 0.957                | 0.887                 | 0.936                | 1.009                 |
| A7a_all    | Cu        | s2_full | 10     | 9     | 0.985      | 0.906                | 1.429                 | 1.214                | 1.202                 |
| A7a_all    | Cu        | s2_1px  | 10     | 9     | 0.988      | 0.964                | 1.152                 | 1.103                | 1.233                 |
| M1_IS2_all | Cu        | s2_full | 10     | 9     | 0.924      | 0.906                | 1.014                 | 0.994                | 0.984                 |
| M1_IS2_all | Cu        | s2_1px  | 10     | 9     | 0.928      | 0.964                | 0.847                 | 0.921                | 1.029                 |
| A7a_all    | Cu        | s2_full | 10     | 16    | 0.981      | 0.910                | 1.427                 | 1.176                | 1.199                 |
| A7a_all    | Cu        | s2_1px  | 10     | 16    | 0.985      | 0.962                | 1.148                 | 1.096                | 1.261                 |
| M1_IS2_all | Cu        | s2_full | 10     | 16    | 0.909      | 0.910                | 0.960                 | 0.993                | 1.013                 |
| M1_IS2_all | Cu        | s2_1px  | 10     | 16    | 0.920      | 0.962                | 0.796                 | 0.917                | 1.055                 |
| A7a_all    | Cu        | s2_full | 10     | 23    | 0.982      | 0.908                | 1.417                 | 1.164                | 1.207                 |
| A7a_all    | Cu        | s2_1px  | 10     | 23    | 0.984      | 0.961                | 1.146                 | 1.091                | 1.253                 |
| M1_IS2_all | Cu        | s2_full | 10     | 23    | 0.898      | 0.908                | 0.951                 | 0.995                | 1.032                 |
| M1_IS2_all | Cu        | s2_1px  | 10     | 23    | 0.916      | 0.961                | 0.764                 | 0.909                | 1.045                 |
| A7a_all    | Cu        | s2_full | 11     | 5     | 0.983      | 0.915                | 1.433                 | 1.204                | 1.087                 |
| A7a_all    | Cu        | s2_1px  | 11     | 5     | 0.974      | 0.950                | 1.146                 | 1.075                | 1.056                 |
| M1_IS2_all | Cu        | s2_full | 11     | 5     | 0.944      | 0.915                | 1.093                 | 1.017                | 0.919                 |
| M1_IS2_all | Cu        | s2_1px  | 11     | 5     | 0.927      | 0.950                | 0.889                 | 0.953                | 0.936                 |
| A7a_all    | Cu        | s2_full | 11     | 9     | 0.981      | 0.910                | 1.430                 | 1.194                | 1.151                 |
| A7a_all    | Cu        | s2_1px  | 11     | 9     | 0.981      | 0.955                | 1.149                 | 1.091                | 1.147                 |
| M1_IS2_all | Cu        | s2_full | 11     | 9     | 0.932      | 0.910                | 1.038                 | 0.997                | 0.961                 |
| M1_IS2_all | Cu        | s2_1px  | 11     | 9     | 0.926      | 0.955                | 0.866                 | 0.944                | 0.993                 |
| A7a_all    | Cu        | s2_full | 11     | 16    | 0.980      | 0.902                | 1.430                 | 1.169                | 1.188                 |
| A7a_all    | Cu        | s2_1px  | 11     | 16    | 0.987      | 0.958                | 1.144                 | 1.098                | 1.217                 |
| M1_IS2_all | Cu        | s2_full | 11     | 16    | 0.909      | 0.902                | 0.990                 | 0.987                | 1.003                 |
| M1_IS2_all | Cu        | s2_1px  | 11     | 16    | 0.914      | 0.958                | 0.808                 | 0.923                | 1.023                 |
| A7a_all    | Cu        | s2_full | 11     | 23    | 0.981      | 0.905                | 1.428                 | 1.179                | 1.206                 |
| A7a_all    | Cu        | s2_1px  | 11     | 23    | 0.988      | 0.963                | 1.147                 | 1.099                | 1.252                 |
| M1_IS2_all | Cu        | s2_full | 11     | 23    | 0.898      | 0.905                | 0.968                 | 0.995                | 1.018                 |
| M1_IS2_all | Cu        | s2_1px  | 11     | 23    | 0.912      | 0.963                | 0.773                 | 0.909                | 1.036                 |
| A7a_all    | Cu        | s2_full | 12     | 5     | 0.980      | 0.884                | 1.430                 | 1.185                | 1.166                 |
| A7a_all    | Cu        | s2_1px  | 12     | 5     | 0.984      | 0.953                | 1.152                 | 1.092                | 1.149                 |
| M1_IS2_all | Cu        | s2_full | 12     | 5     | 0.928      | 0.884                | 1.091                 | 1.002                | 0.986                 |
| M1_IS2_all | Cu        | s2_1px  | 12     | 5     | 0.926      | 0.953                | 0.886                 | 0.945                | 0.995                 |
| A7a_all    | Cu        | s2_full | 12     | 9     | 0.983      | 0.908                | 1.428                 | 1.205                | 1.196                 |
| A7a_all    | Cu        | s2_1px  | 12     | 9     | 0.988      | 0.958                | 1.148                 | 1.101                | 1.203                 |
| M1_IS2_all | Cu        | s2_full | 12     | 9     | 0.926      | 0.908                | 1.020                 | 0.997                | 0.990                 |
| M1_IS2_all | Cu        | s2_1px  | 12     | 9     | 0.923      | 0.958                | 0.854                 | 0.934                | 1.021                 |
| A7a_all    | Cu        | s2_full | 12     | 16    | 0.980      | 0.902                | 1.430                 | 1.177                | 1.196                 |
| A7a_all    | Cu        | s2_1px  | 12     | 16    | 0.988      | 0.958                | 1.149                 | 1.098                | 1.230                 |
| M1_IS2_all | Cu        | s2_full | 12     | 16    | 0.899      | 0.902                | 0.970                 | 0.995                | 1.011                 |
| M1_IS2_all | Cu        | s2_1px  | 12     | 16    | 0.913      | 0.958                | 0.795                 | 0.925                | 1.036                 |
| A7a_all    | Cu        | s2_full | 12     | 23    | 0.983      | 0.905                | 1.427                 | 1.185                | 1.205                 |
| A7a_all    | Cu        | s2_1px  | 12     | 23    | 0.983      | 0.964                | 1.152                 | 1.094                | 1.235                 |
| M1_IS2_all | Cu        | s2_full | 12     | 23    | 0.894      | 0.905                | 0.966                 | 0.998                | 1.015                 |
| M1_IS2_all | Cu        | s2_1px  | 12     | 23    | 0.911      | 0.964                | 0.765                 | 0.910                | 1.027                 |
| A7a_all    | Cu        | s2_full | 13     | 5     | 0.979      | 0.892                | 1.442                 | 1.190                | 1.098                 |
| A7a_all    | Cu        | s2_1px  | 13     | 5     | 0.969      | 0.940                | 1.150                 | 1.085                | 1.048                 |
| M1_IS2_all | Cu        | s2_full | 13     | 5     | 0.922      | 0.892                | 1.053                 | 0.995                | 0.919                 |
| M1_IS2_all | Cu        | s2_1px  | 13     | 5     | 0.906      | 0.940                | 0.883                 | 0.957                | 0.924                 |
| A7a_all    | Cu        | s2_full | 13     | 9     | 0.979      | 0.882                | 1.436                 | 1.182                | 1.192                 |
| A7a_all    | Cu        | s2_1px  | 13     | 9     | 0.971      | 0.944                | 1.155                 | 1.094                | 1.171                 |
| M1_IS2_all | Cu        | s2_full | 13     | 9     | 0.894      | 0.882                | 1.018                 | 0.983                | 0.991                 |
| M1_IS2_all | Cu        | s2_1px  | 13     | 9     | 0.889      | 0.944                | 0.847                 | 0.946                | 1.012                 |
| A7a_all    | Cu        | s2_full | 13     | 16    | 0.984      | 0.901                | 1.431                 | 1.224                | 1.273                 |
| A7a_all    | Cu        | s2_1px  | 13     | 16    | 0.975      | 0.947                | 1.158                 | 1.106                | 1.286                 |
| M1_IS2_all | Cu        | s2_full | 13     | 16    | 0.893      | 0.901                | 0.975                 | 0.990                | 1.029                 |
| M1_IS2_all | Cu        | s2_1px  | 13     | 16    | 0.862      | 0.947                | 0.792                 | 0.933                | 1.085                 |
| A7a_all    | Cu        | s2_full | 13     | 23    | 0.988      | 0.919                | 1.428                 | 1.242                | 1.287                 |
| A7a_all    | Cu        | s2_1px  | 13     | 23    | 0.986      | 0.959                | 1.157                 | 1.117                | 1.327                 |
| M1_IS2_all | Cu        | s2_full | 13     | 23    | 0.910      | 0.919                | 0.967                 | 0.989                | 1.025                 |
| M1_IS2_all | Cu        | s2_1px  | 13     | 23    | 0.875      | 0.959                | 0.777                 | 0.908                | 1.079                 |
| A7a_all    | Cu        | s2_full | 14     | 5     | 0.978      | 0.884                | 1.433                 | 1.177                | 1.148                 |
| A7a_all    | Cu        | s2_1px  | 14     | 5     | 0.976      | 0.953                | 1.147                 | 1.083                | 1.118                 |
| M1_IS2_all | Cu        | s2_full | 14     | 5     | 0.907      | 0.884                | 1.035                 | 0.995                | 0.970                 |
| M1_IS2_all | Cu        | s2_1px  | 14     | 5     | 0.922      | 0.953                | 0.865                 | 0.944                | 0.974                 |
| A7a_all    | Cu        | s2_full | 14     | 9     | 0.984      | 0.905                | 1.429                 | 1.200                | 1.192                 |
| A7a_all    | Cu        | s2_1px  | 14     | 9     | 0.985      | 0.962                | 1.146                 | 1.101                | 1.209                 |
| M1_IS2_all | Cu        | s2_full | 14     | 9     | 0.915      | 0.905                | 0.997                 | 0.988                | 0.982                 |
| M1_IS2_all | Cu        | s2_1px  | 14     | 9     | 0.921      | 0.962                | 0.816                 | 0.916                | 1.005                 |
| A7a_all    | Cu        | s2_full | 14     | 16    | 0.981      | 0.909                | 1.424                 | 1.180                | 1.210                 |
| A7a_all    | Cu        | s2_1px  | 14     | 16    | 0.988      | 0.962                | 1.142                 | 1.104                | 1.266                 |
| M1_IS2_all | Cu        | s2_full | 14     | 16    | 0.899      | 0.909                | 0.956                 | 0.996                | 1.021                 |
| M1_IS2_all | Cu        | s2_1px  | 14     | 16    | 0.904      | 0.962                | 0.767                 | 0.914                | 1.047                 |
| A7a_all    | Cu        | s2_full | 15     | 5     | 0.978      | 0.916                | 1.437                 | 1.169                | 1.040                 |
| A7a_all    | Cu        | s2_1px  | 15     | 5     | 0.976      | 0.946                | 1.145                 | 1.074                | 1.013                 |
| M1_IS2_all | Cu        | s2_full | 15     | 5     | 0.944      | 0.916                | 1.083                 | 1.008                | 0.897                 |
| M1_IS2_all | Cu        | s2_1px  | 15     | 5     | 0.928      | 0.946                | 0.888                 | 0.956                | 0.901                 |
| A7a_all    | Cu        | s2_full | 15     | 9     | 0.977      | 0.905                | 1.429                 | 1.157                | 1.111                 |
| A7a_all    | Cu        | s2_1px  | 15     | 9     | 0.977      | 0.953                | 1.147                 | 1.076                | 1.110                 |
| M1_IS2_all | Cu        | s2_full | 15     | 9     | 0.927      | 0.905                | 1.045                 | 0.993                | 0.953                 |
| M1_IS2_all | Cu        | s2_1px  | 15     | 9     | 0.926      | 0.953                | 0.864                 | 0.947                | 0.976                 |
| A7a_all    | Cu        | s2_full | 15     | 16    | 0.978      | 0.899                | 1.431                 | 1.149                | 1.163                 |
| A7a_all    | Cu        | s2_1px  | 15     | 16    | 0.981      | 0.955                | 1.143                 | 1.086                | 1.191                 |
| M1_IS2_all | Cu        | s2_full | 15     | 16    | 0.912      | 0.899                | 0.997                 | 0.990                | 1.002                 |
| M1_IS2_all | Cu        | s2_1px  | 15     | 16    | 0.920      | 0.955                | 0.819                 | 0.924                | 1.013                 |
| A7a_all    | Cu        | s2_full | 15     | 23    | 0.981      | 0.902                | 1.432                 | 1.161                | 1.184                 |
| A7a_all    | Cu        | s2_1px  | 15     | 23    | 0.985      | 0.960                | 1.149                 | 1.090                | 1.225                 |
| M1_IS2_all | Cu        | s2_full | 15     | 23    | 0.896      | 0.902                | 0.971                 | 0.997                | 1.016                 |
| M1_IS2_all | Cu        | s2_1px  | 15     | 23    | 0.920      | 0.960                | 0.793                 | 0.918                | 1.031                 |
| A7a_all    | Cu        | s2_full | 16     | 5     | 0.951      | 0.800                | 1.435                 | 1.039                | 1.213                 |
| A7a_all    | Cu        | s2_1px  | 16     | 5     | 0.983      | 0.952                | 1.150                 | 1.108                | 1.211                 |
| M1_IS2_all | Cu        | s2_full | 16     | 5     | 0.851      | 0.800                | 1.124                 | 0.962                | 1.123                 |
| M1_IS2_all | Cu        | s2_1px  | 16     | 5     | 0.927      | 0.952                | 0.892                 | 0.945                | 1.033                 |
| A7a_all    | Cu        | s2_full | 16     | 9     | 0.978      | 0.884                | 1.430                 | 1.187                | 1.221                 |
| A7a_all    | Cu        | s2_1px  | 16     | 9     | 0.984      | 0.960                | 1.159                 | 1.110                | 1.272                 |
| M1_IS2_all | Cu        | s2_full | 16     | 9     | 0.911      | 0.884                | 1.028                 | 0.990                | 1.018                 |
| M1_IS2_all | Cu        | s2_1px  | 16     | 9     | 0.928      | 0.960                | 0.859                 | 0.929                | 1.065                 |
| A7a_all    | Cu        | s2_full | 16     | 16    | 0.983      | 0.913                | 1.429                 | 1.208                | 1.250                 |
| A7a_all    | Cu        | s2_1px  | 16     | 16    | 0.987      | 0.963                | 1.151                 | 1.114                | 1.310                 |
| M1_IS2_all | Cu        | s2_full | 16     | 16    | 0.909      | 0.913                | 0.964                 | 0.991                | 1.025                 |
| M1_IS2_all | Cu        | s2_1px  | 16     | 16    | 0.917      | 0.963                | 0.788                 | 0.898                | 1.056                 |
| A7a_all    | Cu        | s2_full | 16     | 23    | 0.986      | 0.916                | 1.418                 | 1.215                | 1.256                 |
| A7a_all    | Cu        | s2_1px  | 16     | 23    | 0.990      | 0.970                | 1.148                 | 1.113                | 1.313                 |
| M1_IS2_all | Cu        | s2_full | 16     | 23    | 0.907      | 0.916                | 0.951                 | 0.993                | 1.026                 |
| M1_IS2_all | Cu        | s2_1px  | 16     | 23    | 0.916      | 0.970                | 0.766                 | 0.885                | 1.044                 |
| A7a_all    | Cu        | s2_full | 17     | 5     | 0.981      | 0.901                | 1.433                 | 1.194                | 1.103                 |
| A7a_all    | Cu        | s2_1px  | 17     | 5     | 0.972      | 0.949                | 1.146                 | 1.075                | 1.046                 |
| M1_IS2_all | Cu        | s2_full | 17     | 5     | 0.937      | 0.901                | 1.121                 | 1.015                | 0.938                 |
| M1_IS2_all | Cu        | s2_1px  | 17     | 5     | 0.931      | 0.949                | 0.897                 | 0.949                | 0.924                 |
| A7a_all    | Cu        | s2_full | 17     | 9     | 0.982      | 0.902                | 1.431                 | 1.201                | 1.166                 |
| A7a_all    | Cu        | s2_1px  | 17     | 9     | 0.982      | 0.956                | 1.153                 | 1.090                | 1.155                 |
| M1_IS2_all | Cu        | s2_full | 17     | 9     | 0.934      | 0.902                | 1.067                 | 1.008                | 0.978                 |
| M1_IS2_all | Cu        | s2_1px  | 17     | 9     | 0.931      | 0.956                | 0.877                 | 0.939                | 0.995                 |
| A7a_all    | Cu        | s2_full | 17     | 16    | 0.983      | 0.913                | 1.428                 | 1.196                | 1.197                 |
| A7a_all    | Cu        | s2_1px  | 17     | 16    | 0.987      | 0.961                | 1.149                 | 1.101                | 1.230                 |
| M1_IS2_all | Cu        | s2_full | 17     | 16    | 0.925      | 0.913                | 1.007                 | 0.993                | 0.993                 |
| M1_IS2_all | Cu        | s2_1px  | 17     | 16    | 0.923      | 0.961                | 0.834                 | 0.925                | 1.033                 |
| A7a_all    | Cu        | s2_full | 17     | 23    | 0.981      | 0.908                | 1.431                 | 1.179                | 1.205                 |
| A7a_all    | Cu        | s2_1px  | 17     | 23    | 0.987      | 0.955                | 1.143                 | 1.100                | 1.256                 |
| M1_IS2_all | Cu        | s2_full | 17     | 23    | 0.904      | 0.908                | 0.967                 | 0.993                | 1.015                 |
| M1_IS2_all | Cu        | s2_1px  | 17     | 23    | 0.913      | 0.955                | 0.795                 | 0.925                | 1.056                 |
| A7a_all    | Cu        | s2_full | 18     | 5     | 0.981      | 0.906                | 1.433                 | 1.199                | 1.099                 |
| A7a_all    | Cu        | s2_1px  | 18     | 5     | 0.973      | 0.950                | 1.143                 | 1.074                | 1.061                 |
| M1_IS2_all | Cu        | s2_full | 18     | 5     | 0.938      | 0.906                | 1.117                 | 1.017                | 0.933                 |
| M1_IS2_all | Cu        | s2_1px  | 18     | 5     | 0.930      | 0.950                | 0.895                 | 0.947                | 0.936                 |
| A7a_all    | Cu        | s2_full | 18     | 9     | 0.983      | 0.907                | 1.430                 | 1.201                | 1.148                 |
| A7a_all    | Cu        | s2_1px  | 18     | 9     | 0.981      | 0.952                | 1.149                 | 1.088                | 1.147                 |
| M1_IS2_all | Cu        | s2_full | 18     | 9     | 0.936      | 0.907                | 1.056                 | 1.007                | 0.962                 |
| M1_IS2_all | Cu        | s2_1px  | 18     | 9     | 0.925      | 0.952                | 0.874                 | 0.944                | 0.995                 |
| A7a_all    | Cu        | s2_full | 18     | 16    | 0.978      | 0.904                | 1.428                 | 1.167                | 1.171                 |
| A7a_all    | Cu        | s2_1px  | 18     | 16    | 0.983      | 0.956                | 1.143                 | 1.090                | 1.197                 |
| M1_IS2_all | Cu        | s2_full | 18     | 16    | 0.919      | 0.904                | 0.996                 | 0.989                | 0.992                 |
| M1_IS2_all | Cu        | s2_1px  | 18     | 16    | 0.921      | 0.956                | 0.821                 | 0.925                | 1.016                 |
| A7a_all    | Cu        | s2_full | 18     | 23    | 0.979      | 0.901                | 1.429                 | 1.153                | 1.181                 |
| A7a_all    | Cu        | s2_1px  | 18     | 23    | 0.985      | 0.958                | 1.151                 | 1.091                | 1.229                 |
| M1_IS2_all | Cu        | s2_full | 18     | 23    | 0.896      | 0.901                | 0.967                 | 0.996                | 1.021                 |
| M1_IS2_all | Cu        | s2_1px  | 18     | 23    | 0.908      | 0.958                | 0.789                 | 0.921                | 1.037                 |
| A7a_all    | Cu        | s2_full | 19     | 5     | 0.981      | 0.906                | 1.433                 | 1.183                | 1.119                 |
| A7a_all    | Cu        | s2_1px  | 19     | 5     | 0.978      | 0.950                | 1.156                 | 1.097                | 1.119                 |
| M1_IS2_all | Cu        | s2_full | 19     | 5     | 0.923      | 0.906                | 1.027                 | 0.997                | 0.942                 |
| M1_IS2_all | Cu        | s2_1px  | 19     | 5     | 0.919      | 0.950                | 0.856                 | 0.946                | 0.965                 |
| A7a_all    | Cu        | s2_full | 19     | 9     | 0.980      | 0.902                | 1.430                 | 1.175                | 1.165                 |
| A7a_all    | Cu        | s2_1px  | 19     | 9     | 0.983      | 0.956                | 1.160                 | 1.104                | 1.184                 |
| M1_IS2_all | Cu        | s2_full | 19     | 9     | 0.914      | 0.902                | 0.997                 | 0.987                | 0.979                 |
| M1_IS2_all | Cu        | s2_1px  | 19     | 9     | 0.912      | 0.956                | 0.813                 | 0.926                | 0.993                 |
| A7a_all    | Cu        | s2_full | 20     | 5     | 0.983      | 0.904                | 1.441                 | 1.205                | 1.082                 |
| A7a_all    | Cu        | s2_1px  | 20     | 5     | 0.973      | 0.943                | 1.147                 | 1.085                | 1.023                 |
| M1_IS2_all | Cu        | s2_full | 20     | 5     | 0.934      | 0.904                | 1.067                 | 1.009                | 0.906                 |
| M1_IS2_all | Cu        | s2_1px  | 20     | 5     | 0.918      | 0.943                | 0.888                 | 0.954                | 0.899                 |
| A7a_all    | Cu        | s2_full | 20     | 9     | 0.981      | 0.897                | 1.435                 | 1.202                | 1.172                 |
| A7a_all    | Cu        | s2_1px  | 20     | 9     | 0.981      | 0.950                | 1.153                 | 1.100                | 1.144                 |
| M1_IS2_all | Cu        | s2_full | 20     | 9     | 0.914      | 0.897                | 1.023                 | 0.992                | 0.966                 |
| M1_IS2_all | Cu        | s2_1px  | 20     | 9     | 0.914      | 0.950                | 0.853                 | 0.936                | 0.974                 |
| A7a_all    | Cu        | s2_full | 20     | 16    | 0.984      | 0.911                | 1.431                 | 1.219                | 1.244                 |
| A7a_all    | Cu        | s2_1px  | 20     | 16    | 0.984      | 0.954                | 1.154                 | 1.107                | 1.255                 |
| M1_IS2_all | Cu        | s2_full | 20     | 16    | 0.915      | 0.911                | 0.983                 | 0.982                | 1.003                 |
| M1_IS2_all | Cu        | s2_1px  | 20     | 16    | 0.898      | 0.954                | 0.800                 | 0.921                | 1.044                 |
| A7a_all    | Cu        | s2_full | 20     | 23    | 0.984      | 0.913                | 1.429                 | 1.211                | 1.249                 |
| A7a_all    | Cu        | s2_1px  | 20     | 23    | 0.987      | 0.956                | 1.150                 | 1.109                | 1.304                 |
| M1_IS2_all | Cu        | s2_full | 20     | 23    | 0.904      | 0.913                | 0.965                 | 0.991                | 1.022                 |
| M1_IS2_all | Cu        | s2_1px  | 20     | 23    | 0.890      | 0.956                | 0.776                 | 0.917                | 1.077                 |
| A7a_all    | Cu        | s2_full | 21     | 5     | 0.979      | 0.887                | 1.433                 | 1.180                | 1.121                 |
| A7a_all    | Cu        | s2_1px  | 21     | 5     | 0.974      | 0.946                | 1.148                 | 1.072                | 1.044                 |
| M1_IS2_all | Cu        | s2_full | 21     | 5     | 0.930      | 0.887                | 1.134                 | 1.014                | 0.963                 |
| M1_IS2_all | Cu        | s2_1px  | 21     | 5     | 0.931      | 0.946                | 0.906                 | 0.952                | 0.927                 |
| A7a_all    | Cu        | s2_full | 21     | 9     | 0.981      | 0.892                | 1.432                 | 1.192                | 1.180                 |
| A7a_all    | Cu        | s2_1px  | 21     | 9     | 0.982      | 0.960                | 1.154                 | 1.088                | 1.149                 |
| M1_IS2_all | Cu        | s2_full | 21     | 9     | 0.938      | 0.892                | 1.117                 | 1.010                | 0.999                 |
| M1_IS2_all | Cu        | s2_1px  | 21     | 9     | 0.940      | 0.960                | 0.888                 | 0.940                | 0.992                 |
| A7a_all    | Cu        | s2_full | 21     | 16    | 0.984      | 0.915                | 1.430                 | 1.203                | 1.197                 |
| A7a_all    | Cu        | s2_1px  | 21     | 16    | 0.986      | 0.965                | 1.152                 | 1.104                | 1.231                 |
| M1_IS2_all | Cu        | s2_full | 21     | 16    | 0.930      | 0.915                | 1.036                 | 1.000                | 0.995                 |
| M1_IS2_all | Cu        | s2_1px  | 21     | 16    | 0.944      | 0.965                | 0.855                 | 0.930                | 1.037                 |
| A7a_all    | Cu        | s2_full | 21     | 23    | 0.983      | 0.911                | 1.425                 | 1.183                | 1.204                 |
| A7a_all    | Cu        | s2_1px  | 21     | 23    | 0.987      | 0.965                | 1.152                 | 1.106                | 1.265                 |
| M1_IS2_all | Cu        | s2_full | 21     | 23    | 0.919      | 0.911                | 0.995                 | 0.993                | 1.011                 |
| M1_IS2_all | Cu        | s2_1px  | 21     | 23    | 0.936      | 0.965                | 0.817                 | 0.909                | 1.040                 |
| A7a_all    | Cu        | s2_full | 22     | 5     | 0.984      | 0.910                | 1.432                 | 1.197                | 1.098                 |
| A7a_all    | Cu        | s2_1px  | 22     | 5     | 0.975      | 0.953                | 1.150                 | 1.085                | 1.078                 |
| M1_IS2_all | Cu        | s2_full | 22     | 5     | 0.942      | 0.910                | 1.114                 | 1.018                | 0.934                 |
| M1_IS2_all | Cu        | s2_1px  | 22     | 5     | 0.932      | 0.953                | 0.892                 | 0.946                | 0.939                 |
| A7a_all    | Cu        | s2_full | 22     | 9     | 0.979      | 0.911                | 1.425                 | 1.177                | 1.138                 |
| A7a_all    | Cu        | s2_1px  | 22     | 9     | 0.980      | 0.956                | 1.140                 | 1.083                | 1.160                 |
| M1_IS2_all | Cu        | s2_full | 22     | 9     | 0.935      | 0.911                | 1.055                 | 1.004                | 0.971                 |
| M1_IS2_all | Cu        | s2_1px  | 22     | 9     | 0.933      | 0.956                | 0.867                 | 0.939                | 1.006                 |
| A7a_all    | Cu        | s2_full | 22     | 16    | 0.977      | 0.901                | 1.429                 | 1.132                | 1.153                 |
| A7a_all    | Cu        | s2_1px  | 22     | 16    | 0.979      | 0.955                | 1.154                 | 1.078                | 1.180                 |
| M1_IS2_all | Cu        | s2_full | 22     | 16    | 0.906      | 0.901                | 0.998                 | 0.993                | 1.011                 |
| M1_IS2_all | Cu        | s2_1px  | 22     | 16    | 0.937      | 0.955                | 0.823                 | 0.922                | 1.010                 |
| A7a_all    | Cu        | s2_full | 22     | 23    | 0.981      | 0.904                | 1.418                 | 1.151                | 1.176                 |
| A7a_all    | Cu        | s2_1px  | 22     | 23    | 0.976      | 0.957                | 1.157                 | 1.078                | 1.195                 |
| M1_IS2_all | Cu        | s2_full | 22     | 23    | 0.897      | 0.904                | 0.960                 | 0.998                | 1.020                 |
| M1_IS2_all | Cu        | s2_1px  | 22     | 23    | 0.922      | 0.957                | 0.792                 | 0.929                | 1.029                 |
| A7a_all    | Cu        | s2_full | 23     | 5     | 0.981      | 0.915                | 1.439                 | 1.190                | 1.021                 |
| A7a_all    | Cu        | s2_1px  | 23     | 5     | 0.966      | 0.934                | 1.149                 | 1.070                | 0.990                 |
| M1_IS2_all | Cu        | s2_full | 23     | 5     | 0.939      | 0.915                | 1.069                 | 1.014                | 0.870                 |
| M1_IS2_all | Cu        | s2_1px  | 23     | 5     | 0.916      | 0.934                | 0.893                 | 0.958                | 0.886                 |
| A7a_all    | Cu        | s2_full | 23     | 9     | 0.982      | 0.907                | 1.434                 | 1.188                | 1.099                 |
| A7a_all    | Cu        | s2_1px  | 23     | 9     | 0.975      | 0.943                | 1.153                 | 1.088                | 1.095                 |
| M1_IS2_all | Cu        | s2_full | 23     | 9     | 0.923      | 0.907                | 1.027                 | 0.997                | 0.922                 |
| M1_IS2_all | Cu        | s2_1px  | 23     | 9     | 0.914      | 0.943                | 0.855                 | 0.952                | 0.958                 |
| A7a_all    | Cu        | s2_full | 23     | 16    | 0.982      | 0.910                | 1.430                 | 1.192                | 1.174                 |
| A7a_all    | Cu        | s2_1px  | 23     | 16    | 0.981      | 0.951                | 1.152                 | 1.099                | 1.197                 |
| M1_IS2_all | Cu        | s2_full | 23     | 16    | 0.920      | 0.910                | 0.994                 | 0.988                | 0.974                 |
| M1_IS2_all | Cu        | s2_1px  | 23     | 16    | 0.906      | 0.951                | 0.815                 | 0.931                | 1.014                 |
| A7a_all    | Cu        | s2_full | 23     | 23    | 0.980      | 0.907                | 1.425                 | 1.182                | 1.200                 |
| A7a_all    | Cu        | s2_1px  | 23     | 23    | 0.983      | 0.955                | 1.152                 | 1.100                | 1.246                 |
| M1_IS2_all | Cu        | s2_full | 23     | 23    | 0.902      | 0.907                | 0.963                 | 0.993                | 1.008                 |
| M1_IS2_all | Cu        | s2_1px  | 23     | 23    | 0.903      | 0.955                | 0.788                 | 0.920                | 1.042                 |
| A7a_all    | Cu        | s2_full | 24     | 5     | 0.952      | 0.786                | 1.433                 | 1.027                | 1.183                 |
| A7a_all    | Cu        | s2_1px  | 24     | 5     | 0.980      | 0.947                | 1.152                 | 1.100                | 1.131                 |
| M1_IS2_all | Cu        | s2_full | 24     | 5     | 0.834      | 0.786                | 1.087                 | 0.965                | 1.112                 |
| M1_IS2_all | Cu        | s2_1px  | 24     | 5     | 0.916      | 0.947                | 0.890                 | 0.944                | 0.971                 |
| A7a_all    | Cu        | s2_full | 24     | 9     | 0.929      | 0.755                | 1.436                 | 0.971                | 1.234                 |
| A7a_all    | Cu        | s2_1px  | 24     | 9     | 0.980      | 0.953                | 1.151                 | 1.112                | 1.240                 |
| M1_IS2_all | Cu        | s2_full | 24     | 9     | 0.777      | 0.755                | 1.031                 | 0.964                | 1.225                 |
| M1_IS2_all | Cu        | s2_1px  | 24     | 9     | 0.912      | 0.953                | 0.863                 | 0.937                | 1.044                 |
| A7a_all    | Cu        | s2_full | 24     | 16    | 0.961      | 0.805                | 1.435                 | 1.065                | 1.243                 |
| A7a_all    | Cu        | s2_1px  | 24     | 16    | 0.974      | 0.947                | 1.154                 | 1.112                | 1.318                 |
| M1_IS2_all | Cu        | s2_full | 24     | 16    | 0.814      | 0.805                | 1.001                 | 0.980                | 1.143                 |
| M1_IS2_all | Cu        | s2_1px  | 24     | 16    | 0.873      | 0.947                | 0.826                 | 0.940                | 1.115                 |
| A7a_all    | Cu        | s2_full | 24     | 23    | 0.981      | 0.871                | 1.427                 | 1.182                | 1.256                 |
| A7a_all    | Cu        | s2_1px  | 24     | 23    | 0.971      | 0.943                | 1.159                 | 1.109                | 1.354                 |
| M1_IS2_all | Cu        | s2_full | 24     | 23    | 0.863      | 0.871                | 0.972                 | 0.994                | 1.056                 |
| M1_IS2_all | Cu        | s2_1px  | 24     | 23    | 0.839      | 0.943                | 0.797                 | 0.945                | 1.153                 |
| A7a_all    | Cu        | s2_full | 25     | 5     | 0.975      | 0.907                | 1.430                 | 1.130                | 1.028                 |
| A7a_all    | Cu        | s2_1px  | 25     | 5     | 0.971      | 0.948                | 1.151                 | 1.065                | 1.013                 |
| M1_IS2_all | Cu        | s2_full | 25     | 5     | 0.937      | 0.907                | 1.122                 | 1.004                | 0.913                 |
| M1_IS2_all | Cu        | s2_1px  | 25     | 5     | 0.932      | 0.948                | 0.904                 | 0.956                | 0.909                 |
| A7a_all    | Cu        | s2_full | 25     | 9     | 0.976      | 0.901                | 1.427                 | 1.127                | 1.091                 |
| A7a_all    | Cu        | s2_1px  | 25     | 9     | 0.975      | 0.951                | 1.142                 | 1.065                | 1.112                 |
| M1_IS2_all | Cu        | s2_full | 25     | 9     | 0.934      | 0.901                | 1.111                 | 1.000                | 0.968                 |
| M1_IS2_all | Cu        | s2_1px  | 25     | 9     | 0.939      | 0.951                | 0.887                 | 0.951                | 0.993                 |
| A7a_all    | Cu        | s2_full | 25     | 16    | 0.974      | 0.899                | 1.421                 | 1.117                | 1.146                 |
| A7a_all    | Cu        | s2_1px  | 25     | 16    | 0.976      | 0.955                | 1.149                 | 1.075                | 1.162                 |
| M1_IS2_all | Cu        | s2_full | 25     | 16    | 0.925      | 0.899                | 1.084                 | 0.988                | 1.013                 |
| M1_IS2_all | Cu        | s2_1px  | 25     | 16    | 0.944      | 0.955                | 0.879                 | 0.941                | 1.017                 |
| A7a_all    | Cu        | s2_full | 25     | 23    | 0.980      | 0.904                | 1.421                 | 1.144                | 1.170                 |
| A7a_all    | Cu        | s2_1px  | 25     | 23    | 0.982      | 0.958                | 1.166                 | 1.083                | 1.173                 |
| M1_IS2_all | Cu        | s2_full | 25     | 23    | 0.925      | 0.904                | 1.053                 | 0.991                | 1.014                 |
| M1_IS2_all | Cu        | s2_1px  | 25     | 23    | 0.948      | 0.958                | 0.871                 | 0.934                | 1.011                 |
| A7a_all    | Cu        | s2_full | 26     | 5     | 0.978      | 0.884                | 1.435                 | 1.184                | 1.127                 |
| A7a_all    | Cu        | s2_1px  | 26     | 5     | 0.979      | 0.953                | 1.153                 | 1.088                | 1.098                 |
| M1_IS2_all | Cu        | s2_full | 26     | 5     | 0.915      | 0.884                | 1.056                 | 1.000                | 0.951                 |
| M1_IS2_all | Cu        | s2_1px  | 26     | 5     | 0.916      | 0.953                | 0.881                 | 0.944                | 0.953                 |
| A7a_all    | Cu        | s2_full | 26     | 9     | 0.977      | 0.872                | 1.430                 | 1.170                | 1.197                 |
| A7a_all    | Cu        | s2_1px  | 26     | 9     | 0.985      | 0.955                | 1.158                 | 1.110                | 1.217                 |
| M1_IS2_all | Cu        | s2_full | 26     | 9     | 0.884      | 0.872                | 1.014                 | 0.986                | 1.009                 |
| M1_IS2_all | Cu        | s2_1px  | 26     | 9     | 0.916      | 0.955                | 0.853                 | 0.923                | 1.013                 |
| A7a_all    | Cu        | s2_full | 26     | 16    | 0.984      | 0.903                | 1.423                 | 1.214                | 1.240                 |
| A7a_all    | Cu        | s2_1px  | 26     | 16    | 0.989      | 0.963                | 1.159                 | 1.118                | 1.305                 |
| M1_IS2_all | Cu        | s2_full | 26     | 16    | 0.895      | 0.903                | 0.968                 | 0.992                | 1.013                 |
| M1_IS2_all | Cu        | s2_1px  | 26     | 16    | 0.895      | 0.963                | 0.792                 | 0.912                | 1.065                 |
| A7a_all    | Cu        | s2_full | 26     | 23    | 0.986      | 0.913                | 1.422                 | 1.220                | 1.262                 |
| A7a_all    | Cu        | s2_1px  | 26     | 23    | 0.988      | 0.959                | 1.161                 | 1.114                | 1.332                 |
| M1_IS2_all | Cu        | s2_full | 26     | 23    | 0.903      | 0.913                | 0.959                 | 0.993                | 1.027                 |
| M1_IS2_all | Cu        | s2_1px  | 26     | 23    | 0.874      | 0.959                | 0.773                 | 0.916                | 1.096                 |
| A7a_all    | Cu        | s2_full | 27     | 5     | 0.983      | 0.896                | 1.437                 | 1.195                | 1.094                 |
| A7a_all    | Cu        | s2_1px  | 27     | 5     | 0.975      | 0.949                | 1.154                 | 1.073                | 1.008                 |
| M1_IS2_all | Cu        | s2_full | 27     | 5     | 0.934      | 0.896                | 1.116                 | 1.014                | 0.929                 |
| M1_IS2_all | Cu        | s2_1px  | 27     | 5     | 0.929      | 0.949                | 0.901                 | 0.951                | 0.894                 |
| A7a_all    | Cu        | s2_full | 27     | 9     | 0.978      | 0.878                | 1.430                 | 1.177                | 1.176                 |
| A7a_all    | Cu        | s2_1px  | 27     | 9     | 0.983      | 0.956                | 1.151                 | 1.088                | 1.133                 |
| M1_IS2_all | Cu        | s2_full | 27     | 9     | 0.923      | 0.878                | 1.092                 | 0.999                | 0.998                 |
| M1_IS2_all | Cu        | s2_1px  | 27     | 9     | 0.937      | 0.956                | 0.884                 | 0.939                | 0.978                 |
| A7a_all    | Cu        | s2_full | 27     | 16    | 0.984      | 0.908                | 1.429                 | 1.207                | 1.206                 |
| A7a_all    | Cu        | s2_1px  | 27     | 16    | 0.988      | 0.964                | 1.151                 | 1.105                | 1.248                 |
| M1_IS2_all | Cu        | s2_full | 27     | 16    | 0.926      | 0.908                | 1.023                 | 0.997                | 0.996                 |
| M1_IS2_all | Cu        | s2_1px  | 27     | 16    | 0.933      | 0.964                | 0.853                 | 0.923                | 1.042                 |
| A7a_all    | Cu        | s2_full | 27     | 23    | 0.984      | 0.916                | 1.425                 | 1.202                | 1.215                 |
| A7a_all    | Cu        | s2_1px  | 27     | 23    | 0.990      | 0.966                | 1.153                 | 1.109                | 1.284                 |
| M1_IS2_all | Cu        | s2_full | 27     | 23    | 0.922      | 0.916                | 0.992                 | 0.991                | 1.003                 |
| M1_IS2_all | Cu        | s2_1px  | 27     | 23    | 0.927      | 0.966                | 0.822                 | 0.909                | 1.053                 |
| A7a_all    | Cu        | s2_full | 28     | 5     | 0.976      | 0.897                | 1.436                 | 1.184                | 1.010                 |
| A7a_all    | Cu        | s2_1px  | 28     | 5     | 0.965      | 0.935                | 1.147                 | 1.064                | 0.968                 |
| M1_IS2_all | Cu        | s2_full | 28     | 5     | 0.936      | 0.897                | 1.108                 | 1.016                | 0.867                 |
| M1_IS2_all | Cu        | s2_1px  | 28     | 5     | 0.914      | 0.935                | 0.903                 | 0.966                | 0.879                 |
| A7a_all    | Cu        | s2_full | 28     | 9     | 0.976      | 0.873                | 1.439                 | 1.170                | 1.123                 |
| A7a_all    | Cu        | s2_1px  | 28     | 9     | 0.978      | 0.945                | 1.149                 | 1.090                | 1.080                 |
| M1_IS2_all | Cu        | s2_full | 28     | 9     | 0.913      | 0.873                | 1.076                 | 0.998                | 0.958                 |
| M1_IS2_all | Cu        | s2_1px  | 28     | 9     | 0.917      | 0.945                | 0.889                 | 0.951                | 0.942                 |
| A7a_all    | Cu        | s2_full | 28     | 16    | 0.972      | 0.847                | 1.433                 | 1.136                | 1.203                 |
| A7a_all    | Cu        | s2_1px  | 28     | 16    | 0.980      | 0.946                | 1.156                 | 1.105                | 1.213                 |
| M1_IS2_all | Cu        | s2_full | 28     | 16    | 0.867      | 0.847                | 1.023                 | 0.983                | 1.041                 |
| M1_IS2_all | Cu        | s2_1px  | 28     | 16    | 0.908      | 0.946                | 0.859                 | 0.939                | 1.030                 |
| A7a_all    | Cu        | s2_full | 28     | 23    | 0.978      | 0.866                | 1.429                 | 1.174                | 1.245                 |
| A7a_all    | Cu        | s2_1px  | 28     | 23    | 0.981      | 0.947                | 1.157                 | 1.110                | 1.285                 |
| M1_IS2_all | Cu        | s2_full | 28     | 23    | 0.875      | 0.866                | 1.003                 | 0.982                | 1.041                 |
| M1_IS2_all | Cu        | s2_1px  | 28     | 23    | 0.883      | 0.947                | 0.831                 | 0.945                | 1.095                 |
| A7a_all    | Zn        | s2_full | 1      | 5     | 0.980      | 0.853                | 1.690                 | 1.188                | 1.174                 |
| A7a_all    | Zn        | s2_1px  | 1      | 5     | 0.986      | 0.980                | 1.091                 | 1.064                | 1.070                 |
| M1_IS2_all | Zn        | s2_full | 1      | 5     | 0.910      | 0.853                | 1.190                 | 1.005                | 0.993                 |
| M1_IS2_all | Zn        | s2_1px  | 1      | 5     | 0.938      | 0.980                | 0.767                 | 0.895                | 0.900                 |
| A7a_all    | Zn        | s2_full | 1      | 9     | 0.983      | 0.848                | 1.712                 | 1.203                | 1.227                 |
| A7a_all    | Zn        | s2_1px  | 1      | 9     | 0.986      | 0.980                | 1.098                 | 1.069                | 1.210                 |
| M1_IS2_all | Zn        | s2_full | 1      | 9     | 0.907      | 0.848                | 1.198                 | 1.003                | 1.023                 |
| M1_IS2_all | Zn        | s2_1px  | 1      | 9     | 0.906      | 0.980                | 0.749                 | 0.919                | 1.041                 |
| A7a_all    | Zn        | s2_full | 1      | 16    | 0.991      | 0.879                | 1.728                 | 1.284                | 1.273                 |
| A7a_all    | Zn        | s2_1px  | 1      | 16    | 0.978      | 0.964                | 1.102                 | 1.056                | 1.244                 |
| M1_IS2_all | Zn        | s2_full | 1      | 16    | 0.929      | 0.879                | 1.194                 | 1.027                | 1.018                 |
| M1_IS2_all | Zn        | s2_1px  | 1      | 16    | 0.922      | 0.964                | 0.751                 | 0.940                | 1.107                 |
| A7a_all    | Zn        | s2_full | 1      | 23    | 0.990      | 0.879                | 1.732                 | 1.259                | 1.265                 |
| A7a_all    | Zn        | s2_1px  | 1      | 23    | 0.960      | 0.953                | 1.104                 | 1.027                | 1.269                 |
| M1_IS2_all | Zn        | s2_full | 1      | 23    | 0.930      | 0.879                | 1.197                 | 1.021                | 1.026                 |
| M1_IS2_all | Zn        | s2_1px  | 1      | 23    | 0.869      | 0.953                | 0.756                 | 1.004                | 1.240                 |
| A7a_all    | Zn        | s2_full | 2      | 5     | 0.978      | 0.834                | 1.698                 | 1.204                | 1.201                 |
| A7a_all    | Zn        | s2_1px  | 2      | 5     | 0.977      | 0.965                | 1.100                 | 1.046                | 1.174                 |
| M1_IS2_all | Zn        | s2_full | 2      | 5     | 0.898      | 0.834                | 1.193                 | 1.000                | 0.998                 |
| M1_IS2_all | Zn        | s2_1px  | 2      | 5     | 0.914      | 0.965                | 0.751                 | 0.934                | 1.048                 |
| A7a_all    | Zn        | s2_full | 2      | 9     | 0.984      | 0.869                | 1.717                 | 1.196                | 1.201                 |
| A7a_all    | Zn        | s2_1px  | 2      | 9     | 0.962      | 0.954                | 1.101                 | 1.029                | 1.221                 |
| M1_IS2_all | Zn        | s2_full | 2      | 9     | 0.925      | 0.869                | 1.202                 | 1.006                | 1.009                 |
| M1_IS2_all | Zn        | s2_1px  | 2      | 9     | 0.872      | 0.954                | 0.749                 | 1.002                | 1.189                 |
| A7a_all    | Zn        | s2_full | 3      | 5     | 0.986      | 0.877                | 1.675                 | 1.192                | 1.085                 |
| A7a_all    | Zn        | s2_1px  | 3      | 5     | 0.976      | 0.971                | 1.098                 | 1.050                | 0.904                 |
| M1_IS2_all | Zn        | s2_full | 3      | 5     | 0.926      | 0.877                | 1.183                 | 1.005                | 0.915                 |
| M1_IS2_all | Zn        | s2_1px  | 3      | 5     | 0.951      | 0.971                | 0.781                 | 0.929                | 0.800                 |
| A7a_all    | Zn        | s2_full | 3      | 9     | 0.971      | 0.846                | 1.685                 | 1.075                | 1.137                 |
| A7a_all    | Zn        | s2_1px  | 3      | 9     | 0.987      | 0.980                | 1.096                 | 1.064                | 1.108                 |
| M1_IS2_all | Zn        | s2_full | 3      | 9     | 0.899      | 0.846                | 1.196                 | 0.972                | 1.028                 |
| M1_IS2_all | Zn        | s2_1px  | 3      | 9     | 0.952      | 0.980                | 0.761                 | 0.900                | 0.936                 |
| A7a_all    | Zn        | s2_full | 3      | 16    | 0.979      | 0.852                | 1.709                 | 1.118                | 1.149                 |
| A7a_all    | Zn        | s2_1px  | 3      | 16    | 0.986      | 0.974                | 1.097                 | 1.066                | 1.224                 |
| M1_IS2_all | Zn        | s2_full | 3      | 16    | 0.910      | 0.852                | 1.199                 | 0.982                | 1.009                 |
| M1_IS2_all | Zn        | s2_1px  | 3      | 16    | 0.930      | 0.974                | 0.749                 | 0.931                | 1.068                 |
| A7a_all    | Zn        | s2_full | 3      | 23    | 0.979      | 0.855                | 1.712                 | 1.139                | 1.153                 |
| A7a_all    | Zn        | s2_1px  | 3      | 23    | 0.980      | 0.963                | 1.105                 | 1.058                | 1.242                 |
| M1_IS2_all | Zn        | s2_full | 3      | 23    | 0.921      | 0.855                | 1.200                 | 0.986                | 0.997                 |
| M1_IS2_all | Zn        | s2_1px  | 3      | 23    | 0.907      | 0.963                | 0.760                 | 0.964                | 1.131                 |
| A7a_all    | Zn        | s2_full | 4      | 5     | 0.978      | 0.813                | 1.678                 | 1.189                | 1.212                 |
| A7a_all    | Zn        | s2_1px  | 4      | 5     | 0.980      | 0.974                | 1.094                 | 1.050                | 1.047                 |
| M1_IS2_all | Zn        | s2_full | 4      | 5     | 0.879      | 0.813                | 1.173                 | 0.993                | 1.012                 |
| M1_IS2_all | Zn        | s2_1px  | 4      | 5     | 0.944      | 0.974                | 0.768                 | 0.922                | 0.920                 |
| A7a_all    | Zn        | s2_full | 4      | 9     | 0.976      | 0.837                | 1.694                 | 1.164                | 1.165                 |
| A7a_all    | Zn        | s2_1px  | 4      | 9     | 0.983      | 0.969                | 1.091                 | 1.052                | 1.161                 |
| M1_IS2_all | Zn        | s2_full | 4      | 9     | 0.895      | 0.837                | 1.187                 | 0.993                | 0.994                 |
| M1_IS2_all | Zn        | s2_1px  | 4      | 9     | 0.906      | 0.969                | 0.748                 | 0.946                | 1.044                 |
| A7a_all    | Zn        | s2_full | 4      | 16    | 0.989      | 0.870                | 1.721                 | 1.211                | 1.185                 |
| A7a_all    | Zn        | s2_1px  | 4      | 16    | 0.971      | 0.959                | 1.102                 | 1.042                | 1.231                 |
| M1_IS2_all | Zn        | s2_full | 4      | 16    | 0.923      | 0.870                | 1.193                 | 1.006                | 0.985                 |
| M1_IS2_all | Zn        | s2_1px  | 4      | 16    | 0.900      | 0.959                | 0.742                 | 0.963                | 1.137                 |
| A7a_all    | Zn        | s2_full | 4      | 23    | 0.986      | 0.871                | 1.718                 | 1.203                | 1.208                 |
| A7a_all    | Zn        | s2_1px  | 4      | 23    | 0.966      | 0.954                | 1.104                 | 1.033                | 1.247                 |
| M1_IS2_all | Zn        | s2_full | 4      | 23    | 0.926      | 0.871                | 1.195                 | 1.006                | 1.010                 |
| M1_IS2_all | Zn        | s2_1px  | 4      | 23    | 0.875      | 0.954                | 0.754                 | 1.000                | 1.207                 |
| A7a_all    | Zn        | s2_full | 5      | 5     | 0.982      | 0.879                | 1.676                 | 1.144                | 1.040                 |
| A7a_all    | Zn        | s2_1px  | 5      | 5     | 0.979      | 0.971                | 1.087                 | 1.051                | 0.922                 |
| M1_IS2_all | Zn        | s2_full | 5      | 5     | 0.929      | 0.879                | 1.180                 | 0.989                | 0.900                 |
| M1_IS2_all | Zn        | s2_1px  | 5      | 5     | 0.949      | 0.971                | 0.778                 | 0.924                | 0.810                 |
| A7a_all    | Zn        | s2_full | 5      | 9     | 0.971      | 0.846                | 1.687                 | 1.046                | 1.105                 |
| A7a_all    | Zn        | s2_1px  | 5      | 9     | 0.986      | 0.980                | 1.090                 | 1.065                | 1.131                 |
| M1_IS2_all | Zn        | s2_full | 5      | 9     | 0.896      | 0.846                | 1.192                 | 0.963                | 1.018                 |
| M1_IS2_all | Zn        | s2_1px  | 5      | 9     | 0.952      | 0.980                | 0.758                 | 0.897                | 0.952                 |
| A7a_all    | Zn        | s2_full | 5      | 16    | 0.987      | 0.861                | 1.716                 | 1.179                | 1.170                 |
| A7a_all    | Zn        | s2_1px  | 5      | 16    | 0.981      | 0.968                | 1.097                 | 1.058                | 1.224                 |
| M1_IS2_all | Zn        | s2_full | 5      | 16    | 0.921      | 0.861                | 1.198                 | 0.998                | 0.990                 |
| M1_IS2_all | Zn        | s2_1px  | 5      | 16    | 0.915      | 0.968                | 0.747                 | 0.948                | 1.096                 |
| A7a_all    | Zn        | s2_full | 5      | 23    | 0.985      | 0.869                | 1.717                 | 1.200                | 1.209                 |
| A7a_all    | Zn        | s2_1px  | 5      | 23    | 0.976      | 0.958                | 1.103                 | 1.050                | 1.244                 |
| M1_IS2_all | Zn        | s2_full | 5      | 23    | 0.925      | 0.869                | 1.200                 | 1.006                | 1.014                 |
| M1_IS2_all | Zn        | s2_1px  | 5      | 23    | 0.902      | 0.958                | 0.751                 | 0.968                | 1.146                 |
| A7a_all    | Zn        | s2_full | 6      | 5     | 0.981      | 0.875                | 1.680                 | 1.116                | 1.031                 |
| A7a_all    | Zn        | s2_1px  | 6      | 5     | 0.978      | 0.971                | 1.095                 | 1.048                | 0.955                 |
| M1_IS2_all | Zn        | s2_full | 6      | 5     | 0.921      | 0.875                | 1.177                 | 0.986                | 0.912                 |
| M1_IS2_all | Zn        | s2_1px  | 6      | 5     | 0.952      | 0.971                | 0.776                 | 0.921                | 0.839                 |
| A7a_all    | Zn        | s2_full | 6      | 9     | 0.971      | 0.843                | 1.689                 | 1.052                | 1.097                 |
| A7a_all    | Zn        | s2_1px  | 6      | 9     | 0.980      | 0.971                | 1.094                 | 1.052                | 1.134                 |
| M1_IS2_all | Zn        | s2_full | 6      | 9     | 0.897      | 0.843                | 1.184                 | 0.965                | 1.005                 |
| M1_IS2_all | Zn        | s2_1px  | 6      | 9     | 0.936      | 0.971                | 0.759                 | 0.934                | 1.007                 |
| A7a_all    | Zn        | s2_full | 6      | 16    | 0.982      | 0.859                | 1.715                 | 1.156                | 1.142                 |
| A7a_all    | Zn        | s2_1px  | 6      | 16    | 0.969      | 0.956                | 1.101                 | 1.040                | 1.201                 |
| M1_IS2_all | Zn        | s2_full | 6      | 16    | 0.920      | 0.859                | 1.191                 | 0.990                | 0.979                 |
| M1_IS2_all | Zn        | s2_1px  | 6      | 16    | 0.890      | 0.956                | 0.745                 | 0.983                | 1.135                 |
| A7a_all    | Zn        | s2_full | 6      | 23    | 0.983      | 0.866                | 1.713                 | 1.172                | 1.185                 |
| A7a_all    | Zn        | s2_1px  | 6      | 23    | 0.958      | 0.946                | 1.105                 | 1.027                | 1.244                 |
| M1_IS2_all | Zn        | s2_full | 6      | 23    | 0.922      | 0.866                | 1.203                 | 0.996                | 1.007                 |
| M1_IS2_all | Zn        | s2_1px  | 6      | 23    | 0.855      | 0.946                | 0.751                 | 1.035                | 1.254                 |
| A7a_all    | Zn        | s2_full | 7      | 5     | 0.984      | 0.874                | 1.685                 | 1.195                | 1.101                 |
| A7a_all    | Zn        | s2_1px  | 7      | 5     | 0.981      | 0.971                | 1.090                 | 1.054                | 0.972                 |
| M1_IS2_all | Zn        | s2_full | 7      | 5     | 0.921      | 0.874                | 1.182                 | 1.005                | 0.926                 |
| M1_IS2_all | Zn        | s2_1px  | 7      | 5     | 0.949      | 0.971                | 0.773                 | 0.915                | 0.844                 |
| A7a_all    | Zn        | s2_full | 7      | 9     | 0.976      | 0.844                | 1.699                 | 1.126                | 1.160                 |
| A7a_all    | Zn        | s2_1px  | 7      | 9     | 0.985      | 0.980                | 1.086                 | 1.060                | 1.155                 |
| M1_IS2_all | Zn        | s2_full | 7      | 9     | 0.900      | 0.844                | 1.191                 | 0.985                | 1.015                 |
| M1_IS2_all | Zn        | s2_1px  | 7      | 9     | 0.934      | 0.980                | 0.752                 | 0.913                | 0.994                 |
| A7a_all    | Zn        | s2_full | 7      | 16    | 0.988      | 0.871                | 1.720                 | 1.256                | 1.234                 |
| A7a_all    | Zn        | s2_1px  | 7      | 16    | 0.978      | 0.965                | 1.098                 | 1.051                | 1.208                 |
| M1_IS2_all | Zn        | s2_full | 7      | 16    | 0.924      | 0.871                | 1.197                 | 1.019                | 1.001                 |
| M1_IS2_all | Zn        | s2_1px  | 7      | 16    | 0.920      | 0.965                | 0.749                 | 0.935                | 1.075                 |
| A7a_all    | Zn        | s2_full | 7      | 23    | 0.987      | 0.874                | 1.721                 | 1.228                | 1.236                 |
| A7a_all    | Zn        | s2_1px  | 7      | 23    | 0.966      | 0.957                | 1.103                 | 1.038                | 1.244                 |
| M1_IS2_all | Zn        | s2_full | 7      | 23    | 0.927      | 0.874                | 1.197                 | 1.014                | 1.021                 |
| M1_IS2_all | Zn        | s2_1px  | 7      | 23    | 0.902      | 0.957                | 0.758                 | 0.965                | 1.156                 |
| A7a_all    | Zn        | s2_full | 8      | 5     | 0.969      | 0.803                | 1.684                 | 1.206                | 1.234                 |
| A7a_all    | Zn        | s2_1px  | 8      | 5     | 0.980      | 0.974                | 1.092                 | 1.050                | 1.062                 |
| M1_IS2_all | Zn        | s2_full | 8      | 5     | 0.863      | 0.803                | 1.166                 | 0.993                | 1.016                 |
| M1_IS2_all | Zn        | s2_1px  | 8      | 5     | 0.941      | 0.974                | 0.765                 | 0.911                | 0.921                 |
| A7a_all    | Zn        | s2_full | 8      | 9     | 0.968      | 0.802                | 1.688                 | 1.184                | 1.228                 |
| A7a_all    | Zn        | s2_1px  | 8      | 9     | 0.984      | 0.971                | 1.088                 | 1.051                | 1.155                 |
| M1_IS2_all | Zn        | s2_full | 8      | 9     | 0.867      | 0.802                | 1.174                 | 0.991                | 1.028                 |
| M1_IS2_all | Zn        | s2_1px  | 8      | 9     | 0.883      | 0.971                | 0.749                 | 0.932                | 1.024                 |
| A7a_all    | Zn        | s2_full | 8      | 16    | 0.987      | 0.862                | 1.717                 | 1.259                | 1.247                 |
| A7a_all    | Zn        | s2_1px  | 8      | 16    | 0.979      | 0.967                | 1.098                 | 1.051                | 1.192                 |
| M1_IS2_all | Zn        | s2_full | 8      | 16    | 0.917      | 0.862                | 1.194                 | 1.016                | 1.006                 |
| M1_IS2_all | Zn        | s2_1px  | 8      | 16    | 0.919      | 0.967                | 0.748                 | 0.934                | 1.059                 |
| A7a_all    | Zn        | s2_full | 8      | 23    | 0.986      | 0.870                | 1.719                 | 1.209                | 1.221                 |
| A7a_all    | Zn        | s2_1px  | 8      | 23    | 0.974      | 0.959                | 1.105                 | 1.049                | 1.236                 |
| M1_IS2_all | Zn        | s2_full | 8      | 23    | 0.925      | 0.870                | 1.199                 | 1.009                | 1.019                 |
| M1_IS2_all | Zn        | s2_1px  | 8      | 23    | 0.905      | 0.959                | 0.756                 | 0.969                | 1.142                 |
| A7a_all    | Zn        | s2_full | 9      | 5     | 0.982      | 0.874                | 1.679                 | 1.138                | 1.020                 |
| A7a_all    | Zn        | s2_1px  | 9      | 5     | 0.976      | 0.964                | 1.094                 | 1.042                | 0.933                 |
| M1_IS2_all | Zn        | s2_full | 9      | 5     | 0.921      | 0.874                | 1.174                 | 0.993                | 0.890                 |
| M1_IS2_all | Zn        | s2_1px  | 9      | 5     | 0.955      | 0.964                | 0.781                 | 0.927                | 0.830                 |
| A7a_all    | Zn        | s2_full | 9      | 9     | 0.971      | 0.843                | 1.685                 | 1.078                | 1.112                 |
| A7a_all    | Zn        | s2_1px  | 9      | 9     | 0.975      | 0.969                | 1.093                 | 1.047                | 1.119                 |
| M1_IS2_all | Zn        | s2_full | 9      | 9     | 0.895      | 0.843                | 1.182                 | 0.974                | 1.004                 |
| M1_IS2_all | Zn        | s2_1px  | 9      | 9     | 0.933      | 0.969                | 0.761                 | 0.937                | 1.002                 |
| A7a_all    | Zn        | s2_full | 9      | 16    | 0.977      | 0.853                | 1.704                 | 1.114                | 1.119                 |
| A7a_all    | Zn        | s2_1px  | 9      | 16    | 0.966      | 0.956                | 1.097                 | 1.033                | 1.177                 |
| M1_IS2_all | Zn        | s2_full | 9      | 16    | 0.905      | 0.853                | 1.191                 | 0.982                | 0.987                 |
| M1_IS2_all | Zn        | s2_1px  | 9      | 16    | 0.901      | 0.956                | 0.746                 | 0.967                | 1.101                 |
| A7a_all    | Zn        | s2_full | 9      | 23    | 0.977      | 0.859                | 1.702                 | 1.113                | 1.130                 |
| A7a_all    | Zn        | s2_1px  | 9      | 23    | 0.958      | 0.947                | 1.104                 | 1.017                | 1.215                 |
| M1_IS2_all | Zn        | s2_full | 9      | 23    | 0.911      | 0.859                | 1.200                 | 0.980                | 0.995                 |
| M1_IS2_all | Zn        | s2_1px  | 9      | 23    | 0.842      | 0.947                | 0.744                 | 1.040                | 1.242                 |
| A7a_all    | Zn        | s2_full | 10     | 5     | 0.966      | 0.804                | 1.674                 | 1.137                | 1.158                 |
| A7a_all    | Zn        | s2_1px  | 10     | 5     | 0.978      | 0.971                | 1.089                 | 1.047                | 1.117                 |
| M1_IS2_all | Zn        | s2_full | 10     | 5     | 0.868      | 0.804                | 1.175                 | 0.980                | 0.999                 |
| M1_IS2_all | Zn        | s2_1px  | 10     | 5     | 0.905      | 0.971                | 0.754                 | 0.927                | 0.990                 |
| A7a_all    | Zn        | s2_full | 10     | 9     | 0.971      | 0.826                | 1.688                 | 1.127                | 1.132                 |
| A7a_all    | Zn        | s2_1px  | 10     | 9     | 0.981      | 0.967                | 1.094                 | 1.043                | 1.158                 |
| M1_IS2_all | Zn        | s2_full | 10     | 9     | 0.890      | 0.826                | 1.198                 | 0.981                | 0.985                 |
| M1_IS2_all | Zn        | s2_1px  | 10     | 9     | 0.905      | 0.967                | 0.749                 | 0.937                | 1.041                 |
| A7a_all    | Zn        | s2_full | 10     | 16    | 0.989      | 0.872                | 1.714                 | 1.219                | 1.204                 |
| A7a_all    | Zn        | s2_1px  | 10     | 16    | 0.968      | 0.958                | 1.092                 | 1.040                | 1.228                 |
| M1_IS2_all | Zn        | s2_full | 10     | 16    | 0.927      | 0.872                | 1.199                 | 1.011                | 0.998                 |
| M1_IS2_all | Zn        | s2_1px  | 10     | 16    | 0.908      | 0.958                | 0.745                 | 0.956                | 1.129                 |
| A7a_all    | Zn        | s2_full | 10     | 23    | 0.986      | 0.871                | 1.726                 | 1.210                | 1.216                 |
| A7a_all    | Zn        | s2_1px  | 10     | 23    | 0.963      | 0.951                | 1.091                 | 1.031                | 1.249                 |
| M1_IS2_all | Zn        | s2_full | 10     | 23    | 0.926      | 0.871                | 1.199                 | 1.009                | 1.013                 |
| M1_IS2_all | Zn        | s2_1px  | 10     | 23    | 0.873      | 0.951                | 0.748                 | 1.011                | 1.225                 |
| A7a_all    | Zn        | s2_full | 11     | 5     | 0.979      | 0.867                | 1.677                 | 1.138                | 1.078                 |
| A7a_all    | Zn        | s2_1px  | 11     | 5     | 0.980      | 0.974                | 1.094                 | 1.049                | 1.018                 |
| M1_IS2_all | Zn        | s2_full | 11     | 5     | 0.914      | 0.867                | 1.174                 | 0.993                | 0.941                 |
| M1_IS2_all | Zn        | s2_1px  | 11     | 5     | 0.951      | 0.974                | 0.772                 | 0.917                | 0.890                 |
| A7a_all    | Zn        | s2_full | 11     | 9     | 0.976      | 0.850                | 1.693                 | 1.105                | 1.124                 |
| A7a_all    | Zn        | s2_1px  | 11     | 9     | 0.980      | 0.970                | 1.090                 | 1.050                | 1.148                 |
| M1_IS2_all | Zn        | s2_full | 11     | 9     | 0.900      | 0.850                | 1.184                 | 0.981                | 0.998                 |
| M1_IS2_all | Zn        | s2_1px  | 11     | 9     | 0.930      | 0.970                | 0.750                 | 0.944                | 1.032                 |
| A7a_all    | Zn        | s2_full | 11     | 16    | 0.986      | 0.864                | 1.718                 | 1.191                | 1.176                 |
| A7a_all    | Zn        | s2_1px  | 11     | 16    | 0.969      | 0.959                | 1.101                 | 1.040                | 1.205                 |
| M1_IS2_all | Zn        | s2_full | 11     | 16    | 0.923      | 0.864                | 1.193                 | 1.001                | 0.989                 |
| M1_IS2_all | Zn        | s2_1px  | 11     | 16    | 0.903      | 0.959                | 0.746                 | 0.968                | 1.121                 |
| A7a_all    | Zn        | s2_full | 11     | 23    | 0.984      | 0.868                | 1.715                 | 1.189                | 1.203                 |
| A7a_all    | Zn        | s2_1px  | 11     | 23    | 0.964      | 0.952                | 1.107                 | 1.036                | 1.246                 |
| M1_IS2_all | Zn        | s2_full | 11     | 23    | 0.924      | 0.868                | 1.200                 | 1.002                | 1.014                 |
| M1_IS2_all | Zn        | s2_1px  | 11     | 23    | 0.879      | 0.952                | 0.758                 | 0.997                | 1.200                 |
| A7a_all    | Zn        | s2_full | 12     | 5     | 0.977      | 0.836                | 1.682                 | 1.152                | 1.152                 |
| A7a_all    | Zn        | s2_1px  | 12     | 5     | 0.979      | 0.969                | 1.090                 | 1.046                | 1.130                 |
| M1_IS2_all | Zn        | s2_full | 12     | 5     | 0.892      | 0.836                | 1.176                 | 0.990                | 0.991                 |
| M1_IS2_all | Zn        | s2_1px  | 12     | 5     | 0.927      | 0.969                | 0.754                 | 0.938                | 1.013                 |
| A7a_all    | Zn        | s2_full | 12     | 9     | 0.981      | 0.854                | 1.701                 | 1.163                | 1.152                 |
| A7a_all    | Zn        | s2_1px  | 12     | 9     | 0.969      | 0.963                | 1.107                 | 1.037                | 1.170                 |
| M1_IS2_all | Zn        | s2_full | 12     | 9     | 0.909      | 0.854                | 1.192                 | 0.995                | 0.985                 |
| M1_IS2_all | Zn        | s2_1px  | 12     | 9     | 0.914      | 0.963                | 0.752                 | 0.952                | 1.074                 |
| A7a_all    | Zn        | s2_full | 12     | 16    | 0.980      | 0.859                | 1.718                 | 1.147                | 1.153                 |
| A7a_all    | Zn        | s2_1px  | 12     | 16    | 0.957      | 0.947                | 1.105                 | 1.024                | 1.246                 |
| M1_IS2_all | Zn        | s2_full | 12     | 16    | 0.920      | 0.859                | 1.198                 | 0.990                | 0.996                 |
| M1_IS2_all | Zn        | s2_1px  | 12     | 16    | 0.856      | 0.947                | 0.745                 | 1.027                | 1.250                 |
| A7a_all    | Zn        | s2_full | 12     | 23    | 0.983      | 0.861                | 1.705                 | 1.155                | 1.170                 |
| A7a_all    | Zn        | s2_1px  | 12     | 23    | 0.950      | 0.934                | 1.110                 | 1.014                | 1.268                 |
| M1_IS2_all | Zn        | s2_full | 12     | 23    | 0.919      | 0.861                | 1.207                 | 0.991                | 1.005                 |
| M1_IS2_all | Zn        | s2_1px  | 12     | 23    | 0.820      | 0.934                | 0.759                 | 1.091                | 1.365                 |
| A7a_all    | Zn        | s2_full | 13     | 5     | 0.993      | 0.895                | 1.682                 | 1.323                | 1.143                 |
| A7a_all    | Zn        | s2_1px  | 13     | 5     | 0.971      | 0.961                | 1.096                 | 1.047                | 0.861                 |
| M1_IS2_all | Zn        | s2_full | 13     | 5     | 0.937      | 0.895                | 1.182                 | 1.042                | 0.900                 |
| M1_IS2_all | Zn        | s2_1px  | 13     | 5     | 0.942      | 0.961                | 0.781                 | 0.944                | 0.777                 |
| A7a_all    | Zn        | s2_full | 13     | 9     | 0.978      | 0.859                | 1.693                 | 1.190                | 1.183                 |
| A7a_all    | Zn        | s2_1px  | 13     | 9     | 0.988      | 0.983                | 1.089                 | 1.069                | 1.062                 |
| M1_IS2_all | Zn        | s2_full | 13     | 9     | 0.915      | 0.859                | 1.200                 | 1.007                | 1.000                 |
| M1_IS2_all | Zn        | s2_1px  | 13     | 9     | 0.934      | 0.983                | 0.765                 | 0.888                | 0.883                 |
| A7a_all    | Zn        | s2_full | 13     | 16    | 0.982      | 0.847                | 1.711                 | 1.201                | 1.238                 |
| A7a_all    | Zn        | s2_1px  | 13     | 16    | 0.988      | 0.983                | 1.094                 | 1.071                | 1.237                 |
| M1_IS2_all | Zn        | s2_full | 13     | 16    | 0.908      | 0.847                | 1.207                 | 1.003                | 1.034                 |
| M1_IS2_all | Zn        | s2_1px  | 13     | 16    | 0.906      | 0.983                | 0.751                 | 0.891                | 1.029                 |
| A7a_all    | Zn        | s2_full | 13     | 23    | 0.991      | 0.875                | 1.719                 | 1.292                | 1.280                 |
| A7a_all    | Zn        | s2_1px  | 13     | 23    | 0.989      | 0.973                | 1.093                 | 1.071                | 1.253                 |
| M1_IS2_all | Zn        | s2_full | 13     | 23    | 0.927      | 0.875                | 1.197                 | 1.028                | 1.019                 |
| M1_IS2_all | Zn        | s2_1px  | 13     | 23    | 0.919      | 0.973                | 0.747                 | 0.916                | 1.072                 |
| A7a_all    | Zn        | s2_full | 14     | 5     | 0.972      | 0.828                | 1.680                 | 1.137                | 1.139                 |
| A7a_all    | Zn        | s2_1px  | 14     | 5     | 0.979      | 0.974                | 1.086                 | 1.049                | 1.081                 |
| M1_IS2_all | Zn        | s2_full | 14     | 5     | 0.890      | 0.828                | 1.189                 | 0.989                | 0.991                 |
| M1_IS2_all | Zn        | s2_1px  | 14     | 5     | 0.946      | 0.974                | 0.756                 | 0.920                | 0.947                 |
| A7a_all    | Zn        | s2_full | 14     | 9     | 0.975      | 0.837                | 1.693                 | 1.137                | 1.156                 |
| A7a_all    | Zn        | s2_1px  | 14     | 9     | 0.980      | 0.966                | 1.095                 | 1.050                | 1.172                 |
| M1_IS2_all | Zn        | s2_full | 14     | 9     | 0.897      | 0.837                | 1.201                 | 0.985                | 1.001                 |
| M1_IS2_all | Zn        | s2_1px  | 14     | 9     | 0.923      | 0.966                | 0.747                 | 0.938                | 1.047                 |
| A7a_all    | Zn        | s2_full | 14     | 16    | 0.985      | 0.871                | 1.717                 | 1.208                | 1.216                 |
| A7a_all    | Zn        | s2_1px  | 14     | 16    | 0.967      | 0.957                | 1.095                 | 1.033                | 1.224                 |
| M1_IS2_all | Zn        | s2_full | 14     | 16    | 0.925      | 0.871                | 1.201                 | 1.010                | 1.017                 |
| M1_IS2_all | Zn        | s2_1px  | 14     | 16    | 0.914      | 0.957                | 0.754                 | 0.954                | 1.130                 |
| A7a_all    | Zn        | s2_full | 15     | 5     | 0.974      | 0.866                | 1.678                 | 1.067                | 1.027                 |
| A7a_all    | Zn        | s2_1px  | 15     | 5     | 0.980      | 0.972                | 1.092                 | 1.049                | 0.959                 |
| M1_IS2_all | Zn        | s2_full | 15     | 5     | 0.914      | 0.866                | 1.177                 | 0.974                | 0.937                 |
| M1_IS2_all | Zn        | s2_1px  | 15     | 5     | 0.953      | 0.972                | 0.777                 | 0.918                | 0.840                 |
| A7a_all    | Zn        | s2_full | 15     | 9     | 0.969      | 0.836                | 1.688                 | 1.024                | 1.090                 |
| A7a_all    | Zn        | s2_1px  | 15     | 9     | 0.979      | 0.972                | 1.094                 | 1.053                | 1.141                 |
| M1_IS2_all | Zn        | s2_full | 15     | 9     | 0.892      | 0.836                | 1.185                 | 0.956                | 1.018                 |
| M1_IS2_all | Zn        | s2_1px  | 15     | 9     | 0.932      | 0.972                | 0.758                 | 0.935                | 1.014                 |
| A7a_all    | Zn        | s2_full | 15     | 16    | 0.982      | 0.855                | 1.713                 | 1.135                | 1.130                 |
| A7a_all    | Zn        | s2_1px  | 15     | 16    | 0.968      | 0.955                | 1.103                 | 1.038                | 1.207                 |
| M1_IS2_all | Zn        | s2_full | 15     | 16    | 0.918      | 0.855                | 1.193                 | 0.983                | 0.979                 |
| M1_IS2_all | Zn        | s2_1px  | 15     | 16    | 0.885      | 0.955                | 0.747                 | 0.990                | 1.151                 |
| A7a_all    | Zn        | s2_full | 15     | 23    | 0.982      | 0.862                | 1.713                 | 1.155                | 1.171                 |
| A7a_all    | Zn        | s2_1px  | 15     | 23    | 0.958      | 0.947                | 1.105                 | 1.024                | 1.240                 |
| M1_IS2_all | Zn        | s2_full | 15     | 23    | 0.921      | 0.862                | 1.203                 | 0.991                | 1.005                 |
| M1_IS2_all | Zn        | s2_1px  | 15     | 23    | 0.851      | 0.947                | 0.749                 | 1.036                | 1.254                 |
| A7a_all    | Zn        | s2_full | 16     | 5     | 0.929      | 0.752                | 1.668                 | 1.052                | 1.211                 |
| A7a_all    | Zn        | s2_1px  | 16     | 5     | 0.980      | 0.963                | 1.092                 | 1.050                | 1.107                 |
| M1_IS2_all | Zn        | s2_full | 16     | 5     | 0.809      | 0.752                | 1.168                 | 0.957                | 1.101                 |
| M1_IS2_all | Zn        | s2_1px  | 16     | 5     | 0.833      | 0.963                | 0.760                 | 0.978                | 1.031                 |
| A7a_all    | Zn        | s2_full | 16     | 9     | 0.960      | 0.796                | 1.683                 | 1.126                | 1.173                 |
| A7a_all    | Zn        | s2_1px  | 16     | 9     | 0.977      | 0.961                | 1.092                 | 1.048                | 1.161                 |
| M1_IS2_all | Zn        | s2_full | 16     | 9     | 0.864      | 0.796                | 1.188                 | 0.980                | 1.021                 |
| M1_IS2_all | Zn        | s2_1px  | 16     | 9     | 0.832      | 0.961                | 0.748                 | 0.984                | 1.090                 |
| A7a_all    | Zn        | s2_full | 16     | 16    | 0.992      | 0.877                | 1.726                 | 1.310                | 1.305                 |
| A7a_all    | Zn        | s2_1px  | 16     | 16    | 0.976      | 0.964                | 1.091                 | 1.046                | 1.249                 |
| M1_IS2_all | Zn        | s2_full | 16     | 16    | 0.930      | 0.877                | 1.189                 | 1.033                | 1.029                 |
| M1_IS2_all | Zn        | s2_1px  | 16     | 16    | 0.920      | 0.964                | 0.745                 | 0.940                | 1.122                 |
| A7a_all    | Zn        | s2_full | 16     | 23    | 0.992      | 0.881                | 1.725                 | 1.302                | 1.309                 |
| A7a_all    | Zn        | s2_1px  | 16     | 23    | 0.971      | 0.959                | 1.094                 | 1.045                | 1.258                 |
| M1_IS2_all | Zn        | s2_full | 16     | 23    | 0.932      | 0.881                | 1.194                 | 1.033                | 1.039                 |
| M1_IS2_all | Zn        | s2_1px  | 16     | 23    | 0.896      | 0.959                | 0.748                 | 0.970                | 1.167                 |
| A7a_all    | Zn        | s2_full | 17     | 5     | 0.981      | 0.854                | 1.680                 | 1.159                | 1.093                 |
| A7a_all    | Zn        | s2_1px  | 17     | 5     | 0.977      | 0.969                | 1.093                 | 1.046                | 0.991                 |
| M1_IS2_all | Zn        | s2_full | 17     | 5     | 0.910      | 0.854                | 1.173                 | 0.997                | 0.940                 |
| M1_IS2_all | Zn        | s2_1px  | 17     | 5     | 0.952      | 0.969                | 0.775                 | 0.924                | 0.875                 |
| A7a_all    | Zn        | s2_full | 17     | 9     | 0.975      | 0.837                | 1.688                 | 1.121                | 1.125                 |
| A7a_all    | Zn        | s2_1px  | 17     | 9     | 0.976      | 0.968                | 1.088                 | 1.046                | 1.134                 |
| M1_IS2_all | Zn        | s2_full | 17     | 9     | 0.893      | 0.837                | 1.183                 | 0.982                | 0.985                 |
| M1_IS2_all | Zn        | s2_1px  | 17     | 9     | 0.922      | 0.968                | 0.753                 | 0.945                | 1.024                 |
| A7a_all    | Zn        | s2_full | 17     | 16    | 0.984      | 0.861                | 1.702                 | 1.184                | 1.162                 |
| A7a_all    | Zn        | s2_1px  | 17     | 16    | 0.968      | 0.959                | 1.097                 | 1.036                | 1.192                 |
| M1_IS2_all | Zn        | s2_full | 17     | 16    | 0.917      | 0.861                | 1.195                 | 1.000                | 0.981                 |
| M1_IS2_all | Zn        | s2_1px  | 17     | 16    | 0.915      | 0.959                | 0.742                 | 0.951                | 1.094                 |
| A7a_all    | Zn        | s2_full | 17     | 23    | 0.984      | 0.872                | 1.718                 | 1.205                | 1.203                 |
| A7a_all    | Zn        | s2_1px  | 17     | 23    | 0.960      | 0.953                | 1.099                 | 1.025                | 1.227                 |
| M1_IS2_all | Zn        | s2_full | 17     | 23    | 0.926      | 0.872                | 1.199                 | 1.008                | 1.006                 |
| M1_IS2_all | Zn        | s2_1px  | 17     | 23    | 0.874      | 0.953                | 0.741                 | 0.987                | 1.183                 |
| A7a_all    | Zn        | s2_full | 18     | 5     | 0.981      | 0.854                | 1.679                 | 1.153                | 1.079                 |
| A7a_all    | Zn        | s2_1px  | 18     | 5     | 0.977      | 0.969                | 1.094                 | 1.045                | 1.000                 |
| M1_IS2_all | Zn        | s2_full | 18     | 5     | 0.909      | 0.854                | 1.174                 | 0.996                | 0.932                 |
| M1_IS2_all | Zn        | s2_1px  | 18     | 5     | 0.949      | 0.969                | 0.774                 | 0.926                | 0.886                 |
| A7a_all    | Zn        | s2_full | 18     | 9     | 0.976      | 0.840                | 1.689                 | 1.118                | 1.120                 |
| A7a_all    | Zn        | s2_1px  | 18     | 9     | 0.978      | 0.968                | 1.092                 | 1.047                | 1.133                 |
| M1_IS2_all | Zn        | s2_full | 18     | 9     | 0.896      | 0.840                | 1.181                 | 0.983                | 0.984                 |
| M1_IS2_all | Zn        | s2_1px  | 18     | 9     | 0.926      | 0.968                | 0.755                 | 0.946                | 1.024                 |
| A7a_all    | Zn        | s2_full | 18     | 16    | 0.986      | 0.860                | 1.713                 | 1.186                | 1.165                 |
| A7a_all    | Zn        | s2_1px  | 18     | 16    | 0.970      | 0.958                | 1.097                 | 1.041                | 1.185                 |
| M1_IS2_all | Zn        | s2_full | 18     | 16    | 0.921      | 0.860                | 1.194                 | 1.000                | 0.982                 |
| M1_IS2_all | Zn        | s2_1px  | 18     | 16    | 0.903      | 0.958                | 0.744                 | 0.965                | 1.098                 |
| A7a_all    | Zn        | s2_full | 18     | 23    | 0.983      | 0.865                | 1.714                 | 1.176                | 1.184                 |
| A7a_all    | Zn        | s2_1px  | 18     | 23    | 0.967      | 0.955                | 1.105                 | 1.041                | 1.224                 |
| M1_IS2_all | Zn        | s2_full | 18     | 23    | 0.924      | 0.865                | 1.199                 | 0.998                | 1.005                 |
| M1_IS2_all | Zn        | s2_1px  | 18     | 23    | 0.882      | 0.955                | 0.754                 | 0.993                | 1.168                 |
| A7a_all    | Zn        | s2_full | 19     | 5     | 0.974      | 0.848                | 1.682                 | 1.105                | 1.110                 |
| A7a_all    | Zn        | s2_1px  | 19     | 5     | 0.984      | 0.978                | 1.093                 | 1.061                | 1.036                 |
| M1_IS2_all | Zn        | s2_full | 19     | 5     | 0.904      | 0.848                | 1.189                 | 0.978                | 0.983                 |
| M1_IS2_all | Zn        | s2_1px  | 19     | 5     | 0.949      | 0.978                | 0.772                 | 0.899                | 0.878                 |
| A7a_all    | Zn        | s2_full | 19     | 9     | 0.980      | 0.848                | 1.703                 | 1.155                | 1.175                 |
| A7a_all    | Zn        | s2_1px  | 19     | 9     | 0.988      | 0.979                | 1.095                 | 1.068                | 1.177                 |
| M1_IS2_all | Zn        | s2_full | 19     | 9     | 0.906      | 0.848                | 1.195                 | 0.990                | 1.007                 |
| M1_IS2_all | Zn        | s2_1px  | 19     | 9     | 0.943      | 0.979                | 0.749                 | 0.907                | 1.000                 |
| A7a_all    | Zn        | s2_full | 20     | 5     | 0.991      | 0.887                | 1.680                 | 1.267                | 1.106                 |
| A7a_all    | Zn        | s2_1px  | 20     | 5     | 0.975      | 0.966                | 1.097                 | 1.044                | 0.896                 |
| M1_IS2_all | Zn        | s2_full | 20     | 5     | 0.932      | 0.887                | 1.180                 | 1.025                | 0.895                 |
| M1_IS2_all | Zn        | s2_1px  | 20     | 5     | 0.947      | 0.966                | 0.783                 | 0.932                | 0.801                 |
| A7a_all    | Zn        | s2_full | 20     | 9     | 0.977      | 0.851                | 1.695                 | 1.141                | 1.154                 |
| A7a_all    | Zn        | s2_1px  | 20     | 9     | 0.985      | 0.980                | 1.087                 | 1.061                | 1.105                 |
| M1_IS2_all | Zn        | s2_full | 20     | 9     | 0.907      | 0.851                | 1.195                 | 0.992                | 1.003                 |
| M1_IS2_all | Zn        | s2_1px  | 20     | 9     | 0.948      | 0.980                | 0.754                 | 0.892                | 0.929                 |
| A7a_all    | Zn        | s2_full | 20     | 16    | 0.985      | 0.857                | 1.717                 | 1.217                | 1.228                 |
| A7a_all    | Zn        | s2_1px  | 20     | 16    | 0.984      | 0.975                | 1.091                 | 1.060                | 1.210                 |
| M1_IS2_all | Zn        | s2_full | 20     | 16    | 0.913      | 0.857                | 1.200                 | 1.006                | 1.015                 |
| M1_IS2_all | Zn        | s2_1px  | 20     | 16    | 0.913      | 0.975                | 0.743                 | 0.930                | 1.062                 |
| A7a_all    | Zn        | s2_full | 20     | 23    | 0.991      | 0.878                | 1.724                 | 1.273                | 1.264                 |
| A7a_all    | Zn        | s2_1px  | 20     | 23    | 0.979      | 0.965                | 1.095                 | 1.053                | 1.236                 |
| M1_IS2_all | Zn        | s2_full | 20     | 23    | 0.928      | 0.878                | 1.193                 | 1.024                | 1.017                 |
| M1_IS2_all | Zn        | s2_1px  | 20     | 23    | 0.923      | 0.965                | 0.751                 | 0.935                | 1.097                 |
| A7a_all    | Zn        | s2_full | 21     | 5     | 0.980      | 0.836                | 1.671                 | 1.169                | 1.093                 |
| A7a_all    | Zn        | s2_1px  | 21     | 5     | 0.976      | 0.968                | 1.095                 | 1.042                | 0.972                 |
| M1_IS2_all | Zn        | s2_full | 21     | 5     | 0.895      | 0.836                | 1.170                 | 0.992                | 0.928                 |
| M1_IS2_all | Zn        | s2_1px  | 21     | 5     | 0.948      | 0.968                | 0.780                 | 0.932                | 0.869                 |
| A7a_all    | Zn        | s2_full | 21     | 9     | 0.965      | 0.808                | 1.679                 | 1.101                | 1.119                 |
| A7a_all    | Zn        | s2_1px  | 21     | 9     | 0.973      | 0.966                | 1.095                 | 1.039                | 1.099                 |
| M1_IS2_all | Zn        | s2_full | 21     | 9     | 0.871      | 0.808                | 1.175                 | 0.976                | 0.992                 |
| M1_IS2_all | Zn        | s2_1px  | 21     | 9     | 0.892      | 0.966                | 0.763                 | 0.949                | 1.004                 |
| A7a_all    | Zn        | s2_full | 21     | 16    | 0.970      | 0.835                | 1.685                 | 1.116                | 1.113                 |
| A7a_all    | Zn        | s2_1px  | 21     | 16    | 0.971      | 0.962                | 1.101                 | 1.042                | 1.151                 |
| M1_IS2_all | Zn        | s2_full | 21     | 16    | 0.892      | 0.835                | 1.185                 | 0.980                | 0.978                 |
| M1_IS2_all | Zn        | s2_1px  | 21     | 16    | 0.881      | 0.962                | 0.758                 | 0.976                | 1.078                 |
| A7a_all    | Zn        | s2_full | 21     | 23    | 0.979      | 0.851                | 1.688                 | 1.148                | 1.135                 |
| A7a_all    | Zn        | s2_1px  | 21     | 23    | 0.965      | 0.954                | 1.100                 | 1.034                | 1.178                 |
| M1_IS2_all | Zn        | s2_full | 21     | 23    | 0.911      | 0.851                | 1.193                 | 0.991                | 0.980                 |
| M1_IS2_all | Zn        | s2_1px  | 21     | 23    | 0.881      | 0.954                | 0.747                 | 1.004                | 1.144                 |
| A7a_all    | Zn        | s2_full | 22     | 5     | 0.974      | 0.857                | 1.681                 | 1.110                | 1.086                 |
| A7a_all    | Zn        | s2_1px  | 22     | 5     | 0.979      | 0.974                | 1.099                 | 1.050                | 1.011                 |
| M1_IS2_all | Zn        | s2_full | 22     | 5     | 0.909      | 0.857                | 1.174                 | 0.985                | 0.964                 |
| M1_IS2_all | Zn        | s2_1px  | 22     | 5     | 0.952      | 0.974                | 0.776                 | 0.916                | 0.882                 |
| A7a_all    | Zn        | s2_full | 22     | 9     | 0.972      | 0.845                | 1.696                 | 1.072                | 1.114                 |
| A7a_all    | Zn        | s2_1px  | 22     | 9     | 0.978      | 0.965                | 1.097                 | 1.056                | 1.163                 |
| M1_IS2_all | Zn        | s2_full | 22     | 9     | 0.897      | 0.845                | 1.183                 | 0.971                | 1.008                 |
| M1_IS2_all | Zn        | s2_1px  | 22     | 9     | 0.920      | 0.965                | 0.754                 | 0.951                | 1.048                 |
| A7a_all    | Zn        | s2_full | 22     | 16    | 0.976      | 0.853                | 1.704                 | 1.096                | 1.110                 |
| A7a_all    | Zn        | s2_1px  | 22     | 16    | 0.965      | 0.952                | 1.103                 | 1.033                | 1.217                 |
| M1_IS2_all | Zn        | s2_full | 22     | 16    | 0.913      | 0.853                | 1.199                 | 0.970                | 0.983                 |
| M1_IS2_all | Zn        | s2_1px  | 22     | 16    | 0.868      | 0.952                | 0.745                 | 1.020                | 1.201                 |
| A7a_all    | Zn        | s2_full | 22     | 23    | 0.980      | 0.860                | 1.692                 | 1.122                | 1.135                 |
| A7a_all    | Zn        | s2_1px  | 22     | 23    | 0.956      | 0.939                | 1.104                 | 1.022                | 1.228                 |
| M1_IS2_all | Zn        | s2_full | 22     | 23    | 0.919      | 0.860                | 1.203                 | 0.980                | 0.992                 |
| M1_IS2_all | Zn        | s2_1px  | 22     | 23    | 0.836      | 0.939                | 0.750                 | 1.073                | 1.289                 |
| A7a_all    | Zn        | s2_full | 23     | 5     | 0.989      | 0.891                | 1.672                 | 1.211                | 1.014                 |
| A7a_all    | Zn        | s2_1px  | 23     | 5     | 0.968      | 0.955                | 1.091                 | 1.033                | 0.850                 |
| M1_IS2_all | Zn        | s2_full | 23     | 5     | 0.936      | 0.891                | 1.177                 | 1.013                | 0.847                 |
| M1_IS2_all | Zn        | s2_1px  | 23     | 5     | 0.944      | 0.955                | 0.784                 | 0.944                | 0.777                 |
| A7a_all    | Zn        | s2_full | 23     | 9     | 0.973      | 0.856                | 1.680                 | 1.094                | 1.093                 |
| A7a_all    | Zn        | s2_1px  | 23     | 9     | 0.982      | 0.976                | 1.089                 | 1.060                | 1.034                 |
| M1_IS2_all | Zn        | s2_full | 23     | 9     | 0.906      | 0.856                | 1.197                 | 0.980                | 0.980                 |
| M1_IS2_all | Zn        | s2_1px  | 23     | 9     | 0.949      | 0.976                | 0.767                 | 0.908                | 0.886                 |
| A7a_all    | Zn        | s2_full | 23     | 16    | 0.976      | 0.847                | 1.697                 | 1.122                | 1.157                 |
| A7a_all    | Zn        | s2_1px  | 23     | 16    | 0.983      | 0.971                | 1.098                 | 1.057                | 1.173                 |
| M1_IS2_all | Zn        | s2_full | 23     | 16    | 0.905      | 0.847                | 1.195                 | 0.984                | 1.015                 |
| M1_IS2_all | Zn        | s2_1px  | 23     | 16    | 0.917      | 0.971                | 0.752                 | 0.935                | 1.038                 |
| A7a_all    | Zn        | s2_full | 23     | 23    | 0.987      | 0.866                | 1.716                 | 1.208                | 1.202                 |
| A7a_all    | Zn        | s2_1px  | 23     | 23    | 0.975      | 0.963                | 1.104                 | 1.051                | 1.200                 |
| M1_IS2_all | Zn        | s2_full | 23     | 23    | 0.926      | 0.866                | 1.202                 | 1.009                | 1.004                 |
| M1_IS2_all | Zn        | s2_1px  | 23     | 23    | 0.919      | 0.963                | 0.757                 | 0.942                | 1.075                 |
| A7a_all    | Zn        | s2_full | 24     | 5     | 0.943      | 0.782                | 1.671                 | 1.184                | 1.278                 |
| A7a_all    | Zn        | s2_1px  | 24     | 5     | 0.975      | 0.968                | 1.087                 | 1.049                | 0.955                 |
| M1_IS2_all | Zn        | s2_full | 24     | 5     | 0.847      | 0.782                | 1.164                 | 0.993                | 1.072                 |
| M1_IS2_all | Zn        | s2_1px  | 24     | 5     | 0.930      | 0.968                | 0.772                 | 0.932                | 0.849                 |
| A7a_all    | Zn        | s2_full | 24     | 9     | 0.934      | 0.771                | 1.673                 | 1.089                | 1.209                 |
| A7a_all    | Zn        | s2_1px  | 24     | 9     | 0.982      | 0.971                | 1.091                 | 1.058                | 1.087                 |
| M1_IS2_all | Zn        | s2_full | 24     | 9     | 0.832      | 0.771                | 1.186                 | 0.970                | 1.077                 |
| M1_IS2_all | Zn        | s2_1px  | 24     | 9     | 0.861      | 0.971                | 0.754                 | 0.948                | 0.975                 |
| A7a_all    | Zn        | s2_full | 24     | 16    | 0.938      | 0.764                | 1.673                 | 1.052                | 1.166                 |
| A7a_all    | Zn        | s2_1px  | 24     | 16    | 0.986      | 0.972                | 1.095                 | 1.062                | 1.154                 |
| M1_IS2_all | Zn        | s2_full | 24     | 16    | 0.831      | 0.764                | 1.196                 | 0.958                | 1.062                 |
| M1_IS2_all | Zn        | s2_1px  | 24     | 16    | 0.834      | 0.972                | 0.751                 | 0.962                | 1.045                 |
| A7a_all    | Zn        | s2_full | 24     | 23    | 0.960      | 0.788                | 1.676                 | 1.129                | 1.209                 |
| A7a_all    | Zn        | s2_1px  | 24     | 23    | 0.990      | 0.981                | 1.090                 | 1.070                | 1.195                 |
| M1_IS2_all | Zn        | s2_full | 24     | 23    | 0.861      | 0.788                | 1.202                 | 0.979                | 1.048                 |
| M1_IS2_all | Zn        | s2_1px  | 24     | 23    | 0.856      | 0.981                | 0.749                 | 0.920                | 1.027                 |
| A7a_all    | Zn        | s2_full | 25     | 5     | 0.968      | 0.855                | 1.677                 | 1.028                | 1.029                 |
| A7a_all    | Zn        | s2_1px  | 25     | 5     | 0.978      | 0.974                | 1.097                 | 1.048                | 0.975                 |
| M1_IS2_all | Zn        | s2_full | 25     | 5     | 0.902      | 0.855                | 1.176                 | 0.967                | 0.969                 |
| M1_IS2_all | Zn        | s2_1px  | 25     | 5     | 0.954      | 0.974                | 0.783                 | 0.918                | 0.854                 |
| A7a_all    | Zn        | s2_full | 25     | 9     | 0.967      | 0.829                | 1.691                 | 1.026                | 1.107                 |
| A7a_all    | Zn        | s2_1px  | 25     | 9     | 0.974      | 0.966                | 1.097                 | 1.050                | 1.141                 |
| M1_IS2_all | Zn        | s2_full | 25     | 9     | 0.880      | 0.829                | 1.177                 | 0.961                | 1.036                 |
| M1_IS2_all | Zn        | s2_1px  | 25     | 9     | 0.922      | 0.966                | 0.763                 | 0.953                | 1.035                 |
| A7a_all    | Zn        | s2_full | 25     | 16    | 0.976      | 0.847                | 1.705                 | 1.126                | 1.145                 |
| A7a_all    | Zn        | s2_1px  | 25     | 16    | 0.962      | 0.953                | 1.096                 | 1.029                | 1.181                 |
| M1_IS2_all | Zn        | s2_full | 25     | 16    | 0.903      | 0.847                | 1.178                 | 0.984                | 1.000                 |
| M1_IS2_all | Zn        | s2_1px  | 25     | 16    | 0.875      | 0.953                | 0.749                 | 1.002                | 1.151                 |
| A7a_all    | Zn        | s2_full | 25     | 23    | 0.980      | 0.852                | 1.717                 | 1.135                | 1.160                 |
| A7a_all    | Zn        | s2_1px  | 25     | 23    | 0.956      | 0.944                | 1.100                 | 1.017                | 1.197                 |
| M1_IS2_all | Zn        | s2_full | 25     | 23    | 0.907      | 0.852                | 1.184                 | 0.982                | 1.004                 |
| M1_IS2_all | Zn        | s2_1px  | 25     | 23    | 0.832      | 0.944                | 0.748                 | 1.074                | 1.264                 |
| A7a_all    | Zn        | s2_full | 26     | 5     | 0.984      | 0.843                | 1.682                 | 1.213                | 1.137                 |
| A7a_all    | Zn        | s2_1px  | 26     | 5     | 0.977      | 0.971                | 1.097                 | 1.053                | 0.991                 |
| M1_IS2_all | Zn        | s2_full | 26     | 5     | 0.901      | 0.843                | 1.180                 | 1.002                | 0.939                 |
| M1_IS2_all | Zn        | s2_1px  | 26     | 5     | 0.947      | 0.971                | 0.771                 | 0.918                | 0.864                 |
| A7a_all    | Zn        | s2_full | 26     | 9     | 0.966      | 0.812                | 1.682                 | 1.135                | 1.161                 |
| A7a_all    | Zn        | s2_1px  | 26     | 9     | 0.986      | 0.978                | 1.088                 | 1.057                | 1.150                 |
| M1_IS2_all | Zn        | s2_full | 26     | 9     | 0.878      | 0.812                | 1.196                 | 0.982                | 1.005                 |
| M1_IS2_all | Zn        | s2_1px  | 26     | 9     | 0.914      | 0.978                | 0.750                 | 0.914                | 0.994                 |
| A7a_all    | Zn        | s2_full | 26     | 16    | 0.979      | 0.830                | 1.694                 | 1.208                | 1.220                 |
| A7a_all    | Zn        | s2_1px  | 26     | 16    | 0.986      | 0.972                | 1.101                 | 1.061                | 1.202                 |
| M1_IS2_all | Zn        | s2_full | 26     | 16    | 0.900      | 0.830                | 1.208                 | 1.001                | 1.011                 |
| M1_IS2_all | Zn        | s2_1px  | 26     | 16    | 0.899      | 0.972                | 0.754                 | 0.921                | 1.043                 |
| A7a_all    | Zn        | s2_full | 26     | 23    | 0.987      | 0.865                | 1.711                 | 1.280                | 1.291                 |
| A7a_all    | Zn        | s2_1px  | 26     | 23    | 0.983      | 0.970                | 1.107                 | 1.051                | 1.223                 |
| M1_IS2_all | Zn        | s2_full | 26     | 23    | 0.923      | 0.865                | 1.202                 | 1.026                | 1.034                 |
| M1_IS2_all | Zn        | s2_1px  | 26     | 23    | 0.922      | 0.970                | 0.759                 | 0.917                | 1.067                 |
| A7a_all    | Zn        | s2_full | 27     | 5     | 0.987      | 0.853                | 1.672                 | 1.224                | 1.092                 |
| A7a_all    | Zn        | s2_1px  | 27     | 5     | 0.969      | 0.960                | 1.090                 | 1.037                | 0.890                 |
| M1_IS2_all | Zn        | s2_full | 27     | 5     | 0.909      | 0.853                | 1.171                 | 1.007                | 0.899                 |
| M1_IS2_all | Zn        | s2_1px  | 27     | 5     | 0.945      | 0.960                | 0.783                 | 0.940                | 0.806                 |
| A7a_all    | Zn        | s2_full | 27     | 9     | 0.967      | 0.814                | 1.677                 | 1.123                | 1.152                 |
| A7a_all    | Zn        | s2_1px  | 27     | 9     | 0.978      | 0.970                | 1.091                 | 1.043                | 1.080                 |
| M1_IS2_all | Zn        | s2_full | 27     | 9     | 0.874      | 0.814                | 1.176                 | 0.983                | 1.008                 |
| M1_IS2_all | Zn        | s2_1px  | 27     | 9     | 0.916      | 0.970                | 0.762                 | 0.933                | 0.966                 |
| A7a_all    | Zn        | s2_full | 27     | 16    | 0.970      | 0.828                | 1.685                 | 1.124                | 1.125                 |
| A7a_all    | Zn        | s2_1px  | 27     | 16    | 0.976      | 0.963                | 1.096                 | 1.040                | 1.149                 |
| M1_IS2_all | Zn        | s2_full | 27     | 16    | 0.888      | 0.828                | 1.194                 | 0.981                | 0.982                 |
| M1_IS2_all | Zn        | s2_1px  | 27     | 16    | 0.916      | 0.963                | 0.748                 | 0.941                | 1.039                 |
| A7a_all    | Zn        | s2_full | 27     | 23    | 0.979      | 0.857                | 1.696                 | 1.150                | 1.142                 |
| A7a_all    | Zn        | s2_1px  | 27     | 23    | 0.966      | 0.957                | 1.104                 | 1.025                | 1.207                 |
| M1_IS2_all | Zn        | s2_full | 27     | 23    | 0.915      | 0.857                | 1.198                 | 0.992                | 0.985                 |
| M1_IS2_all | Zn        | s2_1px  | 27     | 23    | 0.910      | 0.957                | 0.742                 | 0.960                | 1.130                 |
| A7a_all    | Zn        | s2_full | 28     | 5     | 0.993      | 0.890                | 1.681                 | 1.362                | 1.068                 |
| A7a_all    | Zn        | s2_1px  | 28     | 5     | 0.953      | 0.947                | 1.102                 | 1.022                | 0.806                 |
| M1_IS2_all | Zn        | s2_full | 28     | 5     | 0.935      | 0.890                | 1.172                 | 1.051                | 0.824                 |
| M1_IS2_all | Zn        | s2_1px  | 28     | 5     | 0.932      | 0.947                | 0.799                 | 0.958                | 0.756                 |
| A7a_all    | Zn        | s2_full | 28     | 9     | 0.988      | 0.852                | 1.678                 | 1.280                | 1.166                 |
| A7a_all    | Zn        | s2_1px  | 28     | 9     | 0.974      | 0.969                | 1.095                 | 1.046                | 0.927                 |
| M1_IS2_all | Zn        | s2_full | 28     | 9     | 0.908      | 0.852                | 1.173                 | 1.017                | 0.926                 |
| M1_IS2_all | Zn        | s2_1px  | 28     | 9     | 0.942      | 0.969                | 0.779                 | 0.927                | 0.822                 |
| A7a_all    | Zn        | s2_full | 28     | 16    | 0.974      | 0.822                | 1.683                 | 1.170                | 1.189                 |
| A7a_all    | Zn        | s2_1px  | 28     | 16    | 0.984      | 0.980                | 1.084                 | 1.059                | 1.114                 |
| M1_IS2_all | Zn        | s2_full | 28     | 16    | 0.886      | 0.822                | 1.187                 | 0.996                | 1.013                 |
| M1_IS2_all | Zn        | s2_1px  | 28     | 16    | 0.917      | 0.980                | 0.751                 | 0.902                | 0.949                 |
| A7a_all    | Zn        | s2_full | 28     | 23    | 0.972      | 0.816                | 1.690                 | 1.158                | 1.195                 |
| A7a_all    | Zn        | s2_1px  | 28     | 23    | 0.988      | 0.979                | 1.087                 | 1.064                | 1.185                 |
| M1_IS2_all | Zn        | s2_full | 28     | 23    | 0.884      | 0.816                | 1.199                 | 0.986                | 1.018                 |
| M1_IS2_all | Zn        | s2_1px  | 28     | 23    | 0.881      | 0.979                | 0.747                 | 0.924                | 1.030                 |

### R7 (A10.7). Band rule per outer fold (`r7_band_rule_per_fold`, 16 rows)

| repeat   | fold   | n_plots   | n_removed   | added   | missing   | band1_flagged   | band1_kept   | closest_bands_to_threshold   |
|:---------|:-------|:----------|:------------|:--------|:----------|:----------------|:-------------|:-----------------------------|
| all      | all    | 1876      | 30          | -       | -         | True            | True         | nan                          |
| 0        | 0      | 1501      | 30          | -       | -         | True            | True         | 222:0.0510,0:0.0516,2:0.0519 |
| 0        | 1      | 1501      | 30          | -       | -         | True            | True         | 222:0.0510,0:0.0514,2:0.0515 |
| 0        | 2      | 1501      | 30          | -       | -         | True            | True         | 222:0.0509,0:0.0516,2:0.0519 |
| 0        | 3      | 1501      | 30          | -       | -         | True            | True         | 222:0.0508,0:0.0512,2:0.0512 |
| 0        | 4      | 1500      | 30          | -       | -         | True            | True         | 222:0.0511,0:0.0517,2:0.0520 |
| 1        | 0      | 1500      | 30          | -       | -         | True            | True         | 222:0.0510,0:0.0518,2:0.0521 |
| 1        | 1      | 1501      | 30          | -       | -         | True            | True         | 222:0.0507,0:0.0514,2:0.0516 |
| 1        | 2      | 1501      | 30          | -       | -         | True            | True         | 222:0.0510,0:0.0512,2:0.0515 |
| 1        | 3      | 1501      | 30          | -       | -         | True            | True         | 222:0.0510,2:0.0515,0:0.0516 |
| 1        | 4      | 1501      | 30          | -       | -         | True            | True         | 222:0.0511,0:0.0515,2:0.0516 |
| 2        | 0      | 1501      | 30          | -       | -         | True            | True         | 222:0.0509,0:0.0512,2:0.0515 |
| 2        | 1      | 1501      | 30          | -       | -         | True            | True         | 222:0.0512,0:0.0516,2:0.0518 |
| 2        | 2      | 1501      | 30          | -       | -         | True            | True         | 222:0.0507,0:0.0509,2:0.0512 |
| 2        | 3      | 1500      | 30          | -       | -         | True            | True         | 222:0.0510,0:0.0518,2:0.0520 |
| 2        | 4      | 1501      | 30          | -       | -         | True            | True         | 222:0.0510,0:0.0518,2:0.0520 |

