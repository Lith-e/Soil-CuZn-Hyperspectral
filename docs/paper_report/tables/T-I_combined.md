# Table I (combined)

**TABLE I. Accuracy of soil Cu and Zn prediction on the 1,876 HYPERVIEW2 training plots: (a) benchmark of 15 fully in-fold configurations, the original Hype-Spectral protocol and the analysis model (model B); (b) accuracy of model B by Sentinel-2 soil-pixel group**

## (a) Benchmark

**TABLE I. Benchmark for soil Cu and Zn on the 1,876 HYPERVIEW2 training plots: 15 fully in-fold configurations, the original Hype-Spectral protocol and the analysis model (model B)**

| Model | Family | Tuning | Cu nMSE | Zn nMSE | Cu MAE (mg/kg) | Zn MAE (mg/kg) | Score | Friedman mean rank |
|---|---|---|---|---|---|---|---|---|
| *Benchmark: 15 configurations, fully in-fold, sorted by score* | | | | | | | | |
| Hype-Spectral, fully in-fold | tree ensemble | in-fold search | 0.536 ± 0.034 | 0.375 ± 0.031 | **0.242 ± 0.009** | 0.852 ± 0.045 | **0.422 ± 0.014** | **1.0** |
| ExtraTrees | tree ensemble | RS-20 | 0.624 ± 0.032\*† | 0.482 ± 0.020\*† | 0.261 ± 0.011 | 0.977 ± 0.046 | 0.489 ± 0.022\*† | 3.1 |
| XGBoost | boosting | RS-20 | 0.618 ± 0.026\*† | 0.475 ± 0.027\*† | 0.259 ± 0.011 | 0.976 ± 0.045 | 0.489 ± 0.019\*† | 2.8 |
| LightGBM | boosting | RS-20 | 0.621 ± 0.029\*† | 0.471 ± 0.021\*† | 0.260 ± 0.011 | 0.980 ± 0.043 | 0.491 ± 0.022\*† | 3.4 |
| Random forest | tree ensemble | RS-20 | 0.631 ± 0.027\*† | 0.500 ± 0.022\*† | 0.263 ± 0.010 | 1.007 ± 0.047 | 0.500 ± 0.019\*† | 4.9 |
| SVR | kernel | RS-20 | 0.681 ± 0.031\*† | 0.501 ± 0.038\*† | 0.270 ± 0.012 | 0.962 ± 0.053 | 0.520 ± 0.023\*† | 6.5 |
| HistGB | boosting | RS-20 | 0.650 ± 0.031\*† | 0.519 ± 0.036\*† | 0.268 ± 0.013 | 1.026 ± 0.048 | 0.521 ± 0.024\*† | 6.9 |
| Grouped Mamba | state-space | RS-12 | 0.707 ± 0.046\*† | 0.537 ± 0.050\*† | 0.278 ± 0.013 | 1.008 ± 0.048 | 0.547 ± 0.031\*† | 9.7 |
| BiGRU | RNN | RS-12 | 0.684 ± 0.042\*† | 0.550 ± 0.038\*† | 0.276 ± 0.010 | 1.019 ± 0.052 | 0.548 ± 0.018\*† | 9.7 |
| EDL | evidential | RS-12 | 0.689 ± 0.040\*† | 0.593 ± 0.061\*† | 0.275 ± 0.010 | 1.029 ± 0.064 | 0.556 ± 0.033\*† | 10.5 |
| SpectralFormer | Transformer | RS-12 | 0.697 ± 0.047\*† | 0.555 ± 0.058\*† | 0.276 ± 0.011 | 1.004 ± 0.053 | 0.557 ± 0.032\*† | 10.9 |
| S²Mamba | state-space | RS-12 | 0.704 ± 0.060\*† | 0.566 ± 0.052\*† | 0.278 ± 0.013 | 1.021 ± 0.046 | 0.562 ± 0.028\*† | 10.9 |
| 1D-CNN | CNN | RS-12 | 0.723 ± 0.060\*† | 0.559 ± 0.041\*† | 0.283 ± 0.010 | 1.039 ± 0.061 | 0.564 ± 0.026\*† | 11.3 |
| Ridge | linear | untuned | 0.698 ± 0.035\*† | 0.651 ± 0.035\*† | 0.281 ± 0.011 | 1.106 ± 0.048 | 0.590 ± 0.020\*† | 13.6 |
| PLSR | linear | untuned | 0.708 ± 0.040\*† | 0.674 ± 0.039\*† | 0.284 ± 0.012 | 1.142 ± 0.050 | 0.607 ± 0.019\*† | 14.9 |
| *Not ranked* | | | | | | | | |
| Hype-Spectral, original protocol<sup>a</sup> | tree ensemble | winner's settings | 0.505 | 0.344 | -- | -- | 0.396 | -- |
| Analysis model (model B)<sup>b</sup> | tree ensemble | in-fold search | **0.534 ± 0.032** | **0.372 ± 0.029** | **0.242 ± 0.010** | **0.851 ± 0.046** | -- | -- |

Grouped 5-fold × 3-repeat cross-validation (15 folds; plots that share a PRISMA pixel or an identical label vector stay in one fold); every cell is the mean ± SD (ddof = 1) over the 15 folds. nMSE = MSE / MSE of predicting the training-fold mean; score = mean nMSE over the six elements (B, Cu, Zn, Fe, S, Mn), the challenge score; both are ratios computed on mg/kg values, lower is better. MAE in mg/kg. Deep models are fitted on log-transformed targets; their predictions are back-transformed and scored in mg/kg like all other rows. Tuning: in-fold search = raw bands, number of RFE features and ExtraTrees settings chosen by inner grouped 3-fold cross-validation; RS-20 = random search over 20 configurations (tree ensembles, boosting, SVR), scored the same way; RS-12 = random search over 12 configurations per outer fold on an inner grouped 15% split (deep models); untuned = default settings. Friedman mean rank of the score over the 15 folds (post hoc; 15 configurations): χ² = 189.5, df = 14, p < 10^-24 (Cu χ² = 150.3, Zn χ² = 175.9, same df, both p < 10^-24); the 15 folds are not independent (3 repeats of the same plots). * Holm-adjusted Wilcoxon signed-rank test, † Holm-adjusted Nadeau–Bengio corrected t-test, both p < 0.05 against the fully in-fold Hype-Spectral configuration (14 comparisons per column; MAE not tested). Bold = lowest value per column among the fully in-fold rows.
<sup>a</sup> The published winning method reproduced exactly (PCA and RFE fitted on all plots, the winner's fixed choices, ungrouped 20-fold cross-validation with 95% of the plots for training): not fully in-fold; one cross-validation estimate, so no SD; its predictions were not saved, so no MAE.
<sup>b</sup> The fully in-fold Hype-Spectral configuration fitted for Cu and Zn only, with 6 further low-signal PRISMA bands removed (50 removed, 180 kept); it is the model of every later analysis. Cu and Zn only, so no score; not ranked and not tested.

## (b) Accuracy of model B

**TABLE I. Accuracy of the analysis model (model B) for soil Cu and Zn on the 1,876 HYPERVIEW2 training plots, by Sentinel-2 soil-pixel group**

| Element | Plots | n | R² | RMSE (mg/kg) | MAE (mg/kg) | RPIQ | nMSE |
|---|---|---|---|---|---|---|---|
| Cu | all (pooled) | 1,876 | 0.466 | 0.332<sup>c</sup> | 0.242<sup>c</sup> | 1.51 | 0.534 |
| Cu | full-mask | 1,502 | 0.505 | 0.329 | 0.240 | 1.52 | 0.494 |
| Cu | one-pixel | 374 | 0.235 | 0.343 | 0.249 | 1.16 | 0.759 |
| Zn | all (pooled) | 1,876 | 0.629 | 1.238 | 0.851 | 2.02 | 0.371 |
| Zn | full-mask | 1,502 | 0.608 | 1.232 | 0.852 | 1.70 | 0.383 |
| Zn | one-pixel | 374 | 0.545 | 1.259 | 0.846 | 2.22 | 0.328 |

Out-of-fold predictions of model B (grouped 5-fold × 3 repeats), in mg/kg. Each metric is computed per repeat on the pooled predictions of its 5 folds (every plot predicted once per repeat), then averaged over the 3 repeats. R², RMSE, MAE and RPIQ in mg/kg space; RPIQ = interquartile range of the observed values / RMSE. nMSE = sum of squared errors / sum of squared differences from each plot's training-fold mean, pooled per repeat, mean of 3 repeats; Table I (a) instead gives the mean of the 15 per-fold nMSEs (Cu 0.534, Zn 0.372). Full-mask = plots with more than two Sentinel-2 (S2) soil pixels; one-pixel = at most two.
<sup>c</sup> Cu labels are reported in 0.1 mg/kg steps (100.0% of the labels). Uniform rounding alone gives an RMSE of 0.1/√12 = 0.029 mg/kg (8.7% of the pooled Cu RMSE) and an MAE of 0.1/4 = 0.025 mg/kg (10.3% of the pooled Cu MAE).
