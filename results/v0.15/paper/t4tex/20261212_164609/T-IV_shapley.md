# Table 6 (M-T4): Shapley split of the moisture-induced change in nMSE over six input regions

All test plots (both S2 groups). Cell = Shapley value (Δ nMSE) and share in parentheses.

| Region | Wavelengths (nm) | Bands | Cu, MARMIT m4 | Cu, lab. transfer 23 vol% | Zn, MARMIT m4 | Zn, lab. transfer 23 vol% |
|---|---|---:|---:|---:|---:|---:|
| VIS | 400–700 | 37 | +0.080 (17%) | +0.050 (9%) | +0.114 (18%) | +0.076 (12%) |
| NIR | 700–1273 | 55 | −0.035 (−7%) | −0.047 (−9%) | +0.035 (6%) | −0.014 (−2%) |
| SWIR-1 | 1273–1323, 1518–1808 | 32 | **+0.314 (66%)** | **+0.392 (72%)** | **+0.299 (48%)** | **+0.329 (50%)** |
| SWIR-2 | 2040–2500 | 56 | −0.026 (−6%) | −0.022 (−4%) | −0.026 (−3%) | +0.030 (5%) |
| S2-VNIR | 443–945 | 10 | +0.125 (26%) | +0.178 (32%) | +0.191 (31%) | +0.216 (34%) |
| S2-SWIR | 1610–2190 | 2 | +0.016 (4%) | −0.006 (−1%) | −0.005 (0%) | −0.000 (1%) |
| Whole spectrum | all six | 192 | +0.473 | +0.546 | +0.609 | +0.636 |

Notes. Exact Shapley values over all 2⁶ = 64 coalitions of the six input regions, computed in each outer fold and averaged over the 15 outer folds (grouped 5-fold cross-validation, 3 repeats). Value = change in the nMSE of the model on the test plots when the region's input bands are wetted, relative to the unwetted (as-observed) spectra of the same plots; the six values add up to the whole-spectrum change. Share (in parentheses) = the same Shapley split applied to the change in the sum of squared errors, summed over the 15 folds, as a percentage of the whole-spectrum change; shares add up to 100% before rounding, and a negative share means that the region offsets part of the damage. Because the share is pooled over folds and the value is a mean of per-fold nMSE changes, a share can differ by a few points from value/whole-spectrum change. Bold: largest share in each column. MARMIT m4: L = 0.052 mm, ε = 1. Laboratory transfer: response of the four soils of Lobell and Asner (2002) at 23 vol%; Shapley values were computed per soil and fold, averaged over the four soils, then over the folds. PRISMA wavelengths are region edges (the water bands 1323–1518 and 1808–2040 nm are not model inputs); S2 wavelengths are band centres (S2-VNIR: B01–B08, B8A, B09; S2-SWIR: B11, B12). Bands = input bands read by the model (180 PRISMA, 12 S2). SWIR-1 had the largest value in 14 of 15 folds for Cu (both games) and in 12 (MARMIT m4) and 11 (laboratory transfer) of 15 for Zn. The attribution is to input spectral regions, not to model features. Registered as exploratory (no hypothesis, no threshold).

Source: results/v0.8/a4/analysis/shapley/20261113_115607/shapley_mean.csv (run 20261113_115605_v08_a4_shapley).
