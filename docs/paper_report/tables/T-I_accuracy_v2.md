# Table I (b): accuracy of model B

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
