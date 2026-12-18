# Handoff: hv2bench (state on 2026-11-26: analysis phase closed; figures, tables and paper report v2 final)

For a new session or collaborator. Read this, then CLAUDE.md (working rules) and PREREGISTRATION.md
(registered analysis; amendments A1, A2, A3, the E_Lob layout amendment, A4, A5, A6 and A7; outcome notes for A2, A5,
A6, A7 and for A3 parts 1 and 2; the A7 reporting note). This is a working document, not a record of results: the numbers of record are in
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
  subpopulation ("S2-coverage subpopulation shift"; the other 1,502 are "full-mask"). The name is loose: the rule is
  **at most 2 S2 soil pixels** (`n_soil_s2 <= 2`, hv2bench/hv2bench/data.py:89), i.e. 368 plots with one soil pixel
  and 6 with two (docs/IMPLEMENTATION_REPORT.md §2.3; corrected 17 Nov 2026).
- **Lobell & Asner (2002) laboratory spectra: now in use.** `data/Lobell_2002/` (git-ignored; 4 soils, 41
  spectra, 350–2490 nm, moisture in vol%). From the MARMIT repository, with permission (personal
  communication, S. Jacquemoud, 10 Nov 2026; A3.5). Never commit or redistribute; cite Bablet et al. 2018,
  Dupiau et al. 2022 and Lobell & Asner 2002. Download and SHA-256: runs/20261112_102412_download_lobell.
- **Sentinel-2 response functions** (ESA, v4.0): `data/Sentinel2_SRF/` (git-ignored, no redistribution).
  Used only to bring laboratory spectra to the S2 bands. Needs `openpyxl`.
- **LUCAS: file checked, A3.6 not run.** Licence confirmed by the user on 13 Nov 2026 (docs/DATA_LICENCES.md).
  `data/LUCAS/HeavyMetals (1).xlsx` (git-ignored; SHA-256 e2f4f6c8…f31845, full value in runs/RUNS.md) has two
  sheets (2009: 21,684 rows; 2018: 995 rows) with NUTS codes, element values and class columns, but **no point
  identifier and no coordinates**. 0 samples join to the 40,175 LUCAS VisNIR spectra of OSSL, so by the
  registered 1,000 rule A3.6 / A2.9 is not run. No LUCAS value entered any result.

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
| v0.4.1 winner (sensitivity model; **not** the T1 benchmark row, see below) | 186 | 0.538 ± 0.032 | 0.374 ± 0.031 | 0.422 ± 0.014 |
| A: zero bands removed (A2.3) | 183 | 0.534 ± 0.035 | 0.377 ± 0.030 | 0.420 ± 0.014 |
| **B (main model)** | 180 | 0.534 ± 0.032 | 0.372 ± 0.029 | not computed |

- The one B refit (15 full + 75 inner CV+ fits) saved every fitted model: `results/v0.8/a3/models/`
  (105 joblib files: 90 for B and 15 for the repeat-0 comparison models; 34 GB, git-ignored; corrected
  17 Nov 2026, was "106") and its predictions `results/v0.8/a3/units/`. **Everything after
  it is prediction only. Do not refit.**
- Also saved (repeat 0): augmentation only, winner + CLR, winner + SG derivative (the A3.8a models).

**Which space each quantity of B uses** (verified in the code on 13 Nov 2026):

| Quantity | Space | Where |
|---|---|---|
| Tree training target (ExtraTrees, band picks, RFE, grid search) | mg/kg (raw labels; no log) | hv2bench/hv2bench/models_classical.py:434 (target `y`), :442-458 (RFE to final fit), both in `HypeSpectralInFold.fit_infold`; lines re-checked 17 Nov 2026 (were :365, :374-389 before 8d28899 / 4a0fd71 moved them) |
| nMSE (A3.0, A3.1 tables, A3.7, A3.8a) | mg/kg | hv2bench/hv2bench/metrics.py:12-22; hv2bench/scripts/analysis_v08_a3.py:121-122 |
| Conformal residuals, σ̂ and scores | log (log of the mg/kg prediction; each tree's prediction is logged before the SD) | hv2bench/hv2bench/conformal.py:3-7, :39-41, :231-237; item 3 |
| Conformal intervals | built in log, back-transformed to mg/kg; coverage is the same in both; widths in the A3.1 and A3.3 tables are mg/kg, widths in A3.5 (c) are log | hv2bench/hv2bench/conformal.py:183-188 |
| Budget curve (A3.0 h) | log (squared error of the log prediction) | hv2bench/scripts/run_budget.py:54; analysis_v08_a3b.py:228 |
| A4 Shapley | mg/kg (nMSE; shares from squared-error sums in (mg/kg)²) | hv2bench/scripts/analysis_v08_a4.py:200-207 |
| Post-hoc diagnostic | log (residual and scale σ̂ + β) | hv2bench/scripts/analysis_v08_a3b.py:1356-1358, :1380 |
- The 15-model benchmark stays as run. Its winner row (T1, runs/20261031_150634_phase0_final/tables/
  table1_main_benchmark.csv, row 2) is the **v0.2** in-fold run 20261029_120422_hv2v2_B2_hs_infold: Cu 0.536, Zn 0.375,
  score 0.422. It is not the v0.4.1 winner (Cu 0.538, Zn 0.374, table above) and not B (corrected 17 Nov 2026; the
  earlier text said "the v0.4.1 model").
- Reference points: tuned ExtraTrees score 0.488, best deep model (Grouped Mamba) 0.547 (Phase-0 report,
  runs/20261031_150634_phase0_final).

## 5. Pre-registration: tags and outcomes

Tags (pushed to the GitHub remote on 2026-11-16, see §8 item 6): `prereg-v1`, `prereg-v1-a1`, `prereg-v1-a2`,
`prereg-v1-a3`, `prereg-v1-a3-elob`, `prereg-v1-a4`, `prereg-v1-a5`, `prereg-v1-a6`. Annotated: `prereg-v1`, `-a1`, `-a2`,
`-a3`, `-a5`, `-a6`, `-a7` (18 Nov 2026); lightweight (no tag date): `-a3-elob`, `-a4`.

**A5 (registered 16 Nov 2026; commit 58c33e1, annotated tag `prereg-v1-a5`):** mechanism-based moisture-robust
features, designed after A4. Fixed candidates: B (comparator, saved units, no refit), F1 "no SWIR-1" (148 PRISMA
bands) and F2 "block PCA" (3 SWIR-1 + 17 other PRISMA components); Cu and Zn on the same 15 folds; endpoints D_KM,
D_Lob and R; success needs accuracy within 0.02 of B and R ≥ 0.25 with the Nadeau–Bengio interval below 0 (Holm over
the two candidates) on both E_KM and E_Lob, for Cu and Zn. MARMIT is descriptive only. B stays the main model.
State: **done.** Fits and analysis 16 Nov 2026; "A5 outcome" written 16 Nov 2026 (PREREGISTRATION.md, additions
only): **F1 NOT MET, F2 NOT MET**; B stays the main model (A5.5; see §6 item 7).

**A6 (registered 16 Nov 2026; commit f908374, annotated tag `prereg-v1-a6`, pushed):** unused within-plot
information. Fixed candidates: G1 = B + S2 soil-pixel SD, 25th and 75th percentile per band (one-pixel plots: SD 0,
percentiles = the pixel value); G2 = B + S2 non-soil mean spectrum (12 bands; B's soil mean if no non-soil pixel) and
the soil-pixel fraction. New columns enter B's design matrix before RFE; Cu and Zn, same 15 folds, full fits only, as
observed only. Success (per candidate): nMSE improves by ≥ 0.02 for Cu or Zn with the 95% Nadeau–Bengio interval below
0 (Holm over the two candidates), and the other element not worse by more than 0.01 (one-sided 95% NB upper bound).
Per-S2-group results descriptive; G2 site-identification caveat stated whatever the outcome; B stays the main model.
State: **done.** Fits and analysis 16 Nov 2026; "A6 outcome" written 17 Nov 2026 (PREREGISTRATION.md, additions only):
**G1 NOT MET; G2 NOT MET and not evaluable as intended** (every masked S2 pixel is stored as 0, so G2 tested only B +
soil-pixel fraction); B stays the main model (see §6 item 8).

**prereg-v1 (2026-11-04):** items 1–12.

**A1 (2026-11-07):** only the proxy OM_vis passed validation; weighted conformal not applicable; E4
variant 1 (concept bottleneck) failed non-inferiority (negative result). MARMIT from the published
equations, levels m0–m7; Gaussian resampling with FWHM = band spacing (A1.4).

**A2 (2026-11-10):** title fixed. Pilot of E4 variant 2 (MARMIT-EPO): **NOT SUCCESS** ("augmentation
only": accuracy within +0.02, held-out moisture loss reduced 21.2 %, below the 40 % required). A2.6 not
run. A2.3 zero-band sensitivity → supplement. A2.8 learning curve flattened. A2.9 LUCAS: not run.

**A3 (2026-11-12): what has been run** (details: "A3 outcome, part 1" in PREREGISTRATION.md for the first
five rows; "A3 outcome, part 2", added 13 Nov 2026, for the later rows):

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
| **A4 (exploratory; tag `prereg-v1-a4`)**: Shapley split of the whole-spectrum moisture effect over six band groups | done, descriptive | SWIR-1 (1273–1808 nm) carries about half to two thirds of the change, S2-VNIR about a quarter to a third, VIS 9–18 %; no threshold, no claim | results/v0.8/a4/analysis/shapley/20261113_115607 (run 20261113_115605_v08_a4_shapley; path corrected 17 Nov 2026, was "…_115606") |
| **Post-hoc diagnostic, not registered** (residual and scale per S2 group, reference method) | done, descriptive | wet full-mask Zn: residuals grow slightly faster than the scale (90th percentile of the score 1.40–1.46 against a calibrated quantile of 1.28); one-pixel: the scale grows faster than the upper residuals (score percentile falls below the quantile); no claim | analysis/diag/20261113_120445 |

| **A3.6 / A2.9 LUCAS join check** (no model) | done: **A3.6 not run** | the file has no point identifier or coordinates; 0 of 21,507 (2009) and 238 (2018) Cu rows join; below the registered 1,000 | results/v0.8/a36/analysis/join/20261113_161315 |

All paths are under `results/v0.8/a3/` unless the row gives another. Standing consequences: because I_P is not validated, **A3.3 and
A3.4 are exploratory everywhere and no success is claimed**; I_P2 is not promoted; no threshold has been
changed.

**Gap closure note (2026-11-14; "Gap closure, 14 Nov 2026" at the end of PREREGISTRATION.md, commit 6f1bf79, no
tag; nothing was run for it).** It follows a read-only check of five items of the original proposal against the
registration, the run index and the saved outputs:

- A1.7 applicability-flag Mondrian group: not added (the proposed rule had undefined thresholds and flagged 0 of
  1,876 plots; runs/20261107_161329_v05_mixing).
- A1.2 LUCAS secondary proxy-validation table: not run (proxy route closed by the A2 fallback). Clay_BD was close
  to the rule on OSSL (ρ 0.494 at SNR 100, 0.482 at SNR 200), so a LUCAS table could have changed clay's status.
- A2.6 local recalibration at n = 25: not run (A2.6 not run).
- Recorded as cut (never registered, never run): deep ensembles, MC dropout, EDL as an uncertainty baseline, a
  standalone quantile-regression baseline, the grouping check over ≥ 10 partitions.
- Model note: CQR, split conformal, the site-shift test, the weighted-conformal classifier and local recalibration
  used the v0.4.1 winner; the proxy validation fitted no model (OSSL spectra and proxy formulas only); A3 and A4
  used B.
- Found by the same check, **not** in the note: no comparison of interval widths with Mehlich-3 critical ranges
  exists anywhere (not registered, not run).

**Post-hoc Friedman test (2026-11-14; POST-HOC, NOT REGISTERED; descriptive).** Final 15-model benchmark (T1 of
runs/20261031_150634_phase0_final), saved fold-level nMSE of the five source runs, 15 folds; no fit, no prediction,
no label file. Checks passed (15 configurations on identical folds; T1 means reproduced, largest difference
2.2e-16). Score χ² 189.51, Cu 150.29, Zn 175.90 (df 14 each; p 7.58e-33, 6.28e-25, 4.39e-30). The in-fold winner
has average rank 1.00 for all three targets (lowest nMSE in every fold). The winner row of T1 is the **v0.2**
in-fold run, not the v0.4.1 winner and not B. Limit: the 15 folds are 5 folds × 3 repeats, so the blocks are not
independent. Code commit 45c9d60 (before the run); table:
runs/20261114_104813_posthoc_friedman_phase0/results/table.md (friedman.csv, avg_ranks.csv, checks.json). The older
Friedman file (runs/20261030_122950_phase0_report_v2/stats_friedman.csv, 22 configurations) is the v0.2 set.

**Multi-element diagnostic (2026-11-14; UNREGISTERED, EXPLORATORY; descriptive, no test, no claim).** Question:
could the other four elements (B, Fe, S, Mn) help predict Cu and Zn? No refit of B, no threshold or method change.
Code commit 1cb5614 (before the real run; permuted-label check first, runs/20261114_152551_v09_diag_multielement_smoke).
Run runs/20261114_152613_v09_diag_multielement; table results/v0.9/diag_multielement/20261114_152615/table.md.
(1) Label correlations (Spearman), all plots: Cu with B / Fe / S / Mn +0.19 / +0.32 / +0.26 / +0.20; Zn +0.38 /
+0.31 / −0.21 / −0.05; they differ by S2 group (Zn–B +0.65 full-mask, −0.45 one-pixel; Zn–Fe +0.06, +0.75).
(2) Oracle ExtraTrees (500 trees, random_state 1) on the TRUE labels of the four elements, 15 folds: nMSE Cu
0.680 ± 0.046, Zn 0.637 ± 0.072 (B from spectra on the same folds: 0.534 ± 0.032, 0.372 ± 0.029); one-pixel group:
Cu 0.684 (B 0.761), Zn 0.316 (B 0.322). (3) Residuals of B against the predicted B, Fe, S, Mn of the saved
six-element units (nozero = model A, the only six-element units with all 15 folds): |Spearman ρ| ≤ 0.08 in every
cell. Caveat in the table: a step-3 correlation can be non-zero without any label link (permuted-label check
reached |ρ| 0.47). No outcome note in PREREGISTRATION.md (not asked for).

## 6. Still to run

Nothing registered is waiting to run. State on 17 Nov 2026 (items 1 to 5 as on 13–14 Nov; items 6 to 9 added
16–17 Nov):

1. **"A3 outcome, part 2" is written** (PREREGISTRATION.md, additions only): A3.0 (h), A3.5 with its deviations,
   I_S2, E_Lob, A3.7, A4, the post-hoc diagnostic, tags, A3.6.
2. **A3.6 / A2.9: not run by the registered rule** (0 joined samples). To run it later a LUCAS topsoil file with
   the point identifier (POINT_ID) or coordinates is needed; then repeat `bash scripts/v08_a36.sh hash|inventory|join`
   first and write a new dated note. Do not match on NUTS region, texture, land cover, pH or OC class.
3. **Tag slip: on record.** The user gave the wording on 13 Nov 2026 (dated note at the end of PREREGISTRATION.md):
   `prereg-v1-a3-elob` was first placed on the commit before 50bd0c6 by a shell quoting error, then deleted and
   re-created on 50bd0c6 before any E_Lob code was run. The repository confirms where the tag points now, not the slip.
4. **Commit order (deviation 6 of part 2): checked.** The budget, A3.5 (lobfit, lobell) and top-3 analyses were
   re-run from the committed code on 13 Nov 2026 (saved predictions only). All 21 data tables and the budget figure
   are byte-identical to the originals; largest difference 0 (runs/20261113_173537_v08_dev6_compare; result appended
   to deviation 6). The deviation of procedure stands. Keep to "commit, then run" from here on.
   The re-runs left second dated folders under results/v0.8/a3/analysis/{budget, lobfit, lobell, top3}/ (17:30-17:34)
   with identical content; stages that read "the latest folder" (lobboot) now read the re-run copy.
5. Not to be started: A2.6; the cross-sensor test (A3.8 b, user's decision of 12 Nov 2026).
6. **Paper-assets triage: done 17 Nov 2026** (docs/paper_assets.md §10–12; nothing run). A3, A4, post-hoc, A5, A6 and
   the mask-zero check added as T38–T60 and F15, each pinned to its run folder (the deviation-6 re-run copies are not
   the source); P3 and P4 updated. §11 maps the user's proposed main text (M-T1–M-T4, M-F1–M-F6): M-T4 and M-F6
   exist; the rest are to be made from saved outputs. §12 places every other asset (supplement / drop, one-line
   reason), as a proposal. Open decisions for the user: (1) M-F2 needs the MARMIT / K-M transform re-applied to a saved
   dry spectrum and the saved fit parameters evaluated on the raw Lobell spectra (wet copies are not saved); (2) whether
   a figure of Lobell spectra fits the permission ("do not redistribute"; unverified); (3) whether T24 (bottleneck) and
   T27 / T28 (transforms) become rows of M-T3; (4) M-T1 caption: T1's winner row is the v0.2 in-fold run (Cu 0.536),
   not the v0.4.1 winner (0.538) nor B (0.534).
7. **A5 (registered 16 Nov 2026, tag `prereg-v1-a5`): done; "A5 outcome" written** (PREREGISTRATION.md, note of
   16 Nov 2026, additions only): F1 and F2 NOT MET; B stays the main model (A5.5); A5.4 Shapley not run (no success).
   Post-hoc reading (not registered): removing SWIR-1 lowers Cu damage on E_Lob by about 20% and brings Cu full-mask
   coverage back to nominal at about +0.016 nMSE; Zn barely changes; the S2-group split persists; the A4 attribution
   describes B and does not by itself say what to remove (reliance shift of a refitted model: plausible, not tested). Code 8d28899 (committed before the real run): run_v09_a5.py, analysis_v09_a5.py,
   test_a5.py, scripts/v09_a5.sh. Unit tests 7/7; A5.6 equivalence PASS (3.6e-15 mg/kg); permuted-label check in
   results/v0.9/a5_smoke/. Real fits: 180 units, 4 workers, 3.0 h, results/v0.9/a5/{units, models} (~55 GB, git-ignored).
   Rule (results/v0.9/a5/analysis/rule/20261116_144952): **F1 not met, F2 not met.** Cu fails (a) (one-sided upper bound
   +0.025 / +0.023 > 0.02) and R < 0.25 on both environments (Lob +0.21 / +0.19 with ΔD below 0, Holm p 0.005); Zn passes
   (a) but R ≈ 0.10 on E_KM and ≈ 0.02–0.03 on E_Lob. A5.4 tables: results/v0.9/a5/analysis/secondary/20261116_145004.
   Next: not set (ask the user).
8. **A6 (registered 16 Nov 2026, tag `prereg-v1-a6`): done; "A6 outcome" written** (PREREGISTRATION.md, note of
   17 Nov 2026, additions only): G1 NOT MET (no accuracy change; RFE kept ~7–8 of 36 new columns); G2 NOT MET and NOT
   EVALUABLE AS INTENDED: every masked S2 pixel in the raw train cubes is exactly 0 (29,096 / 29,096; PRISMA keeps real
   values under its mask, 0 / 6,397 all-zero), so G2 = B + soil-pixel fraction; not a code bug (mask read correctly,
   data.py:155 and :166). Input check: run 20261117_094825_a6_s2_mask_zero_check, script
   hv2bench/scripts/check_s2_mask_zeros.py (commit 449b5ba). B stays the main model (A6.3). Details as before:
   Code: 4a0fd71 (+ fixes fbbeb73 prep path, ba9689c test sample, b7782be table columns): data.s2_within_plot /
   extract_s2_within / load_s2_within, hv2bench/scripts/prep_a6.py, HypeSpectralInFold(s2_extra, s2_extra_cols),
   run_v09_a6.py, analysis_v09_a6.py (readings in its docstring), tests test_a6.py, launcher scripts/v09_a6.sh.
   Features: data/features/hv2bench/{train,test}_s2_within.npz (git-ignored; test extracted for checks only). Checks:
   0 NaN/inf; soil mean = B's cached S2 mean (diff 0); 0 plots without non-soil pixels (fallback never used);
   **every masked S2 pixel is exactly 0 in all 12 bands (train 1,876 / test 1,888 plots), so G2's 12 non-soil mean
   columns are constant 0 and G2 = B + soil-pixel fraction (25 distinct values)**. Unit tests 5/5. A6.4 equivalence
   PASS (G1 and G2 with the new columns removed vs B r0f0, max 2.7e-15 mg/kg). Permuted-label check in
   results/v0.9/a6_smoke/ (never reused). Real fits (user's "go"): 30 units, 4 workers, 0.95 h, results/v0.9/a6/{units,
   models} (11 GB, git-ignored). Rule (results/v0.9/a6/analysis/rule/20261116_181942): **G1 not met, G2 not met.** d = cand − B (nMSE): G1 Cu −0.004
   [−0.010, +0.003], Zn +0.001 [−0.011, +0.012]; G2 Cu −0.001 [−0.007, +0.006], Zn −0.002 [−0.018, +0.014]; no
   improvement near 0.02; Zn's one-sided bound for the Cu path (+0.010 / +0.011) also above 0.01. RFE kept G1 6.9 (Cu) /
   8.1 (Zn) of 36 new columns; G2 kept exactly the soil fraction in all 30 element fits. Per S2 group: no change
   distinguishable; one-pixel Zn slightly worse (+0.014 / +0.008, intervals include 0). Check: B's fold nMSE = A3.0 (f)
   (5.6e-17).
9. **Next (user's instruction of 17 Nov 2026): the writing phase.** First the paper skeleton (section outline) and
   the choice of tables and figures for the main text and the supplement. The asset map is done (item 6); next: the
   user's answers to the open decisions of item 6, then the figure / table code for the "to make" items (saved outputs
   only), then the paper skeleton. Nothing registered is left to run.
10. **A7 preparation (18 Nov 2026; nothing registered, no refit, no A7 code).** (a) Feasibility check, read-only
    (file lists, keys, shapes, IDs; script hv2bench/scripts/check_a7_inputs.py, commit c2cff66; run
    runs/20261118_095030_a7_feasibility_check): **CASE B.** Saved: as-observed calibration predictions (inner units,
    `mu_cal`, `sd_cal`), MARMIT calibration copies (75/75 calib_units, 3 copies, Cu and Zn, raw/mu/sd), test-side
    predictions of every inner and outer model under MARMIT m1–m7, K-M k1–k4 and all 16 Lobell levels; all 90 B models
    (15 outer + 75 inner, 27.4 GB). Missing: Lobell and K-M predictions on the calibration plots (lob_units hold the
    outer test fold only). All 4 Lobell soils have all 4 levels (none skipped). Note: CV+ (and the reference method)
    builds test intervals from the 5 inner models' test predictions (`analysis_v08_a3.py:te_k (201-203)`), not from
    the outer model. (b) Draft docs/A7_DRAFT.md (**not committed**, by instruction), with six [DECISION] items for
    the user. (c) Backup: see §7.
11. **A7 registered (18 Nov 2026; commit 1070bbb, annotated tag `prereg-v1-a7`, both pushed before any A7 code).**
    PREREGISTRATION.md "Amendment A7" (additions only); draft kept as docs/A7_DRAFT.md. P2 uses A3.3's draw ranges
    (epo.py:44-50). Timing only (code 0dc2199, run runs/20261118_114033_a7_timing): 0.0091 s per prediction
    (batch 100, value + per-tree SD), model load 5.7 s; P0 22,512 + P1 360,192 + P2 11,227,860 predictions;
    projected wall time 7.4 h with 4 workers (P2 7.1 h, P1 0.26 h, P0 0.04 h); P0-style check on 100 plots
    2.7e-15 mg/kg.
12. **A7 code and pre-step (18 Nov 2026).** Code 88d7509: hv2bench/scripts/run_v10_a7.py (pre-step), analysis_v10_a7.py
    (analysis; readings in its docstring), tests hv2bench/tests/test_a7.py (4/4 passed, run 20261118_114942_v10_a7_unit_test).
    Smoke (r0f0 inner0, 50 test plots; results/v0.10/a7_smoke, run 20261118_115022_v10_a7_prestep_smoke): P0 2.7e-15,
    P2 Lobell check 2.7e-15, all shapes as registered, no NaN; P2 took 282 s for 50 plots. **Full pre-step started
    2026-11-18 11:56:04** (run runs/20261118_115604_v10_a7_prestep, outputs results/v0.10/a7/, progress in the run
    folder's results/progress.txt; resumable: re-run the same command and finished files are skipped). **Finished
    2026-11-18 14:42:32 (2.77 h, status ok):** P0 75/75 passed (worst 3.6e-15), P1 75/75, P2 75/75 (Lobell check worst
    4.4e-15; every P2 file covers its full test fold, 5,628 = 3 × 1,876 plot-repeats); 535 MB.
    Completeness check 19 Nov (script check_a7_prestep.py, run 20261119_091637_v10_a7_prestep_check): COMPLETE, no STOP,
    no worker error, no stale lock. **Permuted-label check** (run 20261119_091719_v10_a7_smoke_permuted, table
    results/v0.10/a7/analysis/smoke/20261119_091721; labels permuted, repeat 0; 64 s): ran without error; checks inside
    passed (soil-independent methods identical across folds; reference width ratio exactly 1). Rule output on permuted
    labels: A7a and A7b 'success'; the same rule applied to the other methods (diagnostic only) gives the reference and
    registered M1 'success', plain CV+ and M1 with I_S2 'partial'. Reason: with no label signal the normalised methods
    widen on wet inputs (sigma-hat grows) and over-cover (held-out 0.98-1.00), and rules (a)-(c) do not penalise
    over-coverage, so the permuted check is a code check, not a negative control for the rule. Waiting for the user
    before the real A7 run.
13. **A7 real run (19 Nov 2026).** (a) PREREGISTRATION.md "A7 reporting note" (commit c007c4e, pushed before the
    run; rule unchanged): the permuted check is a code check only; reported with the verdict per cell: interval score
    vs reference, median width vs the as-observed reference width, "over-covered" label (fold 97.5% CI lower bound
    > 0.95; descriptive); paper "success/pass" statements name the over-covered cells with the interval score.
    (b) Real analysis, run 20261119_103021_v10_a7_rule (code c007c4e, clean; repeats 0-2; 160 s; outputs
    results/v0.10/a7/analysis/rule/20261119_103025). **Verdict: A7a partial; A7b partial.** A7a: one-pixel cells pass;
    both full-mask cells fail (c) only (width / reference 1.42 Cu, 1.70 Zn; (a), (b) 4/4). A7b: one-pixel cells pass;
    both full-mask cells fail (a) and (b) (0/4 folds each; width 0.91 Cu, 0.89 Zn). Worst held-out fold: soil 3 in
    7 of 8 cells (A7a Zn one-pixel: soil 2). (c) Reporting script hv2bench/scripts/report_v10_a7.py (commit d2def40;
    read-only), checked on the permuted output (run 20261119_103415_v10_a7_report_smoke) and run on the real output
    (run 20261119_103417_v10_a7_report; results/v0.10/a7/analysis/report/20261119_103419: report.md, fold_table.csv,
    cell_summary.csv, pass_map_all_methods_diagnostic.csv). A7a is over-covered in every held-out-soil and K-M fold
    of all 4 cells except Zn full-mask held-out fold 3; A7b in none. Interval score / reference (held-out, median
    over folds): A7a 1.06-1.19, A7b 0.92-1.03.
14. **A7 outcome recorded (19 Nov 2026; commit b0626ed).** PREREGISTRATION.md "A7 outcome" (user's wording):
    A7a partial, A7b partial; reading = coverage-width trade-off; **analysis phase closed, no further amendments
    planned.** Soil 3 (the worst held-out fold in 7 of 8 cells) is Lobell_2002 ID 3, "Ustic Mollisol" (order
    Mollisols), North Texas Savanna: 14 spectra, SMCv 0-70 (the widest range of the 4 soils), density 0.64
    (data/Lobell_2002/raw/Lobell_2002.csv rows 22-35; level names s{ID}v{SMC} from `meta.ID`,
    analysis_v08_a3b.py:263, 303-327). The other soils: 1 Argic Aridisol (Chihuahuan desert, NM), 2 Xeric Andisol
    (Central Oregon), 4 Aridic Entisol (North Texas Savanna).
15. **Next: the writing phase** (as item 9): the user's answers to the open decisions of item 6, the figure / table
    code for the "to make" items (saved outputs only; A7 hero figure exists at
    results/v0.10/a7/analysis/rule/20261119_103025/hero_coverage_vs_level.png), then the paper skeleton. Any
    A7 "pass" statement in the paper names the over-covered cells and gives the interval score (reporting note
    c007c4e). Nothing registered is left to run.
16. **Writing phase started (19 Nov 2026; saved outputs only, no new analysis).** (a) PREREGISTRATION.md note "Units
    resolved" (commit 7e8df98): SMCv in Lobell_2002 is volumetric; the workbook ReadMe swaps the SMCv / SMCg descriptions
    (ReadMe rows 13-14; definition in row 32); SMCg = SMCv x water density / bulk density holds on all 41 rows (max
    |diff| 0.05, rounding; computed at analysis_v08_a3b.py:402, stated in its docstring at :34). 'vol%' stands.
    (b) The four open decisions of item 6 are answered and recorded in docs/paper_assets.md §13.1; the main-text map
    is §13.2 (supersedes §11); supplement moves §13.3 (tail diagnostic, Shapley bars, MARMIT-only check, per-fold A7
    tables). (c) Code: hv2bench/scripts/paper_v11.py (stages mt1, mt2, mt3, mf2, mf4, mf5; sources pinned in its
    docstring), launcher scripts/v11_paper.sh (commits d7f73de, layout fix e9b61cc; committed before each run).
    Outputs results/v0.11/paper/<stage>/<timestamp>/ (git-ignored). M-T1, M-T2, M-T3, M-F2, M-F4 and M-F5 are made; four first
    attempts superseded (layout only) and marked in runs/RUNS.md. M-F2 check: sample 1141 (full-mask, closest to
    the median dry mean reflectance), repeat-0 fold 1, 28 conditions re-predicted with B r0f1, largest difference
    1.8e-15 mg/kg (limit 1e-12). M-T3: every computed verdict matches PREREGISTRATION.md. **Open:** (i) does panel (a)
    of M-F2 (HYPERVIEW2 plot x saved Lobell transfer factors; derived, not raw Lobell spectra) fit the permission?
    (ii) M-F1 (overview diagram) not made; M-F3 hero exists only as a 150 dpi PNG with a title inside (restyle?);
    M-T4 not condensed. (iii) Palette check: the dataviz validator needs Node.js, which is not installed; series
    also carry distinct markers. Next: the user's review of the six items, then the paper skeleton.
17. **Writing phase, second round (19 Nov 2026; saved outputs only).** Code cdc621c and b50e3a5 (committed before
    the runs): M-T3 descriptive row names + ID column + status legend; new stages mt4 (M-T4, A4 Shapley condensed:
    groups with share >= 10% in any column = VIS, SWIR-1, S2-VNIR), mf3 (M-F3 hero restyled at 7.16 in, colours as
    M-F4), mf1 (M-F1 overview diagram; tags read from git); M-F2 and M-F5 layout fixes. Current outputs:
    results/v0.11/paper/{mt3/20261119_231259, mt4/20261119_231302, mf1/20261119_231410, mf2/20261119_231307,
    mf3/20261119_231413, mf5/20261119_231342}; superseded first attempts marked in runs/RUNS.md. All main-text items
    of docs/paper_assets.md §13.2 now exist. M-F2 check again 1.8e-15 mg/kg. Open: item 16 (i) (Lobell transfer
    copies in M-F2 a). Next: the paper skeleton.
18. **Audit updated (19 Nov 2026; commit f5ee9ed, documentation only).** docs/IMPLEMENTATION_REPORT.md now covers
    993e582 to 02938b0: A7 (§9.7), Lobell units and soils (§2.9), paper assets (§9.8), backups (§15.2), where things
    live (§1.6), 19 Nov status and open items (§13; new D20 registered run name, D21 CLAUDE.md results layout, S15).
19. **Backup, provenance fix, descriptive reporting (21 Nov 2026; no refit, no new rule or threshold).**
    (a) Backup: scripts/backup_incremental.py (compares SHA-256 with the 18 Nov manifest; the 18 Nov copy is not touched),
    run runs/20261121_134634_backup_incremental: 507 files, 2.22 GB (505 new, 2 changed, no model changed) in
    D:\Backup_Path\hv2bench_20261121_incr, MANIFEST.sha256 and MANIFEST_combined.sha256 there, 0 read-back mismatches.
    Archive without models: scripts/backup_archive.py, run runs/20261121_135852_backup_archive,
    D:\Backup_Path\offsite\hv2bench_20261121_tables_predictions.tar.gz (2.33 GB, SHA-256 9f14e7ca…0b0 in the .sha256 file
    beside it). It contains Lobell-derived files (listed in the .lobell_derived.txt beside it; permission: do not
    redistribute). Both were made BEFORE the runs (b)-(c), so results/v0.12 is not in them. D: is the project's disk.
    (b) S2/S15 (part): hv2bench/scripts/saved_values.py reads O_SIM, the V2 outcomes and the expected verdicts from pinned
    run files (commit b830ab1). Regression results/v0.12/s2s15_regression (runs v12_regr_*): 14 files, largest numeric
    difference 0, verdicts identical. Still typed in: M-T1 stop values, M-F1 box text, GROUP_WL, LOB_SHA, SRF_SHA, KM_LEVELS,
    B_PUBLISHED.
    (c) Post-hoc descriptive analyses, hv2bench/scripts/descriptive_v12.py, launcher scripts/v12_descriptive.sh:
    test inference results/v0.12/testpred/20261121_140948 (B's 15 saved outer models, units in testpred/units; run
    20261121_140947_v12_testpred); shift results/v0.12/shift/20261121_141427 (run 20261121_141426; the earlier folder
    141339 has the same numbers, figure labels moved); metrics results/v0.12/metrics/20261121_141336 (run 20261121_141335;
    run 20261121_140942 failed on a code bug before writing results); conditional coverage
    results/v0.12/condcov/20261121_140946 (run 20261121_140944); trade-off and M-F4 effect-size figure
    results/v0.12/tradeoff/20261121_141453 (run 20261121_141451; the earlier folder 141357 has the same numbers).
    The published M-F4 (results/v0.11/paper/mf4) is unchanged; which version goes in the paper is open.
    **Deferred to after submission:** D5 version stamping; S12 git_dirty; S3/S6 path manifest; make-paper rebuild
    script; Docker/CI; Zenodo.
20. **A8 preparation (21 Nov 2026; no refit, no flag computed, no coverage on a flagged/unflagged split).**
    (a) Backup: D: run 20261121_154254_backup_incremental_D (205 files, 0.01 GB, D:\Backup_Path\hv2bench_20261121_incr2);
    C: run 20261121_155251_backup_incremental_C (709 files, 2.22 GB, C:\Backup_hv2bench\hv2bench_20261121_incr2; base is the C:
    manifest of 18 Nov, so it includes the 21 Nov files first written to D: only); archive run 20261121_160309_backup_archive,
    D:\Backup_Path\offsite\hv2bench_20261121b_tables_predictions.tar.gz (2.337 GB, SHA-256 2b8cb8c5…8812). All verified, 0
    mismatches. The .lobell_derived.txt list matches on file names only and omits other outputs of Lobell copies (for example
    results/v0.10/a7/test_copy_units): treat the whole archive as containing Lobell-derived data.
    (b) Code hv2bench/scripts/a8_prep_v13.py, scripts/v13_a8prep.sh: **NOT committed** (commit blocked by the permission check;
    SHA-256 80aab00e…d087 and 4e9c33ec…0572). Runs from this uncommitted code: v13_condcov_detail (160541), v13_feasibility
    (160550), v13_drift_smoke (permuted labels). **The real drift run (step 3) has NOT been run**: it reads labels and needs
    the commit first (`bash scripts/v13_a8prep.sh drift`).
    (c) Feasibility: CASE B (75 inner models must predict the 1,888 test plots). docs/A8_DRAFT.md written, **not committed**,
    with seven [DECISION] items for the user.
21. **v0.13 block (23 Nov 2026; no refit, no new prediction, no new registered method). Analysis phase closed; writing phase
    starts.** Code de68736 (hv2bench/scripts/flags_v13.py, scripts/v13_descriptive.sh, scripts/backup_archive_v13.py), committed
    before the permuted-label check and the real runs. The A8 draft and its code (item 20) are still **not committed** and were
    not used.
    (a) Backup: run 20261123_094641_v13_backup_incremental, 264 files, 0.007 GB, D:\Backup_Path\hv2bench_20261123_incr
    (MANIFEST.sha256, MANIFEST_combined.sha256), 0 mismatches. Same physical disk as the project. Archives: run
    20261123_100101_v13_backup_archives, D:\Backup_Path\offsite\hv2bench_20261123_full_PRIVATE_USB.tar.gz (2.337 GB, SHA-256
    69f24c73…e894; private USB only) and hv2bench_20261123_cloud_safe.tar.gz (1.306 GB, SHA-256 c9bb50a9…b4a0), excluded paths in
    its .excluded.txt (1,869 files). The classifier is deliberately over-inclusive (names, contents, shared output folder, citations);
    PREREGISTRATION.md, HANDOFF and RUNS.md are excluded from the cloud-safe archive. Dry runs: 20261123_095907, 20261123_100026.
    (b) Warning flags (post hoc, descriptive): run 20261123_101122_v13_flags, results/v0.13/flags/20261123_101123 (permuted-label
    check: run 20261123_101052_v13_flags_smoke). Rule: I_S2 > P99 OR sigma-hat(element) > P99, real as-observed plots, train + test
    pooled. **P99:** full-mask I_S2 0.0858, sigma-hat Cu 0.2278, Zn 0.5040; one-pixel I_S2 -0.0891, sigma-hat Cu 0.2207, Zn 0.3596.
    Limits: test plots are about half of the P99 pool, so the test false-flag rate (1.9-2.2%) is not out of sample; copies of one plot
    are not independent; MARMIT copies are in the A7a/A7b calibration set; A7b on MARMIT test copies is not available (never predicted).
    (c) Under-covered bins: run 20261123_101152_v13_bins, results/v0.13/bins/20261123_101154: 5 bins with CI below 0.90, 31 with point
    coverage below 0.90 and CI including it, 4 with mean n < 20 (4 more have one cell with n < 20), empty bin confirmed.
    (d) Top-up: run 20261123_101253_v13_backup_topup, 85 files, D:\Backup_Path\hv2bench_20261123_incr2, 9,602 files in the combined
    manifest, 0 mismatches. Its copies of RUNS.md and this file predate the last records commit; git holds the current versions.
    Archives: run 20261123_102245_v13_backup_archives_topup, D:\Backup_Path\offsite\hv2bench_20261123b_full_PRIVATE_USB.tar.gz (2.337 GB,
    SHA-256 91a9c979…f8d6) and hv2bench_20261123b_cloud_safe.tar.gz (1.306 GB, SHA-256 5d80a5bb…dae9). **The cloud-safe archive holds no
    file of results/v0.13:** the rule excludes all 51 (they use Lobell copies, A7 intervals calibrated on them, or cite such outputs).
    **v0.13 is not on C: (disk 2) yet;** until the USB copy is made it exists only on the project's physical disk.
22. **Read-only reference check by moisture level (23 Nov 2026; post hoc, descriptive; no refit, no new prediction).** Code b1a9dbf
    (hv2bench/scripts/refcheck_v13.py). Run 20261123_105007_v13_refcheck, results/v0.13/refcheck/20261123_105009 (reference_by_level.csv,
    table_A_bins_20261123_101152.csv, report.md, sentences.md); permuted-label check run 20261123_104948_v13_refcheck_smoke. Checks: inside-range
    fractions equal the saved v0.13 values (1.1e-16); Lobell and K-M coverage equal the saved A7 cells (2.2e-16). MARMIT reference intervals
    were not saved as a table and were assembled from saved predictions by flags_v13.interval_table. This run is **not in the 23 Nov backups
    or archives**.
23. **Paper report built (v0.14-report, 24 Nov 2026; read-only, no refit, no new analysis).** docs/paper_report/: 00_inventory.md
    (records, version map, planned item → source map, table index, generated indices of 345 run folders and 135 figure files with
    current/superseded and Lobell-derived marks), 01_verified_numbers.md (122 checks), PAPER_REPORT.md (manuscript material by section,
    abstract 243 words), 02_claims_matrix.md (29 claims with allowed wording strength), 03_gaps.md, code/ (copies of the run scripts).
    Run folder results/v0.14/report/20261124_163607 (git-ignored): runs 20261124_164035_v14_report_inventory (v2; 163811 superseded),
    20261124_163828_v14_report_verify, 20261124_163919_v14_report_mf6 (v2; 163902 superseded), 20261124_164214_v14_report_tables.
    **Verification: 1 MISMATCH**, not a headline: full-mask wet copies outside the real I_S2 range, minimum 59.47% (expected 60%);
    the paper uses "59–98%". All accuracy and coverage headline numbers match. M-F6 re-rendered from budget.csv
    (figures/fig_mf6_budget_v2.pdf, 600 dpi PNG). Nothing planned is missing. Open (03_gaps.md): [ASK] the seven base papers (repo
    records six), author order/roles, title-change note; [UNTRACED] the organisers' 10 Nov refusal of dates/coordinates and the 21 Nov
    "when to trust" idea; [CHECK] JSTARS page limit (not on the author page; APC US$1,800, figures ≥ 600 dpi, PDF/EPS/TIFF), M-F2
    panel (a) permission, HYPERVIEW2 licence for sharing derived data. The A8 draft and its code were not read and are still uncommitted.
    Report committed in 6474f62. Backup: run 20261124_164810_v14_backup_incremental, 87 files (85 new, 2 changed, 0 models) to
    D:\Backup_Path\hv2bench_20261124_incr (MANIFEST.sha256, MANIFEST_combined.sha256: 9,687 files), 0 read-back mismatches; it includes
    results/v0.13/refcheck and results/v0.14/report. docs/paper_report (outside that script's scope): run
    20261124_165838_v14_backup_paper_report, 9 files to D:\Backup_Path\hv2bench_20261124_paper_report (MANIFEST.sha256), 0 mismatches.
    Same physical disk as the project; not yet on C: or USB.
24. **Figure fixes v0.14-figfix (25 Nov 2026; plotting only, no refit, no new analysis, no bootstrap, no new prediction).** Code
    366fb18 (hv2bench/scripts/figfix_v14.py, launcher scripts/v14_figfix.sh), committed before the runs. Block folder
    results/v0.14/figfix/20261125_104258/<fig>/ (git-ignored): PDF, 600 dpi PNG, greyscale preview, plotted_values.csv, checks.json,
    caption_numbers.csv, meta.json and a copy of the script (also copied into each run folder). Every plotted value is re-read from its
    source: max |diff| 0 in all six figures. Fonts ≥ 8 pt, no text outside the figure, PNG edges white, IEEE widths: all checked.
    | Figure | Run | New file | Supersedes |
    |---|---|---|---|
    | M-F1 | 20261125_104259_v14_figfix_mf1 | mf1/fig_mf1_overview.pdf (+ prereg_tags.md) | run 20261119_231409_v11_paper_mf1 |
    | M-F2 | 20261125_104303_v14_figfix_mf2 | mf2/fig_mf2_spectra.pdf | figure of run 20261119_231305_v11_paper_mf2 (its npz and CSVs stay as sources) |
    | M-F3 | 20261125_104306_v14_figfix_mf3 | mf3/fig_mf3_hero.pdf | figure of run 20261119_231412_v11_paper_mf3 |
    | M-F4 | 20261125_104310_v14_figfix_mf4 | mf4/fig_mf4_tradeoff.pdf | fig_mf4_effect_sizes of run 20261121_141451_v12_tradeoff (data stay as sources) and the v0.11 M-F4 (run 20261119_230302) |
    | M-F5 | 20261125_104314_v14_figfix_mf5 | mf5/fig_mf5_is2_quintiles.pdf | run 20261119_231341_v11_paper_mf5 |
    | M-F6 | 20261125_104316_v14_figfix_mf6 | mf6/fig_mf6_budget.pdf | fig_mf6_budget_v2 of run 20261124_163919_v14_report_mf6 |
    Notes: M-F4 reference consistency check (fold_table.csv mean over 4 folds vs the saved M-F4 reference) max |diff| 1.1e-16 ≤ 1e-9,
    so M1 was added (point = fold mean on both axes, dashed bar = fold range). M-F2 copies were read from the saved npz of run
    20261119_231305 (re-prediction check 1.8e-15 there), not regenerated, so no new re-prediction. Soil 3 (Ustic Mollisol) is the widest
    measured range, **2–70 vol%** in a_fit_per_spectrum.csv (the brief said 0–70). M-F5: the 0.90 line had been drawn twice because a grid
    line sat under it; y-grids are now off. Method colours (blue #2C7BD0, orange #E69F00, teal #00807F, pink #E58FC0, green #2F6B1F) have
    OKLab ΔE×100 ≥ 12 for every pair under simulated protan/deutan; teal vs green is 12.6 for normal vision, so marker shape carries
    identity. Captions: docs/paper_report/figure_captions.md; tag table: docs/paper_report/prereg_tags.md.
    Backup (scripts/backup_figfix_v14.py, committed 4033224 before the runs): 94 files (the block folder, the six run folders, the two
    new docs files), 7.0 MB, to new folders D:\Backup_Path\hv2bench_20261125_figfix (run 20261125_104556_v14_figfix_backup_D) and
    C:\Backup_hv2bench\hv2bench_20261125_figfix (disk 2; run 20261125_104557_v14_figfix_backup_C). Each has MANIFEST.sha256 and an
    updated MANIFEST_combined.sha256 (D: 9,781 entries on base hv2bench_20261124_incr; C: 9,562 on base hv2bench_20261121_incr2; base
    files untouched). Read-back mismatches 0 on both. C: still lacks results/v0.13 and the v0.14 report (item 21, 23).
    **Touch-ups (same day, code b4b6064):** block results/v0.14/figfix/20261125_110234/{mf3, mf4, mf5, mf6}, runs 20261125_110234,
    110238, 110242, 110245 (v14_figfix_<fig>); they supersede the first figfix runs of those four figures (104306, 104310, 104314,
    104316). **Current figure files:** M-F1, M-F2 in block 20261125_104258; M-F3 to M-F6 in block 20261125_110234. Changes: M-F3 y label
    "90% coverage"; as-observed range bars (M1, A7a, A7b) are drawn, but 11 of 12 are shorter than the marker (only M1, Cu one-pixel
    shows), table mf3/obs_bar_visibility.csv, stated in the caption. M-F4 (c): M1 full-mask drawn 0.03 left of its value (display only,
    recorded in checks.json). M-F5: dotted target line, gap to the x label 3 pt. M-F6: same figure; caption number for the
    reference-width ranking added. Value checks 0 in all four; M-F4 reference check 1.1e-16. Captions updated in
    docs/paper_report/figure_captions.md. Backup: D:\Backup_Path\hv2bench_20261125_figfix2 (run *_v14_figfix_backup2_D) and
    C:\Backup_hv2bench\hv2bench_20261125_figfix2 (run *_v14_figfix_backup2_C): 100 files, 3.7 MB each (touch-up block, all ten
    v14_figfix run folders, the two docs files); MANIFEST_combined D: 9,843, C: 9,624 entries (62 new paths; 38 already listed in the
    base, the earlier run folders); read-back mismatches 0 on both.

25. **Organiser reply, 10 Nov 2026 (recorded 26 Nov 2026).** J. Nalepa to A. K. Sangaiah, e-mail; copy kept by the user:
    test labels refused (challenge permanently open); coordinates, acquisition dates and metadata refused, 'removed during
    anonymisation. Final.'; sampling: 5 cm depth, 12 points in a zig-zag per field, composite >= 200 g, Mehlich-3. Cite as
    personal communication until the challenge summary paper appears. (Closes gap G-U1 in docs/paper_report/03_gaps_v2.md.)

26. **v0.14-close: figures and tables final, report v2 (26 Nov 2026; plotting and formatting only, no refit, no new analysis,
    no bootstrap, no new prediction).** Code 77fad12 (hv2bench/scripts/close_v14.py, launcher scripts/v14_close.sh), committed
    before the runs. Block results/v0.14/close/20261126_111053/{mf4, captions, tables, report}/ (git-ignored); runs
    20261126_111053_v14_close_mf4, 111057_v14_close_captions, 111059_v14_close_tables, 111102_v14_close_report. Every number is
    re-read from its saved source (max |diff| 0 in all four items; shown strings equal the re-read values rounded the same way).
    | Item | Output | Check |
    |---|---|---|
    | Fig. 4 (M-F4) | close/…/mf4/fig_mf4_tradeoff.{pdf,png} (600 dpi) | no display shift (drawn = value, 0); M1 on top (z-order 4, white edge on filled markers, 80% size); same data as run 20261125_110238 (1.1e-16); reference consistency 1.1e-16; legend with reader-facing names, "rule c" removed. **Supersedes** mf4 of run 20261125_110238 |
    | Captions | docs/paper_report/figure_captions_v2.md (checks under each caption) | 82 checks, 36 numeric, 0; Fig. 3 and 4 text as given, names applied |
    | Tables | docs/paper_report/tables/{T-I_accuracy, T-II_coverage_moisture, T-V_reference_by_level, T-VI_most_uncertain, S-ref_reference_by_level_full, S-cond_conditional_coverage}.tex; .md twins and checks_*.csv in close/…/tables/ | 22/24/15/4/108/156 rows, max |diff| 0; widths estimated (STIX 8 pt; no LaTeX installed) |
    | Report v2 | docs/paper_report/PAPER_REPORT_v2.md, 02_claims_matrix_v2.md, 03_gaps_v2.md | abstract 248 words (v1 243); 76 checks, 0; v1 files unchanged (= git HEAD); diff in close/…/report/v1_to_v2.diff |
    After the report check the four "<TS>" placeholders in PAPER_REPORT_v2.md were replaced by 20261126_111053 (path text only;
    all 73 checked numbers still present, abstract still 248 words). Gaps closed: G-U1, G-U2, G-A3, G-W1, G-W2. New open items
    G-N1–G-N5 (03_gaps_v2.md): the Table VI footnote gives the saved one-pixel n (Cu 53, Zn 5), not "53–75"; Fig. 1 and Fig. 3
    still carry the figfix labels; "full-mask group" used before its definition in the abstract; tables not compiled.
    PREREGISTRATION.md: dated title note added (26 Nov 2026). Organiser reply recorded as item 25.
    Commits 77fad12 (code), c9cd76d (docs, records). Backup (scripts/backup_close_v14.py, committed before the runs): close
    block, the v14_close run folders, docs/paper_report/, PREREGISTRATION.md, HANDOFF.md, RUNS.md to new folders
    D:\Backup_Path\hv2bench_20261126_close (run 20261126_111203_v14_close_backup_D, 97 files, 3.0 MB; MANIFEST_combined 9,935
    entries on base hv2bench_20261125_figfix2) and C:\Backup_hv2bench\hv2bench_20261126_close (disk 2; run
    20261126_111205_v14_close_backup_C, 103 files incl. the D: backup run folder; MANIFEST_combined 9,722 entries). Read-back
    mismatches 0 on both; independent re-hash of both MANIFEST.sha256 files: 0 mismatches. Base folders untouched. **Not yet on
    USB** (user to copy). This item's final lines and the two backup RUNS.md rows postdate the backup copy.

27. **v0.14-touchup: T-VI Zn one-pixel row dropped, abstract without group labels (PAPER_REPORT_v3), Fig. 1/3 method names
    (26 Nov 2026; formatting and plotting only, no refit, no new analysis, no new prediction).** Code 608a805
    (hv2bench/scripts/touchup_v14.py, launcher scripts/v14_touchup.sh, scripts/backup_touchup_v14.py), committed before the
    runs. Block results/v0.14/touchup/20261126_151557/{tvi, abstract, mf1, mf3}/ (git-ignored), each with checks.csv; runs
    20261126_151557_v14_touchup_tvi, 151559_v14_touchup_abstract, 151602_v14_touchup_mf1, 151607_v14_touchup_mf3. Max |diff| 0
    in all four. Earlier outputs, PAPER_REPORT_v2.md and the v0.14-close tables and figures are unchanged.
    | Item | Output | Check |
    |---|---|---|
    | T-VI | docs/paper_report/tables/T-VI_v2.tex; .tex/.md twin in touchup/…/tvi/ | 3 rows (Zn one-pixel dropped); footnote "Zn, one-pixel: about 5 plots in this bin; omitted (see Table S-cond)." added after the v0.14-close note (kept verbatim); 50 checks vs condcov_summary.csv; kept rows = v0.14-close rows string for string |
    | Abstract | docs/paper_report/PAPER_REPORT_v3.md (Changes from v2, old and new abstract at the top) | 245 words (v2 248); no "full-mask"/"one-pixel" in the abstract; the 13 numbers identical v2 vs v3 and re-read; rest of the file = v2 except the abstract lines and heading. **[DECISION] open:** the literal replacement gives 251 words (> 250), so the second mention reads "these plots" |
    | Fig. 1 (M-F1) | touchup/…/mf1/fig_mf1_overview.{pdf,png} (600 dpi) | Intervals box: σ̂-scaled CV+ (reference), index-binned calibration (M1), worst-state calibration (A7a), spread-scaled calibration (A7b); same data (8 values), axes, artists and all other texts as an old-label render, which equals the saved v0.14 PNG byte for byte. **Supersedes** mf1 of run 20261125_104259 |
    | Fig. 3 (M-F3) | touchup/…/mf3/fig_mf3_hero.{pdf,png} (600 dpi) | legend names as Fig. 4; 284 values, caption numbers and bar table equal the saved render; layout, colours, markers identical. **Supersedes** mf3 of run 20261125_110234 |
    Not done: copy of the figures to "the same docs location as the other final figures"; no docs folder holds final figures
    (they are in results/ only; figure/ in the repo root is untracked). figure_captions_v2.md still names the figfix files
    for Fig. 1 and 3 (not edited; earlier output).
    Commits 608a805 (code), a0a3ae1 (docs, records), pushed. Backup (scripts/backup_touchup_v14.py): touch-up block, the
    v14_touchup run folders, docs/paper_report/, PREREGISTRATION.md, HANDOFF.md, RUNS.md to new folders
    D:\Backup_Path\hv2bench_20261126_touchup (run *_v14_touchup_backup_D, 92 files, 3.6 MB; MANIFEST_combined 10,003 entries on
    base hv2bench_20261126_close) and C:\Backup_hv2bench\hv2bench_20261126_touchup (disk 2; run *_v14_touchup_backup_C, 98 files;
    MANIFEST_combined 9,796 entries). Read-back mismatches 0; independent re-hash of both MANIFEST.sha256: OK; base folders
    re-hashed unchanged. **Not yet on USB** (user to copy). These lines and the two backup RUNS.md rows postdate the copy.
    **Follow-up (26 Nov 2026): final figures in docs.** docs/paper_report/figures/fig1–fig6.{pdf,png} + FIGURES.md (source,
    sha256, caption reference), copied by scripts/figures_copy_v14.py (commit 8e205d3; run 20261126_152456_v14_touchup_figures,
    checks in results/v0.14/touchup/20261126_152456/figures/checks.csv): sha256 match 12/12. Sources: Fig. 1, 3 touch-up block
    20261126_151557; Fig. 4 close block 20261126_111053; Fig. 2 figfix 20261125_104258; Figs. 5, 6 figfix 20261125_110234.
    Copy only, no re-render. Backup to new folders D:\Backup_Path\hv2bench_20261126_figures and
    C:\Backup_hv2bench\hv2bench_20261126_figures (scripts/backup_touchup_v14.py, base = the touchup combined manifests).
    **Decision (user, 26 Nov 2026):** abstract [DECISION] closed: the 245-word v3 abstract with "these plots" is accepted;
    no further change. PAPER_REPORT_v3.md is left as written (its top-block [DECISION] note records the choice offered).
28. **v0.14-tableI: Table I v2, MAE, rounding floor, number checks (28 Nov 2026; saved files only: no refit, no new
    prediction, no tuning, no bootstrap).** Code 27ecb9f (hv2bench/scripts/tablei_v14.py, launcher scripts/v14_tableI.sh,
    scripts/backup_tablei_v14.py), committed before the runs. Block results/v0.14/tableI/20261128_154208/{mae, floor, bench,
    acc, verify, xsensor}/ (git-ignored), each with checks.csv; runs 20261128_154208_v14_tableI_mae, 154211_…_floor,
    154213_…_bench, 154215_…_acc, 154217_…_verify, 154220_…_xsensor. Earlier tables (incl. T-I_accuracy.tex) and
    PAPER_REPORT_v3.md unchanged; PREREGISTRATION.md unchanged.
    | Item | Output | Check |
    |---|---|---|
    | MAE | mae/mae.csv (+ mae_folds_modelB.csv, mae_per_repeat_modelB.csv) | Phase 0 MAE from each run's fold_metrics.csv; per-fold MAE recomputed from the saved predictions.csv = fold_metrics; nMSE/RMSE mean and SD (ddof 1) = Table 1. Model B from results/v0.8/a3/units: fold nMSE = accuracy_folds.csv; pooled (per repeat, mean of 3) nMSE/R²/RMSE/RPIQ = v0.12 metrics_summary.csv. 794 checks, max \|diff\| 4.4e-16 |
    | Rounding floor | floor/rounding_floor.csv | Cu and Zn step 0.1 mg/kg (100% of labels); Cu floor 0.1/√12 = 0.029 mg/kg = 8.7% of B's Cu RMSE (MAE 0.025 = 10.3%); Zn 2.3% |
    | Table I (a) | docs/paper_report/tables/T-I_benchmark_v2.{tex,md} | 17 rows; 327 checks, max \|diff\| 0; width 508.7 / 517.5 pt (estimate, no LaTeX here) |
    | Table I (b) + combined | docs/paper_report/tables/T-I_accuracy_v2.{tex,md}, T-I_combined.{tex,md} | 404 checks, max \|diff\| 0; panel (a) in the combined table = T-I_benchmark_v2 string for string |
    | Number checks | verify/verify_v2_numbers.md | 26 numbers: 25 match; **"Holm-adjusted Wilcoxon p = 0.0013" [UNTRACED]** (saved value 0.00085 for all 42 comparisons; use 0.00085). NB "p ≤ 0.005" holds (max 0.0016); 0.00085 / 2.9e-06 = score, winner vs tuned ExtraTrees |
    | Cross-sensor | xsensor/xsensor.md, hits.csv | NOT RUN (A3.8 b, user decision 12 Nov 2026); only run mentioning it: 20261111_115553_v07_EST (estimate) |
    Commits 27ecb9f (code) and the records commit; pushed. Backup (scripts/backup_tablei_v14.py) to new folders
    D:\Backup_Path\hv2bench_20261128_tableI (run 20261128_154303_v14_tableI_backup_D, 124 files, 5.3 MB; MANIFEST_combined
    10,120 entries on base hv2bench_20261126_figures) and C:\Backup_hv2bench\hv2bench_20261128_tableI (disk 2; run
    *_v14_tableI_backup_C, 130 files; MANIFEST_combined 9,919 entries). Read-back mismatches 0; independent re-hash of both
    MANIFEST.sha256: OK; base folders re-hashed unchanged. **Not yet on USB** (user to copy). These lines and the two backup
    RUNS.md rows postdate the copy.
29. **v0.14-figfix2: label fixes Figs. 1, 2, 4 (3); Fig. 6 band identified (30 Nov 2026; plotting only: no refit, no new
    analysis, no bootstrap, no new prediction, no new moisture copy).** Code hv2bench/scripts/figfix2_v14.py (applies the
    listed edits as exact source-text replacements to the code of the current renders: figfix_v14 + touchup_v14 for
    Figs. 1-3, close_v14.item_mf4 for Fig. 4), launcher scripts/v14_figfix2.sh, copy scripts/figures_copy_figfix2_v14.py,
    backup scripts/backup_figfix2_v14.py. Block results/v0.14/figfix2/20261130_160155/{mf1, mf2, mf3, mf4}/ (git-ignored;
    PDF + 600-dpi PNG, plotted_values.csv, checks.csv, labels_changed.csv, artist_changes.csv, search_terms.csv,
    source_diff.txt); runs 20261130_160156_v14_figfix2_mf1, 160201_…_mf2, 160207_…_mf3, 160212_…_mf4, 160256_…_figures.
    Every figure: value check vs sources max |diff| 0; plotted values = replaced figure (max |diff| 0); a reference render
    of the current code reproduces the saved PNG byte for byte; size, axes, artists, texts identical except the listed
    change; fonts >= 8 pt, nothing outside, white PNG edge.
    | Fig. | Change | Docs file |
    |---|---|---|
    | 1 | box "Model B" -> "Analysis model"; "15-configuration benchmark"; "in-fold Hype-Spectral, 180 PRISMA bands; fixed for all moisture analyses" (sources HANDOFF.md:59, PAPER_REPORT_v3.md:85); timeline "12 Nov: analysis model, coverage under moisture" (now 3 lines). The ledger row "30 low-signal bands on the audit" was replaced by the two new text rows. Left in place (not drawn): ledger labels "Model B"/"Data/Model B" in plotted_values.csv, TAG_TOPIC "model B, coverage under moisture" in prereg_tags.csv/.md (supplement table) | fig1_v2 |
    | 2 | panel (d) x label "Volumetric moisture of the measured wet spectrum (vol%)" | fig2_v2 |
    | 3 | y label "Coverage of 90% intervals" in panels (a), (c) | fig3_v2 |
    | 4 | M1 markers 4.0 -> 5.0 pt (= other methods), full-mask M1 edge teal 1.0 pt instead of white 0.8 pt (the white edge made the filled triangles look smaller); range bars and caps unchanged (caps kept at 0.8 pt); legend handle 5.0 pt. Fig. 4 y label is still "90% coverage" (not in the brief) | fig4_v2 |
    Fig. 6 (read only): the shaded bands are mean ± 1 SD (pandas std, ddof 1) over the 3 CV repeats (figfix_v14.py:612,
    `fill_between(mu - sd, mu + sd)`; sd = budget.csv remaining_sd, analysis_v08_a3b.py:151-154); not a CI, not a range;
    for "random" each repeat is already the mean of 200 random orders (run_budget.py:38), so its SD is over 3 repeat
    means. Share of squared log error left at 20% (budget.csv rows repeat = mean, k = 0.2; file lines in parentheses):
    Cu σ̂ 0.628 (534), reference width 0.630 (479), random 0.800 (523), oracle 0.276 (512); Zn σ̂ 0.560 (611), reference
    width 0.567 (556), random 0.801 (600), oracle 0.271 (589).
    docs/paper_report/figures/: fig1_v2-fig4_v2 added, fig1-fig6 unchanged, FIGURES.md old rows of Figs. 1-4 marked
    superseded. Captions (figure_captions_v2.md) not changed: check the Fig. 1 / 2 / 3 caption wording against the new labels.
    PDFs are git-ignored (.gitignore:19 `*.pdf`, as for fig1-fig6): only the v2 PNGs are committed (7757903; pushed).
    Backup (scripts/backup_figfix2_v14.py) to new folders D:\Backup_Path\hv2bench_20261130_figfix2 (run
    *_v14_figfix2_backup_D, 149 files, 12.2 MB; MANIFEST_combined 10,224 entries on base hv2bench_20261128_tableI) and
    C:\Backup_hv2bench\hv2bench_20261130_figfix2 (disk 2; run *_v14_figfix2_backup_C, 155 files; MANIFEST_combined 10,029
    entries). Read-back mismatches 0; independent `sha256sum -c` of both MANIFEST.sha256: 0 failures; base folders
    re-hashed unchanged. **Not yet on USB** (user to copy). These lines and the two backup RUNS.md rows postdate the copy.
30. **v0.15-a9prep: Hick 2026 inventory, no model output (7 Dec 2026; inputs only: no model run, no prediction, no refit,
    no moisture copy, no transfer fit, no coverage number; PREREGISTRATION.md not edited).** Analysis phase still closed
    except for the A9 supporting test, to be registered after this block and before any A9 model output.
    Data: https://github.com/DeniseHck/soil-moisture-reflectance-spectroscopy cloned 2026-12-07 (hooks off, no
    submodules) into data/Hick_2026/raw/ (git-ignored), commit 5297661042708e1a484870d14a3988a722420945 (2026-04-08).
    Untrusted: CSVs read only; notebook not run, environment not installed, nothing imported. MIT licence; citation and the
    placeholder README DOI in docs/DATA_LICENCES.md. Code f98bb23 (committed before the runs): hv2bench/scripts/
    hick_inventory_v15.py, launcher scripts/v15_a9prep.sh. Runs 20261207_115209_v15_a9prep_hashes and
    20261207_115212_v15_a9prep_inventory; outputs results/v0.15/a9prep/20261207_115209/{hashes, inventory}/ (inventory.md,
    moisture_per_sample.csv, prisma_coverage.csv, s2_coverage.csv, noise.csv, soil_properties.csv, code_reuse.csv);
    committed copy docs/a9prep/Hick_2026_inventory.md (sha256 = the run's inventory.md).
    Findings: 28 samples, 214 spectra (4-11 per sample), long layout, 350-2500 nm in 1-nm steps, no gaps, reflectance
    0.017-0.579 (0-1), no NaN / negative / > 1. Coverage: all 180 PRISMA bands of the analysis model and S2 B1-B12 (B10
    excluded; S2A and S2B) lie inside the file grid (none uncovered; Lobell ended at 2490 nm). theta (column SM, read as
    vol%; unit not stated) 0-66.6 vol%; every sample has a theta = 0 spectrum (oven- vs air-dry not stated); max theta per
    sample 14.3-66.6 (Lobell 0-70). Lobell levels 5/9/16/23 in range for 107 of 112 sample-levels (23 out of range for
    samples 2, 14, 19; 16 also for 2, 19). Soil properties: no missing values; units not stated except BD (g cm-3).
    LUCAS lookup: 27 POINT IDs (sample 22, UK, none); survey year not stated; not joined.
    Code reuse: s2_response, ossl.gaussian_srf / local_spacing, transfer_bundle reusable as is; lob_data, lob_setup
    (calls lob_data internally), stage_lobell (needs new prediction units) and the A7 Lobell-copy path need an adapter;
    **level names are parsed with `int(k[1])` (analysis_v08_a3b.py:499) and `lv()` (925-926), wrong for two-digit sample
    IDs**: use soil_of (analysis_v10_a7.py:81-83) or new keys. Adapter not written. Which samples / levels form A9's wet
    sets is a registration matter.
    Backup (scripts/backup_a9prep_v15.py, commit 351cc0c) to new folders D:\Backup_Path\hv2bench_20261207_a9prep (run
    *_v15_a9prep_backup_D, 69 files, 42.0 MB incl. data/Hick_2026 with the clone's .git; MANIFEST_combined 10,291 entries
    on base hv2bench_20261130_figfix2) and C:\Backup_hv2bench\hv2bench_20261207_a9prep (disk 2; run *_v15_a9prep_backup_C,
    75 files; MANIFEST_combined 10,102 entries). Read-back mismatches 0; independent `sha256sum -c` of both MANIFEST.sha256:
    0 failures; base folders re-checked unchanged; the six Hick file hashes in both backups = step-1 hashes.csv.
    **Not yet on USB** (user to copy). These lines and the two backup RUNS.md rows postdate the copy.
31. **v0.15-a9reg: A9 registered, code + tests + timing, no A9 output (7 Dec 2026; no coverage, drift or width computed;
    no refit).** (a) PREREGISTRATION.md "Amendment A9" appended word for word as given by the user (64 lines added, 0
    removed): commit 770d0fb "Register Amendment A9", annotated tag `prereg-v1-a9` (tag object 2a8f4c3), both pushed
    before any A9 code. (b) Code c3a871f (pushed before any run): hv2bench/scripts/hick_v15.py (hick_data with the six
    inventory SHA-256 checks; hick_setup = lob_setup(b, data=hick_data()); fit convergence; spike bands; soil
    properties, LUCAS lookup file hashed only, never parsed); analysis_v08_a3b.lob_setup(b, data=None) (default =
    Lobell; mathematics unchanged); the one-digit level parser (analysis_v08_a3b.py:499 and lv()) replaced by
    analysis_v10_a7.soil_of; run_v15_a9.py (fits + predictions: 75 inner units with the Hick copies of their test plots
    and the 214 lab spectra, 5 repeat-0 full units with the lab spectra; as-observed check <= 1e-12 inside each unit);
    analysis_v15_a9.py (A9.2-A9.5; **not run**); a9_timing_v15.py; hv2bench/tests/test_a9.py; launcher scripts/v15_a9.sh.
    Test fix 7aae019. Readings are in the module docstrings. **[DECISION] for the user before the A9 run:** A9.4's
    "Hick c-factor" is one value per wavelength in samples_cfactor.csv; the code uses the mean over 1000-2500 nm.
    (c) Unit tests: run 20261207_143242_v15_a9_unit_test, 19/19 checks pass (results/v0.15/a9reg/20261207_143242/
    unit_test/unit_tests.csv): (a) Lobell factors and the 16 copies = saved (max |diff| 0), signature = saved, copy
    predictions of B__r0f0__inner0 = saved lob_units (3.6e-15); (b) all 16 saved labels parse the same, s12v5 -> 12,
    s28v23 -> 28; (c) F(theta = 0) - 1 <= 1.1e-16 (Lobell 0, Hick 1 ulp), the theta = 0 copy = inputs (3.3e-16); (d)
    as-observed predictions inner0 1.8e-15, full 1.8e-15; (e, extra) Hick loader and analysis pure functions. Run
    20261207_142441_v15_a9_unit_test FAILED on two test-side exact-equality checks (17/19), kept and marked superseded.
    (d) Smoke: run 20261207_144007_v15_a9_smoke (outer fold r0f0: 5 inner + full model; Hick soils 1 and 2, levels
    s1v5, s1v9, s1v16, s1v23, s2v5, s2v9; 4 workers) -> results/v0.15/a9_smoke/20261207_144007/{fits, hick_units};
    report run 20261207_144058_v15_a9_timing -> results/v0.15/a9reg/20261207_144007/timing/smoke_report.md. Shapes:
    te@lob arrays (375,) x 6 levels x 6 keys per inner unit, lab arrays (214,) x 6 keys. Fits: 107 of 107 pairs
    converged (no c at a grid end, all finite; no factor <= 0; a < 0 at some wavelengths for soils 8, 13, 20, 27, 28,
    reported only). Spike (soil 14, theta 0, jump -0.0188 between 1899 and 1900 nm): touches PRISMA bands 153 (1896 nm,
    weight 0.132) and 154 (1905 nm, 0.086), neither among the analysis model's 180 bands (both removed by the winner's
    band rule); no S2 band. Timing: 1.13 s per copy (375 plots), load 4.8 s, lab 1.0 s; projected full prediction run
    0.69 h with 4 workers (75 x 128 s + 5 x 8 s, / 4). As-observed check worst 3.6e-15. No prediction value was
    summarised. Next: the user's answer on the c-factor reading, then the full run_v15_a9.py, the permuted-label
    analysis_v15_a9.py --smoke, then the real analysis.
    Backup (scripts/backup_a9reg_v15.py, commit 9ca6f7c) to new folders D:\Backup_Path\hv2bench_20261207_a9reg (run
    *_v15_a9_backup_D, 62 files, 1.2 MB; MANIFEST_combined 10,350 entries on base hv2bench_20261207_a9prep) and
    C:\Backup_hv2bench\hv2bench_20261207_a9reg (disk 2; run *_v15_a9_backup_C, 68 files; MANIFEST_combined 10,167
    entries). Read-back mismatches 0; independent `sha256sum -c` of both MANIFEST.sha256: 0 failures; base folders
    re-checked unchanged; PREREGISTRATION.md in the backup = the tagged file. **Not yet on USB** (user to copy). These
    lines and the two backup RUNS.md rows postdate the copy.
32. **v0.15-a9run: A9 outcome (7 Dec 2026; A9 as registered, tag prereg-v1-a9; no change to the registered design).**
    (a) PREREGISTRATION.md "A9 clarification" (c-factor = mean over 1000-2500 nm; 107/107 fits; spike bands unused),
    commit cd3b17d, before any A9 output. (b) Prediction run runs/20261207_145806_v15_a9_pred -> results/v0.15/a9/
    {fits, hick_units, logs}: 80 unit files (75 inner x 107 copies + 214 lab spectra; 5 full x 214 lab spectra), wall
    0.70 h with 4 workers; check run 20261207_153958_v15_a9_predcheck: 10/10 (no STOP / lock / error, as-observed worst
    3.6e-15, no non-finite value, keys and shapes). The launcher shell exited 2 after the run because scripts/v15_a9.sh
    was edited while it ran (bash reads scripts as it goes); the run itself is ok and its scripts were copied; do not
    edit a launcher while it runs. (c) Code fixes before any real A9 number, all found by the permuted-label smoke and
    committed before the real run: 228517e (smoke skips the saved-interval check; drift_log; table (c); output
    layout), 10903ac (report: column 'cov'), 7785a8f (ties within 1e-12: label vs 0.90 and A9.4 ranks; report reads
    CSVs round-trip), 3d8d702 (figure layout). Smoke runs 20261207_154238_v15_a9_analysis_smoke (ok) and
    20261207_154353_v15_a9_report_smoke (13/13); the failed / superseded smoke rows are marked in RUNS.md.
    (d) Real analysis runs/20261207_154408_v15_a9_analysis -> results/v0.15/a9/20261207_154407/ (as-observed intervals
    = saved A3.1 run, max |diff| 0); independent re-checks + figure runs/20261207_154605_v15_a9_report ->
    results/v0.15/a9/20261207_154407_report/ (13/13 re-checks, max |diff| 1.1e-16; 492 plotted values, max |diff| 0;
    figure checks passed). **Summary word (A9.3): "partly replicated"**: full-mask Zn reference "below" at 5, 9, 16, 23
    vol%; full-mask Cu "contains 0.90" at 5 and 9 vol%. Reference cells: 4 below, 2 contains, 10 above; plain CV+: 15
    below, 1 contains. A9.4 exploratory (Zn: rho 0.40 for OC and clay, 95% bootstrap intervals above 0; Cu: intervals
    include 0). A9.5 descriptive (bins in a95_bins.md). Tables (.md) and the figure (PNG committed; PDF git-ignored)
    copied to docs/a9/ (sha256 = sources, 8/8). PREREGISTRATION.md "A9 outcome" appended (17 lines, 0 removed).
    (e) Backup (scripts/backup_a9run_v15.py, commit 1ca275f) to new folders D:\Backup_Path\hv2bench_20261207_a9run
    (run *_154940_v15_a9_backup_D, 320 files, 267.3 MB; MANIFEST_combined 10,667 entries on base
    hv2bench_20261207_a9reg) and C:\Backup_hv2bench\hv2bench_20261207_a9run (disk 2; run *_154943_v15_a9_backup_C,
    326 files; MANIFEST_combined 10,490 entries); read-back mismatches 0; sha256sum -c 0 failures on both; a9reg base
    folders unchanged (sha256sum -c 0 failures). USB copy of the a9prep, a9reg and a9run folders: by the user.
33. **v0.16-a10reg: A10 registered, code + tests + smoke + R2 timing, no A10 output (18 Dec 2026; no A10 coverage,
    width, score or detection number computed or read; no refit; no new Cu/Zn model).**
    (a) Inputs confirmed before registering: results/v0.10/a7/lob_cal_units (75), results/v0.8/a3/{units, lob_units}
    (15 full + 75 inner each), results/v0.15/a9/hick_units (75 inner), results/v0.8/a3/models (75 inner). Every
    statement of the A10 text was checked against the code first (e.g. band 92 = 1273.3 nm is the first PRISMA band
    >= 1273; S2 >= 1273 nm = B11, B12; 180 + 12 = 192 inputs; 4 + 28 soils at 5 vol%; Fig. 6 = full-model sigma-hat on
    log error; A3.0 (a) gives 30 bands on 1,876 plots). Registration: commit 27f774c "Register Amendment A10"
    (PREREGISTRATION.md +83 lines, 0 removed), annotated tag `prereg-v1-a10` (tag object c7d588a), pushed. GitHub
    answers that the repository moved to https://github.com/Lith-e/Soil-CuZn-Hyperspectral.git (push still accepted;
    `origin` not changed).
    (b) Code, commit 4a4af25 (after the tag, before any logged run): hv2bench/scripts/run_v16_a10.py (R2 predictions
    only), analysis_v16_a10.py (R1-R7; imports analysis_v10_a7, analysis_v15_a9, flags_v13, report_v10_a7, run_budget,
    descriptive_v12 unchanged), export_folds_v16.py, tests hv2bench/tests/test_a10.py, launcher scripts/v16_a10.sh.
    Readings fixed in the analysis docstring before any output; three to note: "standardised" in A10.4 (b) is a step
    of the detector (z-score with the fitted plots' mean/SD; B itself scales only S2); the v0.13 flag needs outer-model
    sigma-hat, which exists for MARMIT, K-M and Lobell copies only, so flagged/unflagged is "not available" for Hick
    and SWIR-only K-M copies (inside/outside is computed for all); R4 (c) scenes = 50 held-out plots of one outer fold.
    (c) Runs: 20261218_114457_v16_a10_unit_test (21/21 checks; (a) A7 intervals recomputed = saved, max |diff| 0,
    cell summary 2.2e-16; (d) threshold-0 predictions vs saved K-M 2.7e-15; (e) synthetic false alarms 0.0595
    (n = 300) and 0.0506 (n = 1,500)); 20261218_114958_v16_a10_r2_timing (one unit, B__r0f0__inner0: load 5 s, check
    1 s (1.8e-15), R2 5 s; file kept in results/v0.16/a10/kmswir_units, the full run resumes from it; projection 75 x
    ~12 s = ~15 min on 1 worker); 20261218_115013_v16_fold_export (docs/fold_indices.csv, 5,628 rows, 15/15 folds
    = saved units); 20261218_115027_v16_a10_analysis_smoke (permuted labels, repeat 0, R2 stand-in = saved
    full-spectrum K-M; code check only, 3/3 checks; numbers not read).
    (d) Look-ups (no computation): Phase-0 score, soil-pixel minus patch mean: ExtraTrees 0.489719 - 0.476444 =
    0.013275, ridge 0.590278 - 0.544081 = 0.046198 (fold_metrics.csv of runs 20261028_170503_hv2_phase0_classical
    and 20261029_104325_hv2_phase0_patch, prisma+s2, 15 folds). Diagnostic table
    results/v0.8/a3/analysis/diag/20261113_120445/table.md lines 9, 12, 15, 18 (as observed; 90th percentile /
    quantile / coverage): Cu full 1.30 / 1.33 / 0.909; Cu one-pixel 1.45 / 1.53 / 0.914; Zn full 1.26 / 1.28 /
    0.911; Zn one-pixel 1.35 / 1.36 / 0.907. A9 per soil (results/v0.15/a9/20261207_154407/a9_per_soil.csv,
    unrounded): 11 Hick soils have mean full-mask Cu coverage < 0.90 (8 below 0.8995 + soils 27, 14, 12 at
    0.89952-0.89974); soil 2 (0.90036) is above.
    (e) Next (not run): full R2 run `run_v16_a10.py --out results/v0.16/a10 --workers 4` (74 units left), then the real
    analysis `analysis_v16_a10.py --out results/v0.16/a10/<ts>`.
    (f) Backup (scripts/backup_a10reg_v16.py, commit eda19c8) to new folders D:\Backup_Path\hv2bench_20261218_a10reg
    (run *_115621_v16_a10reg_backup_D, 60 files, 1.9 MB; MANIFEST_combined 10,724 entries on base
    hv2bench_20261207_a9run) and C:\Backup_hv2bench\hv2bench_20261218_a10reg (disk 2; run *_115622_v16_a10reg_backup_C,
    66 files; MANIFEST_combined 10,553 entries); read-back mismatches 0; sha256sum -c 0 failures on both. USB copy: by
    the user. These lines and the two backup RUNS.md rows postdate the copy.
34. **v0.16-a10run: A10 run, re-checked, outcome note (18 Dec 2026; no definition changed; no refit; no new Cu/Zn
    model).**
    (a) R2: run 20261218_141319_v16_a10_r2 (4 workers, 0.09 h): 75/75 files in results/v0.16/a10/kmswir_units, no STOP
    file, 0 non-finite values, 24 kmswir arrays per file, as-observed reload worst 4.4e-15; .locks and .tmp empty.
    (b) Analysis: run 20261218_141907_v16_a10_analysis -> results/v0.16/a10/20261218_141906 (parts R1, R3, R4, R2, R5,
    R6, R7; 788 s; 16 tables as .csv + .md, table.md, checks.csv 7/7: A7 intervals = saved (0), A7 cell summary
    2.2e-16, Hick reference = A9 (0, 1,204,392 rows), I_S2 0, v0.12 fractions 1.1e-16, budget curves 2.2e-16, R7
    rule = PRISMA_DROP_AUDIT). Commit 9622d7c before it: each table also as its own .md (output only). I edited
    scripts/v16_a10.sh while bash was running it; bash printed a syntax error after the run had ended (the case
    branch, including the script copy to the run folder, had completed; record status ok).
    (c) Independent re-check, hv2bench/scripts/recheck_v16_a10.py (commit 74185a0; own CV+, label-only, merge rule,
    M1 groups, Ledoit-Wolf, detector, scenes, bootstraps, budget, band rule; shares only the input loaders): try 1
    runs/20261218_143248 failed on a comparison bug (empty text cells on both sides counted as different; all numbers
    matched); fix b496b80; try 2 runs/20261218_144324 -> results/v0.16/a10/20261218_141906_recheck2: 19/19 checks,
    16/16 tables, 4,467,108 values, worst 4.4e-13 (detector thresholds; scipy pinvh vs sklearn).
    (d) Report: hv2bench/scripts/a10_report_v16.py, run 20261218_145417_v16_a10_report (try 1 *_145357 failed: the runs
    list file did not exist, nothing written): every .md table = its CSV rendered again; docs/a10/ = 16 table .md +
    table.md + A10_report.md (all tables in full, 749 kB); run/commit list results/v0.16/a10/20261218_141906_runs.json.
    (e) Results to remember: R4 summary word "detected" (median 0.887 over 32 lab soils, range 0.052-1.000).
    "No better than label-only" (A10.1): 55/96 rows (held-out-soil: all 32; K-M: 23; as-observed: 0). Outcome note
    appended to PREREGISTRATION.md ("A10 outcome", +34 lines, 0 removed). Not available: R4 (a) flag split for Hick and
    SWIR-only K-M copies (444 of 1,104 rows).
    (f) Backup (scripts/backup_a10run_v16.py, commit e6e7bec): results/v0.16, the v16 run folders from 20261218_141319,
    docs/a10, PREREGISTRATION, HANDOFF, RUNS to new folders D:\Backup_Path\hv2bench_20261218_a10run (214 files, 12.3 MB;
    MANIFEST_combined 10,906 entries on base a10reg) and C:\Backup_hv2bench\hv2bench_20261218_a10run (disk 2; 220 files;
    10,741 entries); read-back mismatches 0; sha256sum -c 0 failures on both. USB copy: by the user. These lines and
    the two backup RUNS.md rows postdate the copy.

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
| Deviation 6 check (re-runs against the originals) | hv2bench/scripts/compare_outputs.py, launcher scripts/v08_dev6.sh; table in results/v0.8/dev6/analysis/compare/20261113_173537 |
| A3.6 join check (no model) | hv2bench/scripts/a36_join.py, launcher scripts/v08_a36.sh; tables in results/v0.8/a36/analysis/{hash, inventory, join}/ |
| Post-hoc Friedman on T1 (not registered) | hv2bench/scripts/posthoc_friedman.py, launcher scripts/posthoc_friedman.sh; table in runs/20261114_104813_posthoc_friedman_phase0/results/ |
| Multi-element diagnostic (not registered) | hv2bench/scripts/diag_multielement.py, launcher scripts/v09_diag_multielement.sh; table in results/v0.9/diag_multielement/20261114_152615/ |
| A5 code and outputs | hv2bench/scripts/run_v09_a5.py (fits), analysis_v09_a5.py (rule, secondary), tests hv2bench/tests/test_a5.py, launcher scripts/v09_a5.sh (code commit 8d28899); units and models in results/v0.9/a5/{units, models} (~55 GB, git-ignored); rule table results/v0.9/a5/analysis/rule/20261116_144952; A5.4 tables results/v0.9/a5/analysis/secondary/20261116_145004; tests and A5.6 equivalence results/v0.9/a5/tests/20261116_112933; permuted-label check results/v0.9/a5_smoke/ |
| A6 code and outputs | hv2bench/scripts/prep_a6.py, run_v09_a6.py, analysis_v09_a6.py, launcher scripts/v09_a6.sh; units in results/v0.9/a6/; rule tables in results/v0.9/a6/analysis/rule/20261116_181942 |
| S2 masked-pixel zero check (read-only) | hv2bench/scripts/check_s2_mask_zeros.py; table in runs/20261117_094825_a6_s2_mask_zero_check/results/table.md |
| A7 feasibility check (read-only) | hv2bench/scripts/check_a7_inputs.py; table in runs/20261118_095030_a7_feasibility_check/results/table.md |
| A7 draft (uncommitted) | docs/A7_DRAFT.md |
| A7 code and outputs | hv2bench/scripts/run_v10_a7.py (pre-step), analysis_v10_a7.py (rule), report_v10_a7.py (reporting note items); pre-step outputs results/v0.10/a7/{p0_checks, lob_cal_units, test_copy_units}; rule results/v0.10/a7/analysis/rule/20261119_103025; report results/v0.10/a7/analysis/report/20261119_103419 |
| Main-text tables and figures (writing phase) | hv2bench/scripts/paper_v11.py, launcher scripts/v11_paper.sh; outputs results/v0.11/paper/{mt1, mt2, mt3, mt4, mf1, mf2, mf3, mf4, mf5}/<timestamp>/; map in docs/paper_assets.md §13 |
| Backup of results/, runs/, PREREGISTRATION.md | scripts/backup_outputs.py; run runs/20261118_095306_backup_outputs: 8,754 files, 107.7 GB (incl. all 335 model files, 104.4 GB) in D:Backup_Pathhv2bench_20261118, manifest MANIFEST.sha256 there, read-back verified (0 mismatches). **Same physical disk as the project (disk 0, D:), so not a real backup**; C: is disk 2. **Second copy on C: (disk 2, a different physical disk):** run runs/20261118_105901_backup_outputs_C, 8,761 files, 107.7 GB incl. all 335 model files, C:\Backup_hv2bench\MANIFEST.sha256, read-back verified (0 mismatches); its manifest equals the D: manifest for all 8,754 shared files except runs/RUNS.md (rows appended in between) |
| Licence confirmations | docs/DATA_LICENCES.md |
| A3 code | hv2bench/scripts/run_v08_a3.py (fits), analysis_v08_a3.py (A3.0–A3.4), analysis_v08_a3b.py (budget, A3.5, E_Lob), analysis_v08_a37.py (A3.7), analysis_v08_a4.py (A4; results in results/v0.8/a4/); launchers scripts/v08_a3*.sh, v08_a4.sh |

## 8. Open items

1. LUCAS: the file provided cannot be joined (no point identifier, no coordinates). A3.6 / A2.9 needs a file
   with POINT_ID; its documentation is also needed for the extraction method and the citation (both unverified).
2. PRISMA per-band FWHMs: not obtained (A1.4 rule used; unverified). EnMAP response file: not found.
3. Band-to-feature labels (organic matter, Fe oxides, clay, carbonate): **not verified** against the cited
   papers; zones are shown by wavelength range only until they are (A3.7; docs/band_assignments.md does not
   exist yet).
4. USGS DS 801 (public domain, total Cu/Zn): candidate for a later satellite test; not part of A3.
5. OSSL v1.2 has no sample with both VisNIR and Mehlich-3 Cu/Zn (inventory 4a).
6. **Git remote (since 2026-11-16):** `origin` = https://github.com/YazhiniRaja27/Soil-CuZn-Hyperspectral.git,
   a **private** repository (an unauthenticated API request returns 404). `main` and all tags were pushed on
   2026-11-16. Only tracked files go there; everything in .gitignore (data/, results/, runs/* except RUNS.md, PDFs)
   stays local, which keeps the HYPERVIEW2, LUCAS and Lobell terms. Push after each commit. Since 2026-11-17 local
   `main` tracks `origin/main` (set with `git push -u`; before that a plain `git push` failed).

## 9. Data licences

- HYPERVIEW2: non-commercial use only; cite as its README asks.
- LUCAS (JRC licence): non-commercial research; **no wholesale redistribution**; cite the source. Written
  confirmation by the user on 13 Nov 2026 (ESDAC access granted 11 Nov 2026; docs/DATA_LICENCES.md; the email is
  kept by the user). Raw file in data/LUCAS/ (git-ignored), never committed; aggregates only in outputs.
- OSSL: CC-BY subsets used (KSSL.SSL, ICRAF.ISRIC).
- MARMIT repository: no licence in the repository. **No code is used** (`simulate.marmit` was written from
  the published thesis equations, Bablet 2018). **The Lobell_2002 database is used with written
  permission** (S. Jacquemoud, 10 Nov 2026; the email is kept by the user): non-commercial research, cite,
  do not commit or redistribute.
- Sentinel-2 response functions (SentiWiki terms read 2026-11-11): non-commercial, no redistribution.
- Hick et al. (2026) moisture spectra (data/Hick_2026/raw): MIT; cite the EJSS paper and Zenodo
  10.5281/zenodo.19461911; article DOI still a placeholder in the README (docs/DATA_LICENCES.md; item 30).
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
