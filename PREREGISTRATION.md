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

### A2 (2026-11-10, after the week-2 results; tag `prereg-v1-a2`)

The title of the paper is **"Physically Guided, Coverage-Calibrated Estimation of Soil Copper and Zinc from
PRISMA and Sentinel-2"**, in all outcomes. The approved research plan stays as it is; this amendment makes only
minor changes inside it.

Code at the time of writing: hv2bench 0.6.0.dev0 (commit 9fc7e4b). Items 1–12 and amendment A1 stay as they are
unless this amendment changes them. Unlike A1, this amendment was written **after** the results of v0.5
Tasks 4–7 and the v0.5.1–v0.5.3 diagnostics had been seen. A2.1–A2.2 change only the framing and reporting.
A2.3–A2.6, A2.8 and A2.9 add analyses whose results were not known when this was written: no model in them has
been fitted on the training labels. The A2.9 inventory used external data only (no HYPERVIEW2 label). The MARMIT-EPO code has been tested on synthetic data only
(hv2bench/tests/test_epo.py). The only things run on the real inputs are timing and a description of the
simulated moisture differences, and both were run without the labels.

**A2.1 E4 (physically guided readout): two variants.** E4 stays a core experiment.

*E4 variant 1: the constrained concept bottleneck* (items 7 and 9). It failed its pre-registered criteria:

- Non-inferiority (item 2): no κ was non-inferior to the in-fold winner for Cu or for Zn, constrained or
  unconstrained. Best κ = 0.5 (κ = 1 gives the same result, with λ = 1 in every fold): Δ nMSE Cu +0.069
  (one-sided 95% Nadeau–Bengio upper bound +0.100), Zn +0.073 (+0.099)
  (results/v0.5/bottleneck/table_bottleneck.md).
- Moisture (item 9 predicted "better under moisture"): it did worse than both simple fixes. D = +0.250 vs the
  SG first derivative and +0.412 vs CLR (results/v0.5/robustness/table_hypotheses.md).
- The other item-9 hypotheses at κ = 0.5:
  - gain: tie vs the SG derivative (as predicted), worse vs CLR;
  - additive offset: worse vs the SG derivative, better vs CLR (D = −0.031, where a tie was predicted);
  - window-specific band removal: tie with both (worse was predicted).

  Site shift and multispectral sensors were not tested with the bottleneck.

Variant 1 is not better than the *better* of the two simple fixes in any tested family. Its only "better"
result (offset vs CLR) is outweighed by the SG derivative (D = +0.183 vs it). It also failed non-inferiority.
Variant 1 is reported in full as a negative result. The OSSL proxy validation (v0.5 Tasks 1–2) is reported as
part of it, as the evidence on the physical concepts the bottleneck was built on.

*E4 variant 2: MARMIT-EPO* (A2.4), chosen and tested by the selection rule in A2.5.

The pre-specified fallback (item 12 and the approved research plan) is **deferred, not removed**. Item 12's
condition is met for variant 1, but E4 variant 2 is tested first:

- If the pilot result is **SUCCESS** (A2.5: a clear improvement), E4 continues with the proposed variant in
  the full run (A2.6).
- In every other outcome, including the stop rule (no variant within +0.04 nMSE), the plan's fallback applies
  as written: the alternative direction set by the supervisor. The pilot results are then reported as
  descriptive findings, not as claims for a proposed model (A2.5).

The title does not change in either case.

**A2.2 Names and moisture reporting.**

*S2-coverage subpopulation shift.* "Site shift" (item 10) is renamed "S2-coverage subpopulation shift"
everywhere in the paper and in later outputs. Reason: the downloaded data hold no scene, acquisition-date, tile
or batch field (results/v0.5.2/checks/C1_metadata/20261109_102905/table.md). The two groups are defined only by
the number of Sentinel-2 soil pixels (≤ 2 vs > 2; hv2bench/hv2bench/data.py:88-89), so there is no evidence that
they come from different sites. The item-10 design, the A1.9 decision and all numbers stay the same, and the
published v0.5 output files keep their old names.

*Moisture levels.* The MARMIT levels (A1.5) are described by their parameters, the water-film thickness L and
the wet-surface fraction ε, not by soil moisture content. m1–m4 are the **main range**; m5–m7 are a **stress
test**.

| Level | L (mm) | ε | Role | SMC of the one soil the level comes from (Lob02 Entisol) |
|---|---|---|---|---|
| m1 | 0.021 | 0.48 | main range | ≈ 5 vol% |
| m2 | 0.033 | 0.75 | main range | ≈ 9 vol% |
| m3 | 0.042 | 0.91 | main range | ≈ 16 vol% |
| m4 | 0.052 | 1.00 | main range | ≈ 23 vol% |
| m5 | 0.103 | 1.00 | stress test | ≈ 35 vol% |
| m6 | 0.161 | 1.00 | stress test | ≈ 44 vol% |
| m7 | 0.205 | 1.00 | stress test | none (from another soil, 30PrairieB) |

SMC values: thesis Fig. 3.5b (p. 54), via results/v0.5.2/checks/C3_moisture_levels/20261109_102935/table.md.
They describe one soil only, because the thesis finds the film-thickness–SMC relation soil-specific (p. 61).

Reason for the split:

- Across m1–m4 the wet-surface fraction rises to full cover. From m4 on ε = 1 and only L grows: the visible
  drop stays at 28.5% (546 nm, PRISMA training plots) and the extra darkening is in the SWIR only (C3 table).
- For the Lob02 Entisol, m5–m6 (35–44 vol%) lie above the 23–36 vol% field-capacity range the thesis gives for
  clay soils (p. 11).

The registered item-9 moisture verdict for E4 variant 1 (D averaged over m1–m7, Task 7) stays its primary
result. The m1–m4 and m5–m7 summaries are reported next to it as descriptive splits, not as new verdicts. This
split was chosen after the Task 7 results were seen. For E4 variant 2, m1–m4 cannot be a robustness test,
because the model trains on m0–m4 (A2.4). Its robustness is measured by the held-out moisture test in A2.4.

**A2.3 Sensitivity analysis: the in-fold winner without the zero-affected PRISMA bands.**

Rationale: the exact-zero PRISMA values are a **data artefact**, not soil signal. They occur in bands 100–103
(1361–1394 nm), 149–156 (1859–1923 nm) and 227–229 (2477–2490 nm). They appear in about 94% of the full-mask
training plots and in none of the one-pixel plots. Bands 227–229 survive the winner's water-band removal, and
all 15 bands enter its all-band PCA block. The in-fold winner picked some of them as raw features for Mn, Zn and
S, and the residual model picked them for Cu and Zn (results/v0.5.1/diagnostics/D1_shift_classifier/table.md;
results/v0.5.2/checks/C4_prisma_zeros/20261109_103027/table.md). This analysis tests whether any of the winner's
skill depends on them.

The artefact marks the S2 groups, but the group difference itself carries almost no Cu or Zn information
(results/v0.6/prep/prep_summary.md, A1–A2; saved predictions only):

- predicting each plot by its S2 group's training-fold mean explains 0.000 ± 0.003 of the baseline MSE for Cu
  and 0.080 ± 0.031 for Zn;
- the between-group part of the winner's MSE is about 0.006 for both (Cu 0.006 ± 0.006, Zn 0.006 ± 0.005).

So any skill that depends on the zero bands has to work within the groups, and that is what this test can
detect.

- Model: the in-fold winner (hypespectral_infold, v0.4.1 seeded PCA) with these 15 bands removed from every
  PRISMA input:
  - both PCA blocks: the all-band PCA on 215 bands for B and Mn, and the winner-filtered PCA on 183 bands;
  - the in-fold raw-band candidates, and with them the RFE design.

  The S2 inputs, the domain band (191), the hyperparameter grids and all other settings stay the same.
  Implemented as `HypeSpectralInFold(drop_bands=ZERO_BANDS)` (hv2bench/hv2bench/models_classical.py,
  hv2bench/hv2bench/epo.py). With an empty band list the code takes the v0.4.1 path, and test 4 in
  hv2bench/tests/test_epo.py checks bit-identical predictions against the v0.4.1 code (commit f838606,
  synthetic data).
- Design: the same grouped 5×3 folds (cv.repeated_folds(groups, 5, 3, 0)) and the same seeds. The repeat-0
  units also store predictions under every robustness perturbation of A2.4 and A2.6, so the pilot (A2.5) can
  reuse them as its comparator.
- Report:
  - the six-element score and Cu and Zn nMSE (mean ± SD over 15 folds);
  - nMSE per group for the S2 full-mask and one-pixel plots, computed two ways: against the group's own
    training-fold mean (as in v0.6 prep A2) and against the overall training-fold mean;
  - paired comparison with the v0.4.1 winner on the 15 fold-level differences: the mean difference
    (without bands − winner) with the one-sided 95% Nadeau–Bengio upper bound next to it
    (n_test/n_train = 0.25); the NB corrected t and the Wilcoxon signed-rank test, with Holm correction
    across Cu, Zn and the score.
- Decision rule: if, for Cu or for Zn, the **mean** fold-level difference (without bands − winner) is
  > 0.02, the paper reports the winner both with and without these bands and discusses the shortcut.
  Otherwise the main results keep the v0.4.1 winner, and this analysis goes in the supplement. The NB upper
  bound is reported with the mean but does not enter the rule.
- Comparator for A2.4–A2.5: "winner without zero bands" is this model, whatever the outcome above.

**A2.4 E4 variant 2: MARMIT-EPO.** Implementation: hv2bench/hv2bench/epo.py (`HypeSpectralInFoldEPO`).

- **Inputs.** The PRISMA patch mean (183 bands: the winner water-band set PRISMA_DROP_WINNER and the 15 zero
  bands removed) and the S2 soil-masked mean (12 bands). This one input is used for all six elements
  (`filter_all=True`), so B and Mn also lose the water bands that the winner's B and Mn models keep. This
  affects only the four non-focus elements of the six-element score.
- **Wet copies (MARMIT, A1.5).** Inside each training fold, every training plot gets C = 3 wet copies.
  - Each copy draws L ~ U(0, 0.052 mm) and ε ~ U(0, 1) independently: the box spanned by m0–m4, including
    patchy-wet states.
  - The same (L, ε) is applied to the plot's PRISMA and S2 means (simulate.marmit, as in Task 7).
  - The draws are seeded per (repeat, fold), and copy c of a plot does not depend on C.
- **EPO** (external parameter orthogonalisation; Roger et al. 2003; for soil moisture, Minasny et al. 2011).
  - D = wet − dry for each sensor, built from the C copies of the training plots only.
  - V_k = the top k right singular vectors of D (uncentred SVD), computed separately for PRISMA (the 183 input
    bands) and for S2.
  - Every training row and every test plot is replaced by x(I − V_k V_kᵀ).
- **Choice of k (in-fold).** k_PRISMA and k_S2 are chosen jointly from {1, 2, 3, 5} × {1, 2, 3, 5}.
  - Inner grouped 3-fold CV on the training fold. In each inner split, D comes only from the inner-training
    plots' copies, and the inner-training set is augmented as below.
  - Cheap model per element: ExtraTrees with 300 trees on [PCA20 of the projected PRISMA, PCA12 of the scaled
    projected S2].
  - Objective ("clean+wet"): the mean over Cu and Zn of the inner-validation nMSE, averaged over the clean
    validation plots and their MARMIT wet copies (m0–m4 only, never the held-out test models). The lowest
    value wins; ties go to the smaller (k_P, k_S).

  Descriptive and label-free (real fold 0): k = 1 already removes 97.5% (PRISMA) and 95.2% (S2) of ‖D‖², and
  k = 2 removes 99.5% and 99.7% (results/v0.6/prep/C_timing/).
- **Augmentation.** K = 3 MARMIT copies per training plot, the same draws as for D. Each copy keeps its plot's
  label, outer fold and group, so it lands in the same inner-CV fold as its plot (test_epo.py, test 2).
- **Regressor.** The in-fold winner pipeline (band picks, RFE with k chosen in-fold, grid search, 5,000-tree
  ExtraTrees), fitted on the projected, augmented training set. Test plots are projected only. With k = 0 and
  K = 0 the pipeline is the winner bit for bit (test_epo.py, test 4).
- **Variants**, all fitted in the pilot (A2.5) and, for the proposed model, in the full run (A2.6):
  - EPO + augmentation;
  - EPO only (k chosen in-fold, K = 0);
  - augmentation only (K = 3, no projection).
- **Baselines.**
  - winner with zero bands (v0.4.1; accuracy from results/v0.4/conformal);
  - winner without zero bands (A2.3);
  - winner + CLR and winner + SG first derivative (the item-8 transforms). Their accuracy reuses the v0.4
    Task 3 fits (results/v0.4/invariant), which already remove all 15 zero bands: the PRISMA transforms zero
    every band in the audit list, and the list contains them (hv2bench/hv2bench/features_invariant.py:69-84,
    hv2bench/hv2bench/data.py:23).

  Their predictions under the held-out moisture test do not exist (v0.4 saved no models), so all three are
  **refitted in the pilot** (repeat 0, 5 folds), with the same definitions and seeds. These refits are
  required: the success criterion in A2.5 compares with winner + CLR.
- **Held-out moisture test** (never used in training or in the choice of k). It has two parts:
  - (a) MARMIT at m5 and m6, outside the m0–m4 training range. m7 is not used: it comes from another soil and
    has no SMC.
  - (b) the Kubelka–Munk wet-soil model of Sadeghi, Jones & Philpot (2015), an independent model in which
    water is absorbed inside the soil volume; in MARMIT it is a surface film with Fresnel terms. The
    equations used are those given in the MARMIT thesis (Bablet 2018, pp. 37–40, eqs. 2.21–2.44), because the
    2015 paper is closed access:
    - Kubelka–Munk function of a semi-infinite layer: r = k/s = (1 − R)²/(2R), with inverse
      R = 1 + r − √(r² + 2r) (eqs. 2.29–2.30);
    - mixing: k = k_d + k_w·θ and s = s_d + s_w·θ (eqs. 2.33–2.34);
    - σ = s_d/s_s ≈ 1 (water scattering negligible; the paper's own approximation, eq. 2.44), which gives
      r_wet(λ) = r_d(λ) + α_w(λ)·w, with w = θ/s_d (cm) the level parameter.

    Water absorption α_w(λ): the same pure-water tables as MARMIT (A1.5), spliced at 784/785 and 1350/1351 nm
    and taken from the OMLC compilation (https://omlc.org/spectra/water/; SHA-256 in
    data/literature/water_optics/SHA256.txt):
    - Buiteveld et al. (1994), 400–784 nm;
    - Kou et al. (1993), 785–1350 nm;
    - Wieliczka et al. (1989), 1351–2500 nm.

    Implementation: hv2bench/hv2bench/simulate.py (km_wet, KM_LEVELS); tests in hv2bench/tests/test_km.py
    (synthetic data):
    - no change at w = 0;
    - reflectance falls monotonically with w;
    - no change where α_w = 0.

    Levels: four values of w, k1–k4, chosen so that the median relative reflectance drop at PRISMA 2198.9 nm
    over the 1,876 training plots equals that of MARMIT m1–m4 (C3 table: 17.2, 29.1, 37.1 and 42.9%). This uses
    inputs only (results/v0.6/prep/C_km_levels/20261109_172003/).

    | Level | w (cm) | Matched to |
    |---|---|---|
    | k1 | 0.01929 | m1 |
    | k2 | 0.03829 | m2 |
    | k3 | 0.05547 | m3 |
    | k4 | 0.07103 | m4 |

    MARMIT sets only the severity (one number per level, at one band), never the spectral shape. The shape
    comes from the Kubelka–Munk model and α_w(λ). The levels are matched to m1–m4, which lie inside the
    training range of the wet copies, but the test is still held out: the Kubelka–Munk model is never used in
    training or in the choice of k.

    *Limitation:* the model has no visible darkening. Where α_w ≈ 0 (visible and red), reflectance does not
    change: the median drop at 546.5 nm is below 0.05% at every level, against 13.7–28.5% for MARMIT m1–m4.
    Test (b) therefore probes NIR–SWIR water absorption only. This is why the loss averages it with test (a),
    MARMIT m5–m6, which darkens the whole spectrum.

  The held-out moisture loss of a model is computed per part, then averaged:
  1. For each level of a part, take the change in (Cu + Zn)/2 nMSE vs the model's own clean predictions.
  2. Average over that part's levels and the 5 folds of repeat 0.
  3. Loss = the mean of the part (a) and part (b) values.
- **Conditional extra test: Lobell & Asner (2002).** Run only if written data permission arrives before the
  full run starts. It is never part of the selection rule.
  - Model: the exponential form quoted in the MARMIT thesis (eq. 2.5, p. 31),
    R(λ) = R_sat(λ) + (R_d(λ) − R_sat(λ))·exp(−c(λ)·SMC).
  - Fit: a(λ) = R_sat(λ)/R_d(λ) and c(λ), per wavelength, by least squares, separately for each of the four
    soils of the `Lobell_2002` database in the official MARMIT repository
    (https://pss-gitlab.math.univ-paris-diderot.fr/marmit/marmit).
  - Application: to the HYPERVIEW2 plots as a relative change, R = R_d·[a + (1 − a)·exp(−c·SMC)], resampled to
    the PRISMA and S2 band centres. *Unsourced:* applying these coefficients to other soils is our choice.
  - Levels: SMC = 5, 9, 16 and 23 vol%, using only the levels inside each soil's measured range; skipped levels
    are listed. SMC units are checked against the database file.
  - Report: fit quality (R², RMSE) and the measured SMC range of each soil; the mean over the four soils, and
    the Entisol alone.

  Data status, checked 2026-11-09: there is no licence for the repository or its Lobell_2002 database (GitLab
  project licence field empty; no LICENSE file at the root or in marmit/, marmit2/ or
  marmit/databases/Lobell_2002/; no licence or terms in any README; reports/web_cache/marmit_api/). Nothing
  has been downloaded. Written permission is needed from the repository contacts (A. Dupiau, S. Jacquemoud,
  X. Briottet), and possibly from the data's original authors.

**A2.5 Pilot and selection rule for E4 variant 2.** The pilot runs on repeat 0, 5 folds, with the same folds
and seeds for every model. It fits:

- the three variants (EPO + augmentation, EPO only, augmentation only);
- the comparator "winner without zero bands" (A2.3);
- the baseline refits (A2.4).

Definitions:

- Accuracy: Δ_t = mean over the 5 folds of (variant − comparator) nMSE, for t = Cu and t = Zn.
- Loss: the held-out moisture loss (A2.4).
- Reduction = 1 − loss(variant) / loss(comparator). If loss(comparator) ≤ 0.005, the reduction is not
  defined. Then no result can be SUCCESS, and the eligible variant with the lowest loss is proposed (the same
  order as the largest reduction).
- D = loss(variant) − loss(winner + CLR), with the 0.02 tie threshold of item 9.

Selection:

1. **Eligible:** a variant with Δ_Cu ≤ +0.02 and Δ_Zn ≤ +0.02.
2. **Proposed model:** the eligible variant with the largest reduction.
3. If no variant is eligible but at least one has Δ_Cu ≤ +0.04 and Δ_Zn ≤ +0.04, the one with the largest
   reduction among them is proposed, and its accuracy cost (Δ_Cu, Δ_Zn) is reported with it.
4. **Stop rule:** if no variant has both within +0.04: stop and report. The full run is not started.

**Success criterion** (the supervisor's instruction: E4 variant 2 must be a *clear improvement*). The pilot
result is **SUCCESS** only if the proposed model meets all three:

- (a) accuracy: Δ_Cu ≤ +0.02 and Δ_Zn ≤ +0.02 vs "winner without zero bands" (mean fold difference);
- (b) robustness: the held-out moisture loss (Cu + Zn)/2 is reduced by ≥ 40% vs that comparator;
- (c) beyond a simple transform: D < −0.02, i.e. its loss is lower than the loss of winner + CLR by more than
  0.02.

All variants share one comparator, so the eligible variant with the largest reduction also has the lowest
loss. If it fails (b) or (c), every other eligible variant fails too: checking the proposed model is the same
as checking every eligible variant.

Outcomes:

- **SUCCESS:** E4 continues with the proposed model, and the full run (A2.6) is started. The paper may state
  that it improves robustness.
- **Every other outcome** (steps 3 and 4, (b) or (c) not met, or loss(comparator) ≤ 0.005): the supervisor's
  alternative direction applies (the plan's fallback, A2.1), and A2.6 is not run. The pilot is reported in full
  as **descriptive findings, not as claims for a proposed model**:
  - |D| ≤ 0.02: "matches a simple transform (winner + CLR)";
  - D > +0.02: "improves robustness over the winner, but less than a simple log-ratio transform (winner +
    CLR)";
  - D > +0.02 and reduction ≤ 0: "does not improve robustness over the winner";
  - D < −0.02 but reduction < 40% or not defined: "more robust than winner + CLR, but below the 40% reduction
    set for a clear improvement", with the reduction next to it. Not SUCCESS;
  - after step 3, the accuracy cost (Δ_Cu, Δ_Zn) is given with the description; after the stop rule, the
    accuracy of every variant is reported and no robustness description is given.

The pilot uses means only, with no significance test, because 5 folds are too few. It is a selection step, not
a registered test. The following are reported but do not enter the rule:

- the loss of every variant and baseline, per part (a) and (b) and per level;
- loss(winner + SG derivative) and loss(winner with zero bands).

**A2.6 Full run (only if the pilot result is SUCCESS, A2.5).**

- Grouped 5×3 for the proposed model, the other two variants and the baselines.
- Mondrian normalised CV+ by S2 group (items 3, 4 and 11, unchanged; Mondrian by G_S2).
- Local recalibration with n ∈ {10, 20, 25, 50, 100} target plots, over 200 draws. This is the item-10 set plus
  n = 25.
- The budget curve (v0.5 Task 5 method).
- Robustness:
  - offset and gain (V04_TESTS);
  - the held-out moisture test (A2.4), and MARMIT m1–m4 for the baselines only;
  - Lobell & Asner, only if written permission arrived before the full run (A2.4);
  - window removal (proxies.WINDOWS).
- SRF resampling to EnMAP, Sentinel-2 and Landsat-9:
  - the PRISMA input is replaced by PRISMA resampled to the sensor's bands, models are refitted on repeat 0,
    and S2 stays an input;
  - moisture perturbations are simulated with MARMIT at the PRISMA wavelengths first, and the wet spectra are
    then resampled to the target sensor.

  *Unverified sources:* the spectral response functions have not been obtained yet. Suggested searches:
  "EnMAP spectral response function" (DLR / EnMAP-Box), "Sentinel-2 MSI spectral response functions
  COPE-GSEG-EOPG-TN-15-0007" (ESA), "Landsat 9 OLI-2 relative spectral response" (USGS / NASA).
- The S2-coverage subpopulation-shift test (item 10 design, renamed in A2.2).
- Statistics, on the 15 fold-level differences vs "winner without zero bands" (and vs the v0.4.1 winner):
  - the Wilcoxon signed-rank test and the Nadeau–Bengio corrected t, with Holm correction across Cu, Zn and
    the score;
  - TOST equivalence with a ±0.02 nMSE margin: two one-sided NB-corrected t tests at α = 0.05, i.e. the
    90% interval lies inside ±0.02.
- Estimated cost (results/v0.6/prep/): the pilot is in the newest C_pilot_estimate run; the full run is
  ≈ 36 h wall clock with 4 workers at n_jobs 6 (C_timing).

**A2.7 E1 (wavelength-aware encoder).** E1 as specified in the approved research plan; no change.

**A2.8 Data sufficiency: learning curve** (descriptive, outside the selection rule). Does the winner gain from
more training plots?

- Model: "winner without zero bands" (A2.3), unchanged. All in-fold choices (raw-band picks, RFE, grid search)
  are made again inside each training subset.
- Folds: repeat 0 of the A2.3 design (cv.repeated_folds(groups, 5, 3, 0), groups from cv.make_groups,
  hv2bench/hv2bench/cv.py:37, :61). The test folds are the same at every fraction.
- Training fractions f = 0.2, 0.4, 0.6, 0.8 and 1.0 of each training fold (about 300, 600, 900, 1,200 and
  1,500 plots). Grouped subsampling: the training fold's CV groups are shuffled with a fixed seed per fold
  (numpy default_rng(80000 + fold)), and whole groups are taken in that order until the subset holds at least
  ⌈f · n_train⌉ plots. f = 1.0 is the full training fold: the A2.3 repeat-0 fits are reused (same code, folds
  and seeds), not refitted. The subsets are nested: each one contains the smaller ones, so neighbouring
  fractions differ only by the added plots.
- nMSE: the denominator is the test fold's MSE around the mean of the **full** training fold (as in A2.3), so
  it is the same at every fraction.
- Report:
  - Cu and Zn nMSE, mean ± SD over the 5 folds, against the mean training size (table and figure);
  - flattening: per fold, d = nMSE(f = 0.8) − nMSE(f = 1.0); mean d ± fold SD, for Cu and for Zn. The curve is
    called "flattened" if |mean d| ≤ 0.02 (the item-9 tie band), otherwise "still improving at the full
    training size"; the fold SD is always reported next to it.
- Enters no rule and no claim in A2.5–A2.6.
- Estimated cost: 25 winner fits (20 when f = 1.0 is reused), 4.5 h single stream, **≈ 1.2 h wall clock** with
  4 workers at n_jobs 6 (0.8 h with reuse). This is synthetic timing, scaled from the saved winner fit time
  (results/v0.6/prep/C_estimate_a28_a29/).

**A2.9 External data: LUCAS lab ceiling** (exploratory, outside the selection rule). How well can Cu and Zn be
predicted from dry laboratory VisNIR spectra (no atmosphere, no mixed pixels) once these are reduced to PRISMA
and S2 bands? This is an upper reference for HYPERVIEW2.

- **When:** A2.9 runs only after the user provides the LUCAS Heavy Metals file (ESDAC). Until then it is not
  run, and nothing in A2.1–A2.8 waits for it.
- **Data:**
  - Spectra: LUCAS topsoil VisNIR spectra from OSSL v1.2 (dataset LUCAS.SSL;
    https://doi.org/10.1371/journal.pone.0296545). The OSSL layer ids have the form `<survey year>.<LUCAS
    point id>` (results/v0.6/prep/inventory_summary.md, 4a).
  - Cu and Zn: the LUCAS Heavy Metals file, joined to the spectra by LUCAS point id. If the file states the
    survey year, the spectrum of the same year is used. The Cu and Zn values are labelled **aqua regia**, not
    Mehlich-3; the method is checked against the file's documentation when it arrives.
  - Licence: LUCAS data are under the JRC licence (non-commercial research use). They are used under A1.2
    (the user's written confirmation of that licence).
  - Not used: the OSSL Mehlich-3 Cu/Zn samples (AfSIS-1, AfSIS-2, Garrett, KSSL), because none of them has
    a VisNIR spectrum (inventory 4a). No mid-infrared analysis.
- **Sample filters:**
  - surface layers only (upper depth 0 cm);
  - Cu or Zn values ≤ 0.001 mg/kg are dropped (log undefined or placeholder values), and the number dropped is
    reported per element.
- **Resampling:**
  - PRISMA-like: the 230 PRISMA centres (data/HYPERVIEW2/wavelengths.json) with the A1.4 FWHM rule (local band
    spacing), because no PRISMA FWHM is available (A1.4). *Unverified:* the per-band PRISMA FWHMs. Search
    "PRISMA product specification List_Fwhm_Vnir List_Fwhm_Swir" (ASI).
  - S2-like: the 12 HYPERVIEW2 S2 bands, with the Sentinel-2 spectral response functions (not yet obtained,
    A2.6).
- **Grouped CV by location, 5 folds:** group = coordinates rounded to 0.01°; samples without coordinates are
  grouped by their site id (`id.dataset.site_ascii_txt`). A point sampled in more than one survey therefore
  stays in one fold. The OSSL location error of LUCAS points is 1,000 m (inventory 4a).
- **Models:** PLSR (component grid, hv2bench/hv2bench/models_classical.py:108-116) and tuned ExtraTrees
  (`SPECS["et"]`, 20-draw random search in inner grouped 3-fold CV, models_classical.py:128-132) on log Cu
  and log Zn. One pooled model per sensor and target; all choices are made in-fold.
- **Report:** nMSE and R² per sensor (PRISMA-like, S2-like), fold mean ± SD, on the mg/kg scale, next to
  HYPERVIEW2's values (v0.4.1 winner, 15 folds: nMSE Cu 0.538 ± 0.032, Zn 0.374 ± 0.031; R² Cu 0.461, Zn
  0.624; results/v0.4/conformal/accuracy.csv; and A2.3). The HYPERVIEW2 labels are Mehlich-3 (organisers,
  personal communication, J. Nalepa, 10 Nov 2026; not stated in data/HYPERVIEW2/README.md). LUCAS values are
  aqua regia, so the comparison concerns predictability and is not like for like.
- **Moisture:** MARMIT m1–m4 (A1.5, simulate.marmit) applied to the test spectra on their 2-nm grid, then
  resampled. The models are trained on dry spectra only. Report the change in nMSE per level vs dry.
- **Estimated cost** (synthetic timing; results/v0.6/prep/C_estimate_a28_a29/): 20 fits (5 folds × 2 sensors ×
  2 targets), PLSR negligible. With 4 workers at n_jobs 6: ≈ 0.2 h for 4,000 samples and ≈ 1.3 h for 20,000.

**References added by A2** (DOIs checked against Crossref on 2026-11-09, reports/web_cache/refs/):

- Roger, Chauchard, Bellon-Maurel (2003). EPO–PLS external parameter orthogonalisation of PLS. *Chemometr.
  Intell. Lab. Syst.* https://doi.org/10.1016/S0169-7439(03)00051-0 (EPO)
- Minasny et al. (2011). Removing the effect of soil moisture from NIR diffuse reflectance spectra for the
  prediction of soil organic carbon. *Geoderma*. https://doi.org/10.1016/j.geoderma.2011.09.008 (EPO for soil
  moisture)
- Bablet et al. (2018). MARMIT. *Remote Sens. Environ.* https://doi.org/10.1016/j.rse.2018.07.031 (already
  cited in A1.5)
- Bablet (2018). PhD thesis, IPGP/ONERA. https://www.ipgp.fr/~jacquemoud/publications/these_Bablet_2018.pdf
  (already cited in A1.5; source of the Kubelka–Munk equations, pp. 37–40, eqs. 2.21–2.44)
- Sadeghi, Jones, Philpot (2015). A linear physically-based model for remote sensing of soil moisture using
  short wave infrared bands. *Remote Sens. Environ.* 164:66–76. https://doi.org/10.1016/j.rse.2015.04.007
  (held-out test (b); closed access, checked with Unpaywall 2026-11-09)
- Buiteveld, Hakvoort, Donze (1994). Optical properties of pure water. *Proc. SPIE* 2258.
  https://doi.org/10.1117/12.190060 (α_w, 400–784 nm)
- Kou, Labrie, Chylek (1993). Refractive indices of water and ice in the 0.65- to 2.5-µm spectral range.
  *Appl. Opt.* 32:3531–3540. https://doi.org/10.1364/AO.32.003531 (α_w, 785–1350 nm)
- Wieliczka, Weng, Querry (1989). Wedge shaped cell for highly absorbent liquids: infrared optical constants of
  water. *Appl. Opt.* 28:1714–1719. https://doi.org/10.1364/AO.28.001714 (α_w, 1351–2500 nm)
- Schuirmann (1987). A comparison of the two one-sided tests procedure and the power approach for assessing
  the equivalence of average bioavailability. *J. Pharmacokinet. Biopharm.* https://doi.org/10.1007/BF01068419
  (TOST)
- Wilcoxon (1945). Individual comparisons by ranking methods. *Biometrics Bulletin*.
  https://doi.org/10.2307/3001968
- Holm (1979). A simple sequentially rejective multiple test procedure. *Scand. J. Statist.* 6:65–70.
  https://www.jstor.org/stable/4615733 (*not checked*: no DOI)
- OSSL v1.2 (Open Soil Spectral Library), peer-reviewed description as linked from the OSSL manual:
  https://doi.org/10.1371/journal.pone.0296545 (A2.9, LUCAS spectra; *not checked against Crossref*)
- LUCAS Heavy Metals (ESDAC): citation as requested by the file's documentation, added when the file arrives
  (A2.9; *unsourced until then*)
- Lobell, Asner (2002), *SSSAJ*, https://doi.org/10.2136/sssaj2002.7220: already listed. The model form is
  taken from the MARMIT thesis (eq. 2.5, p. 31), not from the paper itself.

### A2 outcome (note added 2026-11-11, after the A2 runs; additions only, nothing above is changed)

Source of every number: results/v0.6/a2/analysis/20261110_232124/summary.md and pilot_summary.csv (run
runs/20261110_232116_v06_a2_analyse; fits in runs/20261110_1632*_v06_a2_fit_w1 to w4; code commit 4055cdc).

**Pilot (A2.5): NOT SUCCESS.** Repeat 0, 5 folds, means only. Δ = clean nMSE minus the comparator's. Loss = the
held-out moisture loss of A2.4: the mean of part (a), MARMIT m5–m6, and part (b), Kubelka–Munk k1–k4.

| Model | Δ Cu | Δ Zn | Loss (a) MARMIT | Loss (b) Kubelka–Munk | Loss | Reduction | D vs winner + CLR |
|---|---|---|---|---|---|---|---|
| winner without zero bands (comparator) | 0 | 0 | 0.532 | 0.439 | 0.486 | 0 | −0.017 |
| EPO + augmentation | +0.029 | +0.022 | 0.408 | 0.410 | 0.409 | 15.8% | −0.094 |
| EPO only | +0.034 | +0.029 | 0.503 | 0.456 | 0.480 | 1.2% | −0.023 |
| augmentation only | +0.020 | +0.015 | 0.374 | 0.391 | 0.383 | 21.2% | −0.120 |
| winner with zero bands (v0.4.1) | +0.007 | −0.005 | 0.524 | 0.461 | 0.493 | −1.4% | −0.010 |
| winner + CLR | +0.047 | +0.045 | 0.626 | 0.379 | 0.503 | −3.5% | 0 |
| winner + SG derivative | +0.020 | +0.014 | 0.540 | 0.425 | 0.482 | 0.7% | −0.020 |

- Selection (A2.5): step 2. Only "augmentation only" was eligible (Δ Cu +0.0198, Δ Zn +0.0148, both ≤ +0.02), so
  it was the proposed model. EPO + augmentation and EPO only were not eligible (Δ Cu +0.029 and +0.034).
- Success criterion: (a) accuracy met; (b) reduction 21.2%, below the 40% required, **not met**; (c) D = −0.120,
  below −0.02, met.
- Description under A2.5: "more robust than winner + CLR, but below the 40% reduction set for a clear improvement".
  This is a descriptive finding, not a claim for a proposed model.
- Consequence (A2.1, A2.5): the supervisor's alternative direction applies (the plan's fallback). A2.6 was not
  run. The title does not change.

Two points on how to read these numbers:

- (a) **Comparator.** As registered in A2.3 and A2.5, the pilot's comparator was the winner **without** the 15
  zero-affected bands: held-out moisture loss 0.486. The main results of the paper keep the v0.4.1 winner
  **with** these bands (A2.3 decision below); its held-out moisture loss in the same pilot was 0.493.
- (b) **The two held-out moisture models rank the methods differently.** On part (a), MARMIT m5–m6, augmentation
  only (0.374) is far below winner + CLR (0.626). On part (b), Kubelka–Munk k1–k4, winner + CLR (0.379) is below
  augmentation only (0.391), so the simple log-ratio transform is the more robust of the two there. The D of
  −0.120 comes from part (a) alone.

**A2.3 zero-band sensitivity: supplement.** Mean fold difference (without bands − winner), 15 folds: Cu −0.0043
(one-sided 95% Nadeau–Bengio upper bound +0.0085), Zn +0.0026 (+0.0085), score −0.0022. Neither Cu nor Zn is above
0.02, so the main results keep the v0.4.1 winner and this analysis goes in the supplement.

**A2.8 learning curve: flattened.** nMSE(f = 0.8) − nMSE(f = 1.0), mean ± fold SD over 5 folds: Cu +0.017 ± 0.013,
Zn +0.010 ± 0.012. Both are inside the 0.02 tie band.

**Not run:** A2.6 (only on SUCCESS) and A2.9 (waiting for the LUCAS Heavy Metals file).

### A3 (2026-11-12, after the A2 runs and the v0.7 analyses; tag `prereg-v1-a3`)

Supervisor's decision (11 Nov 2026): the alternative direction applies (A2.1, A2.5). The priority is a rigorous and
honest contribution, not accuracy. Central research question: **"Can we reliably estimate soil Cu/Zn from satellite
spectra under varying soil moisture, while quantifying when and why predictions become unreliable?"** The title
(A2) does not change. No new model family is introduced: A3 adds calibration, diagnostics and descriptive analyses
around the existing in-fold winner.

Code at the time of writing: hv2bench 0.6.0.dev0 (commit 5f83d2b). Items 1–12, A1 and A2 stay as they are unless
A3 changes them.

**What was known when A3 was written.** All results up to v0.7: the A2 outcome (pilot NOT SUCCESS; point-error
increase under MARMIT m5–m6 and Kubelka–Munk k1–k4 for seven models, repeat 0), the per-S2-group conformal table of
the v0.4.1 winner on unperturbed plots (results/v0.7/conformal_groups/20261111_115545/table.md), the band-pick
table (results/v0.7/interpretability/20261111_115548/table.md), and two label-free band checks made for this
amendment (A3.0: results/v0.8/prep/band_rule/20261112_095709/table.md; A3.2:
results/v0.8/prep/nsmi_bands/20261111_160259/table.md). **Not known:** any result of the in-fold winner on the A3.0
band set (it has not been fitted), any interval coverage under simulated moisture, any value of a moisture index
on simulated wet copies, any reliance result, anything from the Lobell & Asner data or the LUCAS files (none of
these files was opened before this amendment was committed and tagged). Because the pilot already showed that
point error rises under moisture, a drop in coverage under moisture is expected; A3.1 measures its size, it does
not test whether it exists.

Names used below: *as-observed* = the HYPERVIEW2 spectra as delivered (their field moisture is unknown; "dry" in
A1–A2 means this state). *Wet copy* = a spectrum after a moisture model has been applied to it. Moisture models:
MARMIT (A1.5; levels m1–m7), Kubelka–Munk (A2.4; levels k1–k4), Lobell-transfer (A2.4 conditional test; A3.5).

**A3.0 Main ("analysis") model: the in-fold winner under an input-only band-quality rule (post-hoc deviation from
A2.3, labelled as such).**

A2.3 registered that the main results keep the v0.4.1 winner unless the zero-band sensitivity exceeded 0.02 nMSE.
It did not (Cu −0.004, Zn +0.003), so by A2.3 the v0.4.1 winner stays the main model. A3 deviates from this rule
**after seeing the results**.

*(a) The rule.* It uses the inputs only; no label enters it. For each of the 230 PRISMA bands, m = the median
over the 1,876 training plots of the plot's patch-mean reflectance (the winner's PRISMA input;
hv2bench/hv2bench/models_classical.py:215-216). A band with **m < 0.05** is flagged as low-signal. This is the
benchmark's own low-signal rule, from the dataset audit of 21 Oct 2026, made before any model was fitted
(scripts/audit_extra_checks.py:64-68; runs/20261021_172640_audit_extra_checks/extra_checks.json:114-159). The
threshold is unchanged. The audit used the soil-pixel mean; both statistics flag the same bands. **A flagged band
is removed from every PRISMA input of the model, with one exception: band 1 (411 nm) is kept.** The audit kept it
then as "just dark blue reflectance, not a defect" (reports/HYPERVIEW2_dataset_guide.md:181; in the repository
since the baseline commit b45bc5d of 2026-11-04, before `prereg-v1`), and it was never in the benchmark's band
list.

*Band 1 next to band 143* (inputs only; results/v0.8/prep/nsmi_bands/20261111_160259/bands.csv; roughness as
defined in A3.2, reference = the 1600–1750 nm bands, 0.0045):

| Band | nm | Median reflectance, all plots | S2 full-mask / one-pixel | Relative to the nearest unflagged bands | Roughness (× reference) |
|---|---|---|---|---|---|
| 1 | 411.3 | 0.047 | 0.045 / 0.173 | 0.91× the mean of bands 0 and 2 (0.052, 0.052) | 0.065 (14×) |
| 143 | 1803.4 | 0.011 | 0.011 / 0.083 | 0.04× band 141 (0.288), the last band before the absorption | 0.404 (89×) |

Band 1 lies 9% below its two neighbours, on a blue end that is dark as a whole; band 143 lies 96% below the band
next to the absorption. Band 1 is not a clean band either: its roughness is 14× the SWIR plateau's, and its
neighbours are similar (bands 2–4: 0.038–0.059, 8–13×). The blue end is noisier than the plateau, and this is
stated as a limitation of keeping it.

*(b) What the rule removes* (applied to every band; run 20261112_095710_a3prep_BANDRULE;
results/v0.8/prep/band_rule/20261112_095709/table.md):

| Flagged bands | nm | Highest m in the run | Zero bands inside (A2.3) | Removed already by the winner's own filter | Rule |
|---|---|---|---|---|---|
| 1 | 411 | 0.047 | none | no | **kept** (audit: dark blue reflectance) |
| 99–107 | 1350–1438 | 0.028 | 100–103 | all 9 | removed |
| 142–158 | 1794–1941 | 0.033 | 149–156 | 144–158 (15 of 17) | removed |
| 226–229 | 2469–2490 | 0.037 | 227–229 | none | removed |

- The 30 removed bands are exactly the benchmark's audit list (`PRISMA_DROP_AUDIT`, hv2bench/hv2bench/data.py:23).
  It contains all 15 zero bands. The benchmark's classical and deep models use this list by default
  (models_classical.py:65, models_deep.py:334), and so do the proxies (item 5) and the CLR and SG-derivative
  transforms (hv2bench/hv2bench/features_invariant.py:69-84). Only the winner kept its own filter (bands 97–114 and
  144–169; data.py:25).
- **Change to the Cu and Zn input:** six bands leave it: 142 (1794 nm), 143 (1803 nm), 226 (2469 nm) and the zero
  bands 227–229 (2477–2490 nm). The input has 180 of 230 bands (v0.4.1 winner: 186; A2.3 model: 183).

*(c) The model.* **B = the in-fold winner with the rule applied**: `HypeSpectralInFold(drop_bands=PRISMA_DROP_AUDIT)`.
The S2 inputs, the domain band (191), the hyperparameter grids, the seeds and all other settings are those of A2.3.
**B is the main ("analysis") model of the paper whatever its accuracy turns out to be.** No accuracy result can move
the main analyses back to another band set.

*(d) Reason (post hoc).* Two of the bands the rule removes are among the most frequent Zn band picks of the v0.4.1
winner: band 227 (2477 nm, a zero-artefact band tied to the S2 group, A2.3) is picked in 15 of 15 outer-fold fits
with mean rank 1.1, and band 143 (1803 nm, inside the water-vapour absorption, A3.2) in 15 of 15 with mean rank 4.7
(results/v0.7/interpretability/20261111_115548/table.md:24, :26). A model whose most frequent Zn picks are
low-signal bands is not a defensible basis for a paper about reliability.

*(e) How it is reported.* As a post-hoc deviation from A2.3: the decision to apply this rule to the winner was
made after the A2.3 result, the v0.7 pick table and the A3.2 band check had been seen. The rule itself, its
threshold and the band-1 exception are older than every model in this project. Limits stated with it:

- it is one fixed band list computed from the inputs of all training plots, not an in-fold choice;
- the threshold matters at the edges: at 0.04 only band 1 leaves the flagged set; at 0.06 bands 0, 2–3, 222 and 225
  would also be flagged; the nearest kept band is 222 (2442 nm, m = 0.051) (same table);
- the medians differ between the S2 groups: in the one-pixel plots most of the removed bands are not below 0.05
  (band 143: 0.083; same table);
- band 1 is flagged by the threshold and kept.

*(f) Accuracy table (one table; grouped 5×3, 15 folds, nMSE mean ± SD).*

| Model | PRISMA bands in the Cu and Zn input | Cu | Zn | Six-element score | Source |
|---|---|---|---|---|---|
| v0.4.1 winner | 186 | 0.538 ± 0.032 | 0.374 ± 0.031 | 0.422 ± 0.014 | results/v0.4/conformal/accuracy.csv |
| A: zero bands removed (A2.3) | 183 | 0.534 ± 0.035 | 0.377 ± 0.030 | 0.420 ± 0.014 | results/v0.6/a2/analysis/20261110_232124/summary.md |
| **B: rule applied (main model)** | 180 | from the A3 refit | from the A3 refit | not computed (Cu and Zn only, (g)) | A3 refit |

Reported next to it: the mean fold-level differences B − v0.4.1 and B − A for Cu and Zn with the two-sided 95%
Nadeau–Bengio interval (n_test/n_train = 0.25). Descriptive; no rule is attached to them.

**The 15-model benchmark (T1–T6, F1–F4) stays as run.** Nothing in it is refitted, and every model keeps the band
set it was run with; its winner row is the v0.4.1 model. The v0.4.1 results on as-observed plots (T7–T10) stay as
the sensitivity model in the supplement; its coverage under moisture is not computed.

*(g) Cu and Zn only, gated by an exact-match test.* The winner fits each element separately on shared, label-free
PCA transformers (models_classical.py:345-378). All A3 fits therefore fit the Cu and Zn models only (a new
`elements` option). Before any A3 fit is used, the option must pass an exact-match test against saved units: the
Cu and Zn predictions of a Cu-and-Zn-only refit must equal those of the saved six-element unit, max |difference|
≤ 1e-9 mg/kg under every condition both units hold (refits of the same saved model differ by up to 1.7e-13;
results/v0.6/a2/analysis/20261110_232124/summary.md:81).

| Model path | Test fit | Saved unit it must reproduce |
|---|---|---|
| in-fold winner | repeat 0, fold 0, `drop_bands=ZERO_BANDS` (the A2.3 model) | results/v0.6/a2/units/nozero__r0f0.npz |
| augmentation only | repeat 0, fold 0, A2.4 definition (zero bands removed) | results/v0.6/a2/units/aug_only__r0f0.npz |
| winner + CLR, winner + SG derivative | their five repeat-0 units of A3.8a (the rule changes none of their inputs) | winner_clr__r0f{0–4}.npz, winner_sgd1__r0f{0–4}.npz |

If a test fails: stop and report. The fallback for that model is to fit all six elements (cost in A3.9).
Consequence of fitting Cu and Zn only: B has no six-element score.

*(h) The B refit, and what it saves.* 15 full fits + 75 inner CV+ fits (K = 5; inner folds seeded
10000 + 100 r + f, as in v0.4, so they are the inner folds of the v0.4.1 conformal run). New folder
results/v0.8/a3/; resumable, one file per fit, as in v0.4. **This is the only refit of the main model: everything
later items need is saved.**

| Saved | For which fits |
|---|---|
| The fitted model (PCA transformers, band picks, RFE columns, the ExtraTrees), reloadable | all 90 |
| Prediction, target-space prediction and per-tree SD σ̂ (items 3 and 11) for the outer test fold, under: as observed, MARMIT m1–m7, Kubelka–Munk k1–k4 | all 90 (full and inner; CV+ needs every inner model's prediction for the test plot) |
| The same three outputs for the inner calibration fold, as observed | the 75 inner fits |
| Band picks, k, hyperparameters, fit time, code version | all 90 |

- All other predictions (the calibration wet copies of A3.3, the Lobell & Asner inputs of A3.5, the zone
  perturbations of A3.7) are made later from the saved models. No further fit.
- Saved-model check and stop rule: each model is reloaded after saving and must reproduce its stored as-observed
  predictions (max |difference| ≤ 1e-9 mg/kg). If not: stop and report.
- Recomputed for B from these units: the per-S2-group conformal table (T9) and the sampling-budget curve (T10, F5;
  v0.5 Task 5 code). The split-conformal and CQR rows of T8 are not recomputed; they stay with the v0.4.1 winner in
  the supplement.

**A3.1 Coverage under simulated moisture.**

- Intervals: the four CV+ methods of T9: plain CV+, normalised CV+, Mondrian CV+ (G_S2) and Mondrian normalised
  CV+ (G_S2) (items 3, 4, 11; unchanged). They are calibrated on the **as-observed** training plots only. Mondrian
  normalised CV+ (G_S2) is called the **reference method** below.
- Test inputs: every test plot's PRISMA and S2 means are replaced by its wet copy (both sensors together, as in
  Task 7); the label does not change. Levels: MARMIT m1–m4 (main range), MARMIT m5–m7 (stress test), Kubelka–Munk
  k1–k4. Results are reported **separately per moisture model and never pooled across models**.
- Design: main model B, grouped 5×3, all 15 folds. Per repeat every plot appears once per level.
- Report, per level, for Cu and Zn at 80% and 90%, overall and per S2 group: coverage pooled within a repeat and
  averaged over the 3 repeats; the CI is the mean of the per-repeat Clopper–Pearson 95% bounds (the T9 convention,
  hv2bench/scripts/run_conformal.py:239-256); mean interval width in mg/kg and its ratio to the as-observed width.
  A cell is described as "below nominal", "at nominal" or "above nominal" by whether its CI lies below, contains or
  lies above the nominal level. No significance test.
- Limitation stated with the table: the copies of one plot at different levels are not independent, so levels are
  never pooled inside one CI; plots within a repeat share folds, so the CIs are approximate (as in T9).

**A3.2 Moisture index from the spectra.**

*Definition asked for:* NSMI = (R1800 − R2119)/(R1800 + R2119) (Haubrock et al. 2008; formula and wavelengths as
given in the MARMIT thesis, p. 29, eq. 2.2, and Fabre et al. 2015, Table 3). Nearest PRISMA centres: band 143
(1803.4 nm) and band 179 (2119.0 nm).

*Band check (label-free, inputs of the 1,876 training plots; run 20261111_160300_a3prep_NSMI; rule written in
hv2bench/scripts/prep_a3.py before the numbers were seen):* a band is usable if no plot has a non-finite or ≤ 0
value and its roughness (median over plots of the relative second difference along the spectrum) is at most 2× the
median roughness of the reference bands (1600–1750 nm for the short band, 2100–2300 nm for the long band).

| Band | nm | Median reflectance, S2 full-mask / one-pixel | Roughness (× reference) | Usable |
|---|---|---|---|---|
| 143 | 1803.4 | 0.011 / 0.083 | 0.404 (89×) | **no** |
| 179 | 2119.0 | 0.279 / 0.147 | 0.006 (0.5×) | yes |
| 174 | 2077.8 | 0.298 / 0.126 | 0.006 (0.6×) | yes |
| 193 | 2229.8 | 0.284 / 0.194 | 0.005 (0.5×) | yes |
| 138 | 1755.5 | 0.324 / 0.216 | 0.007 (1.5×) | yes |

Band 143 fails: in these data 1803 nm lies inside the atmospheric water-vapour absorption (this is the weakness of
NSMI named by Fabre et al. 2015, section 3.1, and the MARMIT thesis, pp. 29 and 75). It is also one of the bands
the A3.0 rule removes. NSMI on bands 143/179 is therefore **not used**; its values are reported once, to document
the failure.

*Indices registered:*

| Name | Formula | Bands | Source | Role |
|---|---|---|---|---|
| I_P | (R2076 − R2230)/(R2076 + R2230) | PRISMA 174 (2077.8 nm), 193 (2229.8 nm) | NINSOL, Fabre et al. 2015 (wavelengths 2.076 and 2.228 µm, both inside an atmospheric window; formula as in the MARMIT thesis, Table 2.1) | **primary** |
| I_P2 | (R1756 − R2119)/(R1756 + R2119) | PRISMA 138, 179 | NSMI with its short band moved to the nearest usable band below 1803 nm outside the audit list (mechanical rule, prep_a3.py); *unsourced* as an index | sensitivity |
| I_S2 | (B11 − B12)/(B11 + B12) | S2 1610 nm, 2190 nm | the NSMI form on the two S2 SWIR bands; *unsourced* as a soil-moisture index (search: "Sentinel-2 SWIR normalised difference bare soil moisture B11 B12"; Sadeghi et al. 2017 use B12 for soil moisture in another form) | S2 version (sensitivity) |

**I_P is the primary index and I_P2 the sensitivity index. Both are always reported. If I_P fails its validation,
I_P2 is not promoted to primary, whatever its own result.**

All are computed on the plot spectra the model uses (PRISMA patch mean; S2 soil-masked mean). Known limits, stated
with every result: the index wavelengths and the index–moisture relation depend on the soil (thesis p. 29; clay
dependence of NINSOL: Oltra-Carrió et al. 2015); band 174 lies next to the removed 1900 nm window and its level
differs between the S2 groups (table above), so every use of the index is made **within S2 group**; on the
as-observed plots I_P2 and I_S2 do not agree (Spearman ρ = −0.06; same run), which is expected if the two sensors
saw the fields on different days and is reported as a caution.

*Orientation:* o = the sign of the pooled Spearman ρ between the index and the water amount on the MARMIT copies
(below). "Wetter" means larger o × index.

*Validation rule (rank agreement with known moisture).* Water amount: MARMIT φ = L·ε over m0–m4; Kubelka–Munk w
over the as-observed state and k1–k4; Lobell & Asner: the measured SMC.

| Check | Role | Data | Statistic | Threshold |
|---|---|---|---|---|
| V1 within plot | **sanity check only**; does not enter the status | each training plot's copies, MARMIT m0–m4 and Kubelka–Munk k0–k4 | Spearman ρ between index and level, per plot | median \|ρ\| ≥ 0.9 and the same sign in ≥ 95% of plots |
| V2 across plots (the practical case: the dry state of a plot is unknown) | **decisive** | all plots × levels pooled, within each S2 group | Spearman ρ between index and water amount | \|ρ\| ≥ 0.5 (the item-6 threshold) in both S2 groups, for MARMIT and for Kubelka–Munk, with the same sign (o) for both models |
| V3 measured | **decisive** | Lobell & Asner spectra resampled to the PRISMA bands (A1.4 rule) and the S2 bands (A3.5) | Spearman ρ between index and measured SMC, per soil; and pooled over soils | per soil \|ρ\| ≥ 0.8 in at least 3 of the 4 soils; pooled \|ρ\| ≥ 0.5; sign as in simulation |

An index is **validated** if V2 and V3 hold; **simulation-validated only** if V2 holds and the Lobell & Asner data
turn out not to be usable (A3.5); **not validated** otherwise. V1 is reported next to the status; if it fails,
that is stated as a caution and the status does not change. If I_P is not validated, A3.3 and A3.4 are still run
and reported with I_P, but as exploratory, and no success is claimed for them. Thresholds 0.9, 95% and 0.8 are
*unsourced* (our choice).

**A3.3 Moisture-aware calibration (a calibration method, not a new model).** The main model and its fits are
unchanged; only the conformal calibration set and its grouping change.

- **Calibration data: MARMIT only.** In each outer training fold every training plot gets C = 3 MARMIT wet copies,
  L ~ U(0, 0.052 mm), ε ~ U(0, 1) (the m0–m4 box of A2.4; both sensors; seed 90000 + 100 r + f; copy-major draws).
  Calibration scores come from the saved inner CV+ models as in item 11: a plot and its copies are scored by the
  inner model that did not see the plot. The calibration set is the as-observed plots plus their copies (4 states
  per plot). Kubelka–Munk, Lobell-transfer and MARMIT m5–m7 are never used for calibration, bin edges or thresholds.
- **Method M1 (primary): Mondrian normalised CV+ by S2 group × moisture-index bin.** Bins: terciles of o × I_P
  over the calibration set, computed per outer fold and separately in each S2 group (6 groups). The item-4 merge
  rule applies (a group with fewer than 150 calibration points is merged into the neighbouring bin of the same S2
  group). β as in item 11, on this calibration set. A test spectrum is assigned to a bin by its own index value.
- **Method M2 (secondary, reported only): index in the difficulty model.** Score = |z − μ| / ((σ̂ + β)·exp(γ·(o·I_P
  − mean))), with γ fitted per outer fold and S2 group by least squares of log(|z − μ|/(σ̂ + β)) on o·I_P over the
  calibration set; Mondrian by G_S2 (normalised scores with a difficulty estimate: Lei et al. 2018; Papadopoulos
  et al. 2011). M2 cannot replace M1 in the success rule.
- **Evaluation sets** (test plots of the 15 folds; one copy per plot and level):
  E_KM = Kubelka–Munk k1–k4 (**held out; decides success**); E_Lob = Lobell-transfer levels (A3.5; held out;
  decides success only if the data are usable); E_stress = MARMIT m5–m7 (outside the calibrated range; reported);
  E_M = MARMIT m1–m4 (same moisture model as the calibration, other plots; reported, not part of the rule);
  E_obs = as-observed plots.
- **Success rule**, checked for Cu and Zn at 90% (primary) and 80%, for M1 with I_P:
  - (a) *Coverage.* Coverage is computed per index bin (terciles, S2 groups pooled) and per level of E_KM, with the
    CI of A3.1: 12 cells per element and nominal level. Met if the CI contains the nominal level in at least 11 of
    the 12 cells and no cell's coverage is more than 0.05 below nominal. (With 12 cells and 95% CIs, at least one
    miss is expected by chance in about 46% of cases even under perfect calibration: 1 − 0.95¹².) A cell whose CI
    lies above nominal is described as "conservative"; it counts as a miss.
  - (b) *Width.* Mean width in mg/kg relative to the reference method (A3.1): ≤ 1.25× on E_obs and ≤ 2.0× on E_KM
    (mean over k1–k4).
  - **SUCCESS** for an element = (a) and (b) at 90%. The paper may then state that moisture-aware calibration
    restores nominal coverage under an independent moisture model at that width cost. If E_Lob is usable, the same
    rule is applied to it and reported next to E_KM; a claim that covers both needs both.
  - **Otherwise:** reported as a negative or partial result, with the cells that failed. No threshold is changed
    after the results.
- The limits in the rule (11 of 12 cells; 0.05 below nominal; widths 1.25× and 2.0×) are *unsourced* (our choice,
  fixed here). Reference point for the widths: in the S2-group transfer test normalised CV+ needed 1.7× (Cu) and
  1.5× (Zn) the plain CV+ width to restore 90% coverage (results/v0.5/site_shift/table_site_shift.md:36-39).
- Always reported next to M1: the reference method on the same cells (the size of the problem), and M1 with I_P2
  and I_S2 (sensitivity).
- Limitations stated: the 4 states of one calibration plot are not independent, so the finite-sample conformal
  guarantee does not strictly hold for the mixed calibration set (*unsourced*; search: "conformal prediction
  hierarchical / clustered data"); coverage is therefore judged empirically on held-out plots. The as-observed
  plots already carry unknown field moisture; the simulation adds water on top of it.

**A3.4 "Too wet to trust" flag.**

- **Fixed level:** a spectrum is too wet to trust when the reference method's 90% interval is expected to cover
  less than **0.80** (nominal − 0.10).
- **Threshold τ, set on MARMIT only** (per outer fold and S2 group; the calibration set of A3.3): each calibration
  point is marked covered if its out-of-fold normalised score is at most the reference method's 90% quantile for
  its S2 group (computed from the as-observed scores). The points are sorted by o × I_P into 10 equal-count bins.
  τ = the lower edge of the first bin from which this bin and every wetter bin has coverage < 0.80. If there is no
  such bin, no flag is set in that fold and group (τ = +∞), and this is reported.
- **Check on held-out moisture** (E_KM, E_Lob if usable; E_stress reported): test copies with o × I_P ≥ τ are
  flagged. The flag **passes** on a moisture model if, at every level, (i) the reference method's 90% coverage on
  the unflagged copies is ≥ 0.85, and (ii) wherever at least 50 copies are flagged, their coverage is at least
  0.05 below that of the unflagged copies.
- **Flag rate on the as-observed plots: descriptive only.** The share of as-observed test plots that are flagged
  is reported per S2 group and overall. It is not a pass/fail criterion.
- Reported: τ per fold, flag rate and coverage (with CI) of flagged and unflagged copies per level and model, for
  Cu and Zn; the same with I_P2 and I_S2.
- The levels 0.80 (trigger), 0.85 (unflagged coverage) and 0.05 (gap) are *unsourced* (our choice, fixed here).

**A3.5 Lobell & Asner (2002) tests.** Data: the `Lobell_2002` database (four soils, spectra at measured SMC;
A2.4).

**Permission** (A2.4 data status: no licence in the repository): obtained by email from Prof. Stéphane Jacquemoud
(Université Paris Cité / IPGP, MARMIT co-author) on 10 Nov 2026, in reply to the user's request of 9 Nov 2026
(personal communication, S. Jacquemoud, 10 Nov 2026). He wrote that they have the original authors' permission to
share the soil spectra databases in the MARMIT repository and that we are free to download and use them.
Conditions: none stated. Our own commitments from the request still apply: non-commercial research use; cite
Bablet et al. 2018, Dupiau et al. 2022 and Lobell & Asner 2002; do not commit or redistribute the data. The email
is kept privately by the user and is not in the repository.

The files are downloaded and opened only after this amendment is committed and tagged, into a git-ignored folder;
the source URL, download date and SHA-256 are recorded in runs/RUNS.md. Units of SMC are checked against the file
(A2.4). "Driest" = each soil's spectrum at its lowest measured SMC (it need not be oven-dry; the value is
reported).

*S2 bands for laboratory spectra (used here, in A3.2 V3 and in A3.6):* the official Sentinel-2 spectral response
functions, as registered in A2.9. Source: ESA, "Sentinel-2 Spectral Response Functions 2024",
COPE-GSEG-EOPG-TN-15-0007, version 4.0 (xlsx; SentiWiki S2 Documents,
https://sentiwiki.copernicus.eu/web/s2-documents). The file is downloaded after this amendment is tagged, for this
use only. It is not committed or redistributed (SentiWiki terms as read on 2026-11-11: non-commercial use,
download and copy allowed, no redistribution), and its version and SHA-256 are recorded in runs/RUNS.md. A band
value is the response-weighted mean of the laboratory spectrum on the file's wavelength grid. The S2A responses
are used; S2B is run as a sensitivity check (HYPERVIEW2 does not say which unit acquired the data).

- **(a) Fit error of the two moisture models vs measured moisture.** For each soil and each wet spectrum, with the
  soil's driest spectrum as R_d: MARMIT fitted by least squares over (L, ε), L ∈ [0, 1 mm], ε ∈ [0, 1];
  Kubelka–Munk over w ∈ [0, 1 cm] (a fit at a bound is flagged). Report: RMSE in reflectance units per spectrum
  against SMC, on the file's own wavelength grid (400–2500 nm) and on the PRISMA bands the main model uses; the
  fitted L·ε and w against SMC (Spearman ρ per soil); which model fits better (paired, per spectrum). Descriptive;
  no threshold. This shows how far each simulated moisture model is from measured wet soil, and where (at which
  SMC) it breaks down.
- **(b) Prediction drift vs moisture for the same soil (no labels needed).** Models: the main model B,
  augmentation only, winner + CLR, winner + SG derivative (the four models of A3.8a), as trained on HYPERVIEW2 in
  grouped CV (repeat 0, the five saved fold models). Two routes:
  - *direct:* the laboratory spectra, resampled to the 230 PRISMA centres (A1.4 rule) and to the 12 S2 bands
    (response functions, above), are given to the models;
  - *transfer:* the Lobell-transfer model of A2.4 (per-wavelength exponential fit, applied to the HYPERVIEW2 plots
    as a relative change; levels SMC 5, 9, 16, 23 vol%), which keeps the inputs inside the models' training domain
    and allows error and coverage to be measured (E_Lob in A3.3–A3.4, and a row in A3.1).

  Drift D(SMC) = log prediction at SMC − log prediction at the driest state of the same soil (direct) or of the
  same plot (transfer), averaged over the five fold models; reported as percent change, per soil, against SMC, for
  Cu and Zn. Summary per model: D at the measured SMC nearest 23 vol%, the largest |D| up to 23 vol% and over the
  whole measured range. **Only drift is reported. The predicted mg/kg values for the laboratory soils are not
  reported or interpreted.**
- **(c) Interval width vs moisture.** For the main model: the width of the reference method's and of M1's 90%
  interval (target space), relative to the driest state, against SMC; both routes.
- **Lab-vs-satellite limitation, stated with every Lobell & Asner result:** these are laboratory spectra of four
  sieved soil samples under a lamp, with no atmosphere, no mixed pixels, no residue or roughness, and none of them
  from the HYPERVIEW2 region. A model trained on satellite plot means is applied far outside its training domain
  in the direct route, so absolute predictions are meaningless and only the change with moisture is read. In the
  transfer route the moisture response of four soils is assumed to hold for other soils (*unsourced*, our choice,
  A2.4). The S2 input is synthetic in both routes. Four soils cannot show how drift varies between soil types.
- Fits: none. All Lobell & Asner predictions are made with the saved fitted models (A3.0 (h), A3.8a).

**A3.6 LUCAS lab ceiling: details added to A2.9.** A2.9 stays as registered; A3 adds:

- **Data handling.** Raw LUCAS files stay in data/LUCAS/ (git-ignored: `.gitignore` excludes `data/`), are never
  committed or redistributed, and are used only under A1.2 (the user's written confirmation of the JRC licence).
  They are opened only after this amendment is committed and tagged. The SHA-256, size and name of every LUCAS file
  are recorded in the run's config.json before the file is parsed. Published outputs contain only aggregate
  metrics and figures: no per-sample value, point id or coordinate.
- **Join rate.** Join by LUCAS point id (and survey year where the file gives it; A2.9). Reported: surface samples
  with a VisNIR spectrum; heavy-metal rows; joined samples; join rate from both sides; rows lost to each filter.
  The analysis runs only if at least 1,000 joined samples remain. If fewer than 80% of the heavy-metal rows are
  joined, the Cu and Zn distributions of joined and unjoined rows are compared (quantiles, two-sample KS statistic)
  and the ceiling is described as holding for the joined subset only.
- **Resampling.** PRISMA-like: the 230 PRISMA centres with the A1.4 FWHM rule; the model inputs are then the 180
  bands of the main model's Cu and Zn input (A3.0). S2-like: the Sentinel-2 spectral response functions, as
  registered in A2.9 (the file and its handling: A3.5).
- **Grouped CV** by location (coordinates rounded to 0.01°), 5 folds, as in A2.9; the number of groups and the
  largest group are reported.
- **Extraction mismatch, stated in the table caption and the text:** LUCAS Cu and Zn are aqua regia
  (pseudo-total) values; the HYPERVIEW2 labels are Mehlich-3 (extractable; organisers, pers. comm., A2.9). The two
  are different quantities, so the LUCAS result is a reference for *predictability from dry laboratory spectra at
  PRISMA and S2 bands*, not a like-for-like ceiling. The extraction method is checked against the file's
  documentation and corrected here by a dated note if it differs.
- Citation: as the file's documentation asks (A2.9); candidate references, to be confirmed against it: Tóth et
  al. 2016a, 2016b.

**A3.7 Reliance analysis ("why"), at prediction time on held-out folds.**

*Can the units saved before A3 do this without a refit? No.* They hold arrays only (predictions, σ̂, band picks,
k and hyperparameters; run_conformal.py:134-144, run_v06_a2.py:129-133): no fitted estimator and not even the
RFE-selected columns, so no new input can be predicted. The reliance predictions are therefore made with the
saved fitted models of the 15 full main-model fits (A3.0 (h)); no additional fit.

*Zones, fixed here.* The 13 zones of the v0.7 table (edges from hv2bench/scripts/analysis_v07.py:265-283; the two
removed water windows contain no input band), restricted to the 180 bands of the main model, plus two S2 zones.
Zones are identified by wavelength range only.

| Zone | nm | Input bands | Zone | nm | Input bands |
|---|---|---|---|---|---|
| Z1 | 400–700 | 37 | Z8 | 1758–1808 | 3 (139–141, to 1784 nm; 142–143 removed by A3.0) |
| Z2 | 700–850 | 14 | Z9 | 2040–2090 | 6 |
| Z3 | 850–950 | 10 | Z10 | 2090–2120 | 4 |
| Z4 | 950–1273 | 31 | Z11 | 2120–2260 | 17 |
| Z5 | 1273–1323 | 5 | Z12 | 2260–2400 | 20 |
| Z6 | 1518–1568 | 5 | Z13 | 2400–2500 | 9 (217–225, to 2463 nm; 226–229 removed by A3.0) |
| Z7 | 1568–1758 | 19 | S2-VNIR / S2-SWIR | B01–B09 / B11–B12 | 10 / 2 |

- **(a) Permutation importance per zone** (Breiman 2001; grouped form, Gregorutti et al. 2015). In each test fold
  the values of all bands of one zone are permuted jointly across plots (one permutation for the whole zone, so
  the zone keeps its own spectral shape), **within S2 group**; the fitted model predicts the permuted inputs
  (through its PCA blocks and raw-band picks, unchanged). 10 permutations per zone and fold (seed 110000 + 100 r +
  f). Importance = nMSE(permuted) − nMSE(as observed), mean over permutations, then mean ± SD over the 15 folds,
  for Cu and Zn. Secondary: the same with permutation across all test plots. A zone is called **relied on** if
  the mean importance is ≥ 0.02 (the item-9 tie band).
- **(b) Zone-wise wet perturbation.** MARMIT at m4 (and m2) is applied to the bands of one zone only; all other
  bands stay as observed. Per zone: the change in prediction (mean and mean absolute change of the log prediction)
  and the change in error (Δ nMSE), mean ± SD over the 15 folds. A zone is called **moisture-sensitive** if
  Δ nMSE ≥ 0.02 at m4. The sum of the single-zone Δ nMSE is reported next to the Δ nMSE of the whole-spectrum m4
  copy (interaction). This is an attribution device, not a physical state: real moisture changes all bands at
  once.
- **Reading:** "when and why" = the zones that are both relied on (a) and moisture-sensitive (b). Reported per S2
  group as well.
- The v0.7 pick-frequency table stays **descriptive**: it shows which bands correlate with the label in a
  training fold of the v0.4.1 winner, not what the fitted model relies on. It is not used as evidence of reliance.
- **Band-to-feature labels stay out of paper tables and figures until verified.** A zone gets a feature name
  (organic matter, Fe oxides, Al–OH clay, carbonate, water) in a paper table or figure only after the assignment
  has been checked against the cited paper itself, with the page, table or figure recorded in
  docs/band_assignments.md. A label that is not verified is left out and the zone is shown by its wavelength
  range. This also applies to the "known feature" column of the v0.7 pick table (T35) and to the zone names in its
  figure (F13). Status on 2026-11-12:

  | Assignment | Status |
  |---|---|
  | Liquid-water absorption at 1440 and 1930 nm (weaker at 970, 1200 nm) | verified: MARMIT thesis p. 22; Fabre et al. 2015, section 3.1 |
  | NSMI and NINSOL wavelengths and their relation to the atmospheric windows | verified: thesis pp. 29, 75; Fabre et al. 2015, section 3.1 |
  | Organic matter in the visible; Fe oxides 480–550 and ~900 nm; Al–OH clay ~2200 nm; carbonate ~2340 nm | **not verified** (the v0.7 table quoted them from memory of Viscarra Rossel & Behrens 2010, Stenberg et al. 2010, Ben-Dor et al. 1997, Clark et al. 1990; these papers were not available to re-read) |

**A3.8 The A2 moisture table, re-registered as descriptive; the cross-sensor test, not run.** Both were inside
A2.6, which ran only on SUCCESS.

- **(a) A2 moisture table under the A3.0 band set, all three repeats.** **This is descriptive. It does not reopen
  the A2 verdict:** the pilot result (NOT SUCCESS; "A2 outcome") rests on the registered pilot (repeat 0, comparator
  = winner without zero bands) and stays as recorded. Nothing here can support a claim for a proposed model.
  - Models, all on the A3.0 band set, Cu and Zn only (A3.0 (g)):
    - comparator = the main model B (its 15 full fits, A3.0 (h); no separate fit);
    - augmentation only (A2.4 definition, with the A3.0 band list in place of the zero bands; wet-copy seeds
      60000 + 100 r + f);
    - winner + CLR and winner + SG derivative (A2.4 definitions, unchanged: these transforms already set every
      band of the audit list to zero, features_invariant.py:69-84, so the rule changes none of their inputs).
  - Design: grouped 5×3 (cv.repeated_folds(groups, 5, 3, 0)), 15 folds per model, 45 new fits. Each unit stores
    its predictions as observed, under MARMIT m1–m7 and under Kubelka–Munk k1–k4. The repeat-0 fitted models are
    saved (for A3.5 (b)). New folder; no earlier unit is overwritten. EPO + augmentation and EPO only are not
    repeated (not eligible in the pilot).
  - Stop rule: the repeat-0 units of winner + CLR and winner + SG derivative must reproduce the saved pilot units
    (A3.0 (g)); else stop and report.
  - Report, over 15 folds, **per held-out moisture model, never averaged across the two**: (i) MARMIT m5–m6;
    (ii) Kubelka–Munk k1–k4. For each moisture model:
    - each model's change in (Cu + Zn)/2 nMSE vs its own as-observed predictions, per level and as the mean over
      that moisture model's levels, mean ± SD over the folds;
    - **each model's difference from the comparator** in that change: per fold, d = change(model) −
      change(comparator); reported as the mean of d over the 15 folds with the two-sided 95% interval of the
      corrected resampled t-test (Nadeau & Bengio 2003; n_test/n_train = 0.25; 14 degrees of freedom), per level
      and for the mean over the levels. **Descriptive only:** no test decision, no multiplicity correction, and
      no claim is attached to an interval that excludes zero.

    Also: as-observed Cu and Zn nMSE per model. MARMIT m1–m4 are shown for context; for augmentation only they
    lie inside its training range and are marked so.
  - The averaged loss, the reduction and D of A2.5 are **not** recomputed under the A3.0 band set. The registered
    pilot table (repeat 0) stays in the paper as it is.
- **(b) Cross-sensor test (EnMAP, Sentinel-2, Landsat-9; A2.6 design): not run.** User's decision of 12 Nov 2026.
  Reasons recorded:
  - Sentinel-2 (12 bands) and Landsat-9 have too few bands for the winner's PRISMA block (20 PCA components and 7
    band picks at least 6 bands apart; models_classical.py:310-311, :328-329, :356). The model would need other
    rules for these sensors, so the result would not be a test of the same model.
  - EnMAP: no stand-alone official response-function file was found (checked 2026-11-11). The table in the
    EnMAP-Box documentation has 177 bands (460–2409 nm) and does not match the 224-band operational configuration;
    the official centres and FWHMs need an EnMAP product.
  - PRISMA bands are no finer than EnMAP's, so an "EnMAP-like" input would be an interpolation: it would show the
    effect of band positions only, not of another sensor's noise, calibration or atmosphere.
  - It is not needed for the central research question above.

  No response file is downloaded for a cross-sensor test. The Sentinel-2 response file of A3.5 is used only to
  bring laboratory spectra to the S2 bands (A3.2 V3, A3.5, A3.6); no model is refitted on another sensor's bands.
  **Future work:** transfer to other sensors, tested with official response functions or, better, with real
  acquisitions of the other sensor.

**A3.9 Order and estimated cost.** Order: (0) the exact-match tests of A3.0 (g) → (1) the B refit and the A2
moisture table, in one launch (main-model full fits first, then the A3.8a models, then the inner fits) → (2)
A3.1–A3.4, assembled from the saved outputs → (3) A3.5 Lobell & Asner → (4) A3.7 reliance → (5) A3.6 LUCAS, when
the file is provided. A later item never waits for data that an earlier item lacks. No fit starts before the
user's go-ahead. The Lobell_2002 data and the Sentinel-2 response file are downloaded once the tag exists
(A3.5); the Lobell & Asner tests start only on the user's word.

Estimates (run 20261112_100007_a3prep_ESTB; results/v0.8/prep/estimates_b/20261112_100006/table.md; 4 workers at
n_jobs 6; from saved unit times of the A2.3 band set):

| Item | Fits | Wall clock, Cu and Zn only | Wall clock if all six elements must be fitted |
|---|---|---|---|
| Exact-match tests (two fits, side by side) | 2 | 0.3 h | 1.0 h |
| B refit: 15 full + 75 inner fits | 90 | 2.4 h | 7.2 h |
| A2 moisture table: augmentation only, + CLR, + SG derivative, 3 repeats | 45 | 2.2 h | 6.5 h |
| B refit + A2 moisture table | 135 | 4.6 h | 13.8 h |

- *Unverified:* the Cu-and-Zn-only column assumes equal fit time per element (2 of 6); the test fits measure it.
  Not in these numbers: per-tree SD under 12 conditions and writing the fitted models.
- Disk: the saved fitted models take at most 227 GB (upper bound, uncompressed, same table); 968 GB were free on
  2026-11-12. The size is measured on the test fits; if it projects to more than 400 GB, stop and report.
- A3.1–A3.7 need predictions only (saved models); A3.6: A2.9 estimate (0.2–1.3 h).

All runs are logged (runs/<timestamp>_<name>/, one line in runs/RUNS.md), resumable unit by unit, and write to new
folders; no earlier output is overwritten.

**References added by A3** (DOIs checked against Crossref on 2026-11-11, reports/web_cache/refs/; "content read"
is said only where the paper or thesis text was read for the point cited):

- Haubrock, Chabrillat, Lemmnitz, Kaufmann (2008). Surface soil moisture quantification models from reflectance
  data under field conditions. *Int. J. Remote Sens.* https://doi.org/10.1080/01431160701294695 (NSMI; closed
  access, not read: formula taken from the MARMIT thesis, p. 29, and Fabre et al. 2015)
- Fabre, Briottet, Lesaignoux (2015). Estimation of soil moisture content from the spectral reflectance of bare
  soils in the 0.4–2.5 µm domain. *Sensors* 15(2):3262–3281. https://doi.org/10.3390/s150203262 (NINSOL, NINSON,
  NSMI and the atmosphere; open access, content read: reports/web_cache/pmc_ncbi_nlm_nih_gov_articles_PMC4367358.txt)
- Oltra-Carrió et al. (2015). Improvement of soil moisture retrieval from hyperspectral VNIR-SWIR data using clay
  content information. *Remote Sens.* https://doi.org/10.3390/rs70303184 (clay dependence of NINSOL; title
  checked, content not read)
- Sadeghi et al. (2017). The optical trapezoid model. *Remote Sens. Environ.*
  https://doi.org/10.1016/j.rse.2017.05.041 (Sentinel-2 SWIR and soil moisture; title checked, content not read)
- Papadopoulos, Vovk, Gammerman (2011). Regression conformal prediction with nearest neighbours. *JAIR*.
  https://doi.org/10.1613/jair.3198 (normalised scores with a difficulty estimate; title checked)
- Breiman (2001). Random forests. *Machine Learning*. https://doi.org/10.1023/A:1010933404324 (permutation
  importance)
- Gregorutti, Michel, Saint-Pierre (2015). Grouped variable importance with random forests and application to
  multiple functional data analysis. *Comput. Stat. Data Anal.* https://doi.org/10.1016/j.csda.2015.04.002
- ESA (2024). Sentinel-2 Spectral Response Functions, COPE-GSEG-EOPG-TN-15-0007, v4.0.
  https://sentiwiki.copernicus.eu/web/s2-documents (listing checked 2026-11-11; file downloaded after the tag,
  version and SHA-256 in runs/RUNS.md)
- Dupiau, Jacquemoud, Briottet et al. (2022). MARMIT-2: An improved version of the MARMIT model to predict soil
  reflectance as a function of surface water content in the solar domain. *Remote Sens. Environ.*
  https://doi.org/10.1016/j.rse.2022.112951 (cited for the MARMIT repository databases, as committed in the
  permission request; DOI checked against Crossref on 2026-11-12; co-author list beyond the first author from
  memory, *unverified*; content not read)
- S. Jacquemoud, personal communication (email), 10 Nov 2026: permission to download and use the soil spectra
  databases of the MARMIT repository (A3.5).
- Tóth, Hermann, Szatmári, Pásztor (2016a). Maps of heavy metals in the soils of the European Union and proposed
  priority areas for detailed assessment. *Sci. Total Environ.* https://doi.org/10.1016/j.scitotenv.2016.05.115;
  Tóth, Hermann, Da Silva, Montanarella (2016b). Heavy metals in agricultural soils of the European Union with
  implications for food safety. *Environ. Int.* https://doi.org/10.1016/j.envint.2015.12.017 (LUCAS heavy metals;
  titles checked; co-author lists from memory, *unverified*; to be replaced by the citation the file asks for)
- Bablet (2018), Lobell & Asner (2002), Clopper & Pearson (1934), Vovk (2013), Lei et al. (2018), Nadeau & Bengio
  (2003): already listed.

### A3 outcome, part 1 (note added 2026-11-13, after the first A3 runs; additions only, nothing above is changed)

Results of A3.0 (f), A3.8 (a), A3.1, the simulated part of A3.2, A3.3 and A3.4. All come from the saved units and
fitted models of the one B refit (runs/20261112_1038*_v08_a3_fit_w1 to w4); nothing was refitted. Code:
hv2bench/scripts/analysis_v08_a3.py (commits b52c543, 3c7eea6). Still open and not in this note: A3.0 (h) budget
curve, A3.2 V3, A3.5, A3.6, A3.7 and the Lobell-transfer set E_Lob of A3.1, A3.3 and A3.4.

| Item | Source table | Run |
|---|---|---|
| A3.0 (f), A3.8 (a) | results/v0.8/a3/analysis/tables/20261112_155401/table.md | runs/20261112_155359_v08_a3_tables |
| A3.1 | results/v0.8/a3/analysis/coverage/20261112_155404/table.md | runs/20261112_155402_v08_a3_coverage |
| A3.2 (V1, V2) | results/v0.8/a3/analysis/index/20261112_155439/table.md | runs/20261112_155437_v08_a3_index |
| A3.3, A3.4 | results/v0.8/a3/analysis/calib/20261112_155821/table.md | runs/20261112_155820_v08_a3_calib |

**A3.0 (f) Accuracy of the main model B: unchanged by the band rule.** Grouped 5×3, 15 folds, nMSE mean ± SD.

| Model | PRISMA bands | Cu | Zn |
|---|---|---|---|
| v0.4.1 winner | 186 | 0.538 ± 0.032 | 0.374 ± 0.031 |
| A: zero bands removed | 183 | 0.534 ± 0.035 | 0.377 ± 0.030 |
| **B: rule applied (main model)** | 180 | 0.534 ± 0.032 | 0.372 ± 0.029 |

Mean fold difference with the two-sided 95% Nadeau–Bengio interval: B − v0.4.1 winner Cu −0.004 [−0.018, +0.010],
Zn −0.002 [−0.014, +0.010]; B − A Cu +0.000 [−0.010, +0.011], Zn −0.005 [−0.017, +0.008]. Descriptive; B has no
six-element score (A3.0 (g)). The exact-match tests of A3.0 (g) passed before the refit. The 75 saved inner models,
reloaded for A3.3, reproduced their stored predictions (largest difference 3.6e-15 mg/kg).

**A3.8 (a) A2 moisture table under the A3.0 band set (descriptive; the A2 verdict stays NOT SUCCESS).** Change in
(Cu + Zn)/2 nMSE against the same model's as-observed value, mean over the levels of each held-out moisture model,
mean ± SD over 15 folds; difference from B with the 95% Nadeau–Bengio interval.

| Model | As observed, Cu / Zn | MARMIT m5–m6: change | difference from B | Kubelka–Munk k1–k4: change | difference from B |
|---|---|---|---|---|---|
| B (comparator) | 0.534 / 0.372 | 0.536 ± 0.047 | – | 0.466 ± 0.029 | – |
| augmentation only | 0.558 / 0.401 | 0.351 ± 0.031 | −0.185 [−0.246, −0.123] | 0.397 ± 0.031 | −0.069 [−0.098, −0.040] |
| winner + CLR | 0.581 / 0.423 | 0.619 ± 0.101 | +0.083 [−0.062, +0.228] | 0.372 ± 0.029 | −0.094 [−0.132, −0.056] |
| winner + SG derivative | 0.551 / 0.395 | 0.523 ± 0.047 | −0.013 [−0.072, +0.046] | 0.407 ± 0.055 | −0.059 [−0.115, −0.003] |

The two held-out moisture models still rank the methods differently, as in the pilot: augmentation only changes
least under MARMIT m5–m6, winner + CLR changes least under Kubelka–Munk. No claim is attached to any interval.

**A3.1 Coverage under simulated moisture.** Intervals calibrated on the as-observed plots; 1,876 plots per repeat
and level; coverage with the mean per-repeat Clopper–Pearson 95% interval. "Below" / "above" = the CI lies below /
above the nominal level.

*Reference method (Mondrian normalised CV+, G_S2), 90%, range of the coverage over the levels:*

| Element | As observed | MARMIT m1–m4 | MARMIT m5–m7 | Kubelka–Munk k1–k4 | Width at m4 / k4 (× as observed) |
|---|---|---|---|---|---|
| Cu, overall | 0.910 | 0.891–0.909, none below | 0.919–0.923, all above | 0.894–0.902, none below | 1.49× / 1.52× |
| Zn, overall | 0.910 | 0.876–0.892, m1 and m2 below | 0.902–0.907, none below | 0.873–0.903, k1 and k2 below | 1.63× / 1.67× |

*The same, split by S2 group. The overall figures hide two opposite errors:*

| Element | S2 group | As observed | MARMIT m1–m7 | Kubelka–Munk k1–k4 | Largest width (× as observed) |
|---|---|---|---|---|---|
| Cu | full-mask (1,502 plots) | 0.909 | 0.879–0.913; below at m1, m2 | 0.878–0.888; below at k1, k3, k4 | 1.60× |
| Cu | one-pixel (374 plots) | 0.914 | 0.939–0.963; above at every level | 0.947–0.961; above at every level | 1.64× |
| Zn | full-mask | 0.911 | 0.851–0.890; below at m1–m5 | 0.855–0.885; below at k1–k3 | 1.62× |
| Zn | one-pixel | 0.907 | 0.971–0.978; above at every level | 0.947–0.977; above at every level | 2.36× |

- In the full-mask group the reference method under-covers when the input is wet (lowest: Zn 0.851 at m2). In the
  one-pixel group it over-covers at every level, with intervals up to 2.4 times as wide for Zn.
- The 80% intervals show the same pattern (Zn under MARMIT: full-mask 0.747–0.796, one-pixel 0.925–0.957).
- Plain CV+ (no per-tree SD in the score) loses coverage at every level: at 90%, overall, Cu 0.773–0.833 and Zn
  0.714–0.802 under MARMIT, Cu 0.773–0.805 and Zn 0.749–0.764 under Kubelka–Munk. All 44 of its overall wet cells
  are below nominal. Of all 528 wet cells (4 methods, 2 nominal levels, 3 subsets, 22 element × level pairs), 278
  are below nominal.
- As registered, this measures the size of an expected drop; no test is attached. Levels are never pooled, and the
  two moisture models are never pooled.

**A3.2 Moisture index, simulated part: the primary index I_P (NINSOL) is not validated.**

| Index | o | V1 within plot (sanity) | V2: Spearman ρ, MARMIT, full-mask / one-pixel | V2: Kubelka–Munk, full-mask / one-pixel | V2 (decisive; needs \|ρ\| ≥ 0.5 in all four) |
|---|---|---|---|---|---|
| I_P (primary) | −1 | fails (Kubelka–Munk: sign o in 93.6% of plots, 67.9% of the one-pixel plots; needs 95%) | −0.952 / −0.303 | −0.960 / −0.197 | **fails** |
| I_P2 (sensitivity) | +1 | holds | +0.813 / +0.410 | +0.940 / +0.645 | **fails** |
| I_S2 (S2 version, sensitivity) | +1 | holds | +0.751 / +0.731 | +0.939 / +0.798 | holds |

- I_P fails V2 in the one-pixel S2 group for both moisture models. By the A3.2 rule its status is **not validated**,
  and V3 cannot change that. I_P2 fails V2 as well (MARMIT, one-pixel group) and is not promoted (A3.2).
- Consequence, as registered: A3.3 and A3.4 were run with I_P and are reported **as exploratory. No success is
  claimed for them**, whatever their rules give.

**A3.3 Moisture-aware calibration: exploratory.** M1 with I_P, calibrated on MARMIT copies only, evaluated on
Kubelka–Munk (E_KM). 90% is the primary level.

| Method | Element | Level | (a) cells whose CI contains nominal (need 11 of 12) | Lowest cell | (b) width × reference, E_obs / E_KM | Rule |
|---|---|---|---|---|---|---|
| M1 with I_P | Cu | 90% | 11 (of 11 non-empty) | 0.898 | 1.008 / 1.001 | met |
| M1 with I_P | Zn | 90% | 9 (two cells above nominal: k3 and k4, wettest bin) | 0.889 | 0.997 / 1.081 | **not met** |
| M1 with I_P | Cu | 80% | 8 | 0.777 | 1.011 / 0.976 | not met |
| M1 with I_P | Zn | 80% | 10 | 0.667 | 0.984 / 1.059 | not met |
| reference method, same cells | Cu / Zn | 90% | 10 / 5 | 0.888 / 0.865 | 1 / 1 | not met / not met |

- Under the rule, Cu is met and Zn is not met at 90%. **Because I_P is not validated, this is an exploratory
  result and no claim of restored coverage is made, for Cu either.**
- Overall on E_KM at 90%, M1 covers Cu 0.901–0.907 and Zn 0.904–0.922 (reference: Cu 0.894–0.902, Zn 0.873–0.903)
  at nearly the same width. M2 and M1 with I_P2 or I_S2 do not meet the rule for either element.

**Reading of the "11 of the 12 cells" rule when a cell is empty (fixed before the real labels were used).** The
rule did not say what to do with a cell that holds no test copy. This happened: wet copies move out of the driest
index bin, so the cell (k4, driest bin) is empty in every repeat, and (k3, driest bin) holds 1.7 copies per repeat
on average. Reading adopted: an empty cell has no CI, so it cannot be one of the cells whose CI contains nominal;
**it counts as a miss**, and the number of non-empty cells is printed. The reading was found in the permuted-label
code check and committed (3c7eea6) before the calibration stage was run on the real labels. It matters for the Cu
row above: 11 of 11 non-empty cells contain nominal, which meets "at least 11 of the 12" only because one miss is
allowed. Had an empty cell made the rule fail outright, Cu would be not met.

**A3.4 "Too wet to trust" flag: no flag is set; exploratory.** In all 15 folds, in both S2 groups, for Cu and Zn
and for each of the three indices, no trailing run of index bins has coverage below 0.80 on the MARMIT calibration
copies, so τ = +∞ everywhere. The reference method's 90% coverage over the whole calibration set (as-observed
plots and copies) is 0.888 (Cu, full-mask), 0.927 (Cu, one-pixel), 0.876 (Zn, full-mask) and 0.947 (Zn,
one-pixel). No test copy and no as-observed plot is flagged (flag rate 0). The registered check then prints
"passes" on E_KM for both elements, but the result is empty: with nothing flagged, condition (ii) never applies
and condition (i) is the overall coverage of A3.1. **No working flag exists and none is claimed.** In these
simulations coverage under the reference method does not fall to the fixed trigger level (nominal − 0.10) as the
index rises.

**Not changed by these results:** every threshold, the main model B, the index roles and the order of A3.9.

### A3 amendment: cell layout of E_Lob for A3.3 and A3.4 (2026-11-13; additions only; tag `prereg-v1-a3-elob`)

A3.3 and A3.4 register that their rules are also applied to the Lobell-transfer set E_Lob "if the data are
usable", but they do not say how the four soils enter the cells. The data are usable (A3.5 run: 4 soils, 41
spectra, none excluded; levels 5, 9, 16 and 23 vol% inside every soil's measured range). This amendment fixes the
layout before the rules are applied to E_Lob. Layout decided by the user on 13 Nov 2026.

**What was known when this was written.** Everything in "A3 outcome, part 1", and the results of the A3.5 run
(runs/20261113_095914_v08_a3_lobell; results/v0.8/a3/analysis/lobell/20261113_095915/table.md). **The coverage of
the 90% interval on the transfer copies had already been seen** for plain CV+, normalised CV+, the reference method
and M1 with I_P: overall, per soil and level (mean over the four soils at 5 / 9 / 16 / 23 vol%: reference Cu
0.877 / 0.893 / 0.912 / 0.916, Zn 0.860 / 0.859 / 0.876 / 0.880; M1 with I_P Cu 0.877 / 0.888 / 0.906 / 0.909, Zn
0.877 / 0.876 / 0.894 / 0.893), with the interval widths. The same run wrote the split by S2 group to a file
(elob_coverage.csv); those rows had not been read. Also known: in A3.4 no flag is set in any fold (τ = +∞), so no
transfer copy can be flagged and the A3.4 check on E_Lob will be empty, as it was on E_KM. **Not known:** coverage
by index bin on E_Lob, the cell counts of rule (a), the width ratios of rule (b) with the soils pooled.

**Status.** I_P is not validated (A3.2 V2). **A3.3 and A3.4 remain exploratory on E_Lob as on E_KM: no success is
claimed, for one set or for both, whatever the rules give.**

**E_Lob.** The transfer copies of the A3.5 run, unchanged: per soil, R/R_d = a + (1 − a)·exp(−c·SMC) fitted per
wavelength (A2.4); factor brought to the PRISMA and S2 bands with the band responses of A3.5; each test plot's
as-observed PRISMA and S2 means (clipped at 0) multiplied by the factor; label unchanged. 4 soils × 4 levels = 16
copies per test plot. Predictions: the saved units of the A3.5 run (results/v0.8/a3/lob_units); no new prediction,
no fit.

**A3.3 on E_Lob.**

- *Cells:* 3 index bins × the four transfer levels (5, 9, 16, 23 vol%) = 12 cells per element and nominal level.
  Bins: the tercile bins of o × I_P with **the same edges as in the Kubelka–Munk run** (per outer fold and S2 group,
  from the MARMIT calibration set of A3.3; a copy is assigned by its own index value; S2 groups pooled in a cell).
  **The four soils are pooled within each level**: a cell holds the copies of all four soils at that level that
  fall into the bin.
- *Coverage and CI:* as in A3.1 and the Kubelka–Munk run (pooled within a repeat, mean over the 3 repeats, mean of
  the per-repeat Clopper–Pearson 95% bounds).
- *Rule (a):* met if the CI contains the nominal level in at least 11 of the 12 cells and no cell's coverage is
  more than 0.05 below nominal. **An empty cell counts as a miss, as for Kubelka–Munk**; the number of non-empty
  cells is printed. A cell whose CI lies above nominal counts as a miss ("conservative").
- *Rule (b):* mean width in mg/kg relative to the reference method: ≤ 1.25× on E_obs (the same number as in the
  Kubelka–Munk run) and ≤ 2.0× on E_Lob, where the E_Lob ratio = (mean over the four levels of the level's mean
  width, soils pooled; M1) / (the same for the reference method).
- *Reported:* M1 with I_P at 90% (primary) and 80%; next to it the reference method on the same cells, M1 with
  I_P2 and I_S2 (each with its own index bins) and M2. Rule = (a) and (b), reported per element next to the E_KM
  result. No threshold is changed.
- **Per-soil results are descriptive only:** the same 12 cells computed for each soil alone are reported (count
  of cells whose CI contains nominal, lowest cell). They are not part of the rule.

**A3.4 on E_Lob.** τ as set in the Kubelka–Munk run (MARMIT calibration copies only). The check is made at each of
the four levels with the four soils pooled: (i) coverage of the unflagged copies ≥ 0.85; (ii) where at least 50
copies are flagged (mean number per repeat), their coverage is at least 0.05 below that of the unflagged copies.
Flag rate and coverage are also reported per soil (descriptive).

**Limitation, stated with the result.** With the soils pooled, each test plot enters a level four times (once per
soil). These copies share the plot's label and as-observed spectrum, so they are not independent and the
Clopper–Pearson intervals are narrower than they should be; rule (a) is therefore harder to meet on E_Lob than on
E_KM (a cell is more easily "below" or "above"). No correction is applied. The lab-vs-satellite limitation of
A3.5 applies: the moisture response of four laboratory soils is assumed to hold for the HYPERVIEW2 plots
(*unsourced*, our choice, A2.4).

### A4 (exploratory; 2026-11-13; additions only; tag `prereg-v1-a4`)

**Shapley attribution of the whole-spectrum moisture effect of the main model B over six band groups.**

**Status: exploratory and descriptive.** A4 has no hypothesis, no threshold and no success criterion. Nothing in it
can support a claim that a band group "causes" the loss of accuracy under moisture, and nothing in it changes the
A3.7 labels, the A3.3 and A3.4 status (exploratory), the main model B or any registered threshold. No new model
family; no fit. Every prediction is made with the saved fitted models of the 15 full B fits (A3.0 (h)).
**Registered before any A4 code exists:** when this section was committed there was no script, function or test
for A4 in the repository (the draft, reports/a4_draft.md, is text only).

**What was known when A4 was written.** Everything in "A3 outcome, part 1", and the later A3 runs that are not yet
in an outcome note: A3.0 (h), A3.5, E_Lob, and the A3.7 reliance analysis
(runs/20261113_110117_v08_a37_reliance; results/v0.8/a3/analysis/reliance/20261113_110119/table.md) with its
top-3 follow-up (runs/20261113_111511_v08_a37_top3). From A3.7:

- every one of the 15 zones passes both 0.02 thresholds for Cu and Zn, so the two labels do not single out a zone;
- the single-zone wet perturbations are far from additive: the 15 single-zone changes in nMSE at m4 sum to 7.25
  (Cu) and 6.19 (Zn), against 0.47 and 0.61 for the whole-spectrum copy;
- under permutation, zones Z4 and Z11 are most often among the top three for Cu, and Z11, Z4 and S2-VNIR for Zn;
  in the one-pixel S2 group the order differs for Zn (Z1 and Z2 lead).

Also known: on the Lobell-transfer copies at 23 vol% the mean absolute change of B's prediction per plot is about
10% (Cu) and 28% (Zn) (runs/20261113_102418_v08_a3_lobdesc). **Not known:** any value of a coalition other than the
empty one, a single A3.7 zone and the whole spectrum; any Shapley value.

**Reason for A4.** A3.7 (b) wets one zone and leaves the rest as observed. B reads its PRISMA input through a PCA
over all 180 bands and its S2 input through a scaler and a PCA over all 12 bands
(hv2bench/hv2bench/models_classical.py:338-341, :346-349), so a spectrum that is wet in one zone only has a shape
these transforms never saw, and the single-zone numbers cannot be added up to the effect of wetting the whole
spectrum. A4 asks a narrower question that does have an additive answer: **how is the whole-spectrum change in
nMSE split between six band groups**, when every order in which the groups could be wetted is given the same
weight. That is the Shapley value (Shapley 1953) of a game whose players are the band groups.

**Attribution is to input regions, not to model features.** Every perturbation is applied to the raw test inputs
(PRISMA patch mean, S2 soil-masked mean) **before** the model's stored S2 scaler and its two stored PCAs, which
are then applied unchanged, as in A3.7. A group's value therefore says how much of the change in error comes from
wetting that wavelength region of the input. It does not say which PCA component, raw band or tree split carries
the effect, and it is not an importance of a model feature.

**A4.1 Groups (players).** Six groups that together hold every input the Cu and Zn models read: the 180 PRISMA
bands of B's input (A3.0) and the 12 S2 bands. Zones as in A3.7.

| Group | A3.7 zones | nm | Input bands |
|---|---|---|---|
| VIS | Z1 | 400–700 | 37 |
| NIR | Z2–Z4 | 700–1273 | 55 |
| SWIR-1 | Z5–Z8 | 1273–1323 and 1518–1808 | 32 |
| SWIR-2 | Z9–Z13 | 2040–2500 (to band 225, 2463 nm) | 56 |
| S2-VNIR | S2-VNIR | B01–B09 | 10 |
| S2-SWIR | S2-SWIR | B11, B12 | 2 |

- The groups follow physical regions of the spectrum: the visible, the near infrared up to the 1400 nm water
  window, the short-wave infrared between the two water windows, the short-wave infrared beyond the 1900 nm
  window, and the same split for Sentinel-2 at 1000 nm. Their edges are A3.7 zone edges.
- **When they were set:** by the user in the request of 13 Nov 2026 that also asked for the A3.7 top-3 table, i.e.
  before that table was computed (first computed in run 20261113_111511_v08_a37_top3). They were set after the
  A3.7 per-zone table had been seen. No result was used to move an edge.
- Groups are identified by wavelength range only; no feature name is attached (A3.7).
- The result depends on the grouping: another split of the same bands gives other values. No second grouping is
  run.

**A4.2 Value of a coalition.** For an outer fold (r, f), an element t (Cu, Zn) and a set S of groups, the columns
of the groups in S are replaced by their wet values and every other column stays as observed; v(S) = nMSE(inputs
with S wet) − nMSE(as observed), nMSE = MSE / MSE of the training-fold mean (item 1), on the test plots of the
fold; v(∅) = 0. Two value functions, never pooled:

- **Primary: MARMIT m4** (L = 0.052 mm, ε = 1), applied to the spectra clipped at 0, exactly as in A3.7 (b) and
  A3.1.
- **Second, descriptive: Lobell-transfer at 23 vol%** (E_Lob; the factors of the A3.5 run, unchanged: the clipped
  as-observed spectrum times the soil's factor). One game per soil (four games per fold); the Shapley values are
  computed per soil and averaged over the four soils (the same as the Shapley value of the averaged game, since
  the value is linear in v). Per-soil values are written to the output. The lab-vs-satellite limitation of A3.5
  applies.

v(all six groups) is the whole-spectrum change of A3.1 / A3.7 (m4) and of the A3.5 run (E_Lob): the 50 PRISMA
bands outside the six groups are not read by the Cu and Zn models, so wetting them changes no prediction (checked,
A4.5). 2⁶ = 64 coalitions per game, 63 of them new predictions; 5 games per fold (m4 and four soils); 15 folds
(grouped 5×3); the full fit of each fold.

**A4.3 Shapley value.** For group i among the n = 6 groups N:

φ_i = Σ over S ⊆ N∖{i} of |S|! (n − |S| − 1)! / n! · [v(S ∪ {i}) − v(S)]

computed exactly from the 64 values (no sampling, no random seed), per fold, element, plot subset and game. By
construction Σ_i φ_i = v(N) (efficiency).

**A4.4 Report** (Cu and Zn; all test plots, S2 full-mask, S2 one-pixel; each value function separately):

- φ_i per group: mean ± sample SD over the 15 folds;
- **share of the total change, free of any denominator:** the same Shapley formula applied to the change in the
  sum of squared errors (mg/kg)² in place of nMSE; share_i = (sum over the 15 folds of φ_i) / (sum over the 15
  folds of v(N)), in percent. The six shares sum to 100%. The range of the per-fold shares is given next to it;
- next to it, the two extreme terms of the same sum: v({i}), the group wetted alone, and v(N) − v(N∖{i}), the
  group wetted last; and v(N);
- the number of folds (of 15) in which each group has the largest φ_i;
- **per S2 group: the A3.7 denominator.** The nMSE of a subset = MSE over the subset's test plots / MSE of the
  training-fold mean (whole training fold) over the same plots. nMSE is a mean over plots divided by a constant,
  so a subset's values are again an exact Shapley split of that subset's whole-spectrum change. The shares above
  do not depend on this choice;
- **squared-error sums:** for every fold, subset, game and coalition the sum of squared errors, the number of
  plots and the denominator are written to the output, so any other normalisation can be computed from them.

No threshold, no "relied on" or "sensitive" label, no ranking rule. A negative φ_i is reported as it is (wetting
that group lowers the error on average over the orders).

**A4.5 Checks (all must hold, else stop and report).**

- *Saved models:* each of the 15 models reproduces its stored as-observed predictions, its stored whole-spectrum
  m4 predictions (all six groups wet) and its stored Lobell-transfer predictions at 23 vol% for each soil (all six
  groups wet); max |difference| ≤ 1e-9 mg/kg (A3.0 (h); results/v0.8/a3/lob_units).
- *Additivity:* per fold, element, subset and game, |Σ_i φ_i − v(N)| ≤ 1e-9 (nMSE), and the same relative to
  v(N) for the squared-error sums. With v(N) tied to the stored units by the first check, the six values sum to
  the whole-spectrum change.
- *Formula:* a unit test on synthetic games, written and run before any real coalition is evaluated: an additive
  game returns each player's own term; a player that changes nothing gets 0; two interchangeable players get equal
  values; the values sum to v(N) for a random game.
- *Agreement with A3.7:* v(N) per fold (m4) equals the whole-spectrum column of the A3.7 interaction table, and
  v({VIS}), v({S2-VNIR}), v({S2-SWIR}) equal the A3.7 (b) values of Z1, S2-VNIR and S2-SWIR (max |difference| ≤
  1e-9).
- *Permuted-label check, before the real labels are used:* the analysis is run once with the labels permuted
  (fixed seed 12345, repeat 0), as for A3.1–A3.7. It must run to the end and pass the additivity check; its numbers
  are not a result. The code is committed before the run on the real labels.

**A4.6 Order, cost and logging.** (1) code and unit test; (2) predictions: 5 × 63 coalitions × about 375 test
plots × 15 saved models, no label used, one resumable file per fold (*estimate, unverified:* about 95 s per fold,
the time of the A3.7 run for a similar number of input variants); (3) permuted-label check; (4) commit; (5) the
analysis. Every run is logged (runs/<timestamp>_<name>/, one line in runs/RUNS.md) and writes to a new folder
under results/v0.8/a4/. No earlier output is overwritten.

**Limitations, stated with every A4 result.**

- An attribution device, not a physical state: a coalition is a spectrum that is wet in some groups and dry in
  others, which does not occur (as in A3.7 (b)). The Shapley value averages over such inputs.
- It attributes the change in *error of this model* to regions of the *input*; it says nothing about which soil
  property or absorption feature is involved, nor which model feature carries the effect.
- Exact for these six groups only; groups differ in size (2 to 56 bands), and the value of a group is not
  divided by its number of bands.
- Two simulated moisture changes at one level each (MARMIT m4; Lobell-transfer 23 vol%), on plots whose own field
  moisture is unknown. They are not pooled and need not agree.
- Fold SDs describe the spread over 15 folds that share plots; no test is attached.

**References added by A4** (DOIs checked against Crossref on 2026-11-13, reports/web_cache/refs/):

- Shapley (1953). A value for n-person games. In *Contributions to the Theory of Games II* (AM-28), pp. 307–317.
  https://doi.org/10.1515/9781400881970-018 (title and DOI checked; page numbers from memory, *unverified*;
  content not read: the formula above is the standard one)
- Štrumbelj, Kononenko (2014). Explaining prediction models and individual predictions with feature
  contributions. *Knowl. Inf. Syst.* https://doi.org/10.1007/s10115-013-0679-x (Shapley values for model
  explanation; title and DOI checked, content not read)
- *Unsourced:* applying the Shapley value to groups of spectral bands with a wet / as-observed switch and the
  change in nMSE as the value. Search terms: "grouped Shapley", "Shapley effects", spectral bands, robustness;
  Owen values; Lundberg & Lee 2017 (SHAP).

### A3 outcome, part 2 (note added 2026-11-13, after the remaining A3 runs and A4; additions only, nothing above is changed)

Results of A3.0 (h), A3.2 V3, A3.5, the Lobell-transfer set E_Lob of A3.3 and A3.4, A3.7 and A4, one analysis that
was not registered, and the outcome of A3.6. All model results come from the saved units and fitted models of the
one B refit and the repeat-0 A3.8a models; nothing was refitted, no threshold and no method was changed. Code:
hv2bench/scripts/analysis_v08_a3b.py (commits 0f40a7d, 8b260b3, 906bdfc, 531a314), analysis_v08_a37.py (ec28f80,
9076876), analysis_v08_a4.py (bef71d8), a36_join.py (71b8ab5). Every analysis that uses the labels was first run
with permuted labels. The code was committed before the run on the real labels for E_Lob, the two A3.5
follow-ups, A3.7, A4 and the post-hoc diagnostic; for A3.0 (h), A3.5 and the top-3 table it was committed just
after the run (deviation 6 under A3.5).

| Item | Source table | Run |
|---|---|---|
| A3.0 (h) budget curve | results/v0.8/a3/analysis/budget/20261113_094430/table.md | runs/20261113_094429_v08_a3_budget |
| A3.5 (a), A3.2 V3, transfer fit | results/v0.8/a3/analysis/lobfit/20261113_094438/table.md | runs/20261113_094436_v08_a3_lobfit |
| A3.5 (b), (c) | results/v0.8/a3/analysis/lobell/20261113_095915/table.md | runs/20261113_095914_v08_a3_lobell |
| A3.5 follow-up (per-plot change) | results/v0.8/a3/analysis/lobdesc/20261113_102420/table.md | runs/20261113_102418_v08_a3_lobdesc |
| A3.5 follow-up (bootstrap) | results/v0.8/a3/analysis/lobboot/20261113_105619/table.md | runs/20261113_105617_v08_a3_lobboot |
| A3.3, A3.4 on E_Lob | results/v0.8/a3/analysis/elob/20261113_102254/table.md | runs/20261113_102253_v08_a3_elob |
| A3.7 | results/v0.8/a3/analysis/reliance/20261113_110119/table.md | runs/20261113_110117_v08_a37_reliance |
| A3.7 follow-up (top 3) | results/v0.8/a3/analysis/top3/20261113_111513/table.md | runs/20261113_111511_v08_a37_top3 |
| A4 | results/v0.8/a4/analysis/shapley/20261113_115607/table.md | runs/20261113_115605_v08_a4_shapley |
| Post-hoc diagnostic (not registered) | results/v0.8/a3/analysis/diag/20261113_120445/table.md | runs/20261113_120444_v08_a3_diag |
| A3.6 file record, inventory, join check | results/v0.8/a36/analysis/{hash/20261113_161249, inventory/20261113_161254, join/20261113_161315}/table.md | runs/20261113_161249_v08_a36_hash, 20261113_161254_v08_a36_inventory, 20261113_161315_v08_a36_join |

**A3.0 (h) Sampling-budget curve of B.** v0.5 Task 5 method, unchanged; as-observed plots; squared error of the
point prediction in target space (log); mean ± SD over the 3 repeats. The same loop on the v0.4.1 intervals
reproduces the published v0.5 files (largest difference 2.2e-16).

| Element | Plots chosen by | Squared error left after testing 20% | Area vs random | AUSE |
|---|---|---|---|---|
| Cu | per-tree SD σ̂ | 0.628 ± 0.006 | 0.0793 ± 0.0028 | 0.428 ± 0.022 |
| Cu | random / oracle | 0.800 / 0.276 | – / 0.2292 | – |
| Zn | per-tree SD σ̂ | 0.560 ± 0.006 | 0.1075 ± 0.0040 | 0.324 ± 0.021 |
| Zn | random / oracle | 0.801 / 0.271 | – / 0.2298 | – |

Ranking the plots by the model's own uncertainty beats random selection and stays far from the oracle. Ranking by
the width of the normalised CV+ or of the reference method's interval gives nearly the same curve (area Cu 0.0806
and 0.0814, Zn 0.1040 and 0.1040). The values are close to those of the v0.4.1 winner (area Cu 0.0799, Zn 0.1038).

**A3.5 Lobell & Asner (2002) tests.** Data as found: 4 soils, 41 spectra, none excluded; 350–2490 nm in 1-nm
steps; SMC in vol% (column SMCv; checked against SMCg × density); the driest spectrum of every soil is at SMC 0, so
(a) has 37 wet spectra. The lab-vs-satellite limitation of A3.5 applies to every result below.

*(a) Fit error against measured moisture (descriptive).* RMSE in reflectance units, median over the wet spectra:

| Grid | MARMIT | Kubelka–Munk | MARMIT fits better |
|---|---|---|---|
| File grid, 400–2490 nm | 0.0168 | 0.0511 | 35 of 37 spectra |
| The 180 PRISMA bands of B | 0.0138 | 0.0522 | 35 of 37 spectra |

MARMIT's error grows with moisture (median 0.0059 up to 10 vol%, 0.0186 above 45 vol%). The fitted water amount
follows the measured SMC within every soil (Spearman ρ of L·ε: 1.000 in each soil, 0.941 pooled; of w: 0.995–1.000,
0.820 pooled). 12 of the 37 MARMIT fits have ε at a bound and 4 have L at a bound; no Kubelka–Munk fit does.
Lobell-transfer fit (A2.4): R² 0.985–0.992 per soil; all four levels (5, 9, 16, 23 vol%) lie inside every soil's
measured range, none skipped.

*A3.2 V3 (measured moisture).* All three indices hold V3: |ρ| ≥ 0.92 with the simulation's sign in all four soils;
pooled ρ: I_P −0.89, I_P2 +0.75, I_S2 +0.70 (S2B responses +0.71). Status under A3.2: **I_P not validated** (V2
failed; part 1); **I_P2 not validated** (V2 failed) and not promoted. **I_S2 holds V2 and V3, so it meets the
registered validation rule. Its registered role is "S2 version (sensitivity)", and it keeps that role: it is not
promoted to primary, A3.3 and A3.4 stay exploratory, and no success is claimed with it.**

*(b) Prediction drift (no label used).* Percent change of the prediction against the driest state.

| Model | Direct route, largest \|D\| over the whole range, Cu / Zn (largest of the four soils) | Transfer route, D at 23 vol%, Cu / Zn (mean of the four soils) | Transfer route, mean \|change\| per plot at 23 vol%, Cu / Zn (follow-up) |
|---|---|---|---|
| B (main model) | 7.5 / 20.0 | +3.7 / −2.4 | 9.8 / 28.5 |
| augmentation only | 8.0 / 20.6 | +8.6 / +8.3 | 11.3 / 25.3 |
| winner + CLR | 6.6 / 16.0 | +4.3 / +6.9 | 8.6 / 20.3 |
| winner + SG derivative | 10.1 / 13.6 | +4.8 / +3.2 | 10.1 / 27.1 |

No model is clearly steadier than B. The mean drift over plots hides most of the change: per plot, B's Zn
prediction moves by about 28% on average at 23 vol% while the mean moves by −2.4%. The predicted mg/kg values for
the laboratory soils are not reported.

*(c) Width of the 90% interval against moisture (B; target space).* Transfer route at 23 vol%, relative to the same
plots as observed, mean of the four soils: plain CV+ 1.01× (Cu) and 1.02× (Zn); normalised CV+ 1.62× and 1.75×;
reference method 1.62× and 1.75×; M1 with I_P 1.56× and 1.84×. Direct route, reference method, range over all
soils and levels: Cu 0.88–1.10×, Zn 0.94–1.39×; plain CV+ 0.98–1.03×. Plain CV+ intervals do not widen when the
input is wet, and its 90% coverage on the transfer copies falls to 0.717–0.756 (Cu) and 0.685–0.709 (Zn); the
reference method covers 0.877–0.916 (Cu) and 0.859–0.880 (Zn) (mean of the four soils per level; descriptive).

*Deviations from the registered text of A3.5 and how the runs were made:*

1. **Fit range.** A3.5 (a) names the file's grid as 400–2500 nm. The file runs from 350 to 2490 nm. The model fits
   use **400–2490 nm**: the water tables start at 400 nm and the file ends at 2490 nm. The transfer fit uses the
   whole file grid (350–2490 nm). Reading written in the module docstring before the run.
2. **Methods in (c).** Registered: the reference method and M1. Reported: **four** methods, with plain CV+ and
   normalised CV+ added at the user's request of 13 Nov 2026, before the run.
3. **What the permuted-label check showed first.** The drift of (b) uses no label, so the permuted-label check
   (runs/20261113_095816_v08_a3_smoke_lobell) already printed the real drift values (its drift files are
   byte-identical to those of the real run). The width table of (c) was also first seen in that check, with
   intervals calibrated on permuted labels; those width values differ from the real ones. No code or reading was
   changed between the check and the real run.
4. **S2 group of a laboratory spectrum.** The reference method and M1 need an S2 group, and a laboratory spectrum
   has none (the registered text is silent). Reading adopted before the run: both are computed under each S2
   group's calibration and both are shown.
5. **Code.** `calib_fold` in analysis_v08_a3.py received two optional arguments (`conds`, `hook`) so that the
   transfer levels can be passed through the A3.3 code; the as-observed intervals are unchanged (largest
   difference from the A3.1 and A3.3 runs: 0). `openpyxl` 3.1.5 was added to the environment (requirements.txt) to
   read the Sentinel-2 response workbook.
6. **Commit order.** The project's practice is to commit analysis code before it is run on the real labels. For
   three runs the commit came after the run: the budget curve (run 09:44), the A3.5 fits and the A3.5 drift and
   width run (09:44 and 09:59) were made from analysis_v08_a3b.py before its first commit (0f40a7d, 10:01:24),
   and the top-3 table (run 11:15:11) before commit 9076876 (11:15:25). Their tables carry the hash of the
   previous commit, so git cannot show that the committed file is byte for byte the file that was run. The
   permuted-label checks were run first in each case.

   *Check of deviation 6 (added later on 2026-11-13; additions only).* The four analyses were run again from the
   committed code (repository at commit 80e4805; analysis_v08_a3b.py as of 531a314, analysis_v08_a37.py as of
   9076876), from the saved units and predictions only, into new run folders; no model of the paper was refitted
   and no threshold or method was changed:

   | Analysis | Original run | Re-run | Data tables compared | Byte-identical | Largest difference |
   |---|---|---|---|---|---|
   | A3.0 (h) budget curve | runs/20261113_094429_v08_a3_budget | runs/20261113_173034_v08_a3_budget | 2 (and the figure) | 2 (and the figure) | 0 |
   | A3.5 (a), V3 (lobfit) | runs/20261113_094436_v08_a3_lobfit | runs/20261113_173044_v08_a3_lobfit | 8 | 8 | 0 |
   | A3.5 (b), (c) (lobell) | runs/20261113_095914_v08_a3_lobell | runs/20261113_173100_v08_a3_lobell | 10 | 10 | 0 |
   | A3.7 top-3 table | runs/20261113_111511_v08_a37_top3 | runs/20261113_173416_v08_a37_top3 | 1 | 1 | 0 |

   **Largest difference from the original outputs: 0.** All 21 data tables (CSV, parquet, npz) and the budget
   figure have the same SHA-256 as the originals. The only lines that differ are the line of each table.md that
   carries the git hash and the run-specific fields of meta.json (time, folder, git hash). Comparison:
   runs/20261113_173537_v08_dev6_compare (results/v0.8/dev6/analysis/compare/20261113_173537; code
   hv2bench/scripts/compare_outputs.py, committed in 6087b73 before the comparison was run). Limits of this check:
   (i) it shows that the committed code gives the original outputs; it cannot show that the file run in the
   morning was byte for byte the committed file, so deviation 6 stands as a deviation of procedure. (ii) The
   lobell stage was restructured in commit 8b260b3 (10:22:52; the loop over folds moved into a function); the
   re-run used that later version and gives the same outputs. (iii) lobfit fits the MARMIT and Kubelka–Munk
   parameters to the laboratory spectra, as registered in A3.5 (a); it reads no label and no prediction. (iv) The
   top-3 launcher repeats its permuted-label check first (runs/20261113_173414_v08_a37_smoke_top3). (v) The
   re-runs of lobfit, lobell and top-3 record an uncommitted change: only runs/RUNS.md, which held the lines of
   the re-runs before it; no code file was modified (the budget re-run records a clean tree). (vi) The comparison
   counts one text cell of a_fit_summary.csv as different although the file is byte-identical: the cell is empty
   in both files and the script counts two empty text cells as unequal.

*A3.5 follow-up (descriptive, not registered as a test).* (i) Mean absolute change per plot: last column of the
table above. (ii) Bootstrap intervals for the 90% coverage per S2 group on the transfer copies (plots resampled
within S2 group, 2,000 resamples, seed 130000; a plot's four soil copies and three repeats stay together).
Reference method, 5 / 9 / 16 / 23 vol%:

| Element | S2 group | As observed | Coverage on the transfer copies | Against 0.90 |
|---|---|---|---|---|
| Cu | full-mask (1,502) | 0.909 | 0.859 / 0.878 / 0.901 / 0.905 | below at 5 and 9 vol% |
| Cu | one-pixel (374) | 0.914 | 0.949 / 0.951 / 0.959 / 0.963 | above at every level |
| Zn | full-mask | 0.911 | 0.831 / 0.829 / 0.852 / 0.857 | below at every level |
| Zn | one-pixel | 0.907 | 0.978 / 0.980 / 0.975 / 0.971 | above at every level |

The split by S2 group found under MARMIT and Kubelka–Munk (part 1) appears again on the transfer copies. These
intervals are descriptive; they are not applied to the A3.3 rule, whose cells and Clopper–Pearson intervals stay
as registered.

**A3.3 and A3.4 on E_Lob (layout of tag `prereg-v1-a3-elob`): exploratory; rule not met.** 3 I_P bins × 4 levels,
the four soils pooled; an empty cell counts as a miss.

| Method | Element | Level | Non-empty cells (of 12) | (a) cells whose CI contains nominal (need 11) | Below / above | Lowest cell | (b) width × reference, E_obs / E_Lob | Rule |
|---|---|---|---|---|---|---|---|---|
| M1 with I_P | Cu | 90% | 11 | 6 | 2 / 3 | 0.863 | 1.008 / 0.983 | **not met** |
| M1 with I_P | Zn | 90% | 11 | 5 | 4 / 2 | 0.838 | 0.997 / 1.050 | **not met** |
| M1 with I_P | Cu / Zn | 80% | 11 / 11 | 3 / 2 | 6 / 2 and 7 / 2 | 0.705 / 0.647 | 1.011 / 0.956 and 0.984 / 1.039 | not met / not met |
| reference method, same cells | Cu / Zn | 90% | 11 / 11 | 4 / 2 | 3 / 4 and 5 / 4 | 0.871 / 0.846 | 1 / 1 | not met / not met |

- **A3.3 is not met for Cu or for Zn on E_Lob** (rule (a) fails; the width rule (b) is met). M1 with I_P2, M1 with
  I_S2 and M2 do not meet it either. On E_KM the rule was met for Cu only (part 1). I_P is not validated, so both
  results are exploratory and **no claim of restored coverage is made, on either set**.
- **A3.4: the flag is empty.** τ = +∞ in every fold and S2 group, so no transfer copy is flagged (0 copies). The
  registered check prints "passes", but with nothing flagged condition (ii) never applies and condition (i) is
  the overall coverage. No working flag exists and none is claimed.
- **Pooling caveat.** With the soils pooled each test plot enters a level four times. These copies are not
  independent, so the Clopper–Pearson intervals are too narrow and rule (a) is harder to meet than on E_KM (stated
  in the layout amendment before the run). No correction is applied.
- **Per soil (descriptive, not part of the rule).** M1 with I_P at 90%, cells whose CI contains nominal / non-empty
  cells: Cu Aridisol 6 / 9, Andisol 9 / 11, Mollisol 5 / 9, Entisol 5 / 10; Zn 3 / 9, 6 / 11, 4 / 9, 5 / 10. No
  soil alone would meet rule (a). Overall coverage of the reference method per soil, range over the four levels:
  Cu Aridisol 0.912–0.925, Andisol 0.886–0.920, Mollisol 0.834–0.904, Entisol 0.877–0.930; Zn 0.883–0.893,
  0.835–0.888, 0.829–0.839, 0.874–0.901. The soils differ: coverage is lowest with the Mollisol's moisture response.

**A3.7 Reliance analysis: the registered labels do not discriminate.**

- (a) Permutation importance (within S2 group, 10 permutations per zone and fold, 15 folds): every one of the 15
  zones has a mean importance ≥ 0.02, for Cu (0.125 to 0.483) and for Zn (0.108 to 0.544). (b) Zone-wise MARMIT m4:
  every zone has Δ nMSE ≥ 0.02, for Cu (0.190 to 0.926) and for Zn (0.218 to 0.664). **All 15 zones are "relied on"
  and "moisture-sensitive" for both elements, so the two registered labels single out no zone.** The thresholds
  are not changed.
- *Top-3 table (descriptive ranking, no threshold; computed after the A3.7 table).* Folds (of 15) in which a zone
  has one of the three largest permutation importances, all test plots: Cu Z4 950–1273 nm 15, Z11 2120–2260 nm 13,
  Z2 700–850 nm 8; Zn Z11 15, Z4 14, S2-VNIR 12. In the S2 one-pixel group the order differs for Zn: Z1 400–700 nm
  15, Z2 12. It ranks the zones; it does not replace the registered labels and supports no claim.
- *Single-zone wet effects are not additive.* The 15 single-zone Δ nMSE at m4 sum to 7.25 (Cu) and 6.19 (Zn); the
  whole-spectrum m4 copy gives 0.47 and 0.61. Explanation: B reads its PRISMA input through PCAs fitted over all
  180 bands and its S2 input through a scaler and a PCA over all 12 bands
  (hv2bench/hv2bench/models_classical.py:338-341, :346-349). A spectrum that is wet in one zone only has a shape
  these shared transforms never saw in training, so every component moves and the error is larger than when the
  whole spectrum is wet. The single-zone values measure this out-of-domain effect as much as moisture
  sensitivity. This reading follows from the model's code; it was not tested as a hypothesis. A4 is consistent
  with it (a group wetted alone: +0.19 to +0.83 nMSE for Cu at m4; the same group wetted last: −0.24 to +0.03).
- Band-to-feature labels are still not verified (A3.7); zones are named by wavelength range only.

**A4 (exploratory; tag `prereg-v1-a4`): Shapley split of the whole-spectrum moisture effect.** No threshold, no
label, no claim. All checks of A4.5 hold (saved models reproduce their stored predictions, largest difference
4.4e-15 mg/kg; additivity 2.2e-16; agreement with A3.7 3.4e-16; unit test and permuted-label check before the real
run). Share of the whole-spectrum change in squared error, all test plots, in descending order:

| Game | Element | Order of the six groups (share) | Whole-spectrum Δ nMSE |
|---|---|---|---|
| MARMIT m4 (primary) | Cu | SWIR-1 66%, S2-VNIR 26%, VIS 17%, S2-SWIR 4%, SWIR-2 −6%, NIR −7% | +0.473 ± 0.038 |
| MARMIT m4 (primary) | Zn | SWIR-1 48%, S2-VNIR 31%, VIS 18%, NIR 6%, S2-SWIR −0%, SWIR-2 −3% | +0.609 ± 0.079 |
| Lobell-transfer 23 vol% | Cu | SWIR-1 72%, S2-VNIR 32%, VIS 9%, S2-SWIR −1%, SWIR-2 −4%, NIR −9% | +0.546 ± 0.052 |
| Lobell-transfer 23 vol% | Zn | SWIR-1 50%, S2-VNIR 34%, VIS 12%, SWIR-2 5%, S2-SWIR 1%, NIR −2% | +0.636 ± 0.049 |

SWIR-1 (1273–1323 and 1518–1808 nm) has the largest value in 14 (Cu) and 12 (Zn) of the 15 folds at m4. The two
moisture models give the same order of the first three groups. In the S2 one-pixel group Zn differs (m4: SWIR-2
31%, S2-VNIR 31%, VIS 22%, SWIR-1 10%). **When the groups were set (A4.1):** by the user on 13 Nov 2026, after the
A3.7 per-zone table had been seen and before the top-3 table was computed; no result was used to move an edge. The
result holds for this grouping only, attributes the change in this model's error to regions of the input, and
says nothing about soil properties or model features.

**Post-hoc diagnostic: NOT REGISTERED.** This analysis is in no amendment. It was asked for after the A3.1, A3.5
and E_Lob results had been seen, and is descriptive: no threshold, no test, no claim. Reference method, 90%,
target space (log); scale = σ̂ + β; a plot is covered when |residual| / scale is below its group's calibrated
quantile.

| Element | S2 group | Input | \|residual\|, wet / as observed (median) | Scale, wet / as observed (median) | 90th percentile of \|residual\| / scale | Calibrated quantile | Coverage |
|---|---|---|---|---|---|---|---|
| Cu | full-mask | m4 / transfer 23 vol% | 1.48 / 1.59 | 1.53 / 1.63 | 1.34 / 1.31 | 1.33 | 0.901 / 0.905 |
| Cu | one-pixel | m4 / transfer 23 vol% | 1.22 / 1.45 | 1.53 / 1.66 | 1.23 / 1.14 | 1.53 | 0.945 / 0.963 |
| Zn | full-mask | m4 / transfer 23 vol% | 1.66 / 1.77 | 1.64 / 1.64 | 1.40 / 1.46 | 1.28 | 0.872 / 0.857 |
| Zn | one-pixel | m4 / transfer 23 vol% | 2.66 / 2.89 | 2.81 / 2.77 | 0.94 / 1.07 | 1.36 | 0.973 / 0.971 |

In the full-mask group the Zn residuals grow slightly faster than the scale, and the 90th percentile of the score
rises above the calibrated quantile (under-coverage). In the one-pixel group the scale grows faster than the upper
residuals, and the score percentile falls below the quantile (over-coverage). This describes the two opposite
errors of A3.1; it does not explain why the groups differ.

**Tags.** The amendment tags and the commits they point to, checked on 2026-11-13 (`git rev-list -n 1 <tag>`):
`prereg-v1` aeca577, `prereg-v1-a1` f41e4f6, `prereg-v1-a2` e82204b, `prereg-v1-a3` 37191c1, `prereg-v1-a3-elob`
50bd0c6, `prereg-v1-a4` 29d62e2. Each of the last three commits changes PREREGISTRATION.md only, and the last two
are older than the first run of the analysis they register (50bd0c6 at 10:18:06 before the first E_Lob code check
at 10:20:47; 29d62e2 at 11:46:41 before the A4 unit test at 11:48:54). `prereg-v1-a3-elob` and `prereg-v1-a4` are
lightweight tags; the four earlier ones are annotated. **A tag slip was made and corrected (stated by the user);
the tags listed here are the corrected state.** *Not recorded in the repository:* which tag slipped, when, and
how it was corrected. Tags have no reflog here, and no commit message, run line or document describes it, so that
description is not given in this note; it can be added by a later dated note. The standing practice: write the
commit message to a file and check the result of each step before tagging (docs/HANDOFF.md, section 10).

**A3.6 / A2.9 LUCAS lab ceiling: NOT RUN, by the registered rule.**

- *Licence (A1.2).* The user confirmed the JRC licence in writing on 13 Nov 2026: ESDAC granted access to the LUCAS
  topsoil heavy metals data on 11 Nov 2026 (non-commercial research, no wholesale redistribution, cite the source).
  Recorded in docs/DATA_LICENCES.md; the approval email is kept by the user outside the repository.
- *File provided.* One file in data/LUCAS/ (git-ignored by the `data/` rule; nothing tracked):
  `HeavyMetals (1).xlsx`, 2,522,779 bytes, SHA-256
  e2f4f6c89bac1ab311bb751c3470acd8fbaa712a110fae7c6ba3e28695f31845, recorded before the file was parsed
  (runs/RUNS.md and runs/20261113_161249_v08_a36_hash; A3.6 named the run's config.json, the record is in the run's
  log and RUNS.md instead). No documentation came with the file.
- *Contents (aggregates only).*

  | Sheet | Rows | Columns | Rows with a numeric Cu / Zn value | Point identifier column | Coordinate column |
  |---|---|---|---|---|---|
  | 2009 | 21,684 | 22 | 21,507 / 21,365 | **none** | **none** |
  | 2018 | 995 | 19 | 238 / 232 | **none** | **none** |

  Columns of sheet 2009: NUTS_0, NUTS_1, NUTS_2; As, Cd, Co, Cr, Cu, Fe, Mg, Mn, Pb, Hg, Sb, V, Zn, Ni (each as
  `<element>_mg_kg`); LC0_Desc_2009, LC0_Desc_2012, USDA Texture, pH_Class, OC_Class. Sheet 2018: As, Cd, Co, Cr,
  Cu, Hg, Ni, Pb, Sb, V, Zn (`_mg_kg`); Depth_y, NUTS_0, NUTS_1, NUTS_2, LC0_Desc, USDA texture, pH_Class, OC_Class.
  No column name suggests a LUCAS point identifier (e.g. POINT_ID) or a coordinate, and in no column do the values
  match LUCAS point ids of OSSL (share of matching values 0.000 in every column).
- *Join.* OSSL v1.2 holds 40,175 LUCAS.SSL surface samples with a VisNIR spectrum (layer ids of 2009: 18,393; of
  2015: 21,782; none of 2018; 25,228 distinct point ids). Joined by `<year>.<point id>`: **Cu 0, Zn 0; join rate 0% from both
  sides.** The file provided has no point identifier and no coordinates, so no row can be joined by the registered
  key. No other column was used for matching (NUTS region, texture, land cover, pH or OC class): the registration
  names the point id only, and such a match would not identify a sample.
- *Rule.* A3.6: "The analysis runs only if at least 1,000 joined samples remain." 0 < 1,000, so **A3.6 and A2.9
  are not run**. No model was fitted, no spectrum was resampled, and no LUCAS value entered any result.
- *Not checked, because nothing was run:* the extraction method (aqua regia) against the file's documentation, and
  the citation the file asks for (none came with the file; the candidate references of A3.6 stay *unverified*).
- LUCAS raw data are not committed and not redistributed. The inventory tables under results/ (git-ignored) hold
  column names, counts, category counts and value ranges only.
- To run A3.6 later, a LUCAS topsoil file with the point identifier (or coordinates) is needed; that would be a
  new dated note, with the join check repeated first.

**Not changed by these results:** every threshold, the main model B, the index roles, the status of A3.3 and A3.4
(exploratory) and the registered labels of A3.7. **Not run:** A2.6, the cross-sensor test (A3.8 b), A3.6 / A2.9.

### Note on the tag slip (added 2026-11-13; additions only, nothing above is changed)

Wording given by the user, recorded word for word:

"13 Nov 2026: while tagging the E_Lob amendment, a shell quoting error first placed prereg-v1-a3-elob on the commit
before 50bd0c6. The tag was deleted and re-created on 50bd0c6 before any E_Lob code was run. Tags are local only."

This fills the gap left in the Tags paragraph of "A3 outcome, part 2". *Checked in the repository on 2026-11-13:*
`prereg-v1-a3-elob` points to 50bd0c6; the commit before 50bd0c6 is 0f40a7d; no git remote is configured. *Not
checkable in the repository (the user's statement):* the first placement, the deletion and the time of the
re-creation, because a lightweight tag keeps no date and tags have no reflog here.

### Gap closure, 14 Nov 2026 (note added 2026-11-14; additions only, nothing above is changed)

Items left open by earlier text, closed here at the user's instruction of 2026-11-14. Nothing was run for this note;
every number is copied from a saved output.

- **A1.7 applicability-flag Mondrian group: not added.** The proposed rule had undefined thresholds (NaN at SNR 100 and 200) and flagged 0 of 1,876 plots (results/v0.5/mixing/report.md and applicability_rule.json; runs/20261107_161329_v05_mixing). No amendment adds the group.
- **A1.2 LUCAS secondary proxy-validation table: not run.** The proxy route was closed by the A2 fallback (pilot NOT SUCCESS; "A2 outcome"). Clay_BD was close to the |ρ| ≥ 0.5 rule on OSSL (ρ = 0.494 at SNR 100, 0.482 at SNR 200; results/v0.5/validation/report.md), so a LUCAS table could have changed the status of clay.
- **A2.6 local recalibration at n = 25: not run** (A2.6 was not run; the item-10 set n ∈ {10, 20, 50, 100} was run, results/v0.5/site_shift/table_site_shift.md).
- **Not registered and not run, recorded as cut:** deep ensembles, MC dropout, EDL as an uncertainty baseline (EDL is in the benchmark as a point model only), a standalone quantile-regression baseline (quantile models were fitted only inside CQR), and the grouping check over ≥ 10 partitions.
- **Model note.** CQR, split conformal, the site-shift test (S2-coverage subpopulation shift, A2.2), the weighted-conformal classifier and local recalibration used the v0.4.1 winner (in the site-shift test fitted on the full-mask plots only). The proxy validation belongs to the same stage (v0.5) and fitted no model: it used OSSL spectra and the proxy formulas only. A3 and A4 used model B.

## Amendment A5: mechanism-based moisture-robust features (registered 16 Nov 2026)

Status of the evidence: designed after A4 (Shapley, MARMIT m4 primary) showed that SWIR-1
(zones Z5-Z8, 1273-1808 nm, 32 of B's 180 PRISMA bands) carries the largest share of moisture
damage, while B relies most on Z4 and Z11 (A3.7). The candidates below were chosen from that
result; therefore MARMIT is NOT used to judge success.

A5.1 Candidates (fixed; no others will be tried under this amendment)
- B: comparator, unchanged (saved units reused, no refit).
- F1 "no SWIR-1": B with the 32 SWIR-1 bands removed from every PRISMA input (PCA and
  raw-band candidates); 148 bands; everything else identical to B (PCA 20, S2 PCA 12,
  7 raw bands + band 191, RFE, k grid, tree grid, 5,000 trees, random_state = 1).
- F2 "block PCA": B's 180 bands; two separate PRISMA PCAs fitted in-fold: SWIR-1 bands only
  (3 components) and all other bands (17 components), so 20 PRISMA components in total;
  everything else identical to B. Raw-band candidates unchanged from B.
Elements: Cu and Zn. Folds: the same 15 folds (repeated_folds(groups,5,3,0)).
For each candidate: full fit + 5 inner CV+ fits per fold (90 fits), with predictions under the
same 12 conditions as B (as observed, m1-m7, k1-k4) and on the Lobell-transfer copies (E_Lob,
4 soils x 5, 9, 16, 23 vol%), as for B.

A5.2 Endpoints
Moisture damage D = nMSE(wet) - nMSE(as observed), per fold and element, mg/kg.
- D_KM: mean over k1-k4. D_Lob: mean over the 4 soils and 4 transfer levels.
- Reduction R = 1 - D(candidate) / D(B), from the 15-fold means.

A5.3 Success rule (all must hold, for the candidate, for Cu AND for Zn)
(a) Accuracy: as-observed nMSE not worse than B by more than 0.02 (one-sided 95% Nadeau-Bengio
    upper bound of candidate - B < 0.02).
(b) Robustness on E_KM: R >= 0.25 and the 95% Nadeau-Bengio interval of D(candidate) - D(B)
    lies below 0, Holm-adjusted over the two candidates.
(c) Robustness on E_Lob: same as (b).
A candidate meeting (a)-(c) is "SUCCESS". If both succeed, the one with the larger R on E_Lob
(mean of Cu and Zn) is reported first. Any other outcome is reported as not met.
Thresholds 0.02 and 0.25 are set by judgement before any run.

A5.4 Secondary (descriptive, no rule)
- Coverage of the reference method (Mondrian normalised CV+ by S2 group, 90%) per S2 group on
  E_Lob and E_KM, with the plot bootstrap of A3 (2,000 resamples, seed 130000).
- D on MARMIT m1-m4 and m5-m7 (descriptive only, because the candidates were designed on MARMIT).
- Shapley split (A4 code, MARMIT m4) for any candidate that succeeds.

A5.5 Consequences
B stays the main model of the paper whatever the outcome. A succeeding candidate is reported as
a moisture-robust variant; earlier A3/A4 results are not recomputed.

A5.6 Checks before the real run
Unit tests: F1 has 148 PRISMA bands; F2 has 3 + 17 PRISMA components; with an empty SWIR-1 set,
F1 reproduces B's saved predictions on one fold to <= 1e-9 mg/kg. Permuted-label check of the
analysis stage first. Code committed before the real run.

### A5 outcome (note added 2026-11-16, after the A5 runs; additions only, nothing above is changed)

Every number below is copied from the saved outputs of the logged runs listed at the end; nothing was run for this note.
Rule outputs: results/v0.9/a5/analysis/rule/20261116_144952 (table.md, rule_table.csv, fold_nmse.csv, fold_damage.csv).
A5.4 outputs: results/v0.9/a5/analysis/secondary/20261116_145004 (table.md, coverage_bootstrap.csv, marmit_damage.csv).
The readings of details the A5 text leaves open (Holm step, one-sided bound, R interval, column order of F2) are written
in the docstring of hv2bench/scripts/analysis_v09_a5.py, committed in 8d28899 before the real run.

**1. Verdict (A5.3): F1 "no SWIR-1": NOT MET. F2 "block PCA": NOT MET.**

15 folds (repeated_folds(groups, 5, 3, 0)); B = saved A3 units, not refitted. Differences are candidate − B per fold.
NB = Nadeau–Bengio corrected resampled t (n_test/n_train = 0.25, 14 df). (a): one-sided 95% upper bound, met if < 0.02.
(b), (c): met if R ≥ 0.25 and the mean ΔD < 0 with Holm-adjusted two-sided p < 0.05 (Holm over the two candidates, per
element and environment). R interval: descriptive only (NB interval of ΔD divided by −mean D(B)).

| Cand. | El. | nMSE obs B / cand | Δ [1-sided 95% NB upper] | (a) | D_KM B / cand | R_KM [int.] | ΔD_KM [95% NB]; Holm p | (b) | D_Lob B / cand | R_Lob [int.] | ΔD_Lob [95% NB]; Holm p | (c) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 | Cu | 0.534 / 0.550 | +0.016 [+0.025] | not met | 0.432 / 0.406 | +0.06 [−0.01, +0.13] | −0.026 [−0.056, +0.004]; 0.176 | not met | 0.602 / 0.475 | +0.21 [+0.09, +0.34] | −0.128 [−0.204, −0.052]; 0.005 | not met |
| F2 | Cu | 0.534 / 0.546 | +0.012 [+0.023] | not met | 0.432 / 0.411 | +0.05 [−0.01, +0.11] | −0.021 [−0.047, +0.005]; 0.176 | not met | 0.602 / 0.486 | +0.19 [+0.08, +0.31] | −0.116 [−0.185, −0.048]; 0.005 | not met |
| F1 | Zn | 0.372 / 0.381 | +0.009 [+0.020] | met | 0.500 / 0.447 | +0.11 [+0.03, +0.19] | −0.053 [−0.093, −0.013]; 0.028 | not met | 0.584 / 0.572 | +0.02 [−0.03, +0.07] | −0.012 [−0.038, +0.015]; 0.350 | not met |
| F2 | Zn | 0.372 / 0.383 | +0.011 [+0.018] | met | 0.500 / 0.449 | +0.10 [+0.01, +0.19] | −0.051 [−0.096, −0.007]; 0.028 | not met | 0.584 / 0.564 | +0.03 [−0.01, +0.08] | −0.019 [−0.046, +0.008]; 0.290 | not met |

F1 Zn upper bound: +0.0195 (below 0.02 before rounding).

Reasons for each failed part:
- **Cu (F1 and F2):** (a) the accuracy upper bound is above 0.02 (+0.025, +0.023). (b) on E_KM the difference is not
  significant (interval contains 0; Holm p 0.176) and R is far below 0.25 (+0.06, +0.05). (c) on E_Lob the damage is
  lower than B's (interval below 0; Holm p 0.005) but R is below 0.25 (+0.21, +0.19).
- **Zn (F1 and F2):** (a) met. (b) on E_KM the difference is below 0 (Holm p 0.028) but R is below 0.25 (+0.11, +0.10).
  (c) on E_Lob the difference is not significant (Holm p 0.350, 0.290) and R is below 0.25 (+0.02, +0.03).

A5.4 Shapley split: not run (it is registered only for a candidate that succeeds).

**2. A5.4 descriptive results (no rule)**

Coverage of the reference method (Mondrian normalised CV+ by S2 group, 90%), point = mean over plots of the plot's share
of covered copies, [95% plot bootstrap, 2,000 resamples, seed 130000]; ↓ interval below 0.90, ↑ above, no mark: contains
0.90. E_KM = mean of k1–k4; E_Lob = mean of the 16 copies (per-level values in table.md).

| El. | S2 group | Model | As observed | E_KM | E_Lob |
|---|---|---|---|---|---|
| Cu | full-mask | B | 0.909 [0.894, 0.923] | 0.882 [0.868, 0.897] ↓ | 0.886 [0.872, 0.899] ↓ |
| Cu | full-mask | F1 | 0.907 [0.892, 0.921] | 0.895 [0.880, 0.909] | 0.910 [0.897, 0.923] |
| Cu | full-mask | F2 | 0.907 [0.892, 0.921] | 0.894 [0.880, 0.909] | 0.908 [0.894, 0.921] |
| Cu | one-pixel | B | 0.914 [0.886, 0.939] | 0.956 [0.934, 0.974] ↑ | 0.956 [0.939, 0.971] ↑ |
| Cu | one-pixel | F1 | 0.912 [0.884, 0.938] | 0.956 [0.935, 0.975] ↑ | 0.967 [0.950, 0.981] ↑ |
| Cu | one-pixel | F2 | 0.915 [0.889, 0.943] | 0.959 [0.938, 0.977] ↑ | 0.969 [0.952, 0.983] ↑ |
| Zn | full-mask | B | 0.911 [0.898, 0.925] | 0.868 [0.853, 0.884] ↓ | 0.842 [0.827, 0.857] ↓ |
| Zn | full-mask | F1 | 0.912 [0.899, 0.925] | 0.868 [0.852, 0.883] ↓ | 0.849 [0.833, 0.864] ↓ |
| Zn | full-mask | F2 | 0.913 [0.900, 0.926] | 0.874 [0.859, 0.890] ↓ | 0.853 [0.836, 0.868] ↓ |
| Zn | one-pixel | B | 0.907 [0.880, 0.931] | 0.964 [0.948, 0.978] ↑ | 0.976 [0.963, 0.988] ↑ |
| Zn | one-pixel | F1 | 0.904 [0.875, 0.929] | 0.955 [0.936, 0.972] ↑ | 0.971 [0.955, 0.985] ↑ |
| Zn | one-pixel | F2 | 0.902 [0.873, 0.928] | 0.957 [0.939, 0.973] ↑ | 0.972 [0.956, 0.986] ↑ |

D on MARMIT (descriptive only, because the candidates were designed on MARMIT): mean over 15 folds; difference from B
with its 95% NB interval. No change is distinguishable from zero (every interval contains 0).

| El. | MARMIT | D: B | D: F1 (Δ [95% NB]) | D: F2 (Δ [95% NB]) |
|---|---|---|---|---|
| Cu | m1–m4 | 0.434 | 0.412 (−0.022 [−0.056, +0.012]) | 0.420 (−0.014 [−0.048, +0.021]) |
| Cu | m5–m7 | 0.484 | 0.522 (+0.038 [−0.069, +0.144]) | 0.508 (+0.024 [−0.072, +0.120]) |
| Zn | m1–m4 | 0.564 | 0.545 (−0.019 [−0.080, +0.042]) | 0.535 (−0.029 [−0.083, +0.025]) |
| Zn | m5–m7 | 0.593 | 0.573 (−0.021 [−0.099, +0.058]) | 0.559 (−0.034 [−0.106, +0.037]) |

**3. Post-hoc reading (not registered)**

Removing SWIR-1 (F1) lowers the Cu moisture damage on E_Lob by about 20% (R +0.21; F2 +0.19) and brings the 90% coverage
of the Cu full-mask plots back to the nominal level on both environments (E_Lob 0.910, E_KM 0.895, both intervals
containing 0.90, against B's 0.886 and 0.882), at a cost of about +0.016 in as-observed Cu nMSE (F2: +0.012). Zn barely
changes (R_Lob +0.02 / +0.03; full-mask coverage still below nominal). The S2-group coverage split persists under both
candidates: under-coverage in the full-mask group, over-coverage in the one-pixel group. A plausible reason, *not tested
here*, is that a refitted model shifts its reliance to the regions the wetting leaves untouched or that remain in the
input (for example VIS and S2-VNIR, which A4 found to carry the rest of B's moisture change), so the A4 attribution
describes model B and does not by itself identify what to remove. Testing this would need the A4 Shapley code applied to
F1 or F2, which A5.4 does not register for candidates that fail.

**4. Runs, commits, consequences**

Runs (runs/, one line each in runs/RUNS.md): unit tests 20261116_112608_v09_a5_unit_test (7/7 passed; the first attempt
20261116_112519_v09_a5_unit_test failed on a bug in the new bootstrap helper and is marked superseded); A5.6 equivalence
20261116_112600_v09_a5_equiv_fit and 20261116_112932_v09_a5_equiv_check (PASS, 28 conditions, max |difference|
3.6e-15 mg/kg); permuted-label check 20261116_112959_v09_a5_smoke_fit, 20261116_114317_v09_a5_smoke_rule,
20261116_114321_v09_a5_smoke_secondary (results/v0.9/a5_smoke/, never used for the real analysis); real fits
20261116_114701_v09_a5_fit_w1, 20261116_114721_v09_a5_fit_w2, 20261116_114742_v09_a5_fit_w3,
20261116_114802_v09_a5_fit_w4 (180 units, 3.0 h; every saved model reproduced its stored predictions); analysis
20261116_144941_v09_a5_rule and 20261116_145001_v09_a5_secondary. Checks in the analysis: B's as-observed fold nMSE equals
the A3.0 (f) table (max |difference| 5.6e-17); B's E_Lob coverage and bootstrap intervals equal the A3 lobboot table
(1.1e-16).

Commits: 58c33e1 registration (tag prereg-v1-a5); 5693117 HANDOFF; 8d28899 A5 code and tests (before the real run);
348f8cf permuted-label check in RUNS.md; f778f5c RUNS.md and HANDOFF after the real run.

**Consequences (A5.5):** B stays the main model of the paper. No candidate is reported as a moisture-robust variant.
Earlier A3 and A4 results are not recomputed. No threshold or registered method was changed.

## Amendment A6: unused within-plot information (registered 16 Nov 2026)
Motivation: B uses only plot-mean spectra; within-plot S2 variation and non-soil pixels are unused.
A6.1 Candidates (fixed; no others):
- G1 = B + S2 soil-pixel statistics: per band SD, 25th and 75th percentile (one-pixel plots: SD 0,
  percentiles = the pixel value).
- G2 = B + S2 non-soil context: mean spectrum of masked pixels (12 bands; B's soil mean if none)
  and the soil-pixel fraction.
New columns enter B's design matrix before RFE; everything else identical to B. Cu and Zn, same 15
folds, full fits only (no CV+ fits), as-observed data only.
A6.2 Rule (per candidate): SUCCESS if for Cu or Zn the nMSE improves by >= 0.02 with the 95%
Nadeau-Bengio interval of (candidate - B) below 0 (Holm over the two candidates), and the other
element is not worse by more than 0.01 (one-sided 95% NB upper bound). Thresholds set by judgement.
A6.3 Reporting: results per S2 group (descriptive). G2 may partly identify sites rather than soil;
this is stated whatever the outcome. B stays the main model for all reliability analyses (A3-A5);
a succeeding candidate is reported as an accuracy variant only.
A6.4 Checks: unit test that G1 and G2 with the new columns removed reproduce B's saved predictions
on one fold (<= 1e-9 mg/kg); permuted-label check before the real run; code committed and pushed
before the real run.

### A6 outcome (note added 2026-11-17, after the A6 runs; additions only, nothing above is changed)

Every number below is copied from the saved outputs of the logged runs listed at the end; the only thing run for this
note is the read-only input check in point 1 (no fit, no labels).
Rule outputs: results/v0.9/a6/analysis/rule/20261116_181942 (table.md, rule_table.csv, fold_nmse.csv, group_nmse.csv,
rfe_table.csv, rfe_new_columns.csv). Readings of details the A6 text leaves open (Holm step, one-sided bound, S2 groups)
are in the docstring of hv2bench/scripts/analysis_v09_a6.py, committed before the real run (4a0fd71; table fix b7782be).

**1. Verdict (A6.2): G1 "S2 soil-pixel statistics": NOT MET. G2 "S2 non-soil context": NOT MET (and not evaluable as
intended, see point 2).**

15 folds (repeated_folds(groups, 5, 3, 0)); B = saved A3 full units, not refitted. d = nMSE(candidate) − nMSE(B) per
fold. NB = Nadeau–Bengio corrected resampled t (n_test/n_train = 0.25, 14 df); interval two-sided 95%; Holm over the two
candidates per element. Rule: for Cu or Zn, mean d ≤ −0.02 with Holm p < 0.05 and interval below 0, and the other
element's one-sided 95% upper bound < 0.01.

| Cand. | El. | nMSE B / cand | d [95% NB] | Holm p | improve ≥ 0.02, below 0 | other element: 1-sided 95% upper | other < 0.01 | rule via this element |
|---|---|---|---|---|---|---|---|---|
| G1 | Cu | 0.534 / 0.530 | −0.0037 [−0.0103, +0.0029] | 0.507 | not met | Zn +0.0103 | not met | not met |
| G2 | Cu | 0.534 / 0.533 | −0.0008 [−0.0072, +0.0056] | 0.786 | not met | Zn +0.0107 | not met | not met |
| G1 | Zn | 0.372 / 0.373 | +0.0008 [−0.0108, +0.0123] | 1.000 | not met | Cu +0.0018 | met | not met |
| G2 | Zn | 0.372 / 0.370 | −0.0023 [−0.0182, +0.0136] | 1.000 | not met | Cu +0.0044 | met | not met |

- **G1: NOT MET.** No accuracy change: both differences are far smaller than 0.02 and every interval contains 0. RFE
  kept on average 6.9 ± 1.6 (Cu) and 8.1 ± 1.8 (Zn) of the 36 new columns per fold (at least one in each of the 15
  folds), so the columns entered the models but did not change accuracy.
- **G2: NOT MET; NOT EVALUABLE AS INTENDED.** Every masked (non-soil) S2 pixel in the HYPERVIEW2 training cubes is
  stored as exactly 0 in all 12 bands (29,096 of 29,096 masked pixels; all 1,876 plots), while no soil pixel is all-zero
  (0 of 23,242). PRISMA keeps real values under its mask (0 of 6,397 masked pixels all-zero), so this is specific to how
  the S2 cubes were stored. Hence G2's 12 non-soil mean columns were 0 for every plot and carried no information. G2
  effectively tested B + the soil-pixel fraction, the only new column RFE kept (1.0 ± 0.0 in every fold, Cu and Zn);
  that did not improve accuracy either (rule not met). The intended question (does the non-soil context help?) remains
  untested with S2 from these files. This is not a code bug: the feature code reads mask == True as not soil
  (hv2bench/hv2bench/data.py:155, soil = ~mask) and takes the plain mean over the raw masked pixels (data.py:166); the
  values are 0 in the files themselves. Source: run 20261117_094825_a6_s2_mask_zero_check
  (hv2bench/scripts/check_s2_mask_zeros.py, commit 449b5ba; table in its results/table.md). The same fact had been
  recorded by the A6 prep checks before the real fits (run 20261116_170611_v09_a6_prep: "masked pixels all exactly 0
  in 1876 plots"; commit b7447a0); the registered G2 was run unchanged.

**2. A6.3 descriptive results (no rule)**

nMSE mean ± SD over the 15 folds; difference from B with its 95% NB interval. S2 groups as in A3: one-pixel = at most 2
S2 soil pixels (374 plots), full-mask = the rest (1,502 plots).

| El. | S2 group | B | G1 (d [95% NB]) | G2 (d [95% NB]) |
|---|---|---|---|---|
| Cu | overall (1876) | 0.534 ± 0.032 | 0.530 (−0.004 [−0.010, +0.003]) | 0.533 (−0.001 [−0.007, +0.006]) |
| Cu | full-mask (1502) | 0.494 ± 0.036 | 0.489 (−0.005 [−0.012, +0.002]) | 0.492 (−0.002 [−0.009, +0.006]) |
| Cu | one-pixel (374) | 0.761 ± 0.100 | 0.765 (+0.004 [−0.010, +0.018]) | 0.764 (+0.003 [−0.014, +0.019]) |
| Zn | overall (1876) | 0.372 ± 0.029 | 0.373 (+0.001 [−0.011, +0.012]) | 0.370 (−0.002 [−0.018, +0.014]) |
| Zn | full-mask (1502) | 0.384 ± 0.040 | 0.381 (−0.003 [−0.014, +0.008]) | 0.379 (−0.005 [−0.023, +0.012]) |
| Zn | one-pixel (374) | 0.322 ± 0.063 | 0.337 (+0.014 [−0.013, +0.042]) | 0.330 (+0.008 [−0.011, +0.028]) |

In the one-pixel group Zn is slightly worse with both candidates (G1 +0.014, G2 +0.008; descriptive, both intervals
include 0). No other group difference stands out; every interval contains 0. As registered (A6.3): G2 may partly
identify sites rather than soil; here its only varying column was the soil-pixel fraction.

**3. Runs, commits, consequences**

Runs (runs/, one line each in runs/RUNS.md): features 20261116_170611_v09_a6_prep (the first attempt
20261116_170600_v09_a6_prep failed in the report step and is marked superseded); unit tests
20261116_170630_v09_a6_unit_test (5/5 passed; the first attempt 20261116_170619_v09_a6_unit_test failed on a test bug
and is marked superseded); A6.4 equivalence 20261116_170646_v09_a6_equiv_fit and 20261116_171212_v09_a6_equiv_check
(PASS, max |difference| 2.66e-15 mg/kg); permuted-label check 20261116_171222_v09_a6_smoke_fit,
20261116_171540_v09_a6_smoke_fit, 20261116_171542_v09_a6_smoke_rule (results/v0.9/a6_smoke/, never used for the real
analysis; the first smoke analysis 20261116_171527_v09_a6_smoke_rule failed and is marked superseded); real fits
20261116_172229_v09_a6_fit_w1, 20261116_172249_v09_a6_fit_w2, 20261116_172310_v09_a6_fit_w3,
20261116_172330_v09_a6_fit_w4 (30 units, 0.95 h); analysis 20261116_181940_v09_a6_rule; input check
20261117_094825_a6_s2_mask_zero_check. Check in the analysis: B's as-observed fold nMSE equals the A3.0 (f) table (max
|difference| 5.6e-17).

Commits: f908374 registration (tag prereg-v1-a6); 0359f94 HANDOFF; 4a0fd71 A6 code (before any A6 run); fixes fbbeb73,
ba9689c, b7782be (before the real fits); b7447a0 RUNS.md and HANDOFF after prep, tests and checks; 5ffae8d RUNS.md and
HANDOFF after the real run; 449b5ba mask-zero check.

**Consequences (A6.3):** B stays the main model of the paper and for all reliability analyses (A3–A5). Neither
candidate is reported as an accuracy variant. Earlier results are not recomputed. No threshold or registered method was
changed.

### Record corrections (17 Nov 2026; note added 2026-11-17; additions only, nothing above is changed; nothing was run)

Two corrections of the record, found by the read-only audit docs/IMPLEMENTATION_REPORT.md §13.2 (items D4 and D18).
No registered rule, threshold, method or result is changed.

(a) **Phase-0 winner row (A3.0 (f)).** A3.0 (f) says that the winner row of the 15-model benchmark "is the v0.4.1
model". It is not. The winner row of T1 (runs/20261031_150634_phase0_final/tables/table1_main_benchmark.csv, row 2) is
the **v0.2** in-fold run 20261029_120422_hv2v2_B2_hs_infold: Cu nMSE 0.536, Zn 0.375, score 0.422 (grouped 5×3). The
v0.4.1 winner, the sensitivity model of A3.0 (f), has Cu 0.538, Zn 0.374, score 0.422 (A3.0 (f) table). The benchmark
stays as run; only the label of its winner row is corrected. The post-hoc Friedman note (HANDOFF §5) already used v0.2.

(b) **A5 code commit and the A5 checks (D18).** A5.6 ("Code committed before the real run") and the message of commit
8d28899 ("committed before any real A5 fit") say the A5 code was committed before the real run.
That holds for the real fits, which recorded commit 348f8cf (results/v0.9/a5/config_fit_*.json, git_dirty false). The
A5 unit tests and the A5.6 equivalence fit and check, however, ran minutes **before** commit 8d28899 (committed
2026-11-16 11:29:49 +0800) and recorded the earlier commit 5693117 with a dirty tree
(results/v0.9/a5/config_test_20261116_112603_pid23508.json; tests folder results/v0.9/a5/tests/20261116_112933). So
the code that passed the tests and A5.6 cannot be shown from git to equal 8d28899. No registered rule is affected: the
fits and the A5 rule were run from committed code, and A5.6 passed (3.6e-15 mg/kg). A6 did not have this gap.

### Record corrections, addendum (18 Nov 2026; note added 2026-11-18; additions only, nothing above is changed; nothing was run)

To (a) of the note of 17 Nov 2026: three different rows carry nearly the same numbers and must not be confused. Model
B, the main model since A3.0, has Cu nMSE 0.534 ± 0.032 and Zn 0.372 ± 0.029 (grouped 5×3; A3.0 (f) table,
results/v0.8/a3/analysis/tables/20261112_155401/table.md, line 13). It is neither the T1 winner row (v0.2 in-fold
run 20261029_120422_hv2v2_B2_hs_infold: Cu 0.536, Zn 0.375) nor the v0.4.1 winner (Cu 0.538, Zn 0.374).

D18 (A5 unit tests and the A5.6 equivalence check ran minutes before code commit 8d28899 and recorded 5693117; the
real fits ran at 348f8cf; no registered rule was broken) is on record in (b) of the note of 17 Nov 2026. Nothing is
added to it here.

## Amendment A7: moisture-aware calibration per plot (registered 18 Nov 2026)

Registered before any A7 code (additions only; nothing above is changed). Text as drafted in docs/A7_DRAFT.md,
with the user's decisions of 18 Nov 2026 (table "Decisions recorded" at the end). Tag `prereg-v1-a7`.

Basis: feasibility check run `runs/20261118_095030_a7_feasibility_check` (script
`hv2bench/scripts/check_a7_inputs.py`, commit c2cff66; table `runs/20261118_095030_a7_feasibility_check/results/table.md`)
= **CASE B**: Lobell-transfer (and K-M) predictions on the calibration plots do not exist; all 75 inner models and 15
outer models of B are saved, so the missing predictions can be made by inference only.

### A7.0 Motivation

The reference method (Mondrian normalised CV+ by S2 group on model B; `analysis_v08_a3.py:REF (99)`) calibrates on
as-observed plots only. Under real-derived moisture (Lobell-transfer copies, E_Lob) it under-covers the full-mask
group and over-covers the one-pixel group (A3 outcome, part 2: plot-bootstrap table, PREREGISTRATION.md 1726-1742).
M1 (MARMIT copies pooled into the calibration set, Mondrian bins on index terciles within S2 group) did not meet the
A3.3 rule on E_Lob with I_P, I_P2 or I_S2 (PREREGISTRATION.md 1744-1755). A7 tests two calibrations that use each
calibration plot's **own** wet copies instead of index bins.

### A7.1 Pre-step (CASE B): missing predictions, by inference only

No model is refitted. The pre-step is logged as its own run (runs/<timestamp>_a7_inference/, RUNS.md row), separate
from the A7 analysis run.

**P0 (reload check, first).** Before any Lobell inference, every saved inner model
`results/v0.8/a3/models/B__r{r}f{f}__inner{k}.joblib` (75 files) re-predicts its as-observed calibration plots
(`cal` of `results/v0.8/a3/units/B__r{r}f{f}__inner{k}.npz`). The new predictions must match the saved
`{Cu,Zn}__raw_cal` to ≤ 1e-12 mg/kg (max |difference|), and the same for `mu_cal` and `sd_cal` in log; else STOP and
nothing further is predicted. (Stricter than the 1e-9 of `analysis_v08_a3.py:stage_calpred (642-650)`; the saved
reload differences of the MARMIT calibration copies are at most 3.6e-15, run 20261118_095030.)

**P1 (needed by A7a and A7b).** Lobell-transfer copies of the calibration plots, all 4 soils × 4 levels (16 copies;
the held-out soil's copies are produced once but never enter that fold's scores):

| Input | Output (new) |
|---|---|
| the 75 inner models; `cal` IDs from the inner units; transfer factors from `analysis_v08_a3b.py:lob_setup` (levels s1v5 … s4v23, signature as in `lob_units`) | `results/v0.10/a7/lob_cal_units/B__r{r}f{f}__inner{k}__lobcal.npz` (75 files): `cal`, `{Cu,Zn}__{raw,mu,sd}_cal@lob@s{s}v{v}` for the 16 levels |

**P2 (needed by A7b only).** The spread s_wet of a test input is computed over copies of the input **as presented**
(option (ii)): the copy set W_s (A7.2) is applied on top of each test input, i.e. the as-observed test plot, each of
its 16 Lobell-transfer copies and each of its 4 K-M copies (21 inputs per test plot).

| Input | Output (new) |
|---|---|
| the 75 inner models; the outer test plots `te`; per test plot 3 MARMIT draws (L ~ U[0, 0.052] mm, ε ~ U[0, 1], as `epo.py:draw_moisture`), seed **150000 + 100 r + f**, the same 3 draws applied to every one of the plot's 21 inputs; the 16 Lobell transfer factors applied to every input | `results/v0.10/a7/test_copy_units/B__r{r}f{f}__inner{k}__compound.npz` (75 files): `{Cu,Zn}__{raw,mu,sd}` for 21 inputs × (3 MARMIT + 16 Lobell) copies; the Lobell copies of the as-observed test plots already exist (`results/v0.8/a3/lob_units/B__r{r}f{f}__inner{k}.npz`, `{t}__mu_te@lob@…`) and must be reproduced to ≤ 1e-12, else STOP |

The ranges are A3.3's exactly: A3.3 drew its calibration copies with `epo.wet_copies(…, C = 3, rng)` (`analysis_v08_a3.py:cal_copies (607-610)`), which calls `epo.draw_moisture` in its default "box" mode: L ~ U[0, 0.052] mm and ε ~ U[0, 1.00], the maxima of levels m0–m4 (`hv2bench/hv2bench/epo.py:44-50`; m4 = (0.052, 1.00) at `hv2bench/hv2bench/simulate.py:26`). P2 draws with the same function on the test rows (C = 3, copy-major), with `np.random.default_rng(150000 + 100 r + f)`.

About 21 × 19 = 399 predictions per test plot and inner model; run time not estimated. For the fold of held-out soil
s only the 12 Lobell copies of the other 3 soils + the 3 MARMIT copies are used.

The calibration plots follow the same procedure: their input as presented is the as-observed spectrum, and their
copies are the A3.3 MARMIT copies (saved) + P1. Calibration and test are therefore symmetric.

Copies of an already-wet input (a Lobell or K-M copy wetted again) are not physical moisture levels. s_wet is a
measure of how sensitive the prediction is to further wetting of the input, not an estimate of moisture.

### A7.2 Methods (both Mondrian by S2 group, on model B; 90% only)

Notation as in docs/IMPLEMENTATION_REPORT.md §6.3: for calibration plot i, inner model k(i) did not see it;
μ, σ̂ are its target-space (log) prediction and per-tree SD; z is the log label. Merge rule (≥ 150 calibration
plots per S2 group, `conformal.py:merge_groups`) as in the reference. Copy set W_s for held-out soil s (A7.3): 3
MARMIT copies + 12 Lobell copies (3 soils × 4 levels) = 15 copies per input.

**A7a (max score).** Each state c ∈ {as observed} ∪ W_s of calibration plot i gets its score normalised by that
state's own σ̂: S_i,c = |z_i − μ_c| / (σ̂_c + β), with μ_c, σ̂_c the prediction and per-tree SD of model k(i) on
state c. The plot's score is S_i = max over c of S_i,c. Reason: the reference's test-side σ̂ is computed on the
input as presented, which may be wet, so each calibration state is scaled by its own σ̂. β = 0.1 × median σ̂ over the
as-observed calibration plots (the reference's constant, kept only to avoid division by a zero σ̂). The quantile is
taken within each S2 group; the test side is the reference's: μ_k(x) ± S·(σ̂_k(x) + β) for the test input x as
presented. No test-side copies are needed.

**A7b (spread in the scale).** For any input x (calibration or test, as presented) and model k:
σ_tot,k(x) = sqrt(σ̂_k(x)² + s_wet,k(x)²), where s_wet,k(x) is the SD with ddof 0 of μ_k over exactly the 15 copies
of x in W_s (x itself excluded), in log space. Calibration plot i uses k = k(i) and its as-observed input; a test
input uses each inner model's own σ_tot,k on its own copies (P2). Standard Mondrian normalised CV+ with σ̂ replaced by
σ_tot (β = 0.1 × median σ_tot over the calibration plots). The copy set is fixed here; there is no other free
parameter.

**Difference from M1.** M1 pools all copies as separate calibration points and bins them by a moisture index.
A7a and A7b keep one calibration point per plot, use that plot's own copies (its worst score, or its spread),
stay within the S2 group, and use no index and no bins.

### A7.3 Calibration moisture set and test sets (fixed)

- Calibration moisture set: the MARMIT calibration copies of A3.3 (3 per plot, saved in
  `results/v0.8/a3/calib_units/`, seed 90000 + 100 r + f) plus the Lobell-transfer copies of 3 soils at every level
  available for those soils.
- Levels: all 4 soils have all 4 levels (5, 9, 16, 23 vol%); measured ranges soil 1 0–32, soil 2 0–58, soil 3 0–70,
  soil 4 0–44 vol%; none skipped (run 20261118_095030, table "Lobell soils"; agrees with PREREGISTRATION.md 1645-1646).
- Test sets, per outer fold (3 repeats × 5):
  (i) the held-out soil's 4 transfer copies of the test plots: 4 leave-one-soil-out folds;
  (ii) the K-M copies k1–k4 of the test plots, evaluated under each of the 4 fold calibration sets;
  (iii) the as-observed test plots (under each of the 4 calibration sets).
- Copies of the held-out soil never enter any calibration score of that fold. (In A7b's test-side spread a test
  input is wetted only with the other 3 soils, so the held-out soil enters only as the test input itself.)
- All four soils and the K-M copies were already seen in A3–A6. This is held-out-soil evidence, not fresh data.

**Sensitivity check:** calibration moisture set = MARMIT copies only (no Lobell soil); one calibration set for all
test sets.

### A7.4 Comparators

Plain CV+ (`cvplus`), the reference (`mondrian_cvplus_norm_G_S2`) and M1, on the same outer folds, held-out-soil
folds, copies and test sets as A7a and A7b. M1 = M1 with I_S2 (the only validated index; o = +1) on the same
calibration moisture set W_s, so that the contrast with A7a and A7b is the method, not the copies. The registered M1
(MARMIT copies, I_P) is reported alongside.

### A7.5 Metrics

At 90%, per element × S2 group × level × held-out soil:

- coverage;
- median width (mg/kg) relative to the reference on the same copies;
- interval score (Gneiting & Raftery 2007, doi:10.1198/016214506000001437, checked on Crossref 18 Nov 2026), mg/kg;
- worst-slab coverage: the lowest coverage over the levels of a cell.

Intervals: 97.5% plot bootstrap (Bonferroni over the 2 methods), otherwise the A3 settings: plots resampled with
replacement within S2 group, a plot's copies and three repeats kept together, 2,000 resamples, seed 130000,
percentiles 1.25–98.75 (`analysis_v08_a3b.py:stage_lobboot (1254-1292)`).

**Missing levels.** A fold's coverage = the mean over the levels available for that soil. Available: all four
levels for each of the 4 soils (A7.3), so the rule does not apply now. A fold with no available level counts as a
miss.

### A7.6 Success rule (per method, A7a and A7b separately)

A cell = element × S2 group (4 cells). A cell passes if all of:

(a) on the held-out-soil copies, the 97.5% CI of the fold coverage contains 0.90 or lies above it in ≥ 3 of the 4
    folds;
(b) on the K-M copies, evaluated under each of the 4 fold calibration sets (3 Lobell soils + MARMIT), the 97.5% CI of
    the fold coverage (the mean over k1–k4) contains 0.90 or lies above it in ≥ 3 of 4;
(c) median width ≤ 1.25 × the reference, on both the held-out-soil copies and the K-M copies (median over the 4
    folds).

The method succeeds only if all 4 cells pass. Otherwise the pass map is reported, the result is called "partial",
and no success is claimed. As-observed coverage and width are reported, not ruled (A7a is expected to be
conservative there). The worst fold is named after the run; no soil is named in advance.

### A7.7 Secondary (descriptive; direction stated in advance)

For the as-observed plots: the reference method's 90% coverage by I_S2 quintile within each S2 group, with
Clopper–Pearson 95% intervals (per repeat, bounds averaged over the 3 repeats, as in §5.3 of the implementation
report). Quintile edges per S2 group over all 1,876 as-observed plots (inputs only). Expected direction: lower
coverage at the wet end in the full-mask group. I_S2 stays a sensitivity index. Across plots it mixes soil type with
moisture: pooled ρ +0.70 against 0.98–1.00 within each Lobell soil (lobfit table
`results/v0.8/a3/analysis/lobfit/20261113_094438/table.md`, line 49; PREREGISTRATION.md 1648-1649). So this result
is descriptive only.

### A7.8 Outputs

Tables (coverage, width ratio, interval score, worst slab; per cell, fold and level), the pass map (4 cells × rules
(a)-(c) × 2 methods), and the hero figure: coverage against level, by S2 group, for plain CV+, the reference, M1,
A7a and A7b, all on the same held-out-soil folds.

### Procedure

Register (PREREGISTRATION.md, additions only) and tag before any A7 code. Then commit the code; run the pre-step
(P0, then P1 and P2) as its own logged run; then the permuted-label check; then the real run. B stays the main model
whatever the result.

### Decisions recorded (user, 18 Nov 2026)

| # | Decision | Choice |
|---|---|---|
| 1 | A7b test-side s_wet | option (ii): copies of the input as presented; calibration plots the same (symmetric); wetted wet inputs are not physical levels, s_wet is a prediction-sensitivity measure |
| 2 | A7a scale | each state normalised by its own σ̂, then max over states; β = 0.1 × median as-observed σ̂ (as the reference); A7b likewise with σ_tot (β = 0.1 × median σ_tot of the calibration plots) |
| 3 | ddof of s_wet | 0 |
| 4 | seed of the test-plot MARMIT copies | 150000 + 100 r + f; the same 3 draws for all 21 inputs of a test plot |
| 5 | M1 comparator | M1 with I_S2 on W_s; registered M1 (I_P, MARMIT copies) alongside |
| 6 | K-M fold coverage for rule (b) | mean over k1–k4 |
| + | pre-step | P0 reload check of the as-observed calibration predictions ≤ 1e-12 before the Lobell inference, STOP otherwise; inference logged as its own run |

### A7 reporting note (19 Nov 2026; note added 2026-11-19, before the real A7 run; additions only, nothing above is changed)

Added after the A7 permuted-label check and before the real A7 analysis. The A7.6 success rule is **unchanged**.

1. **The permuted-label check is a code check only.** The check (run `runs/20261119_091719_v10_a7_smoke_permuted`;
   table `results/v0.10/a7/analysis/smoke/20261119_091721`) gave A7a and A7b "success" on permuted labels. Conformal
   coverage holds whatever the labels are, and rules (a)-(c) have no over-coverage penalty, so the check is not a
   negative control for the rule.
2. **Reported with the verdict, for every cell** (element × S2 group), on the held-out-soil copies and the K-M copies:
   (i) the interval score of A7a and A7b relative to the reference (A7.5, already registered);
   (ii) the median width relative to the **as-observed** reference width (the reference's median width on the
   as-observed test plots of the same cell);
   (iii) cells whose coverage lower CI bound is > 0.95 are labelled **"over-covered"** (checked per fold coverage and
   its 97.5% interval, as in rules (a) and (b); the folds are named). This label is descriptive and is not part of
   the rule.
3. **Any "success" or "pass" statement in the paper** names the over-covered cells and gives the interval score next
   to it.

### A7 outcome (note added 2026-11-19, after the A7 run; additions only, nothing above is changed)

Runs: analysis `runs/20261119_103021_v10_a7_rule` (code c007c4e; outputs `results/v0.10/a7/analysis/rule/20261119_103025`);
reporting-note items `runs/20261119_103417_v10_a7_report` (script `hv2bench/scripts/report_v10_a7.py`, commit d2def40;
outputs `results/v0.10/a7/analysis/report/20261119_103419`).

Registered verdict: A7a partial, A7b partial; no success claimed.

- A7a passes both one-pixel cells (over-covered in all folds; interval score 1.06-1.10x reference) and fails both
  full-mask cells on width (c) only: held-out width 1.42x (Cu) and 1.70x (Zn) reference; coverage 0.937-0.990 in all
  folds; interval score 1.13-1.19x.
- A7b passes both one-pixel cells (no over-covered folds; width 0.82-0.94x; interval score 0.92-0.97x) and fails both
  full-mask cells on coverage (a, b: 0/4): 0.764-0.871, below the reference.
- Worst held-out fold: soil 3 in 7 of 8 cells.
- Reporting note (c007c4e) applied: A7a's one-pixel passes are over-covered.
- Comparators (diagnostic, not ruled): registered M1 meets the rule in 3 cells on wet copies but under-covers
  as-observed one-pixel plots (Cu 0.886, Zn 0.840) and uses the not-validated index I_P.
- MARMIT-only sensitivity: A7a_M passes 3 of 4 cells (fails Zn full-mask width, 1.37x); A7b_M same pattern as A7b.
- I_S2 secondary (descriptive, direction stated in advance): Zn full-mask wettest quintile 0.848 [0.803, 0.887], in
  the predicted direction; Cu full-mask flat (0.900 [0.861, 0.932]); one-pixel bins n = 74-75, inconclusive.

Reading: a coverage-width trade-off. A7a restores coverage at a width cost in the full-mask group; A7b removes
one-pixel over-coverage without cost but does not repair the full-mask group. Analysis phase closed; no further
amendments planned.

### Clarification to the A7 outcome (note added 2026-11-19; additions only, nothing above is changed)

Clarification to the A7 outcome (19 Nov): 'A7b_M same pattern as A7b' refers to which cells pass and fail. In Cu
full-mask, A7b_M meets (a) in 3 of 4 folds and fails (b) 0/4; A7b meets (a) in 0 of 4.

Units note: the Lobell_2002 workbook ReadMe describes SMCv as gravimetric, while this file has used 'vol%'
throughout. Levels and results are unchanged; the unit label is to be confirmed against Lobell & Asner (2002, SSSAJ,
doi:10.2136/sssaj2002.7220) before the paper states it.

### Units resolved (note added 2026-11-19; additions only, nothing above is changed)

Units resolved (19 Nov): SMCv in Lobell_2002 is volumetric. The workbook ReadMe swaps
the SMCv/SMCg descriptions; the Database sheet computes SMCg = SMCv x water density / bulk density
(soil 3: 70/0.64 = 109.4), checked by analysis_v08_a3b.py:34. All 'vol%' labels stand.

### Post-hoc descriptive analyses (note added 2026-11-21; additions only, nothing above is changed)

The analyses below were made after the analysis phase closed. They are post-hoc and descriptive. They add no rule, no
threshold and no claim of success, and they change no registered result. No model was refitted; the 1,888 unlabelled
test plots were only passed through B's 15 saved outer models. Code: `hv2bench/scripts/descriptive_v12.py`.

- Test-split covariate-shift check (label-free): runs/20261121_140947_v12_testpred, runs/20261121_141426_v12_shift
  (same numbers as runs/20261121_141337_v12_shift; figure labels moved). I_S2 mixes soil type with moisture across plots,
  so this shows whether simulated copies lie inside real spectral variation, not that real plots are wet.
- Extra accuracy metrics for the M-T1 rows: runs/20261121_141335_v12_metrics.
- Conditional coverage, as-observed plots, 90%: runs/20261121_140944_v12_condcov.
- Trade-off effect sizes and M-F4 data: runs/20261121_141451_v12_tradeoff (same numbers as
  runs/20261121_141355_v12_tradeoff; figure range changed). The 0.90 and 1.25 lines in that figure are reference lines only.

## Note of 23 Nov 2026: post-hoc descriptive analyses v0.13 (addition only)

The warning-flag analysis and the list of under-covered bins below are POST-HOC, DESCRIPTIVE analyses. They are not registered
and support no pass/fail or success claim. No model was refitted, no new prediction was made, and no registered method, rule or
threshold was changed.

- Flag rule: flag a plot if I_S2 > P99 OR sigma-hat(element) > P99, where P99 is the 99th percentile of the real as-observed plots
  (train + test pooled), per S2 group and, for sigma-hat, per element. The rule was chosen after seeing the v0.12 results. Only this
  one rule was evaluated, and no threshold was tuned.
- Test plots are about half of the pool that defines P99, so the false-flag rate on test plots is not an out-of-sample estimate.
- Plain CV+, reference and A7a on MARMIT test copies were assembled from saved predictions with the A7 functions. A7b on MARMIT test
  copies is not available, because those predictions were never made. MARMIT copies are part of the A7a and A7b calibration set.
- Code: commit de68736 (hv2bench/scripts/flags_v13.py), committed before the permuted-label check and the real runs.
- Run folders: runs/20261123_101052_v13_flags_smoke (permuted labels, code check only); runs/20261123_101122_v13_flags
  (results/v0.13/flags/20261123_101123); runs/20261123_101152_v13_bins (results/v0.13/bins/20261123_101154; read from the saved
  tables of run 20261121_140944_v12_condcov).

## Note of 26 Nov 2026: manuscript title (addition only)

Title (26 Nov 2026): the manuscript title is 'Estimating Soil Copper and Zinc from PRISMA and Sentinel-2 under Varying Soil Moisture', replacing the A2 working title 'Physically Guided, Coverage-Calibrated Estimation of Soil Copper and Zinc from PRISMA and Sentinel-2'. Writing decision after the A7 outcome; no registered method, rule or result changes.

## Amendment A9: supporting test on 28 laboratory soils (registered 7 Dec 2026, before any A9 model output)

A9.0 Scope. The laboratory-derived moisture results of A3.1/A7 rest on four
soils (Lobell & Asner 2002). A9 repeats the same procedure with the measured
moisture response of 28 European soils (Hick et al. 2026, Eur. J. Soil Sci.;
MIT licence; clone commit 5297661042708e1a484870d14a3988a722420945;
inventory results/v0.15/a9prep/20261207_115209: 214 spectra, 350-2500 nm,
theta 0-66.6 vol%, one theta = 0 spectrum per soil). A9 is supporting and
descriptive. It does not change the title, objectives, the analysis model,
the interval methods, or any A1-A7 result or verdict. No model output on
Hick data existed when A9 was registered.

A9.1 Wet copies. For each Hick soil s and each level v in {5, 9, 16, 23}
vol% inside the soil's measured theta range (107 pairs; soils 2 and 19: 5
and 9 only; soil 14: 5, 9, 16), the transfer factor is made exactly as for
the Lobell copies: dry reference = the theta = 0 spectrum; per-wavelength
fit R/R_d = a + (1 - a) exp(-c theta) with the lob_setup mathematics
unchanged; factor evaluated at v; applied to the as-observed PRISMA and
Sentinel-2 inputs of every test plot with transfer_bundle; Sentinel-2 bands
via s2_response, PRISMA bands via gaussian_srf. No smoothing, despiking or
exclusion by fit error. A pair whose fit does not converge is dropped and
reported. The spike in soil 14 (theta = 0, 1899-1900 nm) is kept; the bands
it touches are reported.

A9.2 Methods and metrics. Plain CV+ and sigma-hat-scaled CV+ (reference),
calibrated on as-observed plots exactly as in A3.1/A7; test predictions from
the saved inner models exactly as for the Lobell copies. No wet calibration,
so no leave-one-soil-out. M1, A7a and A7b are not run in A9. Metrics:
coverage of 90% intervals and median width relative to the as-observed
reference, per element (Cu, Zn) x S2 group (full-mask, one-pixel) x soil x
level, pooled over test plots as in A3.1.

A9.3 Primary read-out. For each element x group x level (16 cells): median
over soils of reference coverage, with a 95% percentile bootstrap interval
over soils (2,000 resamples, seed 190000). Label each cell "below" (upper
bound < 0.90), "above" (lower bound > 0.90) or "contains 0.90". Report next
to the Lobell mean of the same cell (fig_mf3_data.csv). Pre-specified
summary: the full-mask under-coverage is "replicated" if full-mask Zn is
"below" at all four levels and full-mask Cu is "below" at 5 and 9 vol%;
"partly replicated" if at least one of these six cells is "below";
otherwise "not replicated". Plain CV+ is reported the same way,
descriptively. No pass/fail rule.

A9.4 Secondary (exploratory). Per soil, the reference coverage gap
(0.90 minus coverage, full-mask, mean over the soil's levels), Cu and Zn
separately, against organic carbon, clay and the Hick c-factor: Spearman rho
with a 95% bootstrap interval over soils (seed 190001), n = 28. Expected
direction: larger gap for higher organic carbon and clay. Property units are
not verified; ranks do not depend on them. No multiplicity correction;
labelled exploratory.

A9.5 Real wet spectra (as A3.5 b, c). The 214 Hick spectra, resampled to
the PRISMA and Sentinel-2 inputs, are predicted with the analysis model.
Drift = log-space prediction minus that of the soil's theta = 0 spectrum;
reference width relative to the theta = 0 spectrum. Reported as median and
range over soils in fixed theta bins 0 (reference), (0,10], (10,20],
(20,30], (30,45], >45 vol%. Descriptive; no coverage (no Cu/Zn labels).

A9.6 Checks. Hick loader verifies the six SHA-256 hashes of the inventory;
lob_setup with Lobell arrays passed in reproduces the saved Lobell factors
and the 16 Lobell copies (<= 1e-12); the soil/level parser (soil_of)
reproduces every saved Lobell soil/level label; as-observed predictions
reproduce the saved ones (<= 1e-12).

A9 clarification (7 Dec 2026, before any A9 model output): in A9.4,
'the Hick c-factor' of a soil is the mean of samples_cfactor.csv over
1000-2500 nm for that soil (the file gives one value per wavelength; it
varies about 26% within a soil). Smoke run 20261207_144007: 107 of 107
fits converged; soils 8, 13, 20, 27, 28 have a < 0 at some wavelengths
and no factor <= 0, so no pair is dropped (A9.1). The soil-14 spike
touches PRISMA bands 153 and 154, neither used by the analysis model,
and no Sentinel-2 band.

A9 outcome (7 Dec 2026). Run folders: predictions results/v0.15/a9/hick_units (run
runs/20261207_145806_v15_a9_pred; 80 unit files, 107 of 107 pairs, as-observed
check worst 3.6e-15, no non-finite value); permuted-label smoke
results/v0.15/a9/smoke/20261207_154238 (code check only); analysis
results/v0.15/a9/20261207_154407 (run runs/20261207_154408_v15_a9_analysis;
as-observed intervals equal the saved A3.1 run, max |difference| 0);
independent re-checks and the supplementary figure
results/v0.15/a9/20261207_154407_report (13 of 13 re-checks <= 1e-12).
Pre-specified summary (A9.3, reference, full-mask): "partly replicated"
(full-mask Zn "below" at 5, 9, 16 and 23 vol%; full-mask Cu "contains 0.90"
at 5 and 9 vol%). Labels of the 16 reference cells: 4 below, 2 contains 0.90,
10 above. Plain CV+ (descriptive): 15 below, 1 contains 0.90, 0 above.
A9.4 exploratory. Two readings were fixed before the real analysis and after
the permuted-label smoke (commit 7785a8f): values within 1e-12 count as equal
when a bound is compared with 0.90 and when the A9.4 gap is ranked. No
registered rule, threshold or design element of A9 was changed.

## Amendment A10: analyses requested in the supervisor's review (registered 18 Dec 2026, before any A10 output)

A10.0 Scope. Requested after all A1-A9 results were known. A10 changes no
earlier result or verdict, and has no success rule. All results are reported
whatever they show. Elements Cu and Zn, 90% intervals, the analysis model B
and its saved units; cells are element x S2 group. Coverage, width and
interval score as in A7 (pooled over plots and repeats; plot bootstrap within
S2 group, 2,000 resamples, seed 200000, 95% percentile intervals).

A10.1 (R1) Widths in mg/kg and a label-only interval. For every method of the
A7 table: median width and mean interval score in mg/kg on the as-observed
plots, the held-out-soil copies and the K-M copies. Label-only interval: per
outer training fold and S2 group, the floor(0.05 (n+1))-th and
ceil(0.95 (n+1))-th smallest training label; no spectrum is used, so it is
the same for every copy of a plot. Primary read-out: interval score of each
method divided by that of the label-only interval, per cell and test set.
A method is called "no better than label-only" in a cell if the 95% interval
of this ratio contains or lies above 1. Also reported: the share of the label
range (minimum to maximum, and 1st to 99th percentile) that the median width
takes up.

A10.2 (R2) Kubelka-Munk in the SWIR only. Levels k1-k4 with the unchanged w
values, applied to inputs with a centre wavelength of at least 1273 nm (the
start of region SWIR-1 of A4: PRISMA bands and S2 B11, B12); all other inputs
stay as observed. Predictions from the 75 saved inner models. Reference
coverage and median width per cell and level, next to the full-spectrum K-M
result.

A10.3 (R3) Known moisture level. For a test copy at level v in {5, 9, 16, 23}
vol%, the calibration set holds only copies at the same level v, from
laboratory soils other than the test soil; the scores are those of the
reference method (|z - mu| / (sigma-hat + beta), each copy with its own
sigma-hat, beta = 0.1 x the median sigma-hat of the calibration copies,
Mondrian by S2 group). (a) Leave-one-soil-out over the four Lobell soils.
(b) Calibration on the four Lobell soils, test on the 28 Hick soils at the
same level. Primary read-out: coverage per cell and level, and the interval
score against the reference and the label-only interval. The level is the
laboratory moisture of the copy; the soil type stays unknown.

A10.4 (R4) Within-level comparison and a stronger detector.
(a) Reference coverage inside and outside the real 1-99% I_S2 range, and
unflagged and flagged (rule of v0.13), separately for each copy type, soil
and level; only strata with at least 100 copies on both sides are compared.
Primary: number of such strata with lower coverage inside.
(b) Primary detector: Mahalanobis distance on the 192 standardised inputs of
the model (180 PRISMA bands, 12 S2 bands), mean and Ledoit-Wolf covariance
from the real plots of the training fold, separately per S2 group. Threshold:
95th percentile of the distances of the training plots, each scored by a fit
without its inner fold. No wet copy and no label is used. Read-out per copy
type, soil and level: share of copies detected, false-alarm rate on held-out
real plots, and reference coverage of undetected copies.
Pre-specified summary, full-mask group, at 5 vol%, median over the 32
laboratory soils: "detected" if at least 80% of copies are detected, "partly
detected" from 20% to below 80%, "not detected" below 20%.
(c) Scene level: 2,000 random scenes of 50 held-out plots of one S2 group and
one copy condition (seed 200001); a scene is flagged if its number of detected
plots exceeds the 95th percentile of that number over real scenes. Share of
flagged scenes per condition.
(d) Secondary, exploratory: a histogram gradient boosting classifier of real
training plots against their MARMIT copies, tested on the laboratory copies
of held-out plots.

A10.5 (R5) Laboratory ranking on wet copies. The analysis of Fig. 6 with the
prediction and sigma-hat of the 15 outer models on MARMIT m1-m7, K-M k1-k4
and the 16 Lobell copies. Read-out: share of squared log error removed by the
20% of plots with the highest sigma-hat, all plots and per S2 group, next to
random and oracle.

A10.6 (R6) Moisture-aware calibration on the 28 soils. A7a and M1 (I_S2),
calibrated on the as-observed plots, the 3 MARMIT copies and the 16 Lobell
copies of all four soils; tested on the 107 Hick soil-level pairs. Read-out
as A9.3 (median over soils, soil bootstrap, seed 200002), with width and
interval score against the reference and the label-only interval. A7b is not
run.

A10.7 (R7) Band rule per fold. The rule of A3.0 (a), threshold 0.05, computed
on the training plots of each of the 15 outer folds (spectra only). Read-out:
the bands that differ from the fixed list in each fold. No refit follows.

A10.8 Title. The manuscript title becomes "Estimating Soil Copper and Zinc
from PRISMA and Sentinel-2 under Simulated Soil Moisture Variation", on the
supervisor's request. Writing decision; no method or result changes.

A10 outcome (18 Dec 2026). Run folders: R2 predictions results/v0.16/a10/kmswir_units
(run runs/20261218_141319_v16_a10_r2; 75 of 75 files, no STOP file, no non-finite
value, as-observed reload check worst 4.4e-15; unit r0f0k0 from the timing run
runs/20261218_114958_v16_a10_r2_timing); analysis results/v0.16/a10/20261218_141906
(run runs/20261218_141907_v16_a10_analysis; parts in the order R1, R3, R4, R2, R5,
R6, R7; 7 of 7 internal checks <= 1e-12, among them the A7 intervals and the Hick
reference intervals equal to the saved runs, max |difference| 0); independent
re-check results/v0.16/a10/20261218_141906_recheck2 (run
runs/20261218_144324_v16_a10_recheck; 19 of 19 checks, 16 of 16 tables, worst
|difference| 4.4e-13); tables and report docs/a10/ (A10_report.md); permuted-label
smoke results/v0.16/a10/smoke/20261218_114456 (code check only).
R4 summary word (A10.4 b, full-mask, 5 vol%, median over the 32 laboratory soils):
"detected" (median share detected 0.887; range over soils 0.052 to 1.000).
"No better than label-only" (A10.1), 55 of 96 method x cell x test-set rows:
held-out-soil copies: all eight A7 methods (cvplus, ref, A7a, A7b, A7a_M, A7b_M,
M1_IS2_W, M1_IP_reg) in all four cells (Cu and Zn, full-mask and one-pixel);
K-M copies: all eight methods in Cu full-mask and in Zn full-mask; ref, A7a, A7a_M,
A7b and A7b_M in Cu one-pixel; A7a and A7a_M in Zn one-pixel; as-observed plots:
none.
Deviations: no registered definition, rule, threshold or seed was changed. Readings
fixed in the code before any A10 output (commit 4a4af25, analysis_v16_a10.py
docstring): in A10.4 (b) "standardised" is a step of the detector (z-scores from the
fitted plots); in A10.4 (c) a scene is drawn from the held-out plots of one outer
fold; in A10.4 (a) the unflagged / flagged split is not available for the Hick and
the SWIR-only K-M copies (the v0.13 rule needs the outer models' sigma-hat on the
copy, which the saved units hold only for MARMIT, K-M and Lobell copies; no new
prediction was made), so 444 of the 1,104 R4 (a) rows carry the note "not
available". Operational: each table is also written as its own .md (commit 9622d7c,
output only, before the runs); the first re-check run (runs/20261218_143248) failed
on a comparison bug (empty text cells counted as different; every number matched)
and was repeated after the fix (commit b496b80); the first report run
(runs/20261218_145357) stopped because its input list was missing and wrote
nothing.
