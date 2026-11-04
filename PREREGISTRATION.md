# Pre-registration: hv2bench v0.4 (calibrated uncertainty, physical proxies, invariant features)

Registered 2026-11-04, before any v0.4 analysis. Code baseline: hv2bench 0.3.0 (the commit before this
file). Tag: `prereg-v1`. This file is never edited after tagging. Changes go in the dated **Amendments**
section at the end, each with a reason.

Three clarifications (marked *[fixed before tagging]*) were agreed with the PI on 2026-11-04 before the
tag, after checking the band list and the ExtraTrees behaviour; they fill gaps in the text, they do not
change any test.

## 1. Primary endpoints

Cu and Zn nMSE (MSE divided by the MSE of the training-fold mean). The six-element score is secondary.

## 2. Non-inferiority

For Cu and Zn separately, a candidate is non-inferior to the in-fold Hype-Spectral if the one-sided 95%
upper bound of the mean fold-level nMSE difference (candidate − winner) is below 0.02, using the
Nadeau–Bengio corrected variance (n_test/n_train = 0.25) over 15 folds.

## 3. Coverage levels

80% and 90%. Conformal in the benchmark's target space (log for Cu, Zn, Fe, S), back-transformed to mg/kg.

*[fixed before tagging]* For a base model fitted on raw mg/kg (the in-fold Hype-Spectral), target-space
predictions are log(ŷ) and each tree's prediction is log-transformed before σ̂ and tree quantiles are
computed. The base model itself is unchanged.

## 4. Mondrian groups

G_S2 = Sentinel-2 one-pixel plots vs full-mask plots; G_PR = PRISMA V0 vs V1+ (V2 merged into V1+).
Merge rule: any group with fewer than 150 plots in a calibration set is merged into its neighbour
(V2→V1). An applicability-flag group may be added only by amendment after proxy validation.

## 5. Proxy definitions

Computed on the plot-mean spectrum of the whole PRISMA patch. Band depth BD = 1 − R/R_c at the minimum
inside the feature window, R_c = upper convex hull fitted over the hull window.

| Proxy | Definition |
|---|---|
| OM_relslope | slope of linear fit of R vs λ over 450–800 nm, divided by mean R over 450–800 nm |
| OM_vis | mean R 450–800 nm / mean R 1600–1700 nm |
| Fe_BD1 | BD, feature 480–550 nm, hull 450–650 nm |
| Fe_BD2 | BD, feature 850–950 nm, hull 750–1300 nm |
| Clay_BD | BD, feature 2180–2230 nm, hull 2120–2260 nm |
| Carb_BD | BD, feature 2320–2360 nm, hull 2270–2400 nm (PRISMA only) |
| NDVI_P | PRISMA, mean R 850–870 and 650–670 nm |
| NDVI_S2 | (B8 − B4)/(B8 + B4), soil-masked S2 mean |
| CAI | 100 × (0.5·(R̄2000–2050 + R̄2190–2240) − R̄2080–2130) (Daughtry 2001) |

A window with fewer than 2 valid bands after water-band removal is reported as unavailable, not moved.

*[fixed before tagging]* Water-band removal uses the benchmark's audit list
(`PRISMA_DROP_AUDIT` in hv2bench/hv2bench/data.py: bands 99–107, 142–158 and 226–229, i.e.
1349.6–1438.2, 1793.7–1940.8 and 2469.4–2490.0 nm). A band is also invalid for a plot if its
reflectance is non-finite or ≤ 0.

## 6. Proxy failure threshold (OSSL validation, week 2)

Spearman ρ < 0.5 with the measured constituent.

## 7. Bottleneck

Sign constraints positive for OM, clay and Fe-oxide proxies; carbonate negative for Zn, free for Cu;
unconstrained sensitivity run. κ ∈ {0, 0.25, 0.5, 1}.

## 8. Simple-fix transforms (fixed parameters)

SNV per spectrum; full-range continuum removal (upper hull over all retained bands); first derivative by
Savitzky–Golay (window 11 bands, polyorder 2), applied per contiguous band segment, never across water
gaps; centred log-ratio (log R minus its mean over bands). S2 gets SNV and centred log-ratio.

## 9. Robustness hypotheses

The bottleneck ties the simple-fix baseline under gain and additive offset; is better under moisture
and site shift; is worse under window-specific band removal and on multispectral sensors.
Multiplicative ±10% is a sanity check only.

## 10. Site-shift design

Train and calibrate on full-mask S2 plots, test on the 374 one-pixel plots; global, weighted (covariate
shift) and local recalibration with n ∈ {10, 20, 50, 100} target plots over 200 draws.

## 11. Normalised conformal

σ̂ = SD of per-tree ExtraTrees predictions in target space; score = |y − ŷ| / (σ̂ + β),
β = 0.1 × median σ̂ of the fitting set.

*[fixed before tagging]* "Fitting set" means the calibration points, with σ̂ computed out of sample:
for CV+, each calibration point's σ̂ comes from the inner model that did not see it; for split
conformal, σ̂ on the 20% calibration set. One β per outer fold and element, shared by all Mondrian
groups. Reason: ExtraTrees without bootstrap and with min_samples_leaf = 1 give σ̂ = 0 on their own
training points (checked 2026-11-04 on HYPERVIEW2 training data), so an in-sample β would be 0.

## 12. Fallback

If the bottleneck adds no robustness beyond the simple-fix baseline under the hypotheses in item 9,
the paper is framed around calibrated uncertainty, the benchmark and proxy validation, and the physics
result is reported as negative.

## References (DOIs checked against Crossref / arXiv on 2026-11-04, scripts/verify_refs.py)

- Barber, Candès, Ramdas, Tibshirani (2021). Predictive inference with the jackknife+. *Ann. Statist.* https://doi.org/10.1214/20-AOS1965 (CV+)
- Romano, Patterson, Candès (2019). Conformalized quantile regression. arXiv:1905.03222 (CQR)
- Lei, G'Sell, Rinaldo, Tibshirani, Wasserman (2018). Distribution-free predictive inference for regression. *JASA*. https://doi.org/10.1080/01621459.2017.1307116 (split and normalised conformal)
- Vovk (2013). Conditional validity of inductive conformal predictors. *Machine Learning*. https://doi.org/10.1007/s10994-013-5355-6 (Mondrian)
- Tibshirani, Barber, Candès, Ramdas (2019). Conformal prediction under covariate shift. arXiv:1904.06019 (weighted recalibration)
- Nadeau, Bengio (2003). Inference for the generalization error. *Machine Learning*. https://doi.org/10.1023/A:1024068626366
- Clopper, Pearson (1934). *Biometrika*. https://doi.org/10.1093/biomet/26.4.404
- Winkler (1972). A decision-theoretic approach to interval estimation. *JASA*. https://doi.org/10.1080/01621459.1972.10481224
- Ilg et al. (2018). Uncertainty estimates and multi-hypotheses networks for optical flow. *ECCV*. https://doi.org/10.1007/978-3-030-01234-2_40 (AUSE)
- Daughtry (2001). Discriminating crop residues from soil by shortwave infrared reflectance. *Agron. J.* https://doi.org/10.2134/agronj2001.931125x (CAI)
- Clark, Roush (1984). Reflectance spectroscopy: quantitative analysis techniques. *JGR*. https://doi.org/10.1029/JB089iB07p06329 (continuum removal, band depth)
- Barnes, Dhanoa, Lister (1989). Standard normal variate transformation. *Appl. Spectrosc.* https://doi.org/10.1366/0003702894202201 (SNV)
- Savitzky, Golay (1964). *Anal. Chem.* https://doi.org/10.1021/ac60214a047
- Aitchison (1982). The statistical analysis of compositional data. *JRSS B*. https://doi.org/10.1111/j.2517-6161.1982.tb01195.x (log-ratio)
- Lobell, Asner (2002). Moisture effects on soil reflectance. *SSSAJ*. https://doi.org/10.2136/sssaj2002.7220 (week 2)

## Amendments

None.
