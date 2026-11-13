# Handoff: hv2bench (state on 2026-11-13)

For a new session or collaborator. Read this, then CLAUDE.md (working rules) and PREREGISTRATION.md
(registered analysis; amendments A1, A2, A3 and the E_Lob layout amendment; outcome notes for A2 and A3
part 1). This is a working document, not a record of results: the numbers of record are in
PREREGISTRATION.md and in the run folders. Code: `hv2bench/` (package), `hv2bench/scripts/` (runners),
`scripts/` (wrappers, downloads). Environment: `.venv` only (Python 3.12, uv).

## 1. Goal and title

Estimate soil copper and zinc from satellite data (PRISMA hyperspectral + Sentinel-2), with calibrated
uncertainty, on the HYPERVIEW2 benchmark. Working title (fixed in A2): **"Physically Guided,
Coverage-Calibrated Estimation of Soil Copper and Zinc from PRISMA and Sentinel-2"**. Background:
`TEEP_Research_Context (1).md`, `Revised-Plan--SoilEstimationUsingHSI.pdf`.

Central question since A3 (the supervisor's alternative direction): how reliable are the predictions and
their intervals when the soil is wet, and why. No new model family: A3 adds calibration, diagnostics and
descriptive analyses around one fixed model.

## 2. Data and labels

- **HYPERVIEW2** (`data/HYPERVIEW2/`, never edit): 1,876 training plots with labels B, Cu, Zn, Fe, S, Mn
  (`train_gt.csv`); 1,888 test plots without public labels (never used for tuning). Inputs used: PRISMA
  patch mean (230 bands) and S2 soil-masked mean (12 bands). Cached features: `data/features/hv2bench/`.
- **Labels are Mehlich-3** (organisers, personal communication, J. Nalepa, 10 Nov 2026; not stated in the
  README). Cu and Zn are reported in 0.1 mg/kg steps (Cu has 28 distinct values).
- Known artefacts: 15 PRISMA bands with exact zeros (`epo.ZERO_BANDS`); 30 low-signal bands on the audit
  list (`data.PRISMA_DROP_AUDIT`, contains all 15); S2 "one-pixel" plots (374) form a separate
  subpopulation ("S2-coverage subpopulation shift"; the other 1,502 are "full-mask").
- **Lobell & Asner (2002) laboratory spectra: now in use.** `data/Lobell_2002/` (git-ignored; 4 soils, 41
  spectra, 350–2490 nm, moisture in vol%). From the MARMIT repository, with permission (personal
  communication, S. Jacquemoud, 10 Nov 2026; A3.5). Never commit or redistribute; cite Bablet et al. 2018,
  Dupiau et al. 2022 and Lobell & Asner 2002. Download and SHA-256: runs/20261112_102412_download_lobell.
- **Sentinel-2 response functions** (ESA, v4.0): `data/Sentinel2_SRF/` (git-ignored, no redistribution).
  Used only to bring laboratory spectra to the S2 bands. Needs `openpyxl`.
- **LUCAS: not opened.** The LUCAS Heavy Metals file has not been provided; there is no `data/LUCAS/`. The
  LUCAS rows of OSSL have not been used either (JRC licence, A1.2).

## 3. Evaluation protocol

- Grouped CV: `cv.make_groups` (identical label vectors / identical PRISMA spectra share a group; 1,788
  groups), `cv.repeated_folds(groups, 5, 3, seed=0)` → 5 folds × 3 repeats (rng seed 0 + 1000·r).
- Primary endpoints: Cu and Zn nMSE (MSE / MSE of the training-fold mean); six-element score secondary.
- Non-inferiority and paired tests: Nadeau–Bengio corrected t (n_test/n_train = 0.25), Wilcoxon, Holm.
- Fixed seeds in use: winner `random_state=1` and seeded PCA (v0.4.1); conformal inner folds 10000+100r+f;
  wet copies for augmentation 60000+100r+f; A2.8 subsets 80000+f; A3.3 calibration copies 90000+100r+f;
  A3.7 permutations 110000+100r+f.
- Moisture models: MARMIT (levels m1–m4 main range, m5–m7 stress), Kubelka–Munk (k1–k4, held out),
  Lobell-transfer (5, 9, 16, 23 vol% × 4 soils, applied to the HYPERVIEW2 plots; "E_Lob").

## 4. Models

**Main ("analysis") model since A3.0: B** = the in-fold winner with the 30 audit-list bands removed
(band 1 kept): `HypeSpectralInFold(drop_bands=PRISMA_DROP_AUDIT)`, 180 PRISMA bands in the Cu and Zn input,
Cu and Zn only (no six-element score). This is a post-hoc deviation from A2.3, reported as such. B stays
the main model whatever any later result is.

| Model (grouped 5×3, nMSE mean ± SD) | Bands | Cu | Zn | Score |
|---|---|---|---|---|
| v0.4.1 winner (benchmark row; sensitivity model) | 186 | 0.538 ± 0.032 | 0.374 ± 0.031 | 0.422 ± 0.014 |
| A: zero bands removed (A2.3) | 183 | 0.534 ± 0.035 | 0.377 ± 0.030 | 0.420 ± 0.014 |
| **B (main model)** | 180 | 0.534 ± 0.032 | 0.372 ± 0.029 | not computed |

- The one B refit (15 full + 75 inner CV+ fits) saved every fitted model: `results/v0.8/a3/models/`
  (106 joblib files, 34 GB, git-ignored) and its predictions `results/v0.8/a3/units/`. **Everything after
  it is prediction only. Do not refit.**
- Also saved (repeat 0): augmentation only, winner + CLR, winner + SG derivative (the A3.8a models).
- The 15-model benchmark stays as run; its winner row is the v0.4.1 model.
- Reference points: tuned ExtraTrees score 0.488, best deep model (Grouped Mamba) 0.547 (Phase-0 report,
  runs/20261031_150634_phase0_final).

## 5. Pre-registration: tags and outcomes

Tags (local): `prereg-v1`, `prereg-v1-a1`, `prereg-v1-a2`, `prereg-v1-a3`, `prereg-v1-a3-elob`, `prereg-v1-a4`.

**prereg-v1 (2026-11-04):** items 1–12.

**A1 (2026-11-07):** only the proxy OM_vis passed validation; weighted conformal not applicable; E4
variant 1 (concept bottleneck) failed non-inferiority (negative result). MARMIT from the published
equations, levels m0–m7; Gaussian resampling with FWHM = band spacing (A1.4).

**A2 (2026-11-10):** title fixed. Pilot of E4 variant 2 (MARMIT-EPO): **NOT SUCCESS** ("augmentation
only": accuracy within +0.02, held-out moisture loss reduced 21.2 %, below the 40 % required). A2.6 not
run. A2.3 zero-band sensitivity → supplement. A2.8 learning curve flattened. A2.9 LUCAS: not run.

**A3 (2026-11-12): what has been run** (details: "A3 outcome, part 1" in PREREGISTRATION.md for the first
five rows; the later rows are **not yet in an outcome note**):

| Item | State | Short reading | Table |
|---|---|---|---|
| A3.0 (f) accuracy of B | done | unchanged by the band rule | analysis/tables/20261112_155401 |
| A3.8 (a) moisture table under B | done, descriptive | the two held-out moisture models rank the methods differently | same |
| A3.1 coverage under simulated moisture | done | reference method under-covers in the full-mask group, over-covers in the one-pixel group; plain CV+ loses coverage everywhere | analysis/coverage/20261112_155404 |
| A3.2 index, simulated part | done | **I_P (NINSOL) not validated** (fails in the one-pixel group); I_P2 fails; I_S2 holds | analysis/index/20261112_155439 |
| A3.3 / A3.4 on Kubelka–Munk | done, **exploratory** | rule at 90 %: Cu met, Zn not met; no flag is ever set; no claim | analysis/calib/20261112_155821 |
| A3.0 (h) budget curve of B | done | ranking by uncertainty beats random, far from the oracle | analysis/budget/20261113_094430 |
| A3.5 (a) fit error, A3.2 V3 | done | MARMIT fits measured wet soil better than Kubelka–Munk; all three indices track moisture in the lab | analysis/lobfit/20261113_094438 |
| A3.5 (b), (c) drift and width | done | no model clearly steadier than B; plain CV+ intervals do not widen | analysis/lobell/20261113_095915 |
| A3.5 follow-up (per-plot change, S2 split) | done, descriptive | same S2-group split on the transfer copies | analysis/lobdesc/20261113_102420 |
| A3.3 / A3.4 on E_Lob | done, **exploratory** | layout fixed in the amendment tagged `prereg-v1-a3-elob` (3 I_P bins × 4 levels, four soils pooled, empty cell = miss); rule not met for Cu or Zn; no copy flagged | analysis/elob/20261113_102254 |
| Band check for the direct route | done | B's highest band is 225 (2462.8 nm); bands 227–229 are cut at the end of the file and reach no model | analysis/bands/20261113_102615 |
| A3.5 follow-up: plot bootstrap of the S2-group coverage | done, descriptive | intervals that keep a plot's soil copies together confirm the S2-group split; not applied to the A3.3 rule | analysis/lobboot/20261113_105619 |
| A3.7 reliance analysis | done | every one of the 15 zones passes both 0.02 thresholds for Cu and Zn, so the thresholds do not single out zones; single-zone wetting adds up to far more than whole-spectrum wetting | analysis/reliance/20261113_110119 |
| A3.7 follow-up: top-3 counts per zone | done, descriptive | Cu: Z4 and Z11 lead; Zn: Z11, Z4, S2-VNIR; one-pixel Zn differs (Z1, Z2) | analysis/top3/20261113_111513 |
| **A4 (exploratory; tag `prereg-v1-a4`)**: Shapley split of the whole-spectrum moisture effect over six band groups | done, descriptive | SWIR-1 (1273–1808 nm) carries about half to two thirds of the change, S2-VNIR about a quarter to a third, VIS 9–18 %; no threshold, no claim | results/v0.8/a4/analysis/shapley/20261113_115606 |
| **Post-hoc diagnostic, not registered** (residual and scale per S2 group, reference method) | done, descriptive | wet full-mask Zn: residuals grow slightly faster than the scale (90th percentile of the score 1.40–1.46 against a calibrated quantile of 1.28); one-pixel: the scale grows faster than the upper residuals (score percentile falls below the quantile); no claim | analysis/diag/20261113_120445 |

All paths are under `results/v0.8/a3/`. Standing consequences: because I_P is not validated, **A3.3 and
A3.4 are exploratory everywhere and no success is claimed**; I_P2 is not promoted; no threshold has been
changed.

## 6. Still to run

1. A3.7 reliance analysis: **run on 13 Nov** (row above; code `hv2bench/scripts/analysis_v08_a37.py`, launcher
   `scripts/v08_a37.sh`; predictions in results/v0.8/a3/reliance_units/). Not yet in an outcome note.
2. **A3.6 / A2.9 LUCAS lab ceiling: asked for on 13 Nov, not run: blocked.** There is no LUCAS Heavy Metals file
   (no `data/LUCAS/`), and no written confirmation of the JRC licence (A1.2) is recorded in the repository. To run:
   the user places the ESDAC file(s) with their documentation in `data/LUCAS/` and confirms the licence in writing.
   Then: SHA-256 before parsing; join count and join rate first; the ≥ 1,000 rule; below 80 % joined, compare
   joined and unjoined rows before any model result; aggregate outputs only. No A3.6 code exists yet (the file
   layout is unknown). LUCAS is aqua regia (near-total), HYPERVIEW2 is Mehlich-3 (extractable).
3. **"A3 outcome, part 2" note** in PREREGISTRATION.md (additions only): A3.0 (h), A3.2 V3, A3.5, E_Lob,
   A3.7, A4, and A3.6 if run. Wording goes to the user first.
4. Not to be started: A2.6; the cross-sensor test (A3.8 b, user's decision of 12 Nov 2026).

## 7. Where things live

| What | Location |
|---|---|
| Run index (one line per run) | runs/RUNS.md; each run in runs/<timestamp>_<name>/ |
| Phase-0 benchmark | runs/20261031_150634_phase0_final/ |
| Conformal (v0.4.1 winner) | results/v0.4/conformal/ |
| v0.5 Tasks 1–7; checks | results/v0.5/…, results/v0.5.1/, results/v0.5.2/, results/v0.5.3/ |
| A2 runs (A2.3, pilot, A2.8) | results/v0.6/a2/analysis/20261110_232124/summary.md; units in results/v0.6/a2/units/ |
| v0.7 conformal by S2 group, band picks | results/v0.7/ |
| A3 preparation (band rule, index bands, estimates) | results/v0.8/prep/ |
| **A3 units, fitted models, calibration copies** | results/v0.8/a3/{units, models, calib_units}/ |
| **A3 Lobell predictions** (lab spectra, transfer copies) | results/v0.8/a3/lob_units/ |
| **A3 analyses** (one dated folder per run, `table.md` + CSVs) | results/v0.8/a3/analysis/<stage>/<timestamp>/ |
| Permuted-label code checks (no real result) | results/v0.8/a3_smoke_analysis/ |
| Amendment drafts (records, as drafted) | reports/prereg-v1-a2_DRAFT*.md, reports/prereg-v1-a3_DRAFT*.md, reports/a4_draft.md |
| A3 code | hv2bench/scripts/run_v08_a3.py (fits), analysis_v08_a3.py (A3.0–A3.4), analysis_v08_a3b.py (budget, A3.5, E_Lob), analysis_v08_a37.py (A3.7), analysis_v08_a4.py (A4; results in results/v0.8/a4/); launchers scripts/v08_a3*.sh, v08_a4.sh |

## 8. Open items

1. LUCAS Heavy Metals file (ESDAC) → A3.6 / A2.9.
2. PRISMA per-band FWHMs: not obtained (A1.4 rule used; unverified). EnMAP response file: not found.
3. Band-to-feature labels (organic matter, Fe oxides, clay, carbonate): **not verified** against the cited
   papers; zones are shown by wavelength range only until they are (A3.7; docs/band_assignments.md does not
   exist yet).
4. USGS DS 801 (public domain, total Cu/Zn): candidate for a later satellite test; not part of A3.
5. OSSL v1.2 has no sample with both VisNIR and Mehlich-3 Cu/Zn (inventory 4a).
6. No git remote is configured; commits and tags are local. Nothing has been pushed.

## 9. Data licences

- HYPERVIEW2: non-commercial use only; cite as its README asks.
- LUCAS (JRC licence): non-commercial research; **no redistribution**; use only after written confirmation
  (A1.2). Not opened.
- OSSL: CC-BY subsets used (KSSL.SSL, ICRAF.ISRIC).
- MARMIT repository: no licence in the repository. **No code is used** (`simulate.marmit` was written from
  the published thesis equations, Bablet 2018). **The Lobell_2002 database is used with written
  permission** (S. Jacquemoud, 10 Nov 2026; the email is kept by the user): non-commercial research, cite,
  do not commit or redistribute.
- Sentinel-2 response functions (SentiWiki terms read 2026-11-11): non-commercial, no redistribution.
- USGS DS 801 and splib07: public domain (USGS). Water tables: OMLC compilation (licence not checked).

## 10. Standing rules (from the user; full list in CLAUDE.md)

- Every run gets a **new run folder** (`runs/<timestamp>_<name>/`, via scripts/run_hv2bench.py) and a line
  in **runs/RUNS.md**; failed or superseded runs stay and are marked.
- **No edits to published outputs**; corrections are new runs. PREREGISTRATION.md: additions only.
- **No refits** unless the pre-registration registers one; ask first. Pre-registration wording and
  decisions go to the user; never commit or tag unapproved choices.
- Any analysis that uses labels is first run with **permuted labels** (`--smoke`), and its code is
  committed before the real run. Readings of open details are written in the module docstring first.
- Cite a source for every claim (or mark it unsourced); file:line references; gentle web access; commit
  code changes; one environment (.venv).
- Gotchas: run scripts with PYTHONIOENCODING=utf-8 (cp1252 console); pytest is not installed (tests run
  as `python hv2bench/tests/test_x.py`); Python `write_text` on Windows writes CRLF (PREREGISTRATION.md and
  the scripts are LF: write bytes); in Git Bash a heredoc that contains an apostrophe can fail, so write
  commit messages and appended text to a file first and check the result of each step before tagging.
