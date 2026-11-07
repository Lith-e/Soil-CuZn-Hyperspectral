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

### A1 (2026-11-07, before any OSSL or simulation result; tag `prereg-v1-a1`)

Code at the time of writing: hv2bench 0.5.0. Items 1–12 above are unchanged.

**A1.1 Fe-oxide proxies.** Reason: the OSSL v1.2 inventory (2026-11-04, results/v0.4/ossl/inventory.md)
found 0 VisNIR samples with dithionite Fe or any other Fe measurement, so item 6 cannot be applied to
Fe_BD1 and Fe_BD2. Change: they are validated only by simulation. Goethite and hematite spectra from the
USGS Spectral Library Version 7 (splib07, https://doi.org/10.5066/F7RR1WDJ, CC0; sample IDs in A1.8) are
mixed linearly with OSSL soil spectra at mineral fractions 0, 1, 2, 5, 10 and 20%; a proxy passes if
Spearman |ρ| ≥ 0.5 between the added fraction and the proxy, across all mixtures, after resampling and
noise (A1.4). They are reported as "simulation-validated only". The bottleneck is run with and without the
Fe concepts.

**A1.2 OSSL subset.** Reason: OSSL marks LUCAS.SSL and LUCAS.WOODWELL.SSL rows as JRC License Agreement.
Change: primary validation uses the CC-BY datasets only (KSSL.SSL, ICRAF.ISRIC). LUCAS rows are used only
after the user confirms the JRC licence in writing, and then only as a separate, secondary table.

**A1.3 Proxy-to-constituent map and orientation.** Clarifies items 6 and 7, which did not say which
constituent each proxy is tested against or in which direction.

| Proxy | Constituent (OSSL column) |
|---|---|
| OM_relslope, OM_vis | organic carbon (`oc_usda.c729_w.pct`) |
| Clay_BD | clay (`clay.tot_usda.a334_w.pct`) |
| Carb_BD | CaCO₃ (`caco3_usda.a54_w.pct`) |
| Fe_BD1, Fe_BD2 | added goethite/hematite fraction (A1.1) |

A proxy fails if |ρ| < 0.5 (item 6 read as absolute value). Its orientation o = sign(ρ) with its
constituent. The bottleneck's monotonic constraint for a proxy = o × the constituent sign in item 7
(positive for OM, clay, Fe oxides; carbonate negative for Zn, free for Cu). Proxies that fail are not
concepts; they may still enter the residual path g.

**A1.4 Resampling and noise.** OSSL spectra (2 nm) are resampled to the 230 PRISMA band centres
(data/HYPERVIEW2/wavelengths.json) with Gaussian response functions. FWHM: HYPERVIEW2 contains no FWHM
(checked 2026-11-07: the PRISMA .npz files hold only `data` and `mask`; wavelengths.json holds band centres
only), and the PRISMA product specification document was not found. Primary choice, recorded as an
assumption: FWHM = local band spacing (mean distance from a band centre to its neighbouring centres; one
neighbour at the ends). Sensitivity run: FWHM fixed at 14 nm, the "≤ 14 nm" spectral width in ESA workshop
slides (https://earth.esa.int/eogateway/documents/20142/2982981/9_LopintoE_v1.pdf, unverified). Noise:
additive Gaussian per band, σ_b = (median over the OSSL subset of the resampled reflectance in band b) /
SNR, recorded as an assumption, at SNR 100 and SNR 200 (both reported; seeded). Proxies are computed
with the same code (`proxies.py`) and the same water-band list.

**A1.5 Moisture model.** Reason: the Lobell & Asner (2002) per-wavelength coefficients were not
obtainable in a usable form (closed access, no repository copy; Unpaywall 2026-11-07). Change: soil
moisture is simulated with MARMIT (Bablet et al. 2018, Remote Sens. Environ. 217:1–17,
https://doi.org/10.1016/j.rse.2018.07.031; equations taken from the open thesis
https://www.ipgp.fr/~jacquemoud/publications/these_Bablet_2018.pdf). Parameters: water-layer thickness L
and wet-surface fraction ε. The levels span the range of L and ε reported in that work, in at least 5
steps from dry (ε = 0), recorded below before any simulation is run. Water absorption coefficients and
refractive index are taken from the published tables MARMIT cites. Lobell & Asner (2002) is cited for the
darkening behaviour only. No parameter is fitted to HYPERVIEW2.

Recorded details (thesis SHA-256 in data/literature/marmit_thesis/SHA256.txt):
- Equations (thesis pp. 35 and 46–47; eqs. 2.17, 2.18, 3.1–3.5): R_w = r12 + t12·t21·R_d·T_w² / (1 − r21·R_d·T_w²);
  T_w = exp(−α(λ)·L); t12 = (t_s + t_p)/2 with the Fresnel terms of eqs. 3.3–3.4 at incidence angle θ;
  r12 = 1 − t12; r21 = 1 − (1 − r̄12)/n_w² with r̄12 the hemispherical air–water reflectance of eq. 2.18;
  t21 = 1 − r21; R_M = ε·R_w + (1 − ε)·R_d. α in cm⁻¹, L converted from mm to cm.
- θ = 15°, the illumination zenith of the MARMIT validation datasets (thesis Table 3.5); r12 = 1 − t12
  (our reading of eq. 3.1, which does not define r12 separately).
- Water tables: the thesis cites Palmer & Williams (1974, J. Opt. Soc. Am. 64:1107) for α, which covers
  690–2632 nm only, and names no refractive-index table. Used instead: the set named in the authors'
  official MARMIT repository (https://pss-gitlab.math.univ-paris-diderot.fr/marmit/marmit, README of
  `marmit/`): n_w from Segelstein (1981); α from Buiteveld et al. (1994) for 400–784 nm, Kou et al. (1993)
  for 785–1350 nm and Wieliczka et al. (1989) for 1351–2500 nm; OMLC files
  (https://omlc.org/spectra/water/; SHA-256 in data/literature/water_optics/SHA256.txt), linearly
  interpolated to the spectrum's wavelengths.
- Levels: the (L in mm, ε) pairs printed in thesis Fig. 3.5b (p. 54; soil Entisol of the Lobell & Asner
  2002 data set, SMC 0–44 vol%), plus the largest printed L (Fig. 3.5a, soil 30PrairieB) at ε = 1:
  m0 (0, 0) dry · m1 (0.021, 0.48) · m2 (0.033, 0.75) · m3 (0.042, 0.91) · m4 (0.052, 1.00) ·
  m5 (0.103, 1.00) · m6 (0.161, 1.00) · m7 (0.205, 1.00). Ordered by L·ε (the thesis's mean water
  thickness φ, p. 61). Not extended beyond L = 0.205 mm.
- The same function is applied to OSSL spectra (on their own 2-nm grid, before PRISMA resampling) and, for
  Task 7, to HYPERVIEW2 PRISMA and S2 test inputs at their band centres.

**A1.6 Vegetation and residue endmembers.** Green vegetation and dry residue (straw or dry grass) spectra
from USGS splib07 (IDs in A1.8), linearly mixed at cover 0, 10, 20, 40, 60, 80%.

**A1.7 Applicability limit.** For each validated proxy, the failure cover (vegetation, residue) and failure
moisture are the smallest simulated level at which |ρ| with the constituent drops below 0.5. An
applicability-flag Mondrian group may be added only by a later amendment.

**A1.8 USGS splib07 endmembers (selection rule).** Library: splib07a ASCII spectra
(data/USGS_splib07/ASCIIdata_splib07a/, downloaded by the user 2026-11-07; Kokaly et al. 2017, USGS Data
Series 1035, https://doi.org/10.3133/ds1035). Every splib07a spectrum is used whose record title names it
as (a) goethite, (b) hematite, (c) green vegetation (leaves or canopy), (d) dry plant material (dry grass,
straw or crop residue), measured with a full-range instrument (BECK, ASDFR, ASDHR, ASDNG or AVIRIS) and with
no deleted channel (−1.23e34) in 400–2500 nm. Excluded: spectral purity code c or d (contaminated; DS 1035
pp. 8–9) and deliberate mixtures (title contains "+", "%", "mix" or "AMX"). Classes are assigned
mechanically from the title (code: hv2bench/hv2bench/usgs.py): (a)/(b) chapter M, first word of the sample
name exactly "Goethite"/"Hematite"; (c) chapter V, a token from {green, grn, leaf, leaves, needle(s),
needls, bush, canopy, forest, frst, forst, fresh} and none from {dry, dried, npv, dead, yellow, stem(s),
branch, flower, lichen, bark}; (d) chapter V, a token from {dry, dried, npv, straw, residue, stubble} and
none from {sediment, soil, water}. Resulting spectra (record number, sample name, instrument and purity;
file names and SHA-256 in results/v0.5/endmembers/selection.csv; every excluded candidate with its reason
in selection.md):
  - Goethite (6): 4347 Goethite GDS134 (ASDFRb); 4370 Goethite HS36.3 (BECKb); 4390 Goethite MPCMA2-B FineGr adj (BECKb); 4395 Goethite MPCMA2-C M-Crsgrad2 (BECKb); 4428 Goethite WS222 Medium Gr. (BECKa); 4445 Goethite WS222 Coarse Gr. (BECKa).
  - Hematite (10): 4858 Hematite FE2602 (BECKb); 4865 Hematite GDS27 (BECKa); 4874 Hematite GDS69.a 150-250u (BECKb); 4891 Hematite GDS69.b 104-150u (BECKb); 4908 Hematite GDS69.c 60-104um (BECKb); 4925 Hematite GDS69.d 30-45um (BECKb); 4959 Hematite GDS69.f 10-20um (BECKb); 4997 Hematite HS45.3 (BECKb); 5001 Hematite HS45.3 (ASDFRb); 5023 Hematite WS161 (BECKb).
  - Green vegetation (12): 20901 Aspen_Leaf-A DW92-2 (BECKa); 20908 Aspen_Leaf-B DW92-3 (BECKa); 20923 Blackbrush ANP92-9A leaves (BECKa); 20930 Blue_Spruce DW92-5 needles (BECKa); 21072 Engelmann-Spruce ES-Needls-1 (ASDFRa); 21532 Lodgepole-Pine LP-Needles-1 (ASDFRa); 21548 Lodgepole-Pine LP-Needles-2 (ASDFRa); 21563 Lodgepole-Pine LP-Needles-3 (ASDFRa); 21762 Maple_Leaves DW92-1 (BECKa); 21769 Oak Oak-Leaf-1 fresh (ASDFRa); 21910 Pinon_Pine ANP92-14A needle (BECKa); 22143 Walnut_Leaf SUN (Green) (BECKa).
  - Dry plant material (9): 21213 Grass_Golden_Dry GDS480 (ASDFRa); 21341 J.roemer. DWV1-0511d NPV.a (ASDFRa); 21357 J.roemer. DWV6a2-0511 NPV.a (ASDFRa); 21958 S.altern. DWV1-0511 NPV.a (ASDFRa); 22000 S.altern. DWV6b3-0511 NPV.a (ASDFRa); 22056 Sagebrush Sage-Leaves-1 dry (ASDFRa); 22136 Tumbleweed ANP92-2C Dry (BECKa); 22166 Willow Willow-Leaves-1 dry (ASDFRa); 22878 Marsh wrack DWV1-0511 NPV.a (ASDFRa).
No splib07a title names straw or crop residue; no field-canopy spectrum passes the no-gap condition (all
have deleted atmospheric channels). Hematite HS45.3 enters twice (BECK and ASDFR measurements of one
sample). Results are reported for each spectrum and as the median across the spectra of each type. The
A1.1 pass rule is applied as registered, pooling all goethite and hematite mixtures; A1.7 failure levels
are given per spectrum and for the median |ρ| across the spectra of each type.

**A1.9 Weighted conformal (item 10).** On 2026-11-07, before any coverage result, the domain classifier
gave out-of-fold AUC 1.000 (each feature block alone also 1.000), so importance weights are unbounded and
weighted intervals are infinite. Weighted conformal is reported as not applicable; global and local
recalibration are reported as registered.
