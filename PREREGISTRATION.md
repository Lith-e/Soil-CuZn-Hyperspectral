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
