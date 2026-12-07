# v0.15-a9prep: Hick et al. (2026) laboratory moisture spectra, inventory (inputs only)

No model output: no prediction, no refit, no moisture copy, no transfer fit, no coverage number. The repository was read as CSV only (notebook not run, environment not installed, nothing imported from it).

## 1. Source

https://github.com/DeniseHck/soil-moisture-reflectance-spectroscopy, commit `5297661042708e1a484870d14a3988a722420945` (2026-04-08T00:42:18+02:00), cloned 2026-12-07 into data/Hick_2026/raw (git-ignored). MIT licence. Cite Hick, D., Chapman, P. J., Breure, T. S., & Ziv, G. (2026), European Journal of Soil Science (README DOI is a placeholder `[insert DOI here]`; check later); Zenodo 10.5281/zenodo.19461911.

| file | bytes | sha256 |
|---|---|---|
| Data/sample_spectra.csv | 16938490 | 9c68576f4f7c906c307d789e30c63d6411a52d722a79a64cef4a1a72a67601cc |
| Data/samples_attributes.csv | 2209 | f19fff6d42f21a7acefbd975919752cca554faf03048d4cf1c598aa11199c2c6 |
| Data/samples_cfactor.csv | 1110240 | 27ef81e004e850fb70195b8fa1d13a2c4732d17ca50db9fe591e8c93bd64b093 |
| Data/samples_LUCASID_lookuptable.csv | 1101 | 1ea8222c139e269d307d14fcd3162e3dd950c68a97746591f6cfae87c0f72b96 |
| Data/samples_sfactor.csv | 1090548 | 935ad2aefb4c579f54fe68150f3c47bd3a0ecdd62e5c65eca71ce9a94415da04 |
| LICENSE | 1089 | 8b748e2bd7eb69d252f4e5444ce3ef2fe7f9532ddf68147a2d777ab8b5135ba6 |

## 2. Spectra (Data/sample_spectra.csv)

- Layout: **long**, one row per (sample, SM, wavelength). Columns: wavelength, SM, reflectance, sample. 460,314 rows x 4 columns.
- Spectra: 214 (sample, theta) pairs over 28 samples; every spectrum has all 2151 wavelengths: True; duplicate (sample, SM, wavelength) rows: 0.
- Wavelength: 350-2500 nm, step 1 nm, gaps: none.
- Reflectance: 0.0174-0.5792 (0-1 scale, not %); NaN 0, negative 0, > 1 0, exactly 0 0.

### Wavelength coverage

- **PRISMA, analysis model**: 180 bands, centres 402.4-2462.8 nm (A1.4 Gaussian, FWHM = local spacing 5.6-11.3 nm). Covered (+/- 3 sigma inside 350-2500 nm, no gap): 180 of 180; largest Gaussian mass outside the file 0.0e+00 (band 0, 402.4 nm). **Not covered: none.**
- All 230 PRISMA bands (for reference): covered 230 of 230; not covered: none.
- **Sentinel-2 B1-B12 (B10 excluded), S2A and S2B responses**: the file grid lies on the response grid: True. Largest share of a response outside the file grid: 0.0e+00. **Not covered: none.**

| platform | band | response_from_nm | response_to_nm | share_outside_file | covered |
|---|---|---|---|---|---|
| S2A | B1 | 412 | 456 | 0 | True |
| S2A | B2 | 456 | 533 | 0 | True |
| S2A | B3 | 538 | 583 | 0 | True |
| S2A | B4 | 646 | 684 | 0 | True |
| S2A | B5 | 695 | 714 | 0 | True |
| S2A | B6 | 731 | 749 | 0 | True |
| S2A | B7 | 769 | 797 | 0 | True |
| S2A | B8 | 760 | 907 | 0 | True |
| S2A | B8A | 837 | 881 | 0 | True |
| S2A | B9 | 932 | 958 | 0 | True |
| S2A | B11 | 1539 | 1682 | 0 | True |
| S2A | B12 | 2078 | 2320 | 0 | True |

(S2B rows: s2_coverage.csv; per PRISMA band: prisma_coverage.csv.)

### Moisture per sample (theta = column SM, vol%)

| Sample | Spectra | theta values (vol%) | min theta | max theta | lowest theta = 0 (dry spectrum present) | Lobell levels 5/9/16/23 in range |
|---|---|---|---|---|---|---|
| 1 | 8 | 0.00, 6.49, 13.96, 23.27, 29.33, 34.12, 40.89, 47.94 | 0.00 | 47.94 | yes | 5, 9, 16, 23 |
| 2 | 4 | 0.00, 4.75, 9.50, 14.25 | 0.00 | 14.25 | yes | 5, 9 |
| 3 | 8 | 0.00, 7.87, 17.31, 23.61, 31.48, 39.35, 47.22, 55.09 | 0.00 | 55.09 | yes | 5, 9, 16, 23 |
| 4 | 7 | 0.00, 7.53, 24.10, 31.63, 37.65, 45.18, 52.71 | 0.00 | 52.71 | yes | 5, 9, 16, 23 |
| 5 | 8 | 0.00, 7.64, 15.29, 22.93, 30.58, 38.23, 45.87, 53.52 | 0.00 | 53.52 | yes | 5, 9, 16, 23 |
| 6 | 9 | 0.00, 5.54, 11.09, 13.31, 22.18, 27.73, 33.27, 38.81, 39.92 | 0.00 | 39.92 | yes | 5, 9, 16, 23 |
| 7 | 6 | 0.00, 8.27, 15.16, 20.67, 27.56, 34.45 | 0.00 | 34.45 | yes | 5, 9, 16, 23 |
| 8 | 8 | 0.00, 4.38, 9.45, 12.25, 18.29, 22.75, 27.12, 29.75 | 0.00 | 29.75 | yes | 5, 9, 16, 23 |
| 9 | 11 | 0.00, 5.33, 11.52, 17.07, 22.30, 26.35, 31.69, 36.28, 43.75, 48.02, 55.48 | 0.00 | 55.48 | yes | 5, 9, 16, 23 |
| 10 | 8 | 0.00, 7.82, 13.03, 19.55, 26.06, 32.58, 39.09, 45.60 | 0.00 | 45.60 | yes | 5, 9, 16, 23 |
| 11 | 8 | 0.00, 5.19, 11.42, 15.57, 20.76, 25.95, 31.14, 36.33 | 0.00 | 36.33 | yes | 5, 9, 16, 23 |
| 12 | 8 | 0.00, 5.23, 10.46, 15.69, 20.92, 26.15, 31.38, 36.61 | 0.00 | 36.61 | yes | 5, 9, 16, 23 |
| 13 | 6 | 0.00, 7.84, 23.52, 39.20, 47.04, 54.88 | 0.00 | 54.88 | yes | 5, 9, 16, 23 |
| 14 | 6 | 0.00, 4.07, 8.13, 13.01, 16.26, 20.32 | 0.00 | 20.32 | yes | 5, 9, 16 |
| 15 | 8 | 0.00, 6.38, 12.76, 19.14, 25.52, 31.90, 38.28, 44.66 | 0.00 | 44.66 | yes | 5, 9, 16, 23 |
| 16 | 9 | 0.00, 2.04, 6.64, 13.55, 19.38, 27.20, 34.00, 41.03, 48.14 | 0.00 | 48.14 | yes | 5, 9, 16, 23 |
| 17 | 8 | 0.00, 7.04, 15.49, 21.12, 28.16, 35.20, 42.24, 49.28 | 0.00 | 49.28 | yes | 5, 9, 16, 23 |
| 18 | 6 | 0.00, 7.54, 12.56, 25.12, 37.68, 43.96 | 0.00 | 43.96 | yes | 5, 9, 16, 23 |
| 19 | 5 | 0.00, 4.90, 6.23, 10.39, 15.59 | 0.00 | 15.59 | yes | 5, 9 |
| 20 | 9 | 0.00, 5.45, 11.99, 16.35, 21.80, 27.25, 32.70, 40.33, 54.50 | 0.00 | 54.50 | yes | 5, 9, 16, 23 |
| 21 | 8 | 0.00, 8.90, 16.45, 21.73, 30.18, 38.63, 45.12, 53.42 | 0.00 | 53.42 | yes | 5, 9, 16, 23 |
| 22 | 8 | 0.00, 6.14, 9.42, 15.07, 20.37, 26.37, 36.67, 37.08 | 0.00 | 37.08 | yes | 5, 9, 16, 23 |
| 23 | 6 | 0.00, 7.87, 19.68, 32.80, 39.36, 45.92 | 0.00 | 45.92 | yes | 5, 9, 16, 23 |
| 24 | 6 | 0.00, 5.88, 23.50, 28.43, 34.78, 42.18 | 0.00 | 42.18 | yes | 5, 9, 16, 23 |
| 25 | 9 | 0.00, 5.57, 11.13, 12.24, 16.70, 21.15, 27.82, 33.39, 38.95 | 0.00 | 38.95 | yes | 5, 9, 16, 23 |
| 26 | 9 | 0.00, 4.97, 10.95, 14.93, 19.90, 24.88, 29.85, 34.83, 36.81 | 0.00 | 36.81 | yes | 5, 9, 16, 23 |
| 27 | 7 | 0.00, 5.11, 10.21, 20.42, 25.52, 30.63, 35.73 | 0.00 | 35.73 | yes | 5, 9, 16, 23 |
| 28 | 11 | 0.00, 6.28, 12.56, 18.84, 25.12, 31.40, 37.68, 43.96, 50.24, 56.52, 66.57 | 0.00 | 66.57 | yes | 5, 9, 16, 23 |

- Overall: 214 spectra; theta 0-66.57 vol%; 28 of 28 samples have a theta = 0 spectrum (oven-dry vs air-dry not stated in the repository); spectra per sample 4-11 (median 8); max theta per sample 14.25-66.57 (median 44.31).
- Lobell & Asner (data/Lobell_2002, lob_data): 4 soils, 41 spectra, SMCv 0-70 vol% (per soil max: 32, 58, 70, 44). Hick reaches 66.6 vol% (below Lobell's 70).
- Lobell levels inside a sample's range (lob_setup rule, counted only, no copy made): 107 of 112 sample-levels; 23 vol% is out of range for 3 samples.

### Noise check (no smoothing; report only)

Point-to-point jump |R(l+1) - R(l)| between neighbouring 1-nm samples inside the window, per spectrum; mean and max over all spectra (reflectance units).

| Window | Wavelengths | Mean jump (all 214) | Max jump | Max at | Mean jump, theta = 0 | Mean jump, theta > 0 | Mean reflectance |
|---|---|---|---|---|---|---|---|
| 1350-1450 nm | 101 | 4.92e-04 | 2.71e-03 | sample 5, theta 53.52, 1386-1387 nm | 2.85e-04 | 5.23e-04 | 2.13e-01 |
| 1800-1950 nm | 151 | 7.69e-04 | 1.88e-02 | sample 14, theta 0.00, 1899-1900 nm | 5.67e-04 | 8.00e-04 | 1.90e-01 |
| 2401-2500 nm (> 2400) | 100 | 2.80e-04 | 9.14e-04 | sample 26, theta 4.97, 2430-2431 nm | 3.11e-04 | 2.75e-04 | 1.49e-01 |
| 700-800 nm (reference, not in the brief) | 101 | 3.13e-04 | 8.88e-04 | sample 28, theta 6.28, 701-702 nm | 4.24e-04 | 2.96e-04 | 1.64e-01 |

## 3. Soil properties

- samples_attributes.csv: 28 rows x 13 columns: index, BD 0-20, OC_y, clay, sand, silt, CaCO3, Ox_Fe, NUTS_0, LC1_Desc, USDA, Soil_Code, Texture. No unit is stated in the file or the README except BD (see table). Categorical: NUTS_0 (16 countries), LC1_Desc, USDA, Soil_Code, Texture. Missing values (all columns): 0.
- clay + silt + sand: 99-101 (median 100).
- Sample IDs identical in all five files: True (28 IDs, 1-28).

| Property | Unit | n | Missing | Min | Median | Max |
|---|---|---|---|---|---|---|
| OC_y | not stated (g/kg as in LUCAS topsoil, unverified) | 28 | 0 | 5 | 16.45 | 75.3 |
| clay | not stated (%, unverified) | 28 | 0 | 2 | 17 | 62 |
| silt | not stated (%, unverified) | 28 | 0 | 3 | 42 | 90 |
| sand | not stated (%, unverified) | 28 | 0 | 1 | 28.5 | 95 |
| CaCO3 | not stated (g/kg as in LUCAS topsoil, unverified) | 28 | 0 | 0 | 0.5 | 369 |
| Ox_Fe | not stated (g/kg as in LUCAS topsoil, unverified) | 28 | 0 | 0.3 | 2.15 | 9.7 |
| BD 0-20 | g cm-3 (README: S = theta / (1 - BD / 2.65), 2.65 g cm-3; 0-20 cm from the column name) | 28 | 0 | 0.813 | 1.238 | 1.574 |

- samples_cfactor.csv: 28 rows x 2152 columns (index + 2151 wavelengths 350-2500 nm); NaN 0. samples_sfactor.csv: 28 x 2102 (index + 2101 wavelengths 400-2500 nm); NaN 0. Both are derived by the authors' notebook (c-factor of the exponential decay; s-factor on degree of saturation, README); not used here.
- samples_LUCASID_lookuptable.csv: columns sample, POINTID, TH_LAT, TH_LONG; 28 rows, POINTID present for 27 (27 unique), missing for 1 (sample 22, NUTS_0 UK). Survey year: **not stated** in the file or the README. The file also holds coordinates (TH_LAT, TH_LONG): not reproduced here. No join to the LUCAS heavy-metals file was attempted (that file has no POINT_ID; HANDOFF section 8, item 1).

## 4. Code reuse check (code read only; nothing run except the read-only helpers named in section 2)

| Used for | File:lines / function | Expects | Hick as is? | Adapter needed |
|---|---|---|---|---|
| Lobell spectra loader | analysis_v08_a3b.py:248-265 `lob_data()` | data/Lobell_2002/raw/Lobell_2002.csv with the recorded SHA-256 (LOB_SHA), one tab file per spectrum (columns Wvl, R; one shared grid); meta columns ID, SMCv, Name, Refl_file -> soil, smc (vol%), short | **no** | a Hick loader returning the same (meta, wl, R): meta with soil = sample, smc = SM (vol%), Name (e.g. 'Hick <id>'); wl = 350-2500 nm; R (214, 2151) from the long CSV pivoted; its own SHA check |
| A3.5 setup: resampling, dry reference, transfer fit, level factors | analysis_v08_a3b.py:282-332 `lob_setup(b)` | calls lob_data() internally (not a parameter); b.wl['prisma'] (230), b.wl['s2']; returns Rp, Rs, dry, dry_of, fit, factors keyed 's{soil}v{level}' | **no** | lob_setup with (meta, wl, R) as arguments (or a Hick copy of it); the math itself needs no change; the signature hash would differ (intended) |
| A3.5 (b) drift and (c) interval width / E_Lob | analysis_v08_a3b.py:674-914 `stage_lobell` ((b) drift from the `# (b) drift` block, (c) from `# (c) widths`); helper analysis_v08_a3b.py:619-621 `near23` | saved prediction units results/v0.8/a3/lob_units/*.npz (stage lobpred) whose signature equals lob_setup's; meta.Name, meta.soil, meta.smc; dry_of; levels from factors; 4 soils | **no** | needs new predictions of the saved models on Hick spectra (a lobpred-like stage with its own units folder) = model output, not allowed in this block; plus the loader / setup adapters above and a two-digit-safe level parser |
| Lobell transfer factor -> wet copy of a plot (A3.5 transfer, A7 P1/P2) | analysis_v08_a3b.py:342-347 `transfer_bundle(b, Fp, Fs)`; factors built in analysis_v08_a3b.py:323-327 (lob_setup) | Fp (230,), Fs (12,) factors on PRISMA / S2 bands; clip as-observed at 0, multiply | yes (given factors) | none for the function; the factors come from lob_setup (adapter above) |
| A7 wet sets: the 12 Lobell copies per held-out-soil fold | run_v10_a7.py:82-88 `setup()` (levels = list(Lb['factors'])), 101-126 `input_bundle` / `copy_bundle`; W_s and `soil_of` in analysis_v10_a7.py:81-83 | AB.lob_setup factors for 4 soils x 4 levels = 16; W_s = levels of the 3 soils other than the held-out soil = 12 copies (analysis_v10_a7.py docstring) | **no** | lob_setup adapter; W_s definition for 28 samples (which samples / levels enter a fold) is a registration matter for A9, not a code change |
| S2 response | analysis_v08_a3b.py:268-279 `s2_response(sheet)` | sheet 'S2A' / 'S2B'; data/Sentinel2_SRF/raw xlsx with SRF_SHA; returns (grid nm, W (12, n)) in S2_COLS order (B10 left out). lob_setup aligns by searchsorted: the file grid must lie on the response grid | yes | none (Hick grid on the response grid: True) |
| PRISMA resampling of lab spectra | ossl.py:73-78 `gaussian_srf`, 65-70 `local_spacing` (called in lob_setup: `Wp = O.gaussian_srf(wl, wp, O.local_spacing(wp))`); also 81-83 `resample` | source grid (any, nm), 230 PRISMA centres; rows normalised on the source grid; band rule analysis_v08_a3b.py:350-358 `b_input_bands` (180 bands) | yes | none |
| Level-name parsing | analysis_v08_a3b.py:499 (`int(k[1])`, stage_lobfit) and analysis_v08_a3b.py:925-926 `lv()`: `int(level[1])` | one-digit soil IDs ('s4v23') | **no** | sample IDs 1-28: 's12v5' would give soil 1; use the parser of analysis_v10_a7.soil_of (`int(level[1:].split('v')[0])`) or new level keys |

- **Dry-reference rule (Lobell)**: R_d = each soil's spectrum with the lowest SMCv (`dry[s] = d.smc.idxmin()`, in analysis_v08_a3b.py:282-332); in Lobell every soil's driest spectrum is at SMCv 0. Hick: every sample has a theta = 0 spectrum, so the same rule picks theta = 0.
- **Lobell copies**: SMC_LEVELS = (5, 9, 16, 23) vol% (analysis_v08_a3b.py:100, A2.4), per soil; a level outside the soil's measured range is skipped (none were for Lobell: 16 factors = 4 soils x 4 levels). No binning: the factor is evaluated at the exact level from the per-soil, per-wavelength fit R/R_d = a + (1 - a) exp(-c SMC) (c on 2000 log-spaced values in [1e-3, 3] per vol%, analysis_v08_a3b.py:101). A7 W_s per held-out-soil fold = 3 MARMIT copies + the 3 other soils x 4 levels = 12 Lobell copies.
- The adapters are not written in this block.
