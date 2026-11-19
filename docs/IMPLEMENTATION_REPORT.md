# hv2bench implementation report (read-only audit)

First written 2026-11-14 from the code at commit `3457d8c`; updated 2026-11-17 from commit `993e582`. **Updated
again 2026-11-19 from commit `02938b0`** (the head of `main` and of `origin/main` before this update). Nothing was
run, refitted or edited for this report or its updates; only this file was changed (two read-only loads of the
Lobell index file and one read of the disk layout were made for §2.9 and §15.2). Every technical statement cites the
code as `path/file.py:function (lines)`. No code file that existed at `993e582` has changed since: `git diff --stat
993e582 02938b0` lists only new files and documents (verified, files). Line numbers of the earlier files therefore
still refer to `993e582` and hold at `02938b0`; the new files are cited at `02938b0`. Labels:

- **verified (code)**: read in the cited file.
- **verified (data)**: checked on the cached files with a read-only load (no fit).
- **verified (files)**: read in a saved output, run folder or the git history (nothing recomputed).
- **from the docs**: taken from HANDOFF.md, PREREGISTRATION.md or RUNS.md and not re-checked.

Where the documents and the code disagree, the difference is listed in section 13 and is not resolved here.

### Changes since 3457d8c (14 Nov → 17 Nov 2026)

| What | Commits | Where in this report |
|---|---|---|
| Multi-element diagnostic (unregistered, exploratory): could B, Fe, S, Mn help predict Cu and Zn? | 1cb5614 (code), dfe69f6 (record) | §1.3, §9.4 |
| A5 registered (tag `prereg-v1-a5`), coded, run; outcome: F1 and F2 **not met** | 58c33e1, 8d28899, 348f8cf, f778f5c, 5d3be3c | §1, §4.5, §9.5 |
| A6 registered (tag `prereg-v1-a6`), coded, run; outcome: G1 **not met**, G2 **not met and not evaluable as intended** | f908374, 4a0fd71, fbbeb73, ba9689c, b7782be, b7447a0, 5ffae8d, f58ece1 | §1, §4.5, §9.6 |
| Data finding: every masked S2 pixel is stored as exactly 0; PRISMA keeps real values under its mask | 449b5ba (check script and run) | §2.7 |
| New feature cache `data/features/hv2bench/{train,test}_s2_within.npz` | 4a0fd71 (code) | §2.8 |
| Two new options of `HypeSpectralInFold` (block PCA; extra S2 columns) and four new functions in `data.py`; **model B's code path is unchanged** | 8d28899, 4a0fd71 | §4.5 |
| `models_classical.py` lines after 314 moved (by +18 to +69 lines); every citation in §2–§4 and §12 updated | – | §3, §4, §12 |
| Paper drafts `docs/paper/` (methods, spaces table, reference list) | 7ed33cc | §1.5, D19 |
| Private GitHub remote since 16 Nov 2026; `main` and all eight tags pushed (nine since 18 Nov) | – | §10.5, §15 |
| `runs/RUNS.md`: 31 rows added; line endings normalised to LF; failed rows marked "SUPERSEDED" | 8d28899, b7447a0 | D13 |
| HANDOFF: A4 table path corrected; paper-assets triage | 993e582 | D3 |
| §13: status column for every earlier item; new items D15–D19, S12–S14 | – | §13 |

### Changes since 993e582 (17 Nov → 19 Nov 2026)

| What | Commits | Where in this report |
|---|---|---|
| Documentation fixes of the audit items (D1, D2, D4, D10–D12, D15–D18 fixed; D19 marked) | 44cc9dc, f6cc7a2, 05a7adb | §13 |
| A7 feasibility check (read-only; CASE B) | c2cff66 (script), 99516ec (record) | §9.7 |
| Backups of `results/`, `runs/`, `PREREGISTRATION.md`: D: (same physical disk) and C: (second disk) | e8cdf45 (script), 99516ec, b1d684b (records) | §15.2 |
| A7 registered (tag `prereg-v1-a7`), timed, coded, tested, pre-step run and checked, permuted-label check, reporting note, real run, report, outcome, clarification; **analysis phase closed** | 1070bbb, 0dc2199, 88d7509, 5e68f94, c007c4e, d2def40, b0626ed, 9bfd2b0; HANDOFF records 21b3494, ff0b75b, ddbf070, 71aacfb, 2eb8d90, 56ea38c, b5a452d | §0, §9.7 |
| Lobell units resolved: `SMCv` is volumetric (the workbook ReadMe swaps the labels); Lobell soil identities | 7e8df98 (note); b5a452d (soil 3 in HANDOFF) | §2.9 |
| Writing phase: decisions on the paper assets; main-text tables M-T1–M-T4 and figures M-F1–M-F5 made from saved outputs | d7f73de, e9b61cc, 7373a30, cdc621c, b50e3a5, 02938b0 | §9.8 |
| New files: 7 scripts, 1 test, 1 launcher, 1 backup tool (no existing code file changed) | see §1.3–§1.5 | §1 |
| §13: status update of 19 Nov; open-items list; new items D20, D21, S15 | – | §13 |

---

## 0. One-page summary

**Status on 2026-11-19.** The **analysis phase is closed**: the plan (`prereg-v1`) and amendments A1–A7 are
registered, run and recorded, and nothing registered is left to run (from the docs: PREREGISTRATION "A7 outcome",
2365-2388, "Analysis phase closed; no further amendments planned"; HANDOFF §6 item 15). The **writing phase** started
on 19 Nov 2026: the main-text tables and figures are made from saved outputs only, with no fit and no new analysis
(§9.8). Model B stays the main model.

**What the project estimates.** The amount of copper (Cu) and zinc (Zn) in farm soil, in mg/kg, for small field
plots. The labels are laboratory values (Mehlich-3 extraction; from the docs).

**From what data.** The HYPERVIEW2 benchmark: 1,876 training plots. Each plot has a PRISMA hyperspectral image
(230 bands, 402–2490 nm) and a Sentinel-2 image (12 bands). Each image is reduced to one average spectrum per
plot. An airborne HySpex image exists too, but the main model does not use it.

**With what model.** "Model B": one ExtraTrees regressor (a forest of 5,000 randomised decision trees) per
element. Its inputs are a compressed PRISMA spectrum (20 principal components), a compressed Sentinel-2 spectrum
(12 components) and up to 8 single PRISMA bands. All choices are made inside each training fold. B is the
HYPERVIEW2 winning method ("Hype-Spectral") re-built so that nothing leaks from the test fold. B removes 50
PRISMA bands and keeps 180: the union of the winner's 44 water-window bands and the 30-band low-signal audit list,
which overlap in 24 bands (99–107, 144–158), so the audit list adds 6 bands (142, 143, 226–229) (§2.5).

**What the analyses test.** The central question is how reliable the predictions and their uncertainty
intervals are when the soil is wet, and why. The steps are:

1. Measure accuracy with grouped cross-validation (5 folds × 3 repeats).
2. Attach prediction intervals with conformal methods (CV+ and variants) and check how often they contain the
   true value ("coverage").
3. Make artificial "wet" copies of each plot's spectrum with three moisture models (MARMIT, Kubelka–Munk,
   Lobell-transfer) and measure how error and coverage change.
4. Test whether a moisture index read from the spectrum can repair the intervals (M1, M2) or flag unreliable
   plots.
5. Find which parts of the spectrum the model relies on and which carry the moisture effect (zone permutation,
   Shapley split).
6. Test two changes of B's PRISMA input designed to lower the moisture damage (A5: drop SWIR-1, or compress it
   separately), and two sets of extra Sentinel-2 columns from inside the plot for accuracy (A6). None met its
   registered rule, so B stays the main model (§9.5, §9.6).
7. Test two interval methods that use each calibration plot's own wet copies (A7a: the worst score over its copies;
   A7b: the spread of its predictions over its copies, added to the interval scale), judged on a soil left out of
   the calibration (leave-one-soil-out over the four Lobell soils). Both are **partial**: each passes the two
   one-pixel cells and fails the two full-mask cells, A7a on width and A7b on coverage (§9.7).

### Data flow

```mermaid
flowchart TD
  A[HYPERVIEW2 .npz cubes<br/>PRISMA 230 bands, S2 12 bands] --> B[data.load_bundle<br/>per-plot mean spectra, cached]
  B --> C[cv.make_groups + repeated_folds<br/>1,788 groups, 5 folds x 3 repeats]
  C --> D[Model B fit on a training fold<br/>PCA 20 + PCA 12 + raw bands, RFE, ExtraTrees]
  D --> E[Predictions on the test fold<br/>mg/kg, plus per-tree SD in log]
  D --> F[5 inner refits per fold<br/>out-of-fold calibration residuals]
  E --> G[nMSE per fold]
  F --> H[Conformal intervals<br/>CV+, normalised, Mondrian by S2 group]
  B --> W[Wet copies of test plots<br/>MARMIT, Kubelka-Munk, Lobell-transfer]
  W --> E
  E --> H
  H --> I[Coverage and width tables]
  F --> P[A7 pre-step: saved inner models predict<br/>Lobell copies of calibration plots and copies of test inputs]
  P --> Q[A7a, A7b intervals<br/>leave-one-soil-out]
  Q --> I
  I --> R[Paper tables and figures<br/>results/v0.11/paper]
```

### Read this first

| If you want to know… | Read |
|---|---|
| Which file does what | §1 |
| What a "plot spectrum" is, and the two S2 groups | §2 |
| Why masked S2 pixels are all 0 and what that changes | §2.7 |
| How the folds are made and what is leak-free | §3 |
| Exactly how model B is built | §4 |
| How the A5 and A6 candidates differ from B | §4.5 |
| What nMSE, Nadeau–Bengio etc. mean here | §5 |
| How the intervals are computed | §6 |
| How wet spectra are simulated | §7 |
| The moisture indices and whether they are validated | §8 |
| Each analysis, its script and its run folder | §9 |
| How runs are logged; how to reproduce a result | §10, §11 |
| Units (mg/kg or log) of every quantity | §12 |
| Where the documents and the code disagree; the 0.891 trace | §13 |
| What a term means | §14 |
| Where the code is hosted and what is not pushed | §15.1 |
| A7 (moisture-aware calibration per plot): design, runs, outcome | §9.7 |
| The Lobell moisture unit (volumetric) and the four Lobell soils | §2.9 |
| The paper's main-text tables and figures: scripts, run folders, checks | §9.8 |
| Where each output lives | §1.6 |
| Backups and which one is a real backup | §15.2 |

---

## 1. Repository map

Legend: **core** = used by model B and the A3–A7 analyses; **phase** = used only by an earlier phase;
**legacy** = superseded or no longer called (list in §13.6); **diagnostic** = unregistered, exploratory.
Files added since `3457d8c` are marked **(new)**; files added since `993e582` are marked **(new, 19 Nov)**.

### 1.1 Folders

| Folder | Contents | In git |
|---|---|---|
| `hv2bench/hv2bench/` | the Python package (data, folds, models, intervals, moisture) | yes |
| `hv2bench/scripts/` | runners and analyses; each is a command-line program | yes |
| `hv2bench/tests/` | 14 test files (12 on synthetic data; `test_a5.py` and `test_a6.py` also read the real data and saved B outputs); run as plain scripts | yes |
| `hv2bench/tools/` | synthetic-data generator | yes |
| `scripts/` | run logger, downloads, dataset audits, Phase-0 report builders, launchers (`.sh`, `.ps1`) | yes |
| `docs/` | HANDOFF.md, paper_assets.md, DATA_LICENCES.md, this report; **(new, 19 Nov)** `A7_DRAFT.md` (the A7 draft, committed unchanged in 1070bbb as its record) | yes |
| `docs/paper/` **(new)** | draft Methods section, spaces table and reference to-do list (LaTeX, Markdown); no results | yes |
| `reports/` | early dataset reports, amendment drafts, literature queries | yes |
| `runs/` | one folder per logged run; only `RUNS.md` is in git | `RUNS.md` only |
| `results/` | analysis outputs by version (`v0.4` … `v0.11`; `v0.10` = A7, `v0.11` = paper tables and figures), fitted models, prediction units | no |
| `data/` | raw datasets and cached features | no |

Source for "in git": `.gitignore` (verified, files): `data/`, `results/`, `runs/*` except `runs/RUNS.md`, and every
`*.npz`, `*.parquet`, `*.pdf`, `*.pptx`, `*.docx`, `*.zip` are ignored.

### 1.2 Package `hv2bench/hv2bench/`

| File | Purpose | Main entry points | Called by | Status |
|---|---|---|---|---|
| `__init__.py` | element order `TARGETS = [B, Cu, Zn, Fe, S, Mn]`, version string | `TARGETS`, `__version__` | everything | core |
| `data.py` | reads the image cubes, makes per-plot means, caches them; **(new)** A6 within-plot S2 columns (`s2_within_plot (140-169)`, `s2_within_names (172-176)`, `extract_s2_within (179-195)`, `load_s2_within (198-206)`, `S2_WITHIN_FILE (137)`) | `load_bundle`, `Bundle`, `prisma_keep`, `PRISMA_DROP_AUDIT`, `PRISMA_DROP_WINNER` | all runners; the A6 functions by `prep_a6`, `run_v09_a6`, `analysis_v09_a6`, `test_a6` | core |
| `cv.py` | groups and folds | `make_groups`, `repeated_folds`, `inner_split` | all runners | core |
| `features.py` | feature matrix for the generic models | `matrix`, `sensor_block` | `models_classical.SkModel`, `models_deep` | phase (benchmark) |
| `models_classical.py` | ridge, PLSR, SVR, RF, ExtraTrees, boosting; the winner and its in-fold version; **(new)** options `block_bands` / `block_components` (A5, F2) and `s2_extra` / `s2_extra_cols` (A6) of `HypeSpectralInFold` (§4.5) | `SkModel`, `HypeSpectral`, `HypeSpectralInFold`, `pick_bands` | `registry`, runners | core |
| `models_deep.py` | PyTorch models (1D-CNN, GRU, transformer, two Mamba variants, evidential) | `TorchModel` | `registry` | phase (benchmark) |
| `registry.py` | model name → constructor | `build` | `run_benchmark`, `run_conformal`, others | core |
| `metrics.py` | nMSE, RMSE, MAE, R², RPIQ, score | `element_metrics`, `flatten` | `run_benchmark`, `run_conformal` | core |
| `conformal.py` | interval methods and their metrics; per-tree SD | `cvplus_interval`, `mondrian_cvplus`, `merge_groups`, `base_outputs`, `to_target`, `from_target` | `run_conformal`, `run_v08_a3`, analyses | core |
| `simulate.py` | MARMIT and Kubelka–Munk wet-soil models, water tables, cover mixing | `marmit`, `km_wet`, `km_solve_w`, `MOISTURE_LEVELS`, `KM_LEVELS` | A2/A3/A4 scripts, `epo` | core |
| `epo.py` | random wet copies, EPO projection, the augmented winner, `ZERO_BANDS` | `wet_copies`, `HypeSpectralInFoldEPO` | `run_v06_a2`, `run_v08_a3`, `analysis_v08_a3` | core (wet copies); EPO part is phase (A2) |
| `features_invariant.py` | SNV, CLR, continuum removal, SG derivative; proxies as features | `Transformed`, `transform_bundle` | `run_invariant`, `run_v06_a2`, `run_v08_a3` | core for the two comparison models |
| `ossl.py` | OSSL loading; Gaussian band resampling | `load_ccby`, `gaussian_srf`, `local_spacing`, `resample` | `validate_proxies`, `run_mixing`, `analysis_v08_a3b` | core (resampling only) |
| `proxies.py` | physical proxies (OM_vis, band depths, NDVI, CAI) | `prisma_proxies`, `proxy_matrix` | A1 scripts | phase (A1) |
| `bottleneck.py` | concept bottleneck f(c) + λ·g(x) | `fit_f`, `HypeSpectralInFoldResidual` | `run_bottleneck`, `run_robustness_v05` | phase (A1; negative result) |
| `robustness.py` | test-time perturbations (dropout, noise, gain, offset) | `band_dropout`, `block_dropout`, … | `run_benchmark`, `run_invariant`, `run_v06_a2` | phase |
| `usgs.py` | USGS splib07 endmember reader and selection rule | `scan`, `load_endmember` | `select_endmembers`, `run_mixing` | phase (A1) |
| `fig_v05.py` | v0.5 robustness figure | `figure`, `figure_v2` | `run_robustness_v05`, `redraw_robustness_v05` | phase (A1) |

### 1.3 Runners `hv2bench/scripts/`

| File | Purpose (stages) | Status |
|---|---|---|
| `run_benchmark.py` | Phase 0: every model × input under the same folds | phase 0 |
| `summarize.py` | Phase 0 tables; Friedman, Wilcoxon, Nadeau–Bengio, Holm | phase 0 |
| `reproduce_hypespectral.py` | reproduces the winner under its own (leaky) protocol | phase 0 |
| `run_conformal.py` | v0.4 intervals of the v0.4.1 winner; also the shared helpers `claim`, `release`, `save_atomic`, `unit_indices`, `load_unit`, `git_info` | core (helpers imported by every later script) |
| `run_invariant.py`, `check_proxies.py` | v0.4 transforms and proxy signal check | phase |
| `run_budget.py` | v0.5 sampling-budget curve; its loop is reused for B | core (imported by `analysis_v08_a3b`) |
| `run_site_shift.py`, `run_mixing.py`, `run_bottleneck.py`, `run_robustness_v05.py`, `validate_proxies.py`, `select_endmembers.py`, `check_proxies_subgroups.py`, `redraw_robustness_v05.py` | v0.5 / A1 tasks | phase (A1) |
| `diagnostics_v051.py`, `checks_v052.py`, `checks_v053.py` | follow-up checks on saved outputs | phase |
| `prep_v06.py`, `inventory_v06.py` | A2 preparation, OSSL and DS 801 inventories | phase (A2) |
| `run_v06_a2.py` | A2 fits and analysis; also the shared helpers `_both`, `nb_stats`, `holm` | core (helpers) |
| `analysis_v07.py` | v0.7 per-S2-group conformal table, band picks, estimates; also `md_table` | core (helper) |
| `prep_a3.py` | A3 preparation: band rule, index band check, estimates | core (documents model B's band list) |
| `run_v08_a3.py` | A3 fits: exact-match tests, the B refit, the three comparison models | **core** |
| `analysis_v08_a3.py` | stages `tables`, `coverage`, `index`, `calpred`, `calib` | **core** |
| `analysis_v08_a3b.py` | stages `budget`, `lobfit`, `lobpred`, `lobell`, `lobdesc`, `elob`, `bands`, `lobboot`, `diag` | **core** |
| `analysis_v08_a37.py` | stages `pred`, `reliance`, `top3` | **core** |
| `analysis_v08_a4.py` | stages `pred`, `shapley` | **core** |
| `a36_join.py` | LUCAS file record, inventory, join check | core (A3.6, not run as an analysis) |
| `compare_outputs.py` | file-by-file comparison of two output folders | core (deviation 6 check) |
| `posthoc_friedman.py` | post-hoc Friedman test on the Phase-0 table | post-hoc |
| `diag_multielement.py` **(new)** | multi-element diagnostic: label correlations, oracle ExtraTrees on the true B, Fe, S, Mn labels, residuals of B against saved six-element predictions (§9.4) | diagnostic |
| `run_v09_a5.py` **(new)** | A5 fits of F1 and F2: stages `test` (A5.6 equivalence fit), `check` (compare with B → `tests/PASS.json`), `fit` (180 units; refuses to start without PASS) | core (A5) |
| `analysis_v09_a5.py` **(new)** | A5 stages `rule` (A5.2, A5.3) and `secondary` (A5.4); also the helpers `nb_stats`, `holm`, `check_b_accuracy`, `fmt`, `yn` that A6 imports | core (A5, A6) |
| `prep_a6.py` **(new)** | A6 features: writes the within-plot S2 cache for train and test, with checks (§2.8) | core (A6) |
| `run_v09_a6.py` **(new)** | A6 fits of G1 and G2: stages `test`, `check`, `fit` (30 full units, no inner fits) | core (A6) |
| `analysis_v09_a6.py` **(new)** | A6 stage `rule` (A6.2 rule, A6.3 per S2 group, RFE counts of the new columns) | core (A6) |
| `check_s2_mask_zeros.py` **(new)** | read-only count of masked and soil pixels that are exactly 0 in the raw S2 and PRISMA cubes (§2.7); no launcher, run through `scripts/run_hv2bench.py` | check (A6 outcome) |
| `check_a7_inputs.py` **(new, 19 Nov)** | A7 feasibility: file lists, key names, shapes and plot IDs of B's saved units, calibration copies, Lobell units and model files; reads no prediction value and loads no model (`main (49-186)`; commit c2cff66) | check (A7) |
| `time_a7_inference.py` **(new, 19 Nov)** | timing only: one inner model, 100 predictions, projection of the A7 pre-step wall time (`main (35-87)`; commit 0dc2199) | check (A7) |
| `run_v10_a7.py` **(new, 19 Nov)** | A7 pre-step, inference only: stages P0 (reload check), P1 (Lobell copies of calibration plots), P2 (copies of test inputs as presented); claiming workers, atomic resumable files, STOP rule (§9.7) | core (A7) |
| `check_a7_prestep.py` **(new, 19 Nov)** | read-only completeness check of the pre-step: 75 files per stage, shapes, NaN, IDs, STOP file, worker logs, stale locks, worst differences (`main (31-104)`; commit 5e68f94) | check (A7) |
| `analysis_v10_a7.py` **(new, 19 Nov)** | A7 analysis (A7a, A7b, comparators, MARMIT-only sensitivity, A7.6 rule, pass map, I_S2 secondary, hero figure); `--smoke` = permuted labels (§9.7) | core (A7) |
| `report_v10_a7.py` **(new, 19 Nov)** | reporting-note items of 19 Nov on one finished A7 analysis folder: interval score / reference, width / as-observed reference, over-covered folds, diagnostic pass map of all methods (`fold_extras (45-64)`, `main (67-139)`; commit d2def40) | core (A7 reporting) |
| `paper_v11.py` **(new, 19 Nov)** | main-text tables and figures from saved outputs; stages `mt1`–`mt4`, `mf1`–`mf5` (§9.8) | paper |

### 1.4 Tests and tools

| File | Checks |
|---|---|
| `tests/test_a3_analysis.py` | `nb_ci`, `tau_rule`, tercile bins and merge, `row_spearman`, `pool`, M1 reduces to the reference |
| `tests/test_a4_shapley.py` | exact Shapley formula on synthetic games |
| `tests/test_clip.py` | predictions clipped to the training-fold range (`TargetTransform`) |
| `tests/test_conformal.py` | coverage of split, CV+, normalised CV+, CQR; Mondrian; back-transform; merge rule; AUSE |
| `tests/test_elements.py` | Cu-and-Zn-only fit equals the six-element fit; joblib round trip |
| `tests/test_epo.py` | EPO removes a planted direction; copies never cross folds; k = 0 reproduces the winner |
| `tests/test_km.py`, `tests/test_simulate.py` | Kubelka–Munk and MARMIT limiting cases |
| `tests/test_pca_determinism.py` | the two PRISMA PCAs give identical components on repeated fits |
| `tests/test_proxies.py`, `tests/test_site_shift.py` | proxies; weighted CV+ |
| `tests/test_scan_equivalence.py` | fast Mamba scan vs reference loop (Linux + CUDA only) |
| `tests/test_a5.py` **(new)** | SWIR-1 set = the 32 bands of A4 group "SWIR-1"; F1 has 148 PRISMA bands; F2 has 3 + 17 components; option guards; a B model pickled before v0.9 still reproduces its stored predictions (≤ 1e-9 mg/kg); `nb_stats` equals `analysis_v08_a3.nb_ci`, Holm on known values; the A5 code reproduces B's A3.0 (f) fold nMSE and the lobboot table (docstring, 1-17; tests at 56-170) |
| `tests/test_a6.py` **(new)** | `s2_within_plot` on synthetic cubes (one pixel, several, no masked pixel, guards); the cache against the raw files for all 368 one-pixel plots plus 200 random others; design width B + 36 / + 13 with the new columns last; with the columns removed the design equals B's; pre-v0.9 pickle; A6.2 rule logic on constructed differences; B's A3.0 (f) reproduced (docstring, 1-20; tests at 44-179) |
| `tests/test_a7.py` **(new, 19 Nov)** | A7a with zero copies equals the reference (`test_a7a_reduces (57-66)`); A7b with s_wet = 0 equals the reference, s_wet of no copy = 0, ddof 0 (`test_a7b_reduces (69-82)`); the held-out soil never enters W_s, and NaN or 1e6 in its copies changes nothing (`test_heldout_excluded (85-116)`); P2 copy code reproduces the saved `lob_units` to ≤ 1e-12 and the MARMIT draws of seed 150000 (`test_p2_lobell (119-143)`). Synthetic data except the last test, which loads one saved model. Passed 4/4 (run `20261118_114942_v10_a7_unit_test`, 22 s; log: "all 4 tests passed"; verified, files) |
| `tools/make_synthetic.py` | fake data in the HYPERVIEW2 layout for smoke tests |

### 1.5 Top-level `scripts/` and other files

| File | Purpose | Status |
|---|---|---|
| `run_hv2bench.py` | wraps one hv2bench script in a logged run folder | core |
| `runlog.py` | the `Run` logger class (folder, config, env, log, status, `RUNS.md` line) | core |
| `download_hyperview2.py`, `download_ossl.py`, `download_ds801.py`, `download_lobell.py`, `download_s2_srf.py` | resumable, verified downloads | core (data provenance) |
| `audit_hyperview2.py`, `audit_extra_checks.py`, `zn_cu_prisma_analysis.py`, `ossl_inventory.py` | dataset audits (October) | phase; `audit_extra_checks.py` is the source of the 0.05 low-signal rule |
| `build_phase0_report.py`, `build_phase0_report_v2.py` | earlier Phase-0 reports | legacy (superseded by `build_phase0_final.py`) |
| `build_phase0_final.py`, `phase0_final_config.json` | final Phase-0 tables and figures; the only config file in the repository | phase 0 |
| `subset_analysis.py`, `check_clip_noop.py`, `check_v03_untuned_equivalence.py` | Phase-0 side checks | phase 0 |
| `lit_search.py`, `verify_refs.py`, `web_check.py` | literature search, DOI check, page fetch | support |
| `v04_orchestrate.ps1`, `v05_site_shift.ps1`, `v05_bottleneck.sh`, `v05_robustness.sh`, `v052_check.sh`, `v053_check.sh`, `v06_prep.sh`, `v06_inventory.sh`, `v06_a2.sh`, `v07_check.sh`, `a3_prep.sh` | launchers of earlier phases | phase |
| `v08_a3.sh`, `v08_a3_analysis.sh`, `v08_a3b.sh`, `v08_a37.sh`, `v08_a4.sh`, `v08_a36.sh`, `v08_dev6.sh`, `posthoc_friedman.sh` | launchers of the A3, A4 and post-hoc stages | core |
| `v09_a5.sh` **(new)** | A5 launcher: `unit`, `test`, `smoke`, `fit` (4 claiming workers, 20 s apart), `analysis` | core (A5) |
| `v09_a6.sh` **(new)** | A6 launcher: `prep`, `unit`, `test`, `smoke`, `fit`, `analysis` | core (A6) |
| `v09_diag_multielement.sh` **(new)** | diagnostic launcher: `smoke`, `run` | diagnostic |
| A7 runs (no launcher) | every A7 run was started directly through `scripts/run_hv2bench.py`; the exact command is in each run's `config.json` (§11) | – |
| `v11_paper.sh` **(new, 19 Nov)** | paper launcher: one logged run per stage `mt1`–`mt4`, `mf1`–`mf5`, or `all` (§9.8) | paper |
| `backup_outputs.py` **(new, 19 Nov)** | resumable copy of `results/`, `runs/` and `PREREGISTRATION.md` with a SHA-256 manifest; models optional and copied last; never overwrites a file it did not list; optional read-back check (docstring 1-15; `main (50-115)`; commit e8cdf45) (§15.2) | support |
| `docs/paper/methods.tex`, `spaces_table.tex`, `refs_todo.md` **(new)** | draft Methods section and spaces table written from this report at commit 5ff9c24 (header comments, lines 1-2 of each `.tex`); citation keys with VERIFY marks. They predate A5, A6 and A7 (D19) | paper draft |
| `wsl_setup.sh`, `wsl_run.sh` | Linux (WSL2) environment for the fast Mamba scan only | phase 0 |
| `starter_pack.py` (root) | the organisers' starter notebook; byte-identical to `data/HYPERVIEW2/starter_pack.py` (verified, files: `cmp`), which `check_s2_mask_zeros.py` cites for the mask convention (docstring, 4) | legacy (not imported by any hv2bench file) |
| `requirements.txt`, `requirements-wsl.txt` | pinned package lists | core |

### 1.6 Where things live (new, 19 Nov)

Outputs of record, pinned to the folder each result was read from (all git-ignored except `runs/RUNS.md`).

| What | Location |
|---|---|
| Run records (one folder per run) and index | `runs/<timestamp>_<name>/`; `runs/RUNS.md` |
| Phase-0 benchmark | `runs/20261031_150634_phase0_final/` |
| v0.4.1-winner intervals; v0.5–v0.7 outputs | `results/v0.4/`, `results/v0.5/` … `results/v0.7/` |
| A2 runs | `results/v0.6/a2/analysis/20261110_232124/` |
| B's units, fitted models, calibration copies, Lobell units | `results/v0.8/a3/{units, models, calib_units, lob_units}/` |
| A3 analyses; A4 | `results/v0.8/a3/analysis/<stage>/<timestamp>/`; `results/v0.8/a4/analysis/shapley/20261113_115607/` |
| A5, A6, multi-element diagnostic | `results/v0.9/a5/`, `results/v0.9/a6/`, `results/v0.9/diag_multielement/20261114_152615/` |
| **A7 pre-step** (P0 checks 75 `.json`, P1 75 `.npz`, P2 75 `.npz`; 99 KB, 19 MB, 516 MB by `du`) | `results/v0.10/a7/{p0_checks, lob_cal_units, test_copy_units}/`; pre-step config `results/v0.10/a7/meta_prestep_20261118_115605.json` |
| **A7 analysis, permuted-label check, report** | `results/v0.10/a7/analysis/rule/20261119_103025/`; `…/analysis/smoke/20261119_091721/`; `…/analysis/report/20261119_103419/`, `…/analysis/report_smoke/20261119_103416/` |
| A7 pre-step smoke (one unit, 50 test plots) | `results/v0.10/a7_smoke/` |
| **Paper tables and figures** | `results/v0.11/paper/<stage>/<timestamp>/` (current folders in §9.8) |
| Backups | `C:\Backup_hv2bench\` (second disk), `D:\Backup_Path\hv2bench_20261118\` (same disk) (§15.2) |

Sizes and file counts verified with `du -sh` and `ls` (verified, files). HANDOFF §7 holds the same list in working
form.

---

## 2. Data

### 2.1 HYPERVIEW2 files and loading

**What it does and why.** Each plot comes as small image cubes (bands × rows × columns), one per sensor, with a
mask that says which pixels are not bare soil. The loader turns each cube into one spectrum per plot, in two
versions, and stores them in a cache file so the cubes are read only once.

**How it works.**

| Step | Input → output | Where |
|---|---|---|
| Find files | `data/HYPERVIEW2/<split>/<folder>/*.npz`, file name = `sample_index`; indices must be 0…N−1 | `data.py:_load_sensor (44-54)` |
| Read one cube | keys `data` and `mask`; `data` × scale; a 2-D mask is broadcast to all bands | `data.py:_plot_features (28-33)` |
| Soil pixels | `soil = ~mask`, so **`mask == True` means not soil** | `data.py:_plot_features (34)`; module docstring (1-4) |
| Patch mean | mean over **all** pixels, per band | `data.py:_plot_features (36)` |
| Soil-pixel ("masked") mean | mean over soil pixels, per band; if a band has no soil pixel, the patch mean is used for that band | `data.py:_plot_features (37-40)` |
| Soil-pixel count | number of pixel positions that are soil in at least one band | `data.py:_plot_features (35)` |
| Labels | `train_gt.csv`, sorted by `sample_index`, columns matched **by name** to `TARGETS` | `data.py:load_bundle (126-130)` |
| Cache | `<cache_dir>/<split>_features.npz` with `masked_<s>`, `patch_<s>`, `nsoil_<s>`; a sensor already in the cache is not re-read | `data.py:load_bundle (106-117)` |

| Sensor key | Folder | Bands | Scale | Wavelengths (verified, data) |
|---|---|---|---|---|
| `prisma` | `hsi_satellite` | 230 | 1.0 | 402.4–2490.0 nm |
| `s2` | `msi_satellite` | 12 | 1.0 | 443, 490, 560, 665, 705, 740, 783, 842, 865, 945, 1610, 2190 nm |
| `air` (HySpex) | `hsi_airborne` | 430 | 1/10000 (stored as integer reflectance × 10⁴) | not used by model B; training split only |

Source: `data.py:SENSORS (16-20)`, `data.py:load_bundle (104-105)`. Units: reflectance, a fraction between 0
and 1 (values can be slightly negative or zero in bad bands; see below).

**Exact details.**

- The cache used by every run is `data/features/hv2bench/train_features.npz` (launchers pass
  `--cache-dir data/features/hv2bench`).
- Counts (verified, data): 1,876 training plots. PRISMA soil pixels per plot: 0 in 578 plots ("V0"), 1 in 1,283
  ("V1"), 2 in 15 ("V2"); `data.py:Bundle.visibility (83-86)`.
- The test split (1,888 plots, no public labels) is from the docs and was not loaded for this report.

### 2.2 Patch mean vs soil-pixel mean: who uses which

| Model | PRISMA input | S2 input | Where |
|---|---|---|---|
| Winner, in-fold winner, model B and everything built on them | **patch mean** (mask ignored) | **soil-pixel mean** | `models_classical.py:HypeSpectral._raw (215-216)` |
| Generic models (ridge, ExtraTrees, deep…) | soil-pixel mean by default; patch mean if `prisma_policy="patch"` | soil-pixel mean | `data.py:Bundle.spectrum (78-81)`, `features.py:sensor_block (16-22)` |

The winner's choice follows the original competition code, which ignores the PRISMA mask
(`models_classical.py:HypeSpectral` docstring, 204-208). A PRISMA plot has at most 2 soil pixels, so the
soil-pixel mean is often a single pixel or falls back to the patch mean.

**The S2 patch mean is read by no model** (verified, code). Because every masked S2 pixel is stored as 0 (§2.7),
the S2 patch mean equals the soil-pixel mean times the soil-pixel fraction. `HypeSpectral._raw (215-216)` reads
`masked["s2"]`, `Bundle.spectrum (78-81)` returns the soil-pixel mean for S2, and a search of `hv2bench/` finds
`patch` for S2 only where bundles are copied or built (`data.py (93, 120)`, `analysis_v08_a3b.py:lab_bundle (337)`).

### 2.3 The two S2 groups ("full-mask" and "one-pixel")

**What it is and why it matters.** For 374 plots the Sentinel-2 mask leaves almost no soil pixel. Their S2
spectrum is the value of one or two pixels, not an average over a field. These plots behave like a separate
population, so intervals are calibrated separately for them (§6.3) and most tables are split by this group.

**Exact rule.** `one-pixel = (number of S2 soil pixels ≤ 2)`; `data.py:Bundle.s2_single_pixel (88-89)`.

| S2 soil pixels | Plots (verified, data) | Group |
|---|---|---|
| 1 | 368 | one-pixel (`s2_1px`) |
| 2 | 6 | one-pixel (`s2_1px`) |
| 11–18 | 1,502 | full-mask (`s2_full`) |

So the "one-pixel" group contains 6 plots with two soil pixels (see D2 in §13.2).

### 2.4 Duplicate labels and duplicate spectra

Plots with the same six label values (rounded to 6 decimals), or the same PRISMA patch-mean spectrum (rounded
to 7 decimals), are joined into one **group** by a union–find pass. A group is never split between training and
test. `cv.py:make_groups (37-44)`, `cv.py:_union_identical (27-34)`.

Verified (data): 1,788 groups = 1,700 single plots + 88 pairs. No plot is removed and no label is averaged.

### 2.5 Band lists (why model B has 180 PRISMA bands)

All band numbers are 0-based positions in the 230-band PRISMA list.

| List | Bands | Count | Defined at | Meaning |
|---|---|---|---|---|
| `PRISMA_DROP_WINNER` | 97–114, 144–169 (1328–1512 nm, 1813–2036 nm) | 44 | `data.py (25)` | water-vapour windows removed by the original winner |
| `PRISMA_DROP_AUDIT` | 99–107, 142–158, 226–229 | 30 | `data.py (23)` | bands whose median reflectance is below 0.05 ("low signal") |
| `ZERO_BANDS` | 100–103, 149–156, 227–229 | 15 | `epo.py (39)` | bands with an exact zero in some pixel; all inside the audit list (verified, data) |
| Domain band | 191 (2214.3 nm) | 1 | `models_classical.py:HS_DOMAIN_BAND (280)` | always offered as a raw band |

Model B removes the union of the first two lists from the Cu and Zn input: 44 + 6 new bands (142, 143,
226–229) = 50 removed, **180 kept**. `models_classical.py:HypeSpectralInFold.fit_transformers (385-389)`;
the count is asserted in `analysis_v08_a3b.py:b_input_bands (350-355)` (verified, data: 180).

**The quality rule behind the audit list.** A band is *flagged* if the median, over all 1,876 training plots,
of the plot's patch-mean reflectance is below 0.05. A flagged band is removed, except band 1 (411 nm), which
the October audit kept. `prep_a3.py:check_bandrule (225-311)`, constants `LOW_SIGNAL = 0.05` and
`AUDIT_KEPT = (1,)` at lines 207-208.

Two points a reader should know:

- The rule is computed **once on all plots** (inputs only, no label). It is a fixed list, not a per-fold choice.
- The rule script only *checks* that its result equals `PRISMA_DROP_AUDIT`
  (`checks["removed_equals_audit_list"]`, line 283). Model B reads the hard-coded list in `data.py`, not the
  output of the rule script.

### 2.6 External data and where each is read

| Data | Location (git-ignored) | Read by | Used for |
|---|---|---|---|
| Lobell & Asner (2002) laboratory spectra: 4 soils, 41 spectra, 350–2490 nm in 1-nm steps, moisture in vol% (`SMCv`, volumetric; the workbook ReadMe labels it "gravimetric" by mistake, §2.9) | `data/Lobell_2002/raw/Lobell_2002.csv` + `spectra/*` | `analysis_v08_a3b.py:lob_data (248-265)`; the SHA-256 of the index file is checked against a constant (`LOB_SHA`, line 95) | A3.5 fit error, index check V3, transfer factors |
| Sentinel-2 spectral response functions (ESA, v4.0, one `.xlsx`) | `data/Sentinel2_SRF/raw/` | `analysis_v08_a3b.py:s2_response (268-279)`; SHA-256 checked (`SRF_SHA`, line 97); sheets `Spectral Responses (S2A)` and `(S2B)`; 12 bands, B10 left out (`S2_COLS`, line 98) | bringing laboratory spectra and transfer factors to the S2 bands |
| Water optical constants (refractive index and absorption) | `data/literature/water_optics/` (`segelstein81_index.txt`, `buiteveld94.txt`, `kou93b.txt`, `wieliczka89.txt`) | `simulate.py:water_tables (51-63)`; folder fixed by `WATER_DIR` (line 29) | MARMIT and Kubelka–Munk |
| MARMIT repository | `data/literature/marmit_repo/` | no code reads it; `simulate.marmit` is written from the thesis equations (docstring, `simulate.py (1-16)`) | reference only |
| LUCAS heavy metals | `data/LUCAS/HeavyMetals (1).xlsx` | `a36_join.py:read_tables`, `stage_hash`, `stage_inventory`, `stage_join` | A3.6 join check only; no model |
| OSSL v1.2 | `data/OSSL/raw/` | `ossl.py:load_ccby`; `a36_join.py:ossl_lucas` | A1 proxy validation; the LUCAS join |
| USGS splib07, USGS DS 801 | `data/USGS_splib07/`, `data/USGS_DS801/` | `usgs.py`; `inventory_v06.py` | A1 cover mixing; inventory only |

### 2.7 Masked pixels in the raw cubes: S2 stores them as 0, PRISMA does not (new)

**What was found.** In the Sentinel-2 cubes every pixel the mask marks as "not soil" holds exactly 0 in all 12
bands. PRISMA keeps real reflectance under its mask. Soil pixels are never all zero. So for S2 the files carry no
information about the non-soil part of a plot.

| Count (training split, 1,876 plots) | S2 | PRISMA |
|---|---|---|
| masked pixels (`mask == True`) exactly 0 in all bands | **29,096 / 29,096** | 0 / 6,397 |
| plots in which every masked pixel is 0 | 1,876 / 1,876 | 0 / 1,862 |
| soil pixels (`mask == False`) exactly 0 in all bands | 0 / 23,242 | 0 / 1,313 |
| plots with no / one soil pixel | 0 / 368 | 578 / 1,283 |
| plots whose mask differs between bands | 0 | 0 |

Source (verified, files): `runs/20261117_094825_a6_s2_mask_zero_check/results/table.md`, produced by
`hv2bench/scripts/check_s2_mask_zeros.py:scan (22-47)` (counts per file; raw values, no scaling, inputs only) and
`main (60-112)`; code commit 449b5ba; run time 1.5 s. The test split shows the same for S2: all 1,888 plots have
only zeros under the mask (A6 prep check, `runs/20261116_170611_v09_a6_prep/results/table.md`, row
`plots_with_all_masked_pixels_exactly_zero`; computed by `data.py:extract_s2_within (193-194)`). The A6 prep run of
16 Nov had already recorded the training-split fact before the A6 fits (from the docs: RUNS.md row of
`20261116_170611_v09_a6_prep`; "A6 outcome", point 1).

**How the code reads the mask** (verified, code). `True` = not soil in every reader: `data.py:_plot_features (34)`
(`soil = ~mask`), `data.py:s2_within_plot (155)`, `check_s2_mask_zeros.py:scan (32-33)`. The zeros are in the files,
not produced by the code.

**What it changes.**

| Quantity | Effect |
|---|---|
| Model B and every earlier result | none: B reads the PRISMA patch mean (real values under the mask) and the S2 soil-pixel mean (§2.2) |
| S2 patch mean | = soil-pixel mean × soil-pixel fraction; read by no model (§2.2) |
| A6 candidate G2 | its 12 "non-soil mean" columns are 0 for every plot; G2 reduced to B + soil-pixel fraction (§9.6) |

### 2.8 A6 feature cache (new)

| Item | Detail | Where (verified, code) |
|---|---|---|
| Files | `data/features/hv2bench/train_s2_within.npz`, `test_s2_within.npz` (git-ignored) | `data.py:S2_WITHIN_FILE (137)` |
| Keys | `g1` (N × 36), `g2` (N × 13), `n_soil`, `n_nonsoil`, `soil_mean` (N × 12), `nonsoil_all_zero`, `g1_names`, `g2_names`, `signature`, `version`, `git_hash` | `extract_s2_within (179-195)`; `prep_a6.py:main (68-70)` |
| Column definitions | G1: per band SD (ddof 0), 25th and 75th percentile (numpy linear) of the soil pixels, order SD b01–b12, P25, P75; one soil pixel → SD 0 and both percentiles = the pixel value. G2: per band mean of the masked pixels (B's soil mean if none), then soil pixels / all pixels | `s2_within_plot (140-169)`, `s2_within_names (172-176)` |
| Signature | SHA-256 of `g1` and `g2` as float64 bytes; stored in every A6 unit and compared by the analysis, which stops on a mismatch | `prep_a6.py:signature (42-46)`; `run_v09_a6.py:run_unit (100)`; `analysis_v09_a6.py:load_full (87-88)` |
| Never overwritten | an existing file is reused, not rebuilt | `prep_a6.py:main (62-66)` |
| Checks | the recomputed soil mean must equal B's cached S2 soil-pixel mean to 1e-12, else stop; NaN / inf counts; one-pixel rules | `prep_a6.py:main (79-96)` |
| Read by | `load_s2_within (198-206)`, attached to the bundle as `b.meta["s2_within"]` | `run_v09_a6.py:attach (86-88)` |
| Test split | extracted for the checks only; no A6 analysis reads it | `prep_a6.py` docstring (12-13) |

Recorded values (verified, files: `runs/20261116_170611_v09_a6_prep/results/table.md`): train 1,876 plots,
signature `4d6381af…77dcb`, 0 plots without a masked pixel (the G2 fallback is never used), 368 one-pixel and 6
two-pixel plots, NaN 0, inf 0, soil mean vs B's cache 0.0, G2 non-soil mean max |value| 0.0. The train file was
written by the first, failed run `20261116_170600_v09_a6_prep` (it stopped in the report step, after the write)
and reused unchanged by the rerun (status "existing file reused"; from the docs: RUNS.md marks the first run
superseded).

### 2.9 Lobell & Asner (2002): moisture unit and soil identities (new, 19 Nov)

**Unit: `SMCv` is volumetric (resolved 19 Nov 2026).** Every "vol%" label in the code, the tables and the
pre-registration is right.

| Evidence | Detail | Label |
|---|---|---|
| The ReadMe labels are swapped | `data/Lobell_2002/raw/Lobell_2002.xlsx`, sheet `ReadMe`: row 13 "SMCv — gravimetric soil moisture content", row 14 "SMCg — volumetric soil moisture content" | verified (data) |
| The ReadMe's own definition says volumetric | same sheet, row 32: `SMCv=100*((m_w-m_d)/rho_w)/(m_d/rho_b)` and `SMCg=SMCv*rho_w/rho_b`. (m_w − m_d)/ρ_w is a volume of water and m_d/ρ_b the bulk volume of the dry soil, so SMCv is a volume ratio; SMCg is then mass of water per mass of dry soil | verified (data) |
| The numbers follow the definition | SMCg = SMCv × `Density_of_water` / `Density` holds on all 41 rows of `data/Lobell_2002/raw/Lobell_2002.csv` (the `Database` sheet), largest difference 0.05 (SMCg is stored with one decimal). Example: soil 3, SMCv 70, density 0.64 → SMCg 109.4 (CSV row 22) | verified (data): read-only load for this report |
| The code reads SMCv and checks the relation | reading stated in the docstring `analysis_v08_a3b.py (34)` ("SMCv = SMCg x Density is checked"); computed in `stage_lobfit (402)` as `max abs(SMCg × Density − SMCv)` and printed in the lobfit table (`512`); SMC = `SMCv` in `lob_data (263)` | verified (code) |
| Record | PREREGISTRATION "Units resolved (note added 2026-11-19)", lines 2399-2403, commit 7e8df98. It cites `analysis_v08_a3b.py:34`, the docstring line; the calculation is at `:402`. It closes the open point of the "Clarification to the A7 outcome" (9bfd2b0, lines 2396-2398), which had asked for a check against Lobell & Asner (2002, doi:10.2136/sssaj2002.7220) before the paper states the unit. The resolution rests on the workbook, not on the paper | verified (files) |

**The four soils** (verified, data: `Lobell_2002.csv`; rows counted with the header as row 1). Level names
`s<ID>v<vol%>` use the file's `ID` column (`analysis_v08_a3b.py:lob_data (263)`, `lob_setup (327)`).

| Soil (level prefix) | Name (USDA order) | Origin (file text) | Spectra | SMCv range (vol%) | Bulk density (g/cm³) | CSV rows |
|---|---|---|---|---|---|---|
| 1 (`s1`) | Argic Aridisol | Chihuahuan desert (New Mexico) | 10 | 0–32 | 1.54 | 2–11 |
| 2 (`s2`) | Xeric Andisol | coniferous forest in Central Oregon | 10 | 0–58 | 1.12 | 12–21 |
| 3 (`s3`) | Ustic Mollisol | North Texas Savanna | 14 | 0–70 | 0.64 | 22–35 |
| 4 (`s4`) | Aridic Entisol | North Texas Savanna | 7 | 0–44 | 1.35 | 36–42 |

All four soils reach the four transfer levels 5, 9, 16 and 23 vol% (none skipped; verified, files:
`runs/20261118_095030_a7_feasibility_check/results/check.json`, `levels_skipped` empty for each soil). Soil 3 has the
widest moisture range and the lowest bulk density; it is the worst held-out fold in 7 of the 8 ruled A7 cells (§9.7).

---

## 3. Cross-validation

**What it does and why.** The model is trained on four fifths of the plots and tested on the remaining fifth,
five times, so every plot is tested once. This is repeated three times with different splits. Plots that look
like duplicates always stay together, so the test never contains a copy of a training plot.

**How it works.**

1. Build the groups (§2.4): 1,788 groups.
2. For repeat r = 0, 1, 2: create a random generator with seed `0 + 1000·r`.
3. Shuffle the groups, sort them largest first (stable), and give each group to the fold that currently holds
   the fewest plots (ties broken by a tiny random number).
4. Result: an array of shape (3, 1876) with a fold number 0–4 per plot and repeat.

`cv.py:repeated_folds (61-68)`, `cv.py:_balanced_assign (47-58)`. Every runner calls
`repeated_folds(groups, 5, 3, 0)` (e.g. `run_v08_a3.py:main (280-281)`, `analysis_v08_a3.py:setup (175-176)`).
Fold sizes are 375 or 376 plots (verified, data).

**Exact details: seeds in use.**

| What | Seed | Where |
|---|---|---|
| Outer folds | `0 + 1000·r` | `cv.py:repeated_folds (65)` |
| Inner CV+ folds (5 per outer fold) | `10000 + 100·r + f` | `run_conformal.py:unit_indices (104)` |
| Split-conformal holdout (v0.4 only) | `20000 + 100·r + f` | `run_conformal.py:unit_indices (101)` |
| Wet copies for training-time augmentation | `60000 + 100·r + f` | `run_v08_a3.py:make_model (109)` |
| Wet copies for the A3.3 calibration set | `90000 + 100·r + f` | `analysis_v08_a3.py:cal_copies (607-610)` |
| A3.7 zone permutations | `110000 + 100·r + f` | `analysis_v08_a37.py (98)` |
| Plot bootstrap (lobboot) | `130000` | `analysis_v08_a3b.py:BOOT_SEED (1250)` |
| Label permutation for `--smoke` checks | `12345` | `analysis_v08_a3.py:setup (179)` |
| All ExtraTrees inside the winner | `random_state = 1`, fixed | `models_classical.py (248, 254, 442, 448, 454, 457)` |
| **(new)** A5 inner CV+ folds of F1 and F2 | `10000 + 100·r + f` (B's scheme, reused) | `run_v09_a5.py:run_unit (111)` → `run_conformal.unit_indices` |
| **(new)** A5 and A6 permuted-label fits and analyses | `12345` | `run_v09_a5.py:PERM_SEED (73)`, `main (252)`; `run_v09_a6.py:PERM_SEED (63)`, `main (230)`; analyses through `analysis_v08_a3.setup` |
| **(new)** A5.4 plot bootstrap | `130000`, 2,000 resamples, same draw order as A3 lobboot | `analysis_v09_a5.py:boot_draws (323-331)` (`Q.BOOT_SEED`, `Q.BOOT_N`) |
| **(new)** Multi-element diagnostic, oracle ExtraTrees | `random_state = 1`, 500 trees | `diag_multielement.py:N_TREES, SEED (74)`, `main (158)` |
| **(new)** Multi-element diagnostic, `--smoke` | rows `12345`; Cu and Zn columns against the other four `12346` | `diag_multielement.py:main (115-119)` |
| **(new)** Synthetic data in the A5 / A6 unit tests | `default_rng(3)`; `default_rng(0)`, `(1)`, `rule_case(seed=0)` | `test_a5.py (129)`; `test_a6.py (45, 77, 135-137)` |
| **(new, 19 Nov)** A7 calibration-side MARMIT copies | none new: the saved A3.3 copies (`90000 + 100·r + f`) are reused | `analysis_v10_a7.py:fold_data (168, 182-185)` re-draws them with `analysis_v08_a3.cal_copies` only to check that the saved L values match |
| **(new, 19 Nov)** A7 P2: MARMIT copies of the outer test plots | `150000 + 100·r + f`; 3 copies, copy-major; the same 3 draws for all 21 inputs of a plot | `run_v10_a7.py:TEST_SEED (55)`, `test_draws (91-98)` |
| **(new, 19 Nov)** A7 plot bootstrap | `130000`, 2,000 resamples, percentiles 1.25 / 98.75; one draw matrix per S2 group, shared by every cell | `analysis_v10_a7.py (69)`, `summarise (269-270)` |
| **(new, 19 Nov)** A7 permuted-label check | `12345` (as A3) | `analysis_v10_a7.py:setup (154-155)` |

The A5 and A6 candidates add no new random step to the model: every ExtraTrees inside `HypeSpectralInFold` keeps
`random_state = 1`, and the two block PCAs of F2 use the exact solver (`fit_transformers (401-402)`).

**What is fitted inside each training fold only** (model B; `models_classical.py:HypeSpectralInFold.fit_infold
(426-461)` and `fit_transformers (379-403)`):

| Fitted in the training fold | Fixed for the whole project (not fitted per fold) |
|---|---|
| S2 standardiser and S2 PCA | the two band lists and the domain band 191 (§2.5) |
| both PRISMA PCAs | the grids for k and for the tree settings (§4.3) |
| the raw-band picks (correlation with the label) | the number of trees and all seeds |
| the RFE ranking and the number of features k | the moisture levels m1–m7 and k1–k4 (§7) |
| the tree hyperparameters (grid search) | the index bands and the orientation sign o (§8) |
| the final ExtraTrees | |
| the conformal calibration residuals, β, the Mondrian groups, the tercile edges, γ and τ (§6) | |

Inside the fit, three **inner** folds are made from the training fold's groups with scikit-learn's `GroupKFold`
(no randomness): `models_classical.py:fit_infold (428)`. They are used to choose k and the tree settings.

Two guarantees are checked by assertion at analysis time: the five inner calibration folds together equal the
outer training fold, and the test rows equal the outer test fold
(`analysis_v08_a3.py:coverage_frames (367-368)`, `run_conformal.py:fold_intervals (180)`).

**Things that use all 1,876 plots at once** (inputs only, never labels): the band-quality rule (§2.5), the
Kubelka–Munk level matching (§7.2) and the orientation sign o of each moisture index (§8). They are listed in
§13.3 (S9) as a point to state, not as leakage of labels.

The baseline for nMSE (§5) is the mean label of the **training** fold: `Y[tr].mean(0)`
(`analysis_v08_a3.py:stage_tables (228)`, `run_conformal.py:fold_intervals (187)`).

---

## 4. Model B, step by step

**What it does and why.** For each element (Cu, Zn) the model turns the two plot spectra into about 40 numbers,
drops the least useful ones, and feeds the rest to a forest of 5,000 randomised trees. The average of the trees
is the prediction in mg/kg. Everything is chosen on the training fold so the test fold stays unseen.

Constructor of B: `HypeSpectralInFold(drop_bands=PRISMA_DROP_AUDIT, n_estimators=5000, rfe_trees=1000,
n_jobs=6, elements=("Cu","Zn"))`; `run_v08_a3.py:make_model (107-111)`.

```mermaid
flowchart TD
  P[PRISMA patch mean<br/>n x 230, reflectance] --> K[keep 180 bands]
  K --> PC[PCA, 20 components<br/>centred, not scaled, exact solver]
  S[S2 soil-pixel mean<br/>n x 12] --> SS[StandardScaler] --> SC[PCA, 12 components]
  P --> PK[pick 7 bands by correlation with y<br/>at least 6 band positions apart<br/>plus band 191]
  PC --> X[design matrix<br/>20 + 12 + up to 8 = up to 40 columns]
  SC --> X
  PK --> X
  X --> R[RFE with ExtraTrees 1000 trees<br/>full ranking of the columns]
  R --> KK[choose k in 24, 28, 32, 36<br/>inner grouped 3-fold CV, 300 trees]
  KK --> G[grid search of tree settings<br/>27 combinations, 500 trees]
  G --> F[final ExtraTrees, 5000 trees<br/>target y in mg/kg]
  F --> O[prediction in mg/kg<br/>per-tree SD of log prediction]
```

### 4.1 Steps

| # | Step | Input → output | Space | Where |
|---|---|---|---|---|
| 1 | Inputs | PRISMA patch mean (n × 230), S2 soil-pixel mean (n × 12) | reflectance | `HypeSpectral._raw (215-216)` |
| 2 | Band mask | `keep` = 230 bands minus audit list minus winner list → 180 | – | `fit_transformers (385-389)` |
| 3 | PRISMA PCA | 180 bands → 20 components. `PCA(n_components=20, svd_solver="full")`. scikit-learn's PCA subtracts the mean of each band (centred); there is no scaling step | reflectance | `fit_transformers (393)` |
| 4 | S2 PCA | `StandardScaler` (mean 0, SD 1 per band), then `PCA(n_components=12)` → 12 components. With 12 of 12 components this is a rotation, not a reduction | standardised | `fit_transformers (390-391)` |
| 5 | Raw band picks | absolute Pearson correlation of each of the 180 candidate bands with y; walk down the ranking and keep a band if it is at least 6 positions (in the 230-band numbering) from every band already kept; stop at 7 | y in mg/kg | `pick_bands (285-300)`; called at `fit_infold (435-439)` |
| 6 | Domain band | add band 191 unless already picked → 7 or 8 raw bands | – | `fit_infold (440)` |
| 7 | Design matrix | `[20 PRISMA components, 12 S2 components, raw bands]`; raw bands are taken by their full index from the unfiltered spectrum | mixed | `HypeSpectralInFold.design (413-418)` |
| 8 | RFE ranking | recursive feature elimination: fit ExtraTrees (1,000 trees, `max_features=0.8`), drop the least important column, repeat down to 1; this gives a full ranking | y in mg/kg | `fit_infold (442-443)` |
| 9 | Choose k | for k in (24, 28, 32, 36): take the top-k columns, fit ExtraTrees (300 trees, default settings) on 2 inner folds, score MSE on the third; keep the k with the lowest mean MSE | mg/kg | `fit_infold (444-453)` |
| 10 | Grid search | `GridSearchCV` over 27 settings, ExtraTrees with 500 trees, same 3 inner folds, score = negative MSE | mg/kg | `fit_infold (454-455)` |
| 11 | Final fit | ExtraTrees, 5,000 trees, best settings, on all training rows and the k selected columns | **mg/kg, no log** | `fit_infold (456-458)` |
| 12 | Predict | same transforms on the test rows; mean of the trees | mg/kg | `HypeSpectral.predict_arrays (259-268)` |

The same two PCA blocks serve both elements (they use inputs only). The picks, RFE, k, grid search and trees
are separate per element (`fit_infold (431-434)`), which is why fitting only Cu and Zn gives the same Cu and Zn
predictions as fitting all six (tested in `tests/test_elements.py`).

### 4.2 Target space

The trees are trained on the raw labels in mg/kg (`y = Y[:, TARGETS.index(t)]`, `fit_infold (434)`; no
transform anywhere in the class). The logarithm appears only later, when intervals are built: the mg/kg
prediction is logged, and each tree's prediction is logged before the spread is computed
(`conformal.py:base_outputs (231, 237-238)`). See §6 and §12.

`TargetTransform` (log, z-score, clipping to the training range; `models_classical.py (31-55)`) belongs to the
generic `SkModel` only. Model B does not use it and does not clip.

### 4.3 Every hyperparameter of B

| Setting | Value | Where |
|---|---|---|
| PRISMA input bands (Cu, Zn) | 180 | §2.5 |
| PRISMA PCA components / solver | 20 / `"full"` (exact, deterministic) | `fit_transformers (393)` |
| S2 scaler | `StandardScaler()` defaults | `fit_transformers (390)` |
| S2 PCA components / solver | `min(12, n_bands)` = 12 / default `"auto"` | `fit_transformers (391)` |
| Raw band picks | 7, `min_gap = 6`, by absolute Pearson r | `fit_infold (439)`, `__init__ (339)` |
| Domain band | 191 | `HS_DOMAIN_BAND (280)` |
| RFE estimator | ExtraTrees, 1,000 trees, `max_features=0.8`, `random_state=1`, step 1, down to 1 feature | `fit_infold (442-443)`; `rfe_trees` default 1000 |
| k grid | (24, 28, 32, 36) | `HS_K_GRID (281)` |
| k-selection trees | 300, default ExtraTrees settings, `random_state=1` | `fit_infold (448)`; `k_trees=300` |
| Inner folds | 3, `GroupKFold` | `fit_infold (428)`; `inner_folds=3` |
| Grid | `max_depth` ∈ {None, 25, 30}; `min_samples_leaf` ∈ {1, 2, 4}; `max_features` ∈ {0.6, 0.75, None} | `HS_GRID (282)` |
| Grid-search trees | 500, `bootstrap=False`, `random_state=1` | `fit_infold (454)`; `grid_trees=500` |
| Final trees | 5,000, `bootstrap=False`, `min_samples_split=2`, `ccp_alpha=0.0`, `random_state=1` | `fit_infold (456-457)` |
| Elements fitted | Cu, Zn (others return NaN) | `run_v08_a3.py:main (260, 265)`; `predict_arrays (261-262)` |
| Parallelism | `n_jobs=6`, joblib backend `threading` | `run_v08_a3.py:main (256-257)`, launcher `scripts/v08_a3.sh` |

What each fit stores: the picked bands, k, the MSE for each k and the chosen tree settings, in `self.info`
(`fit_infold (459-460)`), written into the unit file as JSON (`run_v08_a3.py:run_unit (136)`).

### 4.4 How B differs from the original winner and from `hypespectral_infold`

| Item | Original winner (`HypeSpectral`) | In-fold winner (`HypeSpectralInFold`, defaults = "v0.4.1 winner") | **Model B** |
|---|---|---|---|
| Class | `models_classical.py (203-274)` | `models_classical.py (303-461)` | same class, `drop_bands=PRISMA_DROP_AUDIT` |
| PRISMA bands for Cu, Zn | 230 − 44 = 186 | 186 | **180** |
| Raw bands | fixed lists from the winner's notebook (`HS_RAW_BANDS`, 168-175) | picked per training fold | picked per training fold, from the 180 |
| Number of features after RFE | fixed per element (`HS_N_SELECT`, 176) | k chosen per fold from the grid | same |
| Tree settings | fixed, as printed in the winner's notebook (`HS_BEST`, 177-184) | grid search per fold | same |
| PRISMA PCA solver | `"full"` since v0.4.1 | `"full"` | `"full"` |
| Elements | six | six | Cu and Zn only |
| Leakage | choices were made on all plots by the winner | none of these choices sees the test fold | none |

For the original winner the choices in `HS_RAW_BANDS`, `HS_N_SELECT` and `HS_BEST` come from the winner's own
notebook, where they were found on all 1,876 plots. `scripts/reproduce_hypespectral.py` reproduces that
protocol on purpose (score 0.3959; from the docs).

Other models that appear next to B in the A3 tables (`run_v08_a3.py:make_model (112-120)`):

| Name | Definition |
|---|---|
| `T_nozero` / "A" | in-fold winner with `drop_bands = ZERO_BANDS` (183 bands) |
| `aug_only` | `HypeSpectralInFoldEPO(use_epo=False, K_aug=3, drop_bands=PRISMA_DROP_AUDIT, filter_all=True)`: B's band set, plus 3 MARMIT wet copies of every training plot added to the training set with the plot's label and group (`epo.py:HypeSpectralInFoldEPO.fit (205-234)`, `_augment (150-156)`) |
| `winner_clr` | `Transformed(HypeSpectralInFold(), "clr")`: centred log-ratio of the spectrum before the winner |
| `winner_sgd1` | `Transformed(HypeSpectralInFold(), "sgd1")`: Savitzky–Golay first derivative before the winner |

### 4.5 The A5 and A6 candidates: what differs from B (new)

**What they are and why.** A5 asked whether B can be made less sensitive to wet soil by changing how it sees the
SWIR-1 region (1273–1808 nm), which A4 found to carry most of the moisture damage. A6 asked whether information
inside the plot that B ignores (spread of the S2 soil pixels; the non-soil pixels) improves accuracy. Each
candidate is B with one change; everything else is B's code with B's settings.

Constructor since v0.9: `HypeSpectralInFold(..., block_bands=(), block_components=None, s2_extra=None,
s2_extra_cols=None)` (`models_classical.py:__init__ (338-362)`; docstring of the class, 317-335).

| Candidate | How it is built (verified, code) | What changes compared with B | Where |
|---|---|---|---|
| **F1 "no SWIR-1"** (A5) | `HypeSpectralInFold(drop_bands = PRISMA_DROP_AUDIT ∪ SWIR-1, elements=("Cu","Zn"))` | the 32 SWIR-1 bands are dropped from both the PRISMA PCA input and the raw-band candidates: **148** bands instead of 180. No new code path: it is B's `drop_bands` option with a longer list | `run_v09_a5.py:make_model (86-87)` |
| **F2 "block PCA"** (A5) | `HypeSpectralInFold(drop_bands = PRISMA_DROP_AUDIT, block_bands = SWIR-1, block_components = (3, 17))` | B's 180 bands; B's single 20-component PCA is replaced by two PCAs fitted in the training fold (exact solver): **3 components** on the 32 SWIR-1 bands and **17** on the other 148; stacked block first, in place of B's 20 PCA columns. Raw-band candidates as in B | `run_v09_a5.py:make_model (90-91)`; `fit_transformers (394-403)`, `_filtered_pca (408-411)`, `design (416)` |
| **G1 "S2 soil-pixel statistics"** (A6) | `HypeSpectralInFold(drop_bands = PRISMA_DROP_AUDIT, s2_extra="G1")` | **36 columns** (per S2 band: SD, P25, P75 of the soil pixels) appended after B's columns `[PRISMA PCA 20, S2 PCA 12, raw bands]`, before RFE; unscaled; not part of the S2 scaler or PCA | `run_v09_a6.py:make_model (68-72)`; `_raw (364-372)`, `_s2_split (374-377)`, `fit_transformers (380)`, `design (414, 418)` |
| **G2 "S2 non-soil context"** (A6) | same with `s2_extra="G2"` | **13 columns**: per S2 band the mean of the masked pixels, and the soil-pixel fraction; same placement as G1. In this dataset the 12 means are 0 for every plot (§2.7) | same |

**The SWIR-1 band set.** It is not typed in: `run_v09_a5.py:swir1_bands (76-81)` takes the PRISMA columns of A4
group "SWIR-1" (`analysis_v08_a4.group_cols`, zones Z5–Z8 on B's 180 bands) and asserts there are 32 of them and
no S2 band. The band numbers and wavelengths are written into each fit's `config_*.json` (`main (258-259)`).

**Guards** (verified, code): block PCA refuses B or Mn among the elements, components without bands, bands
without two component counts ≥ 1 (`__init__ (349-355)`), and block bands outside the filtered input
(`fit_transformers (397-398)`); `s2_extra` must be `None`, `"G1"` or `"G2"`, and `s2_extra_cols` needs `s2_extra`
(357-360); the S2 input must have 12 bands before the extra columns are appended (368-369).

**Points a reader should know.**

- The k grid is not changed: k ∈ (24, 28, 32, 36) (`HS_K_GRID (281)`, used at `fit_infold (445-446)`). With G1 the
  design has up to 76 columns (40 + 36) and with G2 up to 53, but RFE can keep at most 36. This follows
  "everything else identical to B" in A6.1; it limits how many new columns can enter (S13).
- The raw-band picks see PRISMA only (`fit_infold (439)`), so the new A6 columns cannot displace a picked band
  except through RFE.
- Each A6 unit records, per element, the selected design columns, B's design width and how many new columns RFE
  kept (`run_v09_a6.py:run_unit (104-112)`; the width is asserted at 110).

**Model B itself is unchanged** (verified, code). With the defaults (`block_bands=()`, `s2_extra=None`) every new
branch is skipped: `_raw` returns the parent's inputs (366-367), `_s2_split` returns the S2 input unchanged
(375-376), the block step is skipped (394), `_filtered_pca` falls back to `pca_hsi_f.transform(hsi[:, keep])`
(411) and `design` returns B's matrix (418). The only edit on the old path is that the no-drop-bands branch
(381-383; used by the v0.4.1 winner, not by B, which has `drop_bands`) no longer returns early; its return value
was never used (`fit_infold (429)`). Models saved before v0.9 have none of the new attributes; every new branch
reads them with `getattr(..., default)` (366, 375, 394, 409), so old pickles load and predict as before.

Checks of this (verified, files):

| Check | Result | Source |
|---|---|---|
| A5.6: F1 with an **empty** SWIR-1 set vs B's saved r0f0 full unit, 12 conditions + 16 Lobell copies | PASS, 28 conditions, max \|difference\| 3.55e-15 mg/kg; 180 PRISMA bands | `results/v0.9/a5/tests/PASS.json`; `run_v09_a5.py:check (163-208)` |
| A6.4: G1 and G2 with the new columns removed (`s2_extra_cols=()`) vs B's saved r0f0 full unit, as observed | PASS, max \|difference\| 2.66e-15 mg/kg | `results/v0.9/a6/tests/PASS.json`; `run_v09_a6.py:check (139-184)` |
| A B model pickled before v0.9 reproduces its stored predictions with the new code | ≤ 1e-9 mg/kg (test passed; from the docs: RUNS.md unit-test rows) | `tests/test_a5.py:test_old_pickle (115-126)`; `tests/test_a6.py` item 3 |
| B's as-observed fold nMSE recomputed by the A5 and A6 analyses equals the A3.0 (f) table | max \|difference\| 5.6e-17 (from the docs: outcome notes) | `analysis_v09_a5.py:check_b_accuracy (186-194)` |

The fits are not bit-identical to B (differences near 1e-15 mg/kg), but far inside the registered 1e-9 tolerance.

---

## 5. Metrics and statistics

### 5.1 Accuracy metrics

All are computed per element, on one test fold, in **mg/kg**. `metrics.py:element_metrics (9-29)`.

| Name | Plain notation | LaTeX | Meaning |
|---|---|---|---|
| nMSE | mean((ŷ − y)²) / mean((y − ȳ_train)²) | $\frac{\frac1n\sum(\hat y_i-y_i)^2}{\frac1n\sum(y_i-\bar y_{\text{train}})^2}$ | error relative to always predicting the training-fold mean; 1.0 = no skill; lower is better |
| score | mean of nMSE over the six elements | $\frac16\sum_t \text{nMSE}_t$ | the challenge score (not available for B) |
| RMSE | sqrt(mean((ŷ − y)²)) | $\sqrt{\frac1n\sum(\hat y_i-y_i)^2}$ | typical error in mg/kg |
| MAE | mean(abs(ŷ − y)) | $\frac1n\sum\lvert\hat y_i-y_i\rvert$ | mean absolute error |
| R² | 1 − Σ(ŷ − y)² / Σ(y − ȳ_test)² | $1-\frac{\sum(\hat y_i-y_i)^2}{\sum(y_i-\bar y_{\text{test}})^2}$ | share of test-fold variance explained |
| RPIQ | IQR(y) / RMSE | $\text{IQR}(y)/\text{RMSE}$ | spread of the labels relative to the error |

Note on the definition: the denominator of nMSE is the squared error of the **training-fold mean measured on
the test fold**, not the variance of the training labels. The two are close but not equal.

The A3 analyses use a two-line copy of the same formula, `analysis_v08_a3.py:nmse (121-122)`. "Mean ± SD over
folds" always means the sample SD (ddof = 1) over the 15 folds (`analysis_v08_a3.py:pm (135-137)`).

### 5.2 Statistical tests

| Test | What it answers | How it is computed here | Where |
|---|---|---|---|
| Friedman | do the models differ at all across folds? | `scipy.stats.friedmanchisquare` on a folds × models table of nMSE; blocks = the 15 (repeat, fold) pairs | `summarize.py:main (88-91)`; `posthoc_friedman.py:main` |
| Wilcoxon signed-rank | is model A better than the reference, fold by fold? | `scipy.stats.wilcoxon(d)` on the 15 fold differences d | `summarize.py:main (98)`; `run_v06_a2.py:nb_stats (148)` |
| Nadeau–Bengio corrected t | same question, allowing for the overlap of training sets between folds | t = mean(d) / sqrt((1/J + n_test/n_train) · var(d)), J = 15, n_test/n_train = 0.25, 14 degrees of freedom | `summarize.py:nadeau_bengio (42-48)`; `run_v06_a2.py:nb_stats (138-148)` |
| Nadeau–Bengio interval | a 95% range for the mean difference | mean(d) ± t(0.975, 14) · sqrt((1/15 + 0.25) · var(d)) | `analysis_v08_a3.py:nb_ci (125-132)` |
| Non-inferiority | is a candidate at most 0.02 nMSE worse? | one-sided 95% upper bound `mean + t(0.95, 14)·se` < 0.02 | `run_v06_a2.py:nb_stats (146)`, field `ub95` |
| Holm | correction when several comparisons are tested together | step-down: sort p-values, multiply the i-th smallest by (m − i), keep the running maximum, cap at 1 | `summarize.py:holm (31-39)`; `run_v06_a2.py:holm (151-159)` |

In LaTeX the corrected standard error is $se=\sqrt{\left(\tfrac1J+\tfrac{n_\text{test}}{n_\text{train}}\right)s_d^2}$.

In the A3 tables the Nadeau–Bengio intervals are descriptive: no decision and no multiplicity correction is
attached to them (table header text in `analysis_v08_a3.py:stage_tables (323-326)`).

### 5.3 Confidence intervals for coverage

| Interval | Resampling unit | Seed | Resamples | Where |
|---|---|---|---|---|
| Clopper–Pearson 95% (exact binomial) for a coverage k/n | none (formula); computed **per repeat**, then the bounds are averaged over the 3 repeats | – | – | `conformal.py:clopper_pearson (139-143)`; `run_conformal.py:pooled (239-256)`; `analysis_v08_a3.py:pool (144-161)` |
| Plot bootstrap of the per-S2-group coverage on the Lobell-transfer copies | **plots**, drawn with replacement inside each S2 group; a plot's four soil copies and three repeats stay together | 130000 | 2,000; percentile 2.5–97.5 | `analysis_v08_a3b.py:stage_lobboot (1254-1292)`, constants `BOOT_N, BOOT_SEED (1250)` |
| Bootstrap of Spearman ρ in the A1 proxy validation | OSSL samples | 70000 (default `--seed`) | `--n-boot` argument | `validate_proxies.py:boot_ci (68-75)`, `main (208, 223)` |

A cell of a coverage table is marked **below** if the upper bound is under the nominal level, **above** if the
lower bound is over it, otherwise **at** (`analysis_v08_a3.py:pool (157-160)`). Limits stated in the code: plots
within a repeat share folds, and the wet copies of one plot are not independent, so these intervals are
approximate (`analysis_v08_a3.py:stage_coverage (424-427)`).

---

## 6. Uncertainty (prediction intervals)

**What it does and why.** A prediction of "3.2 mg/kg" is more useful with a range, such as "between 2.1 and
4.9 with 90% confidence". Conformal methods build such ranges from the errors the model made on plots it did
not train on. If the method works, about 90% of the true values fall inside their 90% ranges ("coverage").

**Common setup.** All interval maths runs in **target space z**: z = log(mg/kg) for Cu and Zn
(`conformal.py:to_target (39-41)`, `LOG_TARGETS` in `models_classical.py (28)`). Bounds are turned back to
mg/kg with exp (`conformal.py:from_target (44-49)`). Because exp keeps the order, a value is inside the
interval in log space exactly when it is inside in mg/kg. Two miscoverage levels are used: α = 0.2 and 0.1
(80% and 90%), `conformal.py:ALPHAS (30)`.

### 6.1 The fits behind the intervals ("units")

For each of the 15 outer folds, model B is fitted 6 times (`run_v08_a3.py:fit_units (84-88)`,
`run_unit (128-172)`):

| Unit | Trained on | Predicts | Saved |
|---|---|---|---|
| `full` | the whole outer training fold | the test fold | prediction (mg/kg), log prediction μ, per-tree SD σ̂, tree quantiles; under 12 conditions (as observed, m1–m7, k1–k4) |
| `inner0` … `inner4` | the training fold without inner fold k | the test fold **and** inner fold k | the same for the test fold; plus μ and σ̂ for inner fold k (the calibration points), as observed |

The five inner folds are grouped folds of the training fold, seed `10000 + 100·r + f`
(`run_conformal.py:unit_indices (103-105)`). Each training plot is therefore predicted once by a model that did
not see it. That gives 15 + 75 = 90 fits of B. File names: `results/v0.8/a3/units/B__r<r>f<f>__<unit>.npz`;
fitted models: `results/v0.8/a3/models/*.joblib`.

**σ̂ (sigma-hat).** For one plot: take the 5,000 single-tree predictions (mg/kg), floor them at 1e-12, take
the log, and compute their standard deviation. `conformal.py:base_outputs (232-238)`, `_per_tree (196-198)`.
A check requires the mean of the tree predictions to equal the model prediction (`base_outputs (235-236)`).

### 6.2 Plain CV+

Notation: calibration point i (a training plot) has inner fold k(i); μ₋ₖ is the inner model fitted without
fold k; n = number of calibration points.

- Residual: R_i = |z_i − μ₋ₖ₍ᵢ₎(x_i)|  —  $R_i=|z_i-\hat\mu_{-k(i)}(x_i)|$
- Lower bound for a test plot x: the ⌊α(n+1)⌋-th smallest of { μ₋ₖ₍ᵢ₎(x) − R_i }
- Upper bound: the ⌈(1−α)(n+1)⌉-th smallest of { μ₋ₖ₍ᵢ₎(x) + R_i }

$$\hat C(x)=\Big[q^-_{\alpha}\{\hat\mu_{-k(i)}(x)-R_i\},\; q^+_{1-\alpha}\{\hat\mu_{-k(i)}(x)+R_i\}\Big]$$

Where: `conformal.py:cvplus_interval (96-109)`; order statistics `k_lower (57-59)`, `k_upper (62-64)`,
`_kth_smallest (67-74)` (an index outside 1…n gives an infinite bound). The ranks are computed with exact
fractions so that 0.1 is exactly 1/10 (`_frac (53-54)`).

Which residuals: the as-observed, out-of-fold residuals of the outer training fold. Which space: log.

### 6.3 Normalised CV+ and the Mondrian version (the reference method)

**Normalised CV+.** Plots where the trees disagree more get wider intervals.

- Scale of a point: σ̂ + β, with **β = 0.1 × median(σ̂ over the calibration points)**. β is one number per
  outer fold and element; it stops the scale from being zero.
- Score: S_i = R_i / (σ̂_i + β)  —  $S_i=\dfrac{|z_i-\hat\mu_{-k(i)}(x_i)|}{\hat\sigma_{-k(i)}(x_i)+\beta}$
- Bounds: as in CV+, with R_i replaced by S_i · (σ̂₋ₖ₍ᵢ₎(x) + β), where σ̂₋ₖ₍ᵢ₎(x) is the per-tree SD of inner
  model k(i) at the test plot.

Where: `analysis_v08_a3.py:four_methods (353-359)` (β at line 355); the same lines in the v0.4 code are
`run_conformal.py:fold_intervals (198-202, 214)`; `conformal.py:cvplus_interval (104-108)` with `scale_te_k`.
σ̂ of a calibration point comes from the inner model that did not see it (`analysis_v08_a3.py:obs_cal
(196-199)`).

**Mondrian by S2 group.** The same calculation is done separately inside each S2 group: one-pixel test plots
use only one-pixel calibration points, full-mask plots only full-mask points. β stays shared.
`conformal.py:mondrian_cvplus (129-135)`.

**Merge rule.** If a group has fewer than 150 calibration points it is merged with its neighbour:
`conformal.py:merge_groups (112-126)`, `MIN_GROUP_CAL = 150 (31)`; applied at
`analysis_v08_a3.py:coverage_frames (369-370)`.

**Reference method** = Mondrian normalised CV+ by S2 group, key `mondrian_cvplus_norm_G_S2`
(`analysis_v08_a3.py:REF (99)`). The four methods compared in A3.1 are listed in `METHODS (97-98)`.

**Under simulated moisture (A3.1).** Calibration never changes: residuals, σ̂ and β come from the as-observed
training plots. Only the test plot's μ and σ̂ are replaced by those stored for its wet copy
(`analysis_v08_a3.py:te_k (202-204)`, `coverage_frames (372-379)`). The label is unchanged.

### 6.4 M1: moisture-aware calibration (primary)

**Idea.** Add simulated wet spectra to the calibration set, and calibrate separately for "dry-looking",
"medium" and "wet-looking" spectra, as judged by a moisture index.

| Step | Detail | Where |
|---|---|---|
| Calibration copies | 3 MARMIT wet copies of every plot of the outer training fold; L uniform in [0, 0.052] mm, ε uniform in [0, 1]; seed `90000 + 100·r + f` | `analysis_v08_a3.py:cal_copies (607-610)`; `epo.py:wet_copies (57-70)`, `draw_moisture (44-49)` |
| Scoring the copies | each copy is predicted by the saved inner model that did not see its plot | `analysis_v08_a3.py:stage_calpred (617-670)` → `results/v0.8/a3/calib_units/` |
| Calibration set | as-observed plots + 3 copies = 4 states per plot, all with the plot's label | `calib_fold (723-738)` |
| β | 0.1 × median σ̂ over all 4 states (`beta_m`) | `calib_fold (740)` |
| Index value | v = o × index (o = orientation sign, §8), for calibration and test spectra | `calib_fold (725, 773)` |
| Bins | tercile edges = the 1/3 and 2/3 quantiles of v over the calibration set, per outer fold and per S2 group → 6 groups; merge rule of §6.3 inside each S2 group | `tercile_groups (674-682)`, `bins_of (685-686)`, `labels (689-694)` |
| Interval | Mondrian normalised CV+ with these 6 groups; a test spectrum goes to the bin of its own index value | `calib_fold (783)` |

Three versions are computed, one per index: `M1_I_P` (primary), `M1_I_P2`, `M1_I_S2`
(`CAL_METHODS (789-791)`). Space: log; bounds back-transformed by `frame (207-212)`.

### 6.5 M2: index in the scale (secondary, reported only)

- Per outer fold and S2 group, fit a line: log S_i = a + γ · (v_i − v̄) over the calibration set (4 states),
  where S_i is the normalised score with `beta_m` and v = o × I_P. Zero scores are left out.
- New score: S_i / exp(γ · (v_i − v̄))  —  $S^{(2)}_i=\dfrac{|z_i-\hat\mu|}{(\hat\sigma+\beta)\,e^{\gamma(v_i-\bar v)}}$
- Interval: Mondrian by S2 group with scale (σ̂ + β) · exp(γ · (v_test − v̄)).

Where: `calib_fold (742-751, 778, 781)`.

### 6.6 The "too wet to trust" flag (A3.4)

| Step | Detail | Where |
|---|---|---|
| Mark calibration points | a point (4 states) is "covered" if its score with the **reference** β is at most the reference method's 90% quantile for its S2 group | `calib_fold (753-755)` |
| Find τ | sort the points of an S2 group by v; cut into 10 equal-count bins; τ = the smallest v in the first bin of the trailing run of bins whose coverage is below 0.80; no such run → τ = +∞ (no flag) | `tau_rule (697-706)`; constants `F_TRIGGER, F_UNFLAGGED, F_GAP, F_MIN, F_BINS = 0.80, 0.85, 0.05, 50, 10 (109)` |
| Flag test copies | flagged if v ≥ τ of its S2 group | `calib_fold (777)` |
| Check | passes if, at every level, unflagged coverage ≥ 0.85, and where at least 50 copies are flagged their coverage is at least 0.05 lower | `stage_calib (861-889)` |

### 6.7 Summary table

| Method | Calibration residuals | Groups | Scale | Space | Function |
|---|---|---|---|---|---|
| Plain CV+ | as-observed, out-of-fold | none | none | log | `conformal.cvplus_interval` |
| Normalised CV+ | as-observed | none | σ̂ + β | log | `conformal.cvplus_interval(scale_te_k=…)` |
| Mondrian CV+ (G_S2) | as-observed | S2 group | none | log | `conformal.mondrian_cvplus` |
| **Reference**: Mondrian normalised CV+ (G_S2) | as-observed | S2 group | σ̂ + β | log | `conformal.mondrian_cvplus(scale_te_k=…)` |
| M1 | as-observed + 3 MARMIT copies | S2 group × index tercile | σ̂ + β_m | log | `analysis_v08_a3.calib_fold (783)` |
| M2 | as-observed + 3 MARMIT copies | S2 group | (σ̂ + β_m) · exp(γ(v − v̄)) | log | `analysis_v08_a3.calib_fold (781)` |
| **(new, 19 Nov)** A7a | one score per plot: max over as-observed + the 15 copies of W_s of \|z − μ_c\| / (σ̂_c + β) | S2 group | test side as the reference: σ̂ + β | log | `analysis_v10_a7.a7a_scores (102-104)`, `a7a_interval (107-109)` (§9.7) |
| **(new, 19 Nov)** A7b | as-observed residual / (σ_tot + β), σ_tot = √(σ̂² + s_wet²) | S2 group | σ_tot + β, with each inner model's s_wet on the test input's own copies | log | `analysis_v10_a7.s_wet (112-117)`, `sigma_tot (120-121)`, `a7b_interval (124-127)` (§9.7) |

All widths in the A3.1 and A3.3 tables are in **mg/kg** (`frame (208-209)`: `w = exp(hi) − exp(lo)`). The
A3.5 (c) width ratios are in **log** (`analysis_v08_a3b.py:stage_lobell (779, 788)`: `width_z`, `wz`).

Methods that exist in the code but belong to the v0.4 run of the v0.4.1 winner only: `none` (raw tree
quantiles), `split` (split conformal on a grouped 20% holdout), `cqr` (conformalised quantile regression with
gradient-boosting quantile models) and Mondrian by PRISMA visibility `G_PR`
(`run_conformal.py:fold_intervals (203-220)`).

---

## 7. Moisture simulation

**What it does and why.** HYPERVIEW2 has no soil-moisture measurement. To study wet soil, the code takes each
plot's spectrum and computes what it would look like with more water, using three different models. Two are
physical formulas (MARMIT, Kubelka–Munk); the third copies the behaviour of four laboratory soils
(Lobell-transfer). Using several models guards against a result that holds only for one formula.

### 7.1 MARMIT (a thin water film on the soil)

Formula (`simulate.py:marmit (90-100)`; equations from the Bablet 2018 thesis, cited in the module docstring):

- T_w² = exp(−2 · α(λ) · L)  (light crosses the film twice)
- R_w = r12 + t12 · t21 · R_d · T_w² / (1 − r21 · R_d · T_w²)
- R_wet = ε · R_w + (1 − ε) · R_d

$$R_w=r_{12}+\frac{t_{12}\,t_{21}\,R_d\,T_w^2}{1-r_{21}\,R_d\,T_w^2},\qquad R_{\text{wet}}=\varepsilon R_w+(1-\varepsilon)R_d$$

| Symbol | Meaning | Value / unit | Where |
|---|---|---|---|
| R_d | the "dry" (as-observed) reflectance | fraction | input |
| L | water film thickness | **mm** in the interface, divided by 10 to cm inside | `marmit (98)` |
| ε | share of the surface covered by water | 0–1 | input |
| α(λ) | absorption of pure water | 1/cm; spliced from three tables: 400–784, 785–1350, 1351–2500 nm | `water_tables (51-63)`, `SPLICE (30)` |
| n(λ) | refractive index of water | – | `water_tables (62)` |
| t12 | air→water transmission at 15° incidence (Fresnel, mean of the two polarisations) | `THETA_DEG = 15.0` | `fresnel_t12 (74-79)` |
| r12 | 1 − t12 | – | `marmit (95)` |
| r21 | internal reflection, 1 − (1 − r̄12)/n² | – | `marmit (96)`, `rbar12 (82-87)` |

Wavelengths outside 400–2500 nm raise an error (`water_at (69-70)`).

**Fixed levels** (`simulate.py:MOISTURE_LEVELS (25-27)`):

| Level | m0 | m1 | m2 | m3 | m4 | m5 | m6 | m7 |
|---|---|---|---|---|---|---|---|---|
| L (mm) | 0 | 0.021 | 0.033 | 0.042 | 0.052 | 0.103 | 0.161 | 0.205 |
| ε | 0 | 0.48 | 0.75 | 0.91 | 1.00 | 1.00 | 1.00 | 1.00 |
| Role | as observed | main range | main range | main range | main range | stress | stress | stress |

**Random levels** (training augmentation and M1 calibration): L uniform in [0, 0.052] mm and ε uniform in
[0, 1], drawn independently ("box" mode); `epo.py:draw_moisture (44-49)`. Draws are "copy-major": copy c of a
plot is the same whatever the number of copies (`wet_copies (63-64)`).

**Fitting MARMIT to measured wet soil (A3.5 a).** For each wet laboratory spectrum, with the soil's driest
spectrum as R_d: least squares over **L ∈ [0, 1] mm** and ε ∈ [0, 1]. For a given L the best ε has a closed
form (the model is linear in ε), clipped to [0, 1]. L is searched on 400 log-spaced values in [1e-5, 1] plus 0,
then refined by a bounded scalar minimiser between the two neighbouring grid values. A fit within 1e-6 of a
bound is flagged. `analysis_v08_a3b.py:fit_marmit (367-377)`, `_refine (359-364)`, `SEARCH (101)`; flags at
`stage_lobfit (424-426)`. The fit is done on the file grid (400–2490 nm) and on B's 180 PRISMA bands
(`stage_lobfit (400, 419)`).

### 7.2 Kubelka–Munk (water inside the soil volume)

Formula (`simulate.py:km_wet (134-143)`, `km_r (122-125)`, `km_R (128-131)`; Sadeghi et al. 2015 as given in
the same thesis, comment block 103-115):

- r = (1 − R)² / (2R)  (the remission function; R is clipped to [1e-6, 1 − 1e-6])
- r_wet = r_dry + α(λ) · w
- R_wet = 1 / (1 + r_wet + sqrt(r_wet² + 2·r_wet))

$$r=\frac{(1-R)^2}{2R},\qquad r_{\text{wet}}=r_{\text{dry}}+\alpha_w(\lambda)\,w,\qquad R_{\text{wet}}=\frac{1}{1+r_{\text{wet}}+\sqrt{r_{\text{wet}}^2+2r_{\text{wet}}}}$$

w is a severity parameter in **cm**. Where water does not absorb (α = 0) the spectrum is unchanged, so this
model does not darken the visible range the way MARMIT does.

**Fixed levels** (`simulate.py:KM_LEVELS (119)`): k1 = 0.01929, k2 = 0.03829, k3 = 0.05547, k4 = 0.07103 cm.
They were chosen so that the median relative drop at PRISMA 2198.9 nm over the 1,876 training plots equals
that of MARMIT m1–m4 (`km_solve_w (147-157)`, run by `prep_v06.py:check_km`). The four numbers are pasted into
the source as constants; the comment names the results file they came from (lines 117-118).

Fitting to laboratory spectra: w ∈ [0, 1] cm, same search as MARMIT (`analysis_v08_a3b.py:fit_km (380-384)`).

### 7.3 How a wet copy of a plot is made (MARMIT and Kubelka–Munk)

`run_v06_a2.py:_both (61-67)`, used by `run_v08_a3.py:conditions (71-77)` and
`analysis_v08_a3.py:cond_bundle (476-483)`:

1. Copy the whole data bundle.
2. For PRISMA and for S2, and for both the soil-pixel mean and the patch mean: clip the spectrum at 0, then
   apply the moisture formula **at the band-centre wavelengths of that sensor**.
3. The label, the groups and the fold are unchanged.

So for these two models the Sentinel-2 wet spectrum is **not** obtained by convolving a wet hyperspectral
spectrum with the S2 response functions. The formula is evaluated directly at the 12 S2 centre wavelengths
(443 … 2190 nm) and at the 230 PRISMA centres. The same L and ε (or w) are used for both sensors. "m0" and "k0"
mean the as-observed spectrum after the clip at 0.

### 7.4 Lobell-transfer route and direct route (A3.5)

Both use the Lobell & Asner laboratory spectra (§2.6). `analysis_v08_a3b.py:lob_setup (282-332)`.

**Resampling laboratory spectra to the sensors** (this is where spectral response convolution is used):

| Sensor | Method | Where |
|---|---|---|
| PRISMA (230 bands) | Gaussian response per band, centre = band centre, FWHM = local band spacing; each row of weights sums to 1 on the file grid | `lob_setup (286)`; `ossl.py:gaussian_srf (73-78)`, `local_spacing (65-70)` |
| S2 (12 bands) | ESA response curves, cut to the file's wavelengths and renormalised to sum 1; S2A is used, S2B is a sensitivity check; the share of each response outside the file grid is recorded | `lob_setup (287-294)`; `s2_response (268-279)` |

Band value = weights × spectrum (`Rp = R @ Wp.T`, `Rs = R @ W.T`, lines 295-296).

**Direct route.** The 41 resampled laboratory spectra are given straight to the saved models. They are wrapped
as a bundle in which the patch mean and the soil-pixel mean are the same spectrum (`lab_bundle (335-339)`).
Only the *change* of the prediction with moisture is read: D = log prediction − log prediction at the same
soil's driest spectrum, averaged over the five repeat-0 fold models (`stage_lobell (700-710)`).

**Transfer route.** The moisture response of each laboratory soil is turned into a multiplying factor and
applied to the HYPERVIEW2 plots:

1. Per soil and per file wavelength, fit R/R_d = a + (1 − a) · exp(−c · SMC) over all moisture levels of that
   soil. c is searched on 2,000 log-spaced values in [0.001, 3] per vol%; a has a closed form for each c and is
   not constrained. `lob_setup (301-322)`, `C_GRID (100)`.
2. Factor F(λ) = a + (1 − a) · exp(−c · v) at v = 5, 9, 16, 23 vol% (`SMC_LEVELS (99)`); a level outside a
   soil's measured range is skipped (`lob_setup (323-325)`).
3. Bring F to the PRISMA and S2 bands with the same response weights as above (`lob_setup (327)`).
4. Wet copy of a plot = its as-observed spectrum, clipped at 0, × F, for both sensors and both mean types
   (`transfer_bundle (342-347)`).

$$\frac{R(\lambda,\text{SMC})}{R_d(\lambda)}=a_\lambda+(1-a_\lambda)\,e^{-c_\lambda\,\text{SMC}}$$

Levels are named `s<soil>v<vol%>` (e.g. `s4v23`). The set of these copies is called **E_Lob**. Predictions on
them are made by `stage_lobpred (552-610)` with the saved models and stored in `results/v0.8/a3/lob_units/`. A
signature (SHA-256 of the factors and resampled spectra) is stored in every unit and checked before use
(`lob_setup (328-330)`, `load_lob_units (663-665)`).

| Route | Input to the model | Inside the training domain? | Can error and coverage be measured? |
|---|---|---|---|
| Direct | laboratory spectrum resampled to PRISMA and S2 | no (lab soils, no atmosphere) | no (no Cu/Zn label); only drift and width ratio |
| Transfer | HYPERVIEW2 plot spectrum × factor F | yes | yes (the plot's label is kept) |

---

## 8. Moisture indices

**What they are and why.** A moisture index is one number computed from two bands of a spectrum that should
rise or fall as the soil gets wetter. The project uses it to sort spectra into "drier-looking" and
"wetter-looking" for M1, M2 and the flag (§6.4–6.6). All have the same form (a normalised difference):

index = (R_short − R_long) / (R_short + R_long)  —  $I=\dfrac{R_{\text{short}}-R_{\text{long}}}{R_{\text{short}}+R_{\text{long}}}$

`analysis_v08_a3.py:idx_from (469-473)`. Inputs are the spectra the model uses: PRISMA patch mean and S2
soil-pixel mean (`cond_index (486-493)`).

### 8.1 Definitions

| Name | Bands (0-based) | Wavelengths (verified, data) | Style | Role | Where |
|---|---|---|---|---|---|
| I_P | PRISMA 174, 193 | 2077.8, 2229.8 nm | NINSOL | primary | `PRISMA_IDX (104)` |
| I_P2 | PRISMA 138, 179 | 1755.5, 2119.0 nm | NSMI with the short band moved | sensitivity | `PRISMA_IDX (104)` |
| NSMI_143 | PRISMA 143, 179 | 1803.4, 2119.0 nm | NSMI as published | not used; reported once | `PRISMA_IDX (104)` |
| I_S2 | S2 bands nearest 1610 and 2190 nm (B11, B12) | 1610, 2190 nm | NSMI form on S2 | sensitivity | `s2_pair (465-466)` |

Why NSMI is not used as published: band 143 (1803 nm) fails the label-free band check (it lies in the
water-vapour absorption and is one of the bands B removes). The check and the fallback band 138 come from
`prep_a3.py:check_nsmi (57-135)`: a band is usable if no plot has a non-finite or ≤ 0 value and its roughness
is at most 2 × the median roughness of reference bands (`ROUGH_FACTOR = 2.0`, line 45).

**Orientation o.** o = the sign of the Spearman correlation between the index and the water amount φ = L·ε,
over all 1,876 plots × levels m0–m4 pooled. "Wetter" then means a larger o × index.
`analysis_v08_a3.py:index_validation (519-522)`. Recorded values: I_P −1, I_P2 +1, I_S2 +1
(`analysis_v08_a3b.py:O_SIM (103)`; RUNS.md line for `v08_a3_index`).

### 8.2 Validation checks

| Check | Data | Statistic | Threshold | Role | Where |
|---|---|---|---|---|---|
| V1 within plot | each plot's 5 levels (m0–m4; k0–k4) | Spearman ρ between index and level order, per plot | median abs(ρ) ≥ 0.9 and sign = o in ≥ 95% of plots, for both moisture models, all plots | sanity only | `index_validation (525-533)`, `row_spearman (496-506)`; `V1_RHO, V1_SHARE (106)` |
| V2 across plots | plots × 5 levels pooled, within each S2 group | Spearman ρ between index and water amount | abs(ρ) ≥ 0.5 with sign o in both S2 groups and for both models | decisive | `index_validation (534-542)`; `V2_RHO (106)` |
| V3 measured | the 41 laboratory spectra, resampled | Spearman ρ between index and measured SMC, per soil and pooled | abs(ρ) ≥ 0.8 with sign o in at least 3 of 4 soils, and pooled abs(ρ) ≥ 0.5 with sign o | decisive | `analysis_v08_a3b.py:stage_lobfit (467-486)`; `V3_SOIL, V3_N, V3_POOL (102)` |

An index is "validated" only if V2 and V3 both hold (`stage_lobfit (481)`).

### 8.3 Validation status (from RUNS.md and HANDOFF.md; not recomputed)

| Index | V1 | V2 | V3 (pooled ρ) | Status |
|---|---|---|---|---|
| I_P | fails | **fails** (in the one-pixel group) | holds (−0.89) | **not validated** |
| I_P2 | holds | **fails** | holds (+0.75) | not validated; not promoted by rule |
| I_S2 | holds | holds | holds (+0.70; +0.71 with S2B responses) | V2 and V3 hold; sensitivity index only |
| NSMI_143 | holds | fails | not run | not used |

Sources: RUNS.md lines `v08_a3_index` (2026-11-12) and `v08_a3_lobfit` (2026-11-13); HANDOFF.md §5.

**Consequence carried in the code.** Because I_P is not validated, the A3.3 and A3.4 tables print that they
are exploratory and that no success is claimed (`analysis_v08_a3.py:stage_calib (855, 914-916)`).

One implementation detail to know: the V3 stage does not read the V2 result from the index run. The V2 outcome
and the orientation signs are written into `analysis_v08_a3b.py` as constants (`O_SIM`, line 103; `v2 = {...}`,
line 472), with a comment naming the run they came from. See S2 in §13.3.

---

## 9. Every registered and exploratory analysis

All paths under `results/` are relative to the project root; "a3/" means `results/v0.8/a3/`. Every stage
writes a `table.md`, CSV files and a `meta.json` into a new dated folder. Result sentences are copied from
RUNS.md and PREREGISTRATION.md (from the docs), not recomputed.

### 9.1 What each analysis asks and how

| ID | Question | Method (one line) | Inputs |
|---|---|---|---|
| Phase 0 | Which of 15 model types is most accurate under one fair protocol? | every model × input under grouped 5×3 folds; Friedman, Wilcoxon, Nadeau–Bengio, Holm | HYPERVIEW2 training split |
| v0.4 conformal | Do intervals of the in-fold winner reach 80% / 90% coverage? | 7 fits per fold (full, split, 5 inner); nine interval methods | v0.4.1 winner |
| A1 | Do physical proxies carry Cu/Zn signal, and does a concept bottleneck help? | OSSL proxy validation; cover and moisture simulation; site-shift test; bottleneck; robustness | OSSL, USGS splib07, HYPERVIEW2 |
| A2 pilot | Does MARMIT-EPO or wet-copy augmentation reduce the moisture loss? | three variants + comparator, repeat 0; success needs ≥ 40% reduction | HYPERVIEW2; MARMIT, Kubelka–Munk |
| A2.3 | Do the 15 zero bands matter? | winner without zero bands, 5×3 | HYPERVIEW2 |
| A2.8 | Does more training data still help? | learning curve at 20–80% of the groups, repeat 0 | HYPERVIEW2 |
| v0.7 CONF | Is coverage the same in both S2 groups? | per-S2-group pooling of the saved v0.4 intervals | `results/v0.4/conformal/intervals.parquet` |
| A3.0 (f) | Is B as accurate as the v0.4.1 winner? | fold nMSE of three models; Nadeau–Bengio interval of the difference | saved units of the three models |
| A3.0 (g) | Does a Cu-and-Zn-only fit equal the six-element fit? | 4 test fits compared with saved units, tolerance 1e-9 mg/kg | `results/v0.6/a2/units` |
| A3.0 (h) | Does the model's own uncertainty point to the plots with the largest error? | plots ranked by σ̂ or interval width; share of squared error left after "lab-testing" the top k% | B's as-observed intervals |
| A3.8 (a) | How do four models lose accuracy under moisture? | change in (Cu+Zn)/2 nMSE per level; difference from B | B, `aug_only`, `winner_clr`, `winner_sgd1` units |
| A3.1 | How much coverage is lost when the test input is wet? | four CV+ methods calibrated on as-observed plots; wet test copies | B units, 12 conditions |
| A3.2 | Does a spectral index track moisture? | V1, V2 on simulated copies; V3 on laboratory spectra | plot spectra; Lobell spectra |
| A3.3 / A3.4 (E_KM) | Can index-aware calibration restore coverage, and can a flag mark unreliable spectra? | M1, M2, τ rule; calibrated on MARMIT, judged on Kubelka–Munk | B inner models, calibration copies |
| A3.5 (a) | How well do MARMIT and Kubelka–Munk fit measured wet soil? | least-squares fit per wet spectrum | Lobell spectra |
| A3.5 (b), (c) | How much do predictions and interval widths drift with measured moisture? | direct and transfer routes; four models (b); four interval methods (c) | saved models; Lobell spectra |
| A3.5 follow-ups | Per-plot change; S2-group split; plot bootstrap; highest band used | descriptive tables from saved predictions | `lob_units`, `lobell` output |
| A3.3 / A3.4 (E_Lob) | The same rules on the Lobell-transfer copies | 3 I_P bins × 4 levels, four soils pooled | `lob_units` |
| A3.6 | Can LUCAS heavy-metal rows be joined to OSSL spectra? | file hash, inventory, join by `<year>.<point id>` | `data/LUCAS`, OSSL |
| A3.7 | Which spectral zones does B rely on, and which are moisture-sensitive? | zone permutation (10 per zone and fold, within S2 group); MARMIT applied to one zone | 15 saved full models |
| A3.7 top-3 | Which zones rank highest? | count of folds in which a zone is among the top 3 | saved reliance output |
| A4 | How is the whole-spectrum moisture effect split over six band groups? | exact Shapley values over 64 coalitions; MARMIT m4 and Lobell-transfer 23 vol% | 15 saved full models |
| Post-hoc diagnostic | Why do the two S2 groups err in opposite directions? | ratio wet / as-observed of residual and scale; 90th percentile of the score vs the calibrated quantile | B units, `lob_units` |
| Post-hoc Friedman | Do the 15 final benchmark models differ? | Friedman test on saved fold nMSE | Phase-0 final tables |
| Multi-element diagnostic (new) | Could B, Fe, S, Mn help predict Cu and Zn? | label correlations; oracle ExtraTrees on true labels; residual correlations | labels; saved B and model-A units (§9.4) |
| A5 (new) | Does dropping or separately compressing SWIR-1 lower B's moisture damage without losing accuracy? | refit F1, F2 (full + 5 inner per fold); damage D on E_KM and E_Lob; NB + Holm rule | HYPERVIEW2; B's saved units (§9.5) |
| A6 (new) | Do within-plot S2 statistics or non-soil S2 pixels improve accuracy? | refit G1, G2 (full fits only); fold nMSE; NB + Holm rule | HYPERVIEW2; A6 feature cache; B's saved units (§9.6) |
| A7 (new, 19 Nov) | Can a calibration that uses each plot's own wet copies keep 90% coverage on a soil it has not seen, without much wider intervals? | pre-step predictions with the saved inner models (no refit); A7a, A7b and comparators on 4 leave-one-soil-out folds and on K-M copies; rule (a)–(c) per element × S2 group | B's saved units, models and copies; Lobell transfer factors (§9.7) |
| Paper assets (new, 19 Nov) | Main-text tables and figures | read saved outputs only; one re-prediction check for M-F2 | the pinned folders of §9.8 |

### 9.2 Where each analysis lives and its status

| ID | Launcher → entry point | Output folder | Run folder(s) in `runs/` | Status | Tag (commit) |
|---|---|---|---|---|---|
| Phase 0 | `scripts/run_hv2bench.py` → `run_benchmark.py:main`; `summarize.py:main`; `scripts/build_phase0_final.py:main` | inside the run folders | `20261031_150634_phase0_final` (12 source runs in `scripts/phase0_final_config.json`) | before registration | – |
| v0.4 conformal | `scripts/v04_orchestrate.ps1` → `run_conformal.py:main` | `results/v0.4/conformal/` | `20261105_09*_v04_conformal_winner_w1–3`, `20261105_201707_…_assemble` | registered | `prereg-v1` (aeca577) |
| A1 | `v05_*.sh`, `v05_site_shift.ps1` → `validate_proxies.py`, `run_mixing.py`, `run_site_shift.py`, `run_bottleneck.py`, `run_robustness_v05.py`, `run_budget.py` | `results/v0.5/…` | `20261107_*_v05_*` | registered | `prereg-v1-a1` (f41e4f6) |
| A2 pilot, A2.3, A2.8 | `scripts/v06_a2.sh` → `run_v06_a2.py:main` (stages `fit`, `analyse`) | `results/v0.6/a2/analysis/20261110_232124/` | `20261110_1632*_v06_a2_fit_w1–4`, `20261110_232116_v06_a2_analyse` | registered | `prereg-v1-a2` (e82204b) |
| v0.7 CONF | `scripts/v07_check.sh CONF …` → `analysis_v07.py:check_conf` | `results/v0.7/conformal_groups/20261111_115545/` | `20261111_115545_v07_CONF` | saved outputs only; not registered as a test | – |
| A3.0 (g) | `scripts/v08_a3.sh test` → `run_v08_a3.py:main`, `check` | `a3/tests/` | `20261112_1029*_v08_a3_test_w1–4`, `20261112_103805_v08_a3_check` | registered | `prereg-v1-a3` (37191c1) |
| B refit, A3.8a fits | `scripts/v08_a3.sh fit` → `run_v08_a3.py:run_unit` | `a3/units/`, `a3/models/` | `20261112_1038*–1039*_v08_a3_fit_w1–4` | registered | `prereg-v1-a3` |
| A3.0 (f), A3.8 (a) | `scripts/v08_a3_analysis.sh tables` → `analysis_v08_a3.py:stage_tables` | `a3/analysis/tables/20261112_155401/` | `20261112_155359_v08_a3_tables` | registered; A3.8 (a) descriptive | `prereg-v1-a3` |
| A3.1 | `… coverage` → `stage_coverage` | `a3/analysis/coverage/20261112_155404/` | `20261112_155402_v08_a3_coverage` | registered | `prereg-v1-a3` |
| A3.2 V1, V2 | `… index` → `stage_index` | `a3/analysis/index/20261112_155439/` | `20261112_155437_v08_a3_index` | registered | `prereg-v1-a3` |
| A3.3 / A3.4 (E_KM) | `… calpred`, `… calib` → `stage_calpred`, `stage_calib` | `a3/calib_units/`, `a3/analysis/calib/20261112_155821/` | `20261112_1553*–1554*_v08_a3_calpred_w1–4`, `20261112_155820_v08_a3_calib` | **exploratory** (I_P not validated) | `prereg-v1-a3` |
| A3.0 (h) | `scripts/v08_a3b.sh budget` → `analysis_v08_a3b.py:stage_budget` | `a3/analysis/budget/20261113_094430/` (re-run: `…_173036/`) | `20261113_094429_v08_a3_budget` (re-run `20261113_173034_…`) | registered | `prereg-v1-a3` |
| A3.5 (a), A3.2 V3 | `… lobfit` → `stage_lobfit` | `a3/analysis/lobfit/20261113_094438/` (re-run `…_173046/`) | `20261113_094436_v08_a3_lobfit` (re-run `20261113_173044_…`) | registered | `prereg-v1-a3` |
| A3.5 predictions | `… lobpred` → `stage_lobpred` | `a3/lob_units/` | `20261113_0944*–0945*_v08_a3_lobpred_w1–4` | registered (no label) | `prereg-v1-a3` |
| A3.5 (b), (c) | `… lobell` → `stage_lobell` | `a3/analysis/lobell/20261113_095915/` (re-run `…_173101/`) | `20261113_095914_v08_a3_lobell` (re-run `20261113_173100_…`) | registered | `prereg-v1-a3` |
| A3.5 follow-ups | `… lobdesc`, `… lobboot`, `… bands` → `stage_lobdesc`, `stage_lobboot`, `stage_bands` | `a3/analysis/lobdesc/20261113_102420/`, `lobboot/20261113_105619/`, `bands/20261113_102615/` | `20261113_102418_…lobdesc`, `20261113_105617_…lobboot`, `20261113_102614_…bands` | descriptive | – |
| A3.3 / A3.4 (E_Lob) | `… elob` → `stage_elob` | `a3/analysis/elob/20261113_102254/` | `20261113_102253_v08_a3_elob` | **exploratory** | `prereg-v1-a3-elob` (50bd0c6) |
| A3.6 | `scripts/v08_a36.sh hash, inventory, join` → `a36_join.py:stage_hash`, `stage_inventory`, `stage_join` | `results/v0.8/a36/analysis/{hash, inventory, join}/` | `20261113_161249_…hash`, `…161254_…inventory`, `…161315_…join` | **not run** as an analysis (0 joined rows, rule needs 1,000) | `prereg-v1-a3` |
| A3.7 | `scripts/v08_a37.sh pred, reliance` → `analysis_v08_a37.py:stage_pred`, `stage_reliance` | `a3/reliance_units/`, `a3/analysis/reliance/20261113_110119/` | `20261113_1053*–1054*_v08_a37_pred_w1–4`, `20261113_110117_v08_a37_reliance` | registered | `prereg-v1-a3` |
| A3.7 top-3 | `scripts/v08_a37.sh top3` → `stage_top3` | `a3/analysis/top3/20261113_111513/` (re-run `…_173418/`) | `20261113_111511_v08_a37_top3` (re-run `20261113_173416_…`) | descriptive | – |
| A4 | `scripts/v08_a4.sh test, pred, shapley` → `analysis_v08_a4.py:stage_pred`, `stage_shapley`; `tests/test_a4_shapley.py` | `results/v0.8/a4/units/`, `results/v0.8/a4/analysis/shapley/20261113_115607/` | `20261113_114854_v08_a4_unit_test`, `…1149*_v08_a4_pred_w1–4`, `20261113_115605_v08_a4_shapley` | **exploratory** | `prereg-v1-a4` (29d62e2) |
| Post-hoc diagnostic | `scripts/v08_a3b.sh diag` → `stage_diag` | `a3/analysis/diag/20261113_120445/` | `20261113_120444_v08_a3_diag` | **not registered** | – |
| Post-hoc Friedman | `scripts/posthoc_friedman.sh` → `posthoc_friedman.py:main` | `runs/20261114_104813_posthoc_friedman_phase0/results/` | same | **not registered** | – |
| Deviation 6 check | `scripts/v08_dev6.sh` → `compare_outputs.py:main` | `results/v0.8/dev6/analysis/compare/20261113_173537/` | `20261113_173537_v08_dev6_compare` | check of procedure | – |
| Multi-element diagnostic (new) | `scripts/v09_diag_multielement.sh smoke, run` → `diag_multielement.py:main` | `results/v0.9/diag_multielement/20261114_152615/` | `20261114_152613_v09_diag_multielement` (smoke `…_152551_…_smoke`) | **not registered** | – (code 1cb5614) |
| A5 (new) | `scripts/v09_a5.sh unit, test, smoke, fit, analysis` → `run_v09_a5.py:main`; `analysis_v09_a5.py:stage_rule`, `stage_secondary` | `results/v0.9/a5/analysis/rule/20261116_144952/`, `…/secondary/20261116_145004/` | §9.5 | registered | `prereg-v1-a5` (58c33e1) |
| A6 (new) | `scripts/v09_a6.sh prep, unit, test, smoke, fit, analysis` → `prep_a6.py:main`, `run_v09_a6.py:main`, `analysis_v09_a6.py:stage_rule` | `results/v0.9/a6/analysis/rule/20261116_181942/` | §9.6 | registered | `prereg-v1-a6` (f908374) |
| S2 mask-zero check (new) | `scripts/run_hv2bench.py … -- hv2bench/scripts/check_s2_mask_zeros.py` (no launcher) | `runs/20261117_094825_a6_s2_mask_zero_check/results/` | same | input check (no label, no fit) | – (code 449b5ba) |
| A7 (new, 19 Nov) | `scripts/run_hv2bench.py … --` `check_a7_inputs.py`, `time_a7_inference.py`, `tests/test_a7.py`, `run_v10_a7.py`, `check_a7_prestep.py`, `analysis_v10_a7.py`, `report_v10_a7.py` (no launcher) | `results/v0.10/a7/` (§1.6) | §9.7 | registered; **partial** (A7a, A7b) | `prereg-v1-a7` (1070bbb) |
| Paper assets (new, 19 Nov) | `scripts/v11_paper.sh <stage>` → `paper_v11.py:main` | `results/v0.11/paper/<stage>/<timestamp>/` | §9.8 | writing phase; saved outputs only | – (code d7f73de … b50e3a5) |

Permuted-label checks of each stage wrote to `results/v0.8/a3_smoke_analysis/` and
`results/v0.8/a4_smoke_analysis/` (run names `v08_a3_smoke_*`, `v08_a37_smoke_*`, `v08_a4_smoke_*`), and since
16 Nov to `results/v0.9/a5_smoke/`, `results/v0.9/a6_smoke/` and `results/v0.9/diag_multielement_smoke/`, and since
19 Nov to `results/v0.10/a7/analysis/smoke/` and `…/report_smoke/`. They are code checks and hold no result.

### 9.3 Notes on four analyses that need more than a table row

**A3.7 zones and draws** (`analysis_v08_a37.py`). The 13 PRISMA zones come from `analysis_v07.zones`, limited
to B's 180 bands; the band counts are asserted against the registered table (`zone_list (73-93)`,
`REG_COUNTS (68)`). Two S2 zones are added: the first ten S2 bands and the last two. For a permutation, the
rows of one zone's columns are shuffled between test plots of the same S2 group; all other columns stay
(`draw_perms (96-109)`, `stage_pred (143-153)`). For the wet version, MARMIT at m4 or m2 is applied to the
clipped spectrum and only the zone's columns are replaced (`stage_pred (154-168)`). Thresholds: "relied on" and
"moisture-sensitive" both at 0.02 nMSE (`RELY, SENS (67)`). All predictions go through the saved model's
`predict_arrays`, so its stored PCA and scaler are applied unchanged (`stage_pred (174)`).

**A4 Shapley** (`analysis_v08_a4.py`). Six players: VIS (Z1), NIR (Z2–Z4), SWIR-1 (Z5–Z8), SWIR-2 (Z9–Z13),
S2-VNIR, S2-SWIR (`GROUPS (58-59)`, `group_cols (85-94)`; band counts 37, 55, 32, 56, 10, 2). A coalition is a
6-bit mask saying which groups are wet. Value of a coalition S, per fold and element:

v(S) = (SSE(S) − SSE(∅)) / (n · D)  —  $v(S)=\dfrac{\text{SSE}(S)-\text{SSE}(\varnothing)}{n\,D}$

with SSE in (mg/kg)², n the number of test plots in the subset and D the mean squared distance of their labels
from the training-fold mean (`stage_shapley (194-207)`). Shapley value (`shapley (69-82)`):

φ_i = Σ over S not containing i of |S|!·(n−|S|−1)!/n! · (v(S ∪ {i}) − v(S))

$$\varphi_i=\sum_{S\subseteq N\setminus\{i\}}\frac{|S|!\,(n-|S|-1)!}{n!}\big(v(S\cup\{i\})-v(S)\big)$$

It is computed exactly from all 64 values; there is no sampling and no seed. "Shares" use the same formula on
the raw change in SSE. Games: MARMIT m4 and Lobell-transfer at 23 vol% for each of four soils, averaged
("lob23") (`GAMES (63)`, `stage_shapley (208-215)`).

**Budget curve** (`run_budget.py`, reused by `analysis_v08_a3b.py:budget_curves (118-155)`). Error of a plot =
(z − μ)² in **log** space, from the full fit (`run_budget.py:rankings (54)`). Plots are ranked by σ̂ or by
interval width; the top k% (k from 0 to 50 in steps of 5, `KS (36)`) are treated as lab-tested and their error
set to zero; the share of total squared error left is reported (`remaining (41-46)`). "Random" is the mean of
200 seeded random orders, seed `0 + 1000·r` (`N_RANDOM (38)`, `budget_curves (132-133)`). "Oracle" ranks by the
true error.

**Post-hoc diagnostic** (`analysis_v08_a3b.py:stage_diag (1348-1394)`). In log space, per test plot:
residual = |z − mean of the five inner models' predictions|; scale = mean of (σ̂ + β) over the five inner
models; score = residual / scale. It reports the median ratio wet / as-observed of residual and of scale, and
the 90th percentile of the score next to the calibrated quantile of the plot's S2 group. These per-plot
summaries were chosen for the diagnostic; CV+ itself uses the five inner models one by one (docstring,
1355-1358).

### 9.4 Multi-element diagnostic (new; unregistered, exploratory)

| Item | Detail |
|---|---|
| Question | Could the other four labelled elements (boron B, Fe, S, Mn) help predict Cu and Zn? |
| Status | **not registered** (not in PREREGISTRATION.md); descriptive; no threshold, no test, no claim; no refit of model B; no outcome note (from the docs: HANDOFF §5) |
| Method | (1) Spearman ρ and Pearson r between Cu or Zn and each of B, Fe, S, Mn, on mg/kg and on log labels, all plots and per S2 group (`diag_multielement.py:main (127-137)`). (2) "Oracle": per outer fold and element, `ExtraTreesRegressor(500 trees, random_state=1)` on the **true** labels of B, Fe, S, Mn only; nMSE in mg/kg as item 1, per S2 group with the whole-training-fold mean (`main (140-169)`). Not a usable model: those labels do not exist at prediction time. (3) Residuals of B (observed − predicted, mg/kg, saved full units) against the predicted B, Fe, S, Mn of the saved six-element units `results/v0.6/a2/units/nozero__r*f*.npz` (model A of A2.3, 183 bands, not B), pooled per repeat, mean over the 3 repeats (`main (191-208)`) |
| Stop rules | test plots of every unit must equal the folds; B's saved units must give Cu 0.534, Zn 0.372 within 6e-4 (`main (148-150, 171-175)`, `B_PUBLISHED (73)`) |
| Entry point | `bash scripts/v09_diag_multielement.sh smoke`, then `run` → `diag_multielement.py:main` |
| Inputs | `data/HYPERVIEW2` labels (cache `data/features/hv2bench`); `results/v0.8/a3/units/B__r*f*__full.npz`; `results/v0.6/a2/units/nozero__r*f*.npz` |
| Outputs | `<out>/<timestamp>/{table.md, step1_label_corr.csv, step2_oracle_folds.csv, step2_oracle_summary.csv, step3_resid_corr.csv, checks.json, meta.json}` (docstring, 42-43) |
| Run folders | permuted-label check `runs/20261114_152551_v09_diag_multielement_smoke` (5.2 s); real run `runs/20261114_152613_v09_diag_multielement` (9.3 s) → `results/v0.9/diag_multielement/20261114_152615/` |
| Tag / commit | no tag; code 1cb5614, record dfe69f6. The real run recorded git 1cb5614 in its `meta.json`, so it ran on the committed code; the permuted-label check ran 22 s before the commit and recorded 7ed33cc (verified, files) |
| Reading (from the docs: HANDOFF §5, copied, not recomputed) | Label correlations (Spearman), all plots: Cu with B / Fe / S / Mn +0.19 / +0.32 / +0.26 / +0.20; Zn +0.38 / +0.31 / −0.21 / −0.05; they differ by S2 group. Oracle nMSE Cu 0.680 ± 0.046, Zn 0.637 ± 0.072 (B on the same folds 0.534 ± 0.032, 0.372 ± 0.029). Residuals of B against the predicted elements: \|ρ\| ≤ 0.08 in every cell. Caveat printed in the table: a step-3 correlation can be non-zero without any label link (the permuted-label check reached \|ρ\| 0.47) |

### 9.5 A5: mechanism-based moisture-robust features (new; registered)

| Item | Detail |
|---|---|
| Question | Can B's moisture damage be cut by at least a quarter, on both held-out moisture models, without losing more than 0.02 nMSE, by removing SWIR-1 (F1) or compressing it separately (F2)? (PREREGISTRATION A5, 1899-1947) |
| Candidates | B (comparator, saved A3 units, not refitted), F1, F2 (§4.5). Cu and Zn; the same 15 folds |
| Fits | per candidate and fold: full fit + 5 inner CV+ fits (B's inner scheme) = 90 fits; 180 units in total, claimed in the order F1 full, F2 full, F1 inner, F2 inner (`run_v09_a5.py:fit_units (95-98)`). Each unit stores predictions under B's 12 conditions (as observed, m1–m7, k1–k4) and the 16 Lobell-transfer copies, made exactly as for B (`run_unit (121-131)`), plus the calibration-fold outputs of inner units (132-134). Every fitted model is saved, reloaded and must reproduce its predictions to 1e-9 mg/kg, else a STOP file (138-153) |
| Endpoints (code readings in the docstring, 16-46) | nMSE per fold in mg/kg. Damage **D** = nMSE(wet) − nMSE(as observed) per fold and element; **D_KM** = mean over k1–k4, **D_Lob** = mean over the 16 copies (`damages (174-183)`). Reduction **R** = 1 − mean₁₅ D(candidate) / mean₁₅ D(B) (`rule_table (211)`) |
| Rule A5.3 (code) | (a) one-sided 95% NB upper bound of nMSE_obs(cand) − nMSE_obs(B) < 0.02, no multiplicity adjustment (`rule_table (203-206)`). (b) on E_KM and (c) on E_Lob: R ≥ 0.25 **and** mean ΔD < 0 **and** Holm-adjusted two-sided NB p < 0.05, Holm over the two candidates per element and environment (`rule_table (219-226)`, `holm (103-115)`, `nb_stats (87-100)`). SUCCESS = (a), (b), (c) for Cu **and** Zn (`verdicts (230-241)`). The R interval is descriptive only |
| Secondary A5.4 (descriptive) | reference-method 90% coverage per S2 group on E_KM and E_Lob with the A3 plot bootstrap (`ref_frames (303-320)`, `boot_cells (334-365)`); D on MARMIT m1–m4 and m5–m7 (`stage_secondary (405-424)`) |
| Built-in checks | B's fold nMSE must equal the A3.0 (f) table (`check_b_accuracy (186-194)`); B's E_Lob coverage and bootstrap must equal the A3 lobboot table (`check_b_lobboot (368-381)`); every candidate unit must carry B's Lobell input signature and the right smoke flag (`load_fold (126-146)`) |
| Entry points | `bash scripts/v09_a5.sh unit`, `test`, `smoke`, `fit`, `analysis` → `tests/test_a5.py`; `run_v09_a5.py --stage test / check / fit`; `analysis_v09_a5.py --stage rule / secondary` |
| Inputs | `data/HYPERVIEW2`, `data/features/hv2bench`, Lobell spectra and S2 response file (through `analysis_v08_a3b.lob_setup`), `results/v0.8/a3/units`, `results/v0.8/a3/lob_units`, `results/v0.8/a3/analysis/{tables, lobboot}` |
| Outputs | `results/v0.9/a5/units/` (180 `.npz`), `results/v0.9/a5/models/` (181 `.joblib` = 180 + the A5.6 test model; 53 GiB on disk, verified, files), `tests/PASS.json`, `analysis/rule/20261116_144952/` (`table.md`, `rule_table.csv`, `fold_nmse.csv`, `fold_damage.csv`), `analysis/secondary/20261116_145004/` (`table.md`, `coverage_bootstrap.csv`, `marmit_damage.csv`, `intervals_ref90.parquet`, `table_coverage_E_*.csv`) |
| Run folders | unit tests `20261116_112608_v09_a5_unit_test` (first try `…_112519_…` failed, superseded); A5.6 `20261116_112600_v09_a5_equiv_fit`, `20261116_112932_v09_a5_equiv_check`; permuted labels `20261116_112959_v09_a5_smoke_fit`, `20261116_114317_v09_a5_smoke_rule`, `20261116_114321_v09_a5_smoke_secondary`; fits `20261116_114701/114721/114742/114802_v09_a5_fit_w1–w4`; analysis `20261116_144941_v09_a5_rule`, `20261116_145001_v09_a5_secondary` |
| Registered / exploratory | registered; MARMIT results and the A5.4 tables descriptive |
| Tag / commits | `prereg-v1-a5` (annotated) on 58c33e1; code 8d28899; outcome note 5d3be3c. Recorded code version: the fits and both analyses ran at 348f8cf (`config_fit_*.json`, `meta.json`; verified, files). The unit tests and the A5.6 equivalence ran before 8d28899 was committed (D18) |
| Verdict (copied from "A5 outcome", PREREGISTRATION 1957-1980) | **F1 "no SWIR-1": NOT MET. F2 "block PCA": NOT MET.** Cu fails (a) (upper bound +0.025 / +0.023 > 0.02); on E_KM R +0.06 / +0.05 and not significant (Holm p 0.176); on E_Lob the damage is lower (Holm p 0.005) but R +0.21 / +0.19 < 0.25. Zn meets (a); on E_KM R +0.11 / +0.10 (Holm p 0.028) < 0.25; on E_Lob R +0.02 / +0.03, not significant. A5.4 Shapley not run (registered only for a success). B stays the main model (A5.5). Post-hoc reading (not registered): without SWIR-1 the Cu full-mask coverage returns to nominal at about +0.016 nMSE; Zn barely changes; the S2-group split persists |

### 9.6 A6: unused within-plot information (new; registered)

| Item | Detail |
|---|---|
| Question | Does B gain at least 0.02 nMSE for Cu or Zn, without the other element losing more than 0.01, when it also sees S2 within-plot statistics (G1) or the non-soil S2 pixels (G2)? (PREREGISTRATION A6, 2044-2061) |
| Candidates | B (comparator, saved A3 full units), G1, G2 (§4.5). Cu and Zn; the same 15 folds; **full fits only** (no inner CV+ fits), as-observed data only |
| Fits | 30 units, G1 then G2 (`run_v09_a6.py:fit_units (78-79)`); each stores the as-observed outputs, and per element the RFE selection, B's design width and the number of new columns kept (`run_unit (102-112)`); saved models reloaded and checked to 1e-9 mg/kg (115-129) |
| Rule A6.2 (code; readings in the docstring, 13-38) | d = nMSE(cand) − nMSE(B) per fold, mg/kg. Per candidate: for Cu or Zn, mean d ≤ −0.02 **and** mean d < 0 **and** Holm-adjusted two-sided NB p < 0.05 (Holm over G1, G2 per element), **and** the other element's one-sided 95% NB upper bound < 0.01 (`analysis_v09_a6.py:rule_table (118-139)`, `verdicts (142-147)`). No adjustment over the two elements |
| Descriptive A6.3 | nMSE per S2 group (full-mask, one-pixel), denominator from the whole training fold (`fold_table (97-115)`, `group_table (150-167)`); RFE counts of the new columns (`rfe_table (170-178)`); the G2 caveat, with an extra sentence printed when the 12 non-soil columns are constant (`stage_rule (223-227)`; flag set in `setup (78)`) |
| Built-in checks | B's fold nMSE must equal the A3.0 (f) table (`analysis_v09_a5.check_b_accuracy`, called at 186-188); every candidate unit must carry the current cache signature, its own candidate name and the right smoke flag (`load_full (82-94)`) |
| Entry points | `bash scripts/v09_a6.sh prep`, `unit`, `test`, `smoke`, `fit`, `analysis` → `prep_a6.py:main`; `tests/test_a6.py`; `run_v09_a6.py --stage test / check / fit`; `analysis_v09_a6.py --stage rule` |
| Inputs | `data/HYPERVIEW2`, `data/features/hv2bench/train_features.npz` and `train_s2_within.npz` (§2.8), `results/v0.8/a3/units/B__r*f*__full.npz`, `results/v0.8/a3/analysis/tables` |
| Outputs | `results/v0.9/a6/units/` (30 `.npz`), `models/` (32 `.joblib` = 30 + the two A6.4 test models; 11 GiB), `tests/PASS.json`, `analysis/rule/20261116_181942/` (`table.md`, `rule_table.csv`, `fold_nmse.csv`, `group_nmse.csv`, `rfe_table.csv`, `rfe_new_columns.csv`) |
| Run folders | prep `20261116_170611_v09_a6_prep` (first try `…_170600_…` failed, superseded); unit tests `20261116_170630_v09_a6_unit_test` (first try `…_170619_…` failed, superseded); A6.4 `20261116_170646_v09_a6_equiv_fit`, `20261116_171212_v09_a6_equiv_check`; permuted labels `20261116_171222_v09_a6_smoke_fit`, `20261116_171540_v09_a6_smoke_fit` (relaunch, nothing refitted), `20261116_171542_v09_a6_smoke_rule` (first try `…_171527_…` failed, superseded); fits `20261116_172229/172249/172310/172330_v09_a6_fit_w1–w4`; analysis `20261116_181940_v09_a6_rule`; input check `20261117_094825_a6_s2_mask_zero_check` |
| Registered / exploratory | registered; A6.3 per-group results descriptive |
| Tag / commits | `prereg-v1-a6` (annotated) on f908374; code 4a0fd71 with fixes fbbeb73 (prep path), ba9689c (test sample), b7782be (table columns); outcome note f58ece1. The fits recorded b7447a0 (`config_fit_*.json`); A6.4 asks that the code be committed **and pushed** before the real run: the remote-tracking log shows b7447a0 pushed at 17:16:15, the first fit started at 17:22:29 (verified, files: `git reflog refs/remotes/origin/main`, `status.json`) |
| Verdict (copied from "A6 outcome", PREREGISTRATION 2071-2100) | **G1: NOT MET.** No accuracy change: d Cu −0.0037 [−0.0103, +0.0029], Zn +0.0008 [−0.0108, +0.0123]; RFE kept 6.9 ± 1.6 (Cu) and 8.1 ± 1.8 (Zn) of the 36 new columns. **G2: NOT MET; NOT EVALUABLE AS INTENDED.** Every masked S2 pixel is stored as 0 (§2.7), so the 12 non-soil columns were 0 for every plot and G2 tested only B + soil-pixel fraction (the one new column RFE kept, in every fit); d Cu −0.0008, Zn −0.0023, intervals include 0. Not a code bug. Per S2 group (descriptive): one-pixel Zn slightly worse with both (+0.014, +0.008; intervals include 0). B stays the main model (A6.3) |

### 9.7 A7: moisture-aware calibration per plot (new, 19 Nov; registered)

**What and why.** Under the Lobell-transfer copies the reference method under-covers the full-mask group and
over-covers the one-pixel group, and M1 did not repair this (PREREGISTRATION A7.0, 2183-2190). A7 tests two
calibrations that use each calibration plot's **own** wet copies instead of index bins, and judges them on a soil
that the calibration never saw. No model is refitted: the missing predictions are made with B's saved inner models.

**Sequence** (each row: verified, files, unless marked).

| Step | When | Code / record | Run folder | What it showed |
|---|---|---|---|---|
| Feasibility check (read-only) | 18 Nov 09:50 | `check_a7_inputs.py`, c2cff66 | `runs/20261118_095030_a7_feasibility_check` (1.2 s) | `results/check.json`: the 75 MARMIT calibration-copy files are complete (reload difference ≤ 3.6e-15); inner units hold calibration-side predictions **as observed only** (`inner_cal_side_conditions` = [""]); **0** Lobell calibration-side keys; 15 full + 75 inner B models saved (27.4 GB); all 4 soils reach all 4 levels. The registration names this **CASE B**: the Lobell (and K-M) predictions on the calibration plots do not exist, but every model is saved, so they can be made by inference (from the docs: PREREGISTRATION 2178-2181) |
| Registration | 18 Nov 11:39 | PREREGISTRATION "Amendment A7", 2173-2345; commit 1070bbb; annotated tag `prereg-v1-a7` (tagger date 11:39:27), on `origin` | – | registered before any A7 code; the draft `docs/A7_DRAFT.md` committed unchanged in the same commit; the six decisions of the user are in the table at 2335-2345 |
| Timing | 18 Nov 11:40 | `time_a7_inference.py`, 0dc2199 | `runs/20261118_114033_a7_timing` (56 s) | RUNS.md row (written from the script's summary): 0.0091 s per prediction, model load 5.7 s; P0 22,512 + P1 360,192 + P2 11,227,860 predictions; projected 7.4 h with 4 workers |
| Code | 18 Nov | `run_v10_a7.py`, `analysis_v10_a7.py`, `tests/test_a7.py`, commit 88d7509 | – | readings of open details written in the analysis docstring (1-42) before any A7 analysis ran |
| Unit tests | 18 Nov 11:49 | `tests/test_a7.py` | `runs/20261118_114942_v10_a7_unit_test` (22 s) | 4/4 passed (log); tests in §1.4 |
| Pre-step smoke | 18 Nov 11:50 | `run_v10_a7.py --units r0f0k0 --limit-te 50` | `runs/20261118_115022_v10_a7_prestep_smoke` (320 s) → `results/v0.10/a7_smoke/` | one inner model, 50 test plots: P0 worst 2.7e-15 (`p0_checks/B__r0f0__inner0__p0.json`), P2 Lobell check 2.7e-15 and array shape (21, 19, 50) (`test_copy_units/…__compound.npz`); code 88d7509, clean |
| **Full pre-step** | 18 Nov 11:56:04 – 14:42:32 | `run_v10_a7.py --out results/v0.10/a7 --log-dir {out} --workers 4` (config recorded git 88d7509: `results/v0.10/a7/meta_prestep_20261118_115605.json`) | `runs/20261118_115604_v10_a7_prestep` (9,988 s = **2.77 h**; the projection was 7.4 h) | P0 75/75 passed, worst **3.6e-15**; P1 75 files; P2 75 files, worst Lobell check **4.4e-15** (read from the 75 `p0_checks/*.json` and the `lob_check_max_abs_diff` of the 75 P2 files for this report) |
| Completeness check | 19 Nov 09:16 | `check_a7_prestep.py`, 5e68f94 | `runs/20261119_091637_v10_a7_prestep_check` (35 s) | `results/check.json`: complete; 75 units; P2 test rows 28,140 = 5 × 5,628 (5 inner models; 5,628 = 3 repeats × 1,876 plots); worst P0 3.6e-15, worst P2 4.4e-15; no STOP file, no stale lock, no worker-log error; wall 2.77 h |
| Permuted-label check | 19 Nov 09:17 | `analysis_v10_a7.py --smoke` (recorded git 5e68f94) | `runs/20261119_091719_v10_a7_smoke_permuted` (64 s) → `results/v0.10/a7/analysis/smoke/20261119_091721/` | `table.md` line 18: A7a **success**, A7b **success** on permuted labels. Diagnostic map of all methods (`report_smoke/20261119_103416/pass_map_all_methods_diagnostic.csv`): reference 4/4 cells, registered M1 4/4, A7a_M 4/4, A7b_M 4/4, plain CV+ 3/4, M1 with I_S2 2/4. See "Why the permuted check is a code check only" below |
| Reporting note | 19 Nov, before the real run | PREREGISTRATION "A7 reporting note", 2347-2363; commit c007c4e | – | rule unchanged; adds interval score / reference, width / as-observed reference and an "over-covered" label (fold 97.5% CI lower bound > 0.95; descriptive) to every verdict |
| **Real run** | 19 Nov 10:30 | `analysis_v10_a7.py --out results/v0.10/a7`, recorded git c007c4e, clean (`meta.json`) | `runs/20261119_103021_v10_a7_rule` (160 s) → `results/v0.10/a7/analysis/rule/20261119_103025/` | verdict in `meta.json`: **A7a partial, A7b partial** |
| Report | 19 Nov 10:34 | `report_v10_a7.py`, d2def40 (recorded d2def40, dirty: S12) | smoke `runs/20261119_103415_v10_a7_report_smoke`; real `runs/20261119_103417_v10_a7_report` → `…/analysis/report/20261119_103419/` | `report.md`, `cell_summary.csv`, `fold_table.csv`, `pass_map_all_methods_diagnostic.csv` |
| Outcome; clarification | 19 Nov | PREREGISTRATION "A7 outcome", 2365-2388 (b0626ed); "Clarification to the A7 outcome", 2390-2398 (9bfd2b0) | – | user's wording; analysis phase closed. The clarification adds that A7b_M meets (a) in 3 of 4 folds in Cu full-mask (A7b 0 of 4) and raises the unit question that 7e8df98 closed (§2.9) |

**Design as coded** (verified, code: `analysis_v10_a7.py` unless stated; registration A7.1–A7.6, 2192-2312).

| Item | Detail | Where |
|---|---|---|
| Folds | 15 outer folds of B (3 repeats × 5); inside each, 4 leave-one-soil-out folds s = 1…4 | `fold_frames (193-253)`, loop over s at 224 |
| Copy set W_s | the 3 saved MARMIT calibration copies (A3.3) + the Lobell copies of the 3 soils other than s at all their levels = 15 copies; copies of soil s never enter a score or an s_wet of fold s (asserted) | `copy_set (86-90)`; assertion in `fold_frames (227)` |
| Reference | Mondrian normalised CV+ by S2 group, β = 0.1 × median as-observed σ̂ | `ref_beta (93-94)`, `ref_interval (97-99)` |
| A7a | per calibration plot, S_i = max over its as-observed state and its 15 copies of \|z − μ_c\| / (σ̂_c + β), each state scaled by its own σ̂; β of the reference; test side as the reference | `a7a_scores (102-104)`, `a7a_interval (107-109)` |
| A7b | σ_tot = √(σ̂² + s_wet²); s_wet = SD with ddof 0 of μ over exactly the 15 copies of the input as presented (calibration: the as-observed plot; test: each inner model's predictions on the test input's own copies, from P2); β = 0.1 × median σ_tot of the calibration plots | `s_wet (112-117)`, `sigma_tot (120-121)`, `a7b_interval (124-127)` |
| Comparators | plain CV+; reference; M1 with I_S2 on W_s (A3.3 form); registered M1 (as observed + 3 MARMIT copies, I_P) | `m1_interval (130-139)`; calls in `fold_frames (239-246)` |
| Sensitivity | A7a_M, A7b_M: W = the 3 MARMIT copies only, one calibration set for all test sets | `copy_set(copies, None)`; `fold_frames (226, 243-244)` |
| Test sets | (i) held-out soil s: its 4 Lobell copies of the test plots; (ii) K-M k1–k4 of the test plots under the calibration set of fold s; (iii) as observed | `fold_frames (233)` |
| Pre-step inputs | P1: 16 Lobell copies of the calibration plots (`run_p1 (148-157)`); P2: 21 inputs (as observed, 16 Lobell, 4 K-M) × 19 copies (3 MARMIT, seed 150000 + 100·r + f, + 16 Lobell) per test plot (`run_p2 (160-191)`) | `run_v10_a7.py` |
| STOP rules | P0: every inner model re-predicts its saved calibration predictions (mg/kg, log μ, log σ̂) to ≤ 1e-12 before P1 / P2 may run; P2: the Lobell copies of the as-observed input must equal the saved `lob_units` to ≤ 1e-12; the analysis refuses to start if any needed P0 file is missing or failed | `run_v10_a7.py:run_p0 (140-145)`, `work (200-246)` (STOP at 219, 231), `run_p2 (178-191)`; `analysis_v10_a7.py:main (383-386)` |
| Fold coverage | coverage pooled over the plots of the S2 group, the 3 repeats and the available levels (each level weighted equally) | docstring (25-27); `summarise (265-304)` |
| 97.5% CI | plot bootstrap within S2 group, 2,000 resamples, seed 130000, percentiles 1.25 and 98.75 (Bonferroni over the 2 methods) | `BOOT_N, BOOT_SEED, CI_PCT (69)`; `boot_ci (142-146)` |
| Rule (a)–(c) | (a) held-out-soil fold coverage: CI contains 0.90 or lies above it (upper bound ≥ 0.90) in ≥ 3 of 4 folds; (b) the same on the K-M copies (mean over k1–k4) under the 4 fold calibration sets; (c) median width / reference ≤ 1.25 on held-out and K-M copies (median over folds). A method succeeds only if all 4 cells (element × S2 group) pass, else "partial" | `FOLDS_NEEDED, WIDTH_MAX (70)`; `pass_map (307-325)`, verdict at 324 |
| Interval score | Gneiting & Raftery 2007, mean in mg/kg | `fold_frames (248-252)` via `conformal.winkler` |
| Invariance check | methods that do not use the held-out soil must give identical intervals in every fold s (asserted) | `main (389-394)` |
| Secondary | reference coverage on as-observed plots by o · I_S2 quintile within each S2 group; Clopper–Pearson 95%, mean of per-repeat bounds | `secondary (328-343)` |
| Reporting-note items | interval score / reference on the same rows; median width / the reference's as-observed width; "over-covered" = fold CI lower bound > 0.95 | `report_v10_a7.py` docstring (10-22), `OVER (41)`, `fold_extras (45-64)` |

**Why the permuted check is a code check only.** With permuted labels there is no signal, so the normalised
methods' σ̂ grows on wet inputs and their intervals widen and over-cover. Coverage holds whatever the labels are, and
rules (a)–(c) have no penalty for over-coverage, so "success" on permuted labels says nothing about the rule (from the
docs: PREREGISTRATION "A7 reporting note", 2350-2354; HANDOFF §6 item 12). What the check did show: the code runs end
to end, and the built-in checks pass (the invariance assertion and, for the reference, a width ratio of exactly 1).

**Result per cell** (90%; verified, files: `rule/20261119_103025/pass_map.csv`, `report/20261119_103419/cell_summary.csv`;
coverage ranges are over the 4 folds; width and interval score are medians over the folds, relative to the reference
on the same copies; "over" lists the over-covered folds, held-out / K-M).

| Cell | A7a: (a), (b), (c) | A7a coverage held-out; width; IS | A7a over | A7b: (a), (b), (c) | A7b coverage held-out; width; IS |
|---|---|---|---|---|---|
| Cu, one-pixel | 4/4, 4/4, 1.14 → **pass** | 0.970–0.984; 1.14; 1.10 | 1–4 / 1–4 | 4/4, 4/4, 0.93 → **pass** | 0.928–0.951; 0.93; 0.97 |
| Cu, full-mask | 4/4, 4/4, **1.42** → fail (c) | 0.964–0.983; 1.42; 1.19 | 1–4 / 1–4 | **0/4, 0/4**, 0.91 → fail (a, b) | 0.815–0.871; 0.91; 1.01 |
| Zn, one-pixel | 4/4, 4/4, 1.09 → **pass** | 0.977–0.988; 1.09; 1.06 | 1–4 / 1–4 | 4/4, 4/4, 0.82 → **pass** | 0.910–0.960; 0.82; 0.92 |
| Zn, full-mask | 4/4, 4/4, **1.70** → fail (c) | 0.937–0.990; 1.70; 1.17 | 1, 2, 4 / 1–4 | **0/4, 0/4**, 0.89 → fail (a, b) | 0.764–0.823; 0.89; 1.03 |

A7b has no over-covered fold. K-M widths agree with the held-out ones to 0.06 or less; K-M interval-score ratios are
1.08 / 1.13 (A7a, Cu one-pixel / full-mask), 1.07 / 1.13 (Zn) and 0.94–1.03 for A7b. **Verdict: A7a partial, A7b
partial**; no success is claimed (`meta.json`; PREREGISTRATION 2371). **Worst held-out fold:** soil 3 (Ustic
Mollisol, §2.9) in 7 of the 8 cells; soil 2 for A7a, Zn one-pixel (`pass_map.csv`, column `worst_fold`).

**Comparators and sensitivity** (diagnostic, not ruled; verified, files: `report/20261119_103419/pass_map_all_methods_diagnostic.csv`,
`cell_summary.csv`).

| Method | Cells meeting (a)–(c) | Note |
|---|---|---|
| Plain CV+ | 0 of 4 | held-out coverage 0.64–0.85 |
| Reference | 2 of 4 (one-pixel) | full-mask fails (b) (Cu) and (a), (b) (Zn); Zn one-pixel over-covered in held-out folds 1, 3, 4 |
| M1 with I_S2 on W_s | 2 of 4 (one-pixel) | Cu full-mask fails (b) (2/4), Zn full-mask fails (a) (2/4) |
| Registered M1 (I_P) | 3 of 4 | fails Zn one-pixel ((a) 1/4); under-covers as-observed one-pixel plots (Cu 0.886, Zn 0.840); uses I_P, which is not validated (§8.3) |
| A7a_M (MARMIT only) | 3 of 4 | fails Zn full-mask width only (1.37) |
| A7b_M (MARMIT only) | 2 of 4 (one-pixel) | Cu full-mask: (a) 3/4, (b) 0/4; Zn full-mask (a) 0/4, (b) 0/4 |

**I_S2 secondary** (descriptive, direction stated in advance; verified, files: `secondary_is2_quintiles.csv`).
Reference coverage on the as-observed plots by quintile 1 (driest) to 5 (wettest), with Clopper–Pearson 95%:

| Group | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| Cu, full-mask (n 300–301) | 0.914 | 0.910 | 0.917 | 0.904 | 0.900 [0.861, 0.932] |
| Zn, full-mask (n 300–301) | 0.929 | 0.942 | 0.922 | 0.914 | **0.848 [0.803, 0.887]** |
| Cu, one-pixel (n 74–75) | 0.884 | 0.898 | 0.883 | 0.929 | 0.973 |
| Zn, one-pixel (n 74–75) | 0.938 | 0.849 | 0.829 | 0.956 | 0.964 |

Zn full-mask falls at the wet end, in the predicted direction; Cu full-mask is flat; the one-pixel bins are too
small to read (95% intervals up to 0.18 wide). I_S2 mixes soil type with moisture across plots, so this stays
descriptive (PREREGISTRATION A7.7, 2313-2321).

**Reading** (from the docs: "A7 outcome", 2386-2388): a coverage–width trade-off. A7a restores coverage in the
full-mask group at a width cost; A7b removes the one-pixel over-coverage at no cost but does not repair the full-mask
group. B stays the main model.

### 9.8 Paper assets: the writing phase (new, 19 Nov)

**What and why.** The main-text tables and figures are made from saved outputs only: no fit, no new analysis. One
script, `hv2bench/scripts/paper_v11.py`, has one stage per item; the launcher `scripts/v11_paper.sh` runs each
stage as its own logged run. Every stage writes a new folder `results/v0.11/paper/<stage>/<timestamp>/` with the
table (CSV, Markdown, LaTeX) or the figure (vector PDF and PNG at 300 dpi), and a `meta.json` that names the git
state and every source folder (`main (778-794)`). Figures use the IEEE widths 3.5 in and 7.16 in, 8 pt text and no
title inside (`mpl (143-152)`, `COL1, COL2`). Code was committed before each run (d7f73de, e9b61cc, cdc621c,
b50e3a5; verified, files: git log and run start times).

**Decisions of the user on the open items** (19 Nov 2026; recorded in `docs/paper_assets.md` §13.1, commit 7373a30;
from the docs):

| # | Item | Decision | As coded |
|---|---|---|---|
| 1 | M-F2 wet copies | regenerate from saved transform and fit parameters, figure only; plot chosen by a fixed rule (the full-mask plot with median dry mean reflectance, repeat 0); re-predict with B and match the saved predictions to ≤ 1e-12, else stop | `stage_mf2 (402-529)`: dry mean = mean of the as-observed PRISMA spectrum over B's 180 input bands; the plot closest to the median over the 1,502 full-mask plots, ties to the lowest index; STOP if the check fails |
| 2 | Lobell spectra in a figure | until the permission holder confirms, panel (b) shows the MARMIT fit error by moisture level, not raw spectra | panel (b) from `lobfit/20261113_094438/a_fit_per_spectrum.csv`; panel (a) shows a HYPERVIEW2 plot × the saved transfer factors (derived, not raw Lobell spectra; whether this is within the permission is still open, HANDOFF §6 item 16) |
| 3 | T24, T27, T28 in M-T3 | rows only if PREREGISTRATION gives a rule and a verdict | T24 and T28 are rows (rule: items 2, 7, 9; verdict A2.1, 249-267); T27 is one "exploratory" row (parameters in item 8, no verdict) |
| 4 | M-T1 rows | "Model B (used in all moisture analyses)" Cu 0.534 / Zn 0.372; "best benchmark configuration (v0.2 in-fold run)" Cu 0.536; v0.4.1 (0.538) to the supplement | `stage_mt1 (167-219)`; stops if B's fold mean ± SD differ from the record or row 1 of T1 is not the v0.2 run |

**Main-text map** (current folders; earlier attempts of mt3, mf1, mf2, mf3, mf4, mf5 are marked "SUPERSEDED" in
RUNS.md; layout only).

| Item | Content | Stage (lines) | Sources (pinned) | Run → output |
|---|---|---|---|---|
| M-T1 | benchmark, condensed: B row + 15 configurations, Cu / Zn nMSE, score, marks, Friedman mean ranks | `mt1` (167-219) | `runs/20261031_150634_phase0_final/tables/table1_main_benchmark.csv`; `runs/20261114_104813_posthoc_friedman_phase0/results/avg_ranks.csv`; `results/v0.8/a3/analysis/tables/20261112_155401/accuracy_folds.csv` | `20261119_230041_v11_paper_mt1` → `mt1/20261119_230050` |
| M-T2 | 90% coverage under moisture, element × S2 group × 6 methods: as observed, held-out-soil range, K-M range, width / ref, interval score / ref, over-covered folds, A7.6 cell verdict | `mt2` (223-281) | `results/v0.10/a7/analysis/report/20261119_103419/cell_summary.csv`; `…/rule/20261119_103025/pass_map.csv` | `20261119_230050_v11_paper_mt2` → `mt2/20261119_230052` |
| M-T3 | 12 registered attempts and ceiling tests, descriptive names, internal ID last, status legend; each computed verdict checked against PREREGISTRATION (STOP if different) | `mt3` (285-398) | `results/v0.5/bottleneck/statistics.csv`, `results/v0.5/robustness/hypotheses.csv`, `results/v0.6/a2/analysis/20261110_232124/`, A5 and A6 `rule_table.csv`, A7 `pass_map.csv`, `results/v0.9/diag_multielement/20261114_152615/step2_oracle_summary.csv` | `20261119_231258_v11_paper_mt3` → `mt3/20261119_231259` |
| M-T4 | A4 Shapley shares, all test plots, Cu / Zn × MARMIT m4 / Lobell 23 vol%; groups with share ≥ 10% in any column (VIS, SWIR-1, S2-VNIR), the other three pooled; whole-spectrum Δ nMSE | `mt4` (655-695), `TOP_SHARE (652)` | `results/v0.8/a4/analysis/shapley/20261113_115607/shapley_mean.csv` (cross-checked with `table_m4.csv`) | `20261119_231300_v11_paper_mt4` → `mt4/20261119_231302` |
| M-F1 | overview diagram: Data → Model B → Moisture copies → Intervals → Evaluation → Outputs; strip of the 9 pre-registration tags (names and dates read from git) | `mf1` (727-771), `tags_from_git (717-724)` | none (design figure); box text in `BOXES (704-715)` | `20261119_231409_v11_paper_mf1` → `mf1/20261119_231410` |
| M-F2 | (a) dry and wet copies of one plot (MARMIT m1–m7, K-M k1–k4, 16 Lobell-transfer copies); (b) MARMIT fit RMSE by moisture level, per soil | `mf2` (402-529) | B r0f1 full unit and model (`results/v0.8/a3/{units, lob_units, models}/B__r0f1__full.*`); `lobfit/20261113_094438/{transfer_factors.npz, a_fit_per_spectrum.csv}`; `simulate.MOISTURE_LEVELS`, `KM_LEVELS` | `20261119_231305_v11_paper_mf2` → `mf2/20261119_231307` |
| M-F3 | hero: coverage vs held-out moisture level, 5 methods × 4 cells (mean of the 4 soils), restyled from `analysis_v10_a7.hero` (346-370) | `mf3` (606-644) | `results/v0.10/a7/analysis/rule/20261119_103025/coverage_cells.csv` | `20261119_231412_v11_paper_mf3` → `mf3/20261119_231413` |
| M-F4 | coverage vs width / reference, held-out soil, 6 methods × 4 cells: median and fold range | `mf4` (533-571) | `report/20261119_103419/fold_table.csv` | `20261119_230302_v11_paper_mf4` → `mf4/20261119_230304` |
| M-F5 | reference coverage by I_S2 quintile per S2 group | `mf5` (575-599) | `rule/20261119_103025/secondary_is2_quintiles.csv` | `20261119_231341_v11_paper_mf5` → `mf5/20261119_231342` |
| M-F6 | sampling-budget curve of B | – (exists) | `results/v0.8/a3/analysis/budget/20261113_094430/fig_budget.png` | `20261113_094429_v08_a3_budget` |

**The M-F2 re-prediction check** (verified, files: `mf2/20261119_231307/check_repredict.csv` and `meta.json`). The
rule picks sample 1141 (repeat-0 fold 1). Model B r0f1 re-predicts 28 regenerated conditions of that plot (as
observed, MARMIT m1–m7, K-M k1–k4, 16 Lobell levels), Cu and Zn, and the largest difference from the saved
predictions is **1.8e-15 mg/kg** (limit 1e-12). The copies are made with the same functions as the saved predictions
(`run_v06_a2._both`, `analysis_v08_a3b.transfer_bundle`). The earlier runs of the stage gave the same check value.

**Moved to the supplement** (from the docs: `docs/paper_assets.md` §13.3): the post-hoc tail diagnostic, the
Shapley bars, the A7 MARMIT-only check and the per-fold A7 tables.

---

## 10. Run system and record keeping

```mermaid
flowchart TD
  A[Write or amend PREREGISTRATION.md<br/>additions only] --> B[Commit, then tag<br/>prereg-v1 ... prereg-v1-a7<br/>push to origin]
  B --> C[Write the analysis code<br/>readings of open details in the module docstring]
  C --> D[Unit tests on synthetic data]
  D --> E[Permuted-label check: --smoke<br/>labels shuffled, repeat 0]
  E --> F[Commit the code]
  F --> G[Real run through scripts/run_hv2bench.py]
  G --> H[runs/timestamp_name/<br/>config, env, log, status, metrics]
  G --> I[results/.../analysis/stage/timestamp/<br/>table.md, CSVs, meta.json]
  H --> J[One line appended to runs/RUNS.md]
  I --> K[Outcome note appended to PREREGISTRATION.md]
  K --> L[docs/HANDOFF.md updated]
```

### 10.1 How a run folder is created and what goes in it

| Step | Detail | Where |
|---|---|---|
| Name | `runs/<YYYYMMDD_HHMMSS>_<name>`; the time is when the wrapper starts; the folder must not exist (`exist_ok=False`) | `scripts/runlog.py:Run.__init__ (63)`, `__enter__ (72)` |
| `config.json` | the wrapper's command line, the purpose text, the resolved child command, the results folder, the working directory | `scripts/run_hv2bench.py:main (65-66)` |
| `env.json` | Python version, platform, processor, GPU name and memory (from `nvidia-smi`), versions of 8 key packages | `runlog.py:_env_info (44-57)`, `KEY_PACKAGES (25)` |
| `log.txt` | everything the child process prints (stdout and stderr merged) | `runlog.py:_Tee (28-41)`; `run_hv2bench.py:main (69-76)` |
| `status.json` | `ok` / `failed` / `interrupted`, start, end, seconds, error text | `runlog.py:Run.__exit__ (84-93)` |
| `metrics.json` | return code, results folder, a leaderboard if the results hold a benchmark `fold_metrics.csv` | `run_hv2bench.py:main (81-99)` |
| Results | by default `runs/<…>/results`; with `--results <folder>` they go to that folder instead (all runs since v0.4 use this) | `run_hv2bench.py:main (61)` |
| `{out}` | every `{out}` in the child command is replaced by the results folder | `run_hv2bench.py:main (63)` |

So for the A3 and A4 work a run folder holds the **record** of the run (command, environment, log, status),
and the numbers are under `results/`. Each analysis stage also writes its own `meta.json` (arguments, git hash,
seeds, thresholds, seconds, result summary) next to its tables (`analysis_v08_a3.py:main (983-989)`), and the
fit stages write a `config_<stage>_<time>_pid<pid>.json` into the results folder (`run_v08_a3.py:main
(282-287)`).

### 10.2 RUNS.md

One Markdown table row per run, six columns: `Started | Name | Status | Purpose | Main result | Folder`. The
row is appended **when the run ends** (`runlog.py:Run.__exit__ (94-102)`). Consequences:

- rows are in order of finishing, not of starting;
- a process that is killed never reaches `__exit__`, so it has no row and no `status.json`; such rows were
  added by hand later (the ten "incomplete, pre-dates RUNS.md logging" rows);
- the "Main result" text is the first of: the reproduction score, the script's own `run_summary.txt`, or the
  best leaderboard row (`run_hv2bench.py:main (83-94)`).

### 10.3 Work sharing, resume and stop

| Mechanism | Detail | Where |
|---|---|---|
| One file per fit ("unit") | a unit that exists is skipped on restart | `run_v08_a3.py:main (291-293)` |
| Lock files | `--claim` creates `<dir>/.locks/<unit>.lock` holding the process id; a lock whose process is gone is taken over | `run_conformal.py:claim (61-81)`, `release (84-85)` |
| Atomic save | write to `<dir>/.tmp/<name>`, then `os.replace` | `run_conformal.py:save_atomic (88-92)` |
| STOP file | any worker stops before its next unit if `<out>/STOP` exists; written when a saved model fails to reproduce its predictions | `run_v08_a3.py:stop (175-177)`, `main (289-290)` |
| Gate | the fit stage refuses to start without `tests/PASS.json` | `run_v08_a3.py:main (277-278)` |
| Workers | 4 processes, each `--n-jobs 6`, joblib backend `threading`, started 15–20 s apart | `scripts/v08_a3.sh` |

### 10.4 "Latest folder" lookups and the duplicate-folder issue

Analysis stages write to `<out>/analysis/<stage>/<timestamp>/` and never overwrite (`mkdir(exist_ok=False)`).
Some later stages read an earlier stage's output by taking the **last folder in sorted order**:

| Reader | Reads the latest folder of | Where |
|---|---|---|
| `stage_lobell` (check) | `coverage`, `calib` | `analysis_v08_a3b.py (794)` |
| `check_obs` (lobdesc, elob) | the stage it is given | `analysis_v08_a3b.py (928)` |
| `stage_elob` | `calib` | `analysis_v08_a3b.py (1068)` |
| `stage_lobboot` | `lobell`, `lobdesc` | `analysis_v08_a3b.py (1265, 1298)` |
| `stage_top3` | `reliance` | `analysis_v08_a37.py (326)` |
| `stage_shapley` (agreement check) | `reliance` | `analysis_v08_a4.py (235)` |
| **(new)** `check_b_accuracy` (A5 rule; A6 rule through the import) | A3 `tables` | `analysis_v09_a5.py (187)`; called by `analysis_v09_a6.py:stage_rule (188)` |
| **(new)** `check_b_lobboot` (A5 secondary) | A3 `lobboot` | `analysis_v09_a5.py (369)` |

The three new readers are checks, not inputs: they compare B's recomputed numbers with the stored table and stop
on any difference larger than 1e-9, and they print the folder they read into `table.md`.

**(new, 19 Nov)** The A7 and paper code adds no "latest folder" reader. `run_v10_a7.py` and `analysis_v10_a7.py`
read fixed folders (`results/v0.8/a3/{units, calib_units, lob_units, models}` and `--out`); `report_v10_a7.py` takes
the analysis folder as a required argument (`--analysis`); `paper_v11.py` pins every source folder in module
constants (`PHASE0 … S2_ZERO (76-90)`, `SHAPLEY (648)`) (verified, code: no `sorted(...glob)` lookup of dated
folders in these files). Pinning by constant is safe but is another case of S3.

After the deviation-6 re-runs of 13 Nov, `budget`, `lobfit`, `lobell` and `top3` each have two dated folders.
The re-run copies were shown to be byte-identical in their data tables, so today both give the same numbers.
The risk is for the future: any new run of `lobell` would become "the latest" for `lobboot` without any message.
The folder actually read is recorded in the reader's output text, not pinned by an argument.

### 10.5 Pre-registration tags

| Tag | Commit | Date | Type | Registers |
|---|---|---|---|---|
| `prereg-v1` | aeca577 | 2026-11-04 | annotated | items 1–12 |
| `prereg-v1-a1` | f41e4f6 | 2026-11-07 | annotated | A1 |
| `prereg-v1-a2` | e82204b | 2026-11-10 | annotated | A2 |
| `prereg-v1-a3` | 37191c1 | 2026-11-12 | annotated | A3 |
| `prereg-v1-a3-elob` | 50bd0c6 | 2026-11-13 | lightweight | E_Lob cell layout |
| `prereg-v1-a4` | 29d62e2 | 2026-11-13 | lightweight | A4 |
| `prereg-v1-a5` **(new)** | 58c33e1 | 2026-11-16 (tagger date 10:59:05) | annotated | A5 (registered before any A5 code) |
| `prereg-v1-a6` **(new)** | f908374 | 2026-11-16 (tagger date 16:29:04) | annotated | A6 (registered before any A6 code) |
| `prereg-v1-a7` **(new, 19 Nov)** | 1070bbb | 2026-11-18 (tagger date 11:39:27) | annotated | A7 (registered before any A7 code) |

Commits and dates verified with `git log -1 <tag>`; tag types of the first six from PREREGISTRATION.md ("Tags"
paragraph of "A3 outcome, part 2"); the types and tagger dates of `-a5`, `-a6` and `-a7` verified with `git cat-file
-t` and `git for-each-ref` (verified, files). **Remote (since 2026-11-16):** all nine tags are on `origin`
(`git ls-remote --tags origin` lists 16 refs = 7 annotated tags with their peeled commits + 2 lightweight tags;
verified, files; §15.1). Before 16 Nov there was no remote and the tags were local, which is what the earlier notes
describe. The file is changed by additions only; outcome notes and the tag-slip note are appended sections. Outcome
notes since the first audit: "Gap closure, 14 Nov 2026" (6f1bf79, before `3457d8c`), "A5 outcome" (5d3be3c), "A6
outcome" (f58ece1); since `993e582`: "Record corrections (17 Nov 2026)" and its addendum of 18 Nov (44cc9dc,
f6cc7a2), "A7 reporting note" (c007c4e, before the real run), "A7 outcome" (b0626ed), "Clarification to the A7
outcome" (9bfd2b0) and "Units resolved" (7e8df98). PREREGISTRATION.md has 2,403 lines at `02938b0`.

### 10.6 Permuted-label ("smoke") checks, unit tests, comparison scripts

| Check | What it does | Where |
|---|---|---|
| Permuted-label check | `--smoke` shuffles the label rows with `default_rng(12345)` and uses repeat 0 only; the stage runs on the real units but the numbers mean nothing; output goes to a separate `*_smoke_analysis` folder and every table says so | `analysis_v08_a3.py:setup (178-181)`; launchers' `smoke` case |
| Synthetic-data smoke test | an older meaning of "smoke": the pipeline run on fake data from `tools/make_synthetic.py` (`hv2_smoke`, `v08_a3_smoke` with `run_v08_a3.py --smoke`) | `run_v08_a3.py:main (262-263, 275-276)` |
| Unit tests | plain scripts, `python hv2bench/tests/test_x.py`, exit code 0 = pass; pytest is not installed | §1.4 |
| Exact-match test | Cu-and-Zn-only refit vs saved six-element unit, max difference ≤ 1e-9 mg/kg under all 12 conditions | `run_v08_a3.py:compare (181-186)`, `check (192-236)` |
| Saved-model check | every saved model is reloaded and must reproduce its stored predictions (≤ 1e-9 mg/kg); repeated in every later prediction stage | `run_v08_a3.py:run_unit (165-171)`; `analysis_v08_a3.py:stage_calpred (646-650)`; `analysis_v08_a3b.py:stage_lobpred (578-582)`; `analysis_v08_a37.py:stage_pred (177-182)`; `analysis_v08_a4.py:stage_pred (155-160)` |
| Reproduce-the-published-table checks | new code is first run on the v0.4.1 units and must give the published numbers (≤ 1e-9) | `analysis_v08_a3.py:stage_coverage (386-397)`; `analysis_v08_a3b.py:stage_budget (175-190)` |
| Byte-identity comparison | two output folders compared file by file: SHA-256, largest absolute and relative difference of numeric cells | `compare_outputs.py:compare_file`, `main (83)`; launcher `scripts/v08_dev6.sh` |
| **(new)** Equivalence test before a candidate refit | the candidate with its change switched off must reproduce B's saved r0f0 full unit (≤ 1e-9 mg/kg); writes `tests/PASS.json` or `FAIL.json`; the `fit` stage refuses to start without PASS | `run_v09_a5.py:check (163-208)`, `main (245-246)`; `run_v09_a6.py:check (139-184)`, `main (220-221)` |
| **(new)** Real-run guards | the real fits refuse other tree counts than 5,000 / 1,000; a smoke run must write to a folder whose name contains "smoke", and the analyses refuse to mix smoke and real units | `run_v09_a5.py:main (227-232)`; `run_v09_a6.py:main (202-207)`; `analysis_v09_a5.py:main (457-458)`, `load_fold (143-144)`; `analysis_v09_a6.py:main (245-246)`, `load_full (91-92)` |
| **(new, 19 Nov)** A7 inference checks | P0 reload check (≤ 1e-12) before any Lobell inference, P2 check against the saved `lob_units` (≤ 1e-12), STOP file; the analysis refuses to start without passed P0 files and asserts that the fold-independent methods give identical intervals in every held-out-soil fold | `run_v10_a7.py:run_p0 (140-145)`, `work (200-246)`, `run_p2 (178-191)`; `analysis_v10_a7.py:main (383-386, 389-394)` (§9.7) |
| **(new, 19 Nov)** Completeness check of a long inference job | file counts, shapes, NaN, IDs, STOP file, stale locks, worker-log errors, worst differences, wall time | `check_a7_prestep.py:main (31-104)` |
| **(new, 19 Nov)** Re-prediction check for a regenerated figure | wet copies rebuilt for M-F2 are re-predicted with B and must match the saved predictions to ≤ 1e-12 mg/kg, else STOP and no figure | `paper_v11.py:stage_mf2 (402-529)` (§9.8) |

---

## 11. How to reproduce each main result

Run from the project root in Git Bash. Times are the recorded `seconds` of the runs' `status.json` on this PC
(Windows 11, Intel CPU, RTX 4060). For stages with four workers the time is the longest worker, which is the
wall-clock time.

**Read before running anything.** The standing rule is "no refits" (HANDOFF §10). The fit launchers skip every
unit that already exists in `results/v0.8/a3/units/`, so running them again today does nothing. A true
reproduction of a fit needs a separate output folder and the user's approval. The analysis stages never refit;
each call writes a new dated folder.

| Result | Command(s) | Time on this PC | Folder to pin |
|---|---|---|---|
| Phase-0 benchmark fits | the exact command of each source run is in `runs/<folder>/config.json` (`resolved_command`); the 12 folders are listed in `scripts/phase0_final_config.json` | classical 17.0 h; tuned classical 6.8 h; in-fold winner 2.4 h; deep 0.7 h; tuned deep 5.4 h; tuned Mamba 3.0 h (WSL) | the 12 run folders |
| Phase-0 final tables | `.venv/Scripts/python.exe scripts/build_phase0_final.py --config scripts/phase0_final_config.json` (inside a logged run) | < 1 min | `runs/20261031_150634_phase0_final` |
| Intervals of the v0.4.1 winner | `scripts/v04_orchestrate.ps1` (3 workers + assembly) | about 10.7 h (second, seeded-PCA round) | `results/v0.4/conformal/` |
| A2 pilot, A2.3, A2.8 | `bash scripts/v06_a2.sh` | 6.8 h fits + < 1 min analysis | `results/v0.6/a2/analysis/20261110_232124` |
| v0.7 per-group table | `bash scripts/v07_check.sh CONF conformal_groups "<purpose>"` | seconds | `results/v0.7/conformal_groups/20261111_115545` |
| Exact-match tests | `bash scripts/v08_a3.sh test` | 8.4 min + check | `results/v0.8/a3/tests/` |
| **B refit + three comparison models** | `bash scripts/v08_a3.sh fit` | **3.0 h** (4 workers) | `results/v0.8/a3/units`, `models` |
| A3.0 (f), A3.8 (a) | `bash scripts/v08_a3_analysis.sh tables` | seconds | `…/analysis/tables/20261112_155401` |
| A3.1 | `bash scripts/v08_a3_analysis.sh coverage` | 0.6 min | `…/analysis/coverage/20261112_155404` |
| A3.2 V1, V2 | `bash scripts/v08_a3_analysis.sh index` | seconds | `…/analysis/index/20261112_155439` |
| A3.3 / A3.4 on E_KM | `bash scripts/v08_a3_analysis.sh smoke`, then `calpred`, then `calib` | 4.7 min + 1.0 min | `…/analysis/calib/20261112_155821` |
| A3.0 (h) budget | `bash scripts/v08_a3b.sh smoke budget`, then `bash scripts/v08_a3b.sh budget` | 0.1 min | `…/analysis/budget/20261113_094430` |
| A3.5 (a), V3 | `bash scripts/v08_a3b.sh lobfit` | 0.1 min | `…/analysis/lobfit/20261113_094438` |
| A3.5 (b), (c) | `bash scripts/v08_a3b.sh lobpred`, then `lobell` | 13.8 min + 2.0 min | `…/analysis/lobell/20261113_095915` |
| A3.5 follow-ups | `bash scripts/v08_a3b.sh lobdesc`, `lobboot`, `bands` | 1.9, 0.1, 0.1 min | `…/lobdesc/20261113_102420`, `lobboot/20261113_105619`, `bands/20261113_102615` |
| A3.3 / A3.4 on E_Lob | `bash scripts/v08_a3b.sh smoke elob`, then `bash scripts/v08_a3b.sh elob` | 1.4 min | `…/analysis/elob/20261113_102254` |
| A3.6 join check | `bash scripts/v08_a36.sh hash`, `inventory`, `join` | 0.2 min | `results/v0.8/a36/analysis/join/20261113_161315` |
| A3.7 | `bash scripts/v08_a37.sh pred`, `smoke`, `reliance`, `top3` | 7.0 min + seconds | `…/analysis/reliance/20261113_110119`, `top3/20261113_111513` |
| A4 | `bash scripts/v08_a4.sh test`, `pred`, `smoke`, `shapley` | 6.3 min + seconds | `results/v0.8/a4/analysis/shapley/20261113_115607` |
| Post-hoc diagnostic | `bash scripts/v08_a3b.sh smoke diag`, then `bash scripts/v08_a3b.sh diag` | 0.1 min | `…/analysis/diag/20261113_120445` |
| Post-hoc Friedman | `bash scripts/posthoc_friedman.sh` | 0.1 min | `runs/20261114_104813_posthoc_friedman_phase0/results` |
| **(new)** Multi-element diagnostic | `bash scripts/v09_diag_multielement.sh smoke`, then `run` | 5 s + 9 s | `results/v0.9/diag_multielement/20261114_152615` |
| **(new)** A5 unit tests | `bash scripts/v09_a5.sh unit` | 32 s | `runs/20261116_112608_v09_a5_unit_test` |
| **(new)** A5.6 equivalence | `bash scripts/v09_a5.sh test` (fit, then check) | 3.5 min + 2 s | `results/v0.9/a5/tests/PASS.json` |
| **(new)** A5 permuted-label check | `bash scripts/v09_a5.sh smoke` | 13.3 min + seconds | `results/v0.9/a5_smoke/` (code check only) |
| **(new)** A5 fits (F1, F2) | `bash scripts/v09_a5.sh fit` (needs PASS) | **3.0 h** (4 workers; longest 10,908 s) | `results/v0.9/a5/units`, `models` |
| **(new)** A5.3 rule and A5.4 tables | `bash scripts/v09_a5.sh analysis` | 19 s + 69 s | `results/v0.9/a5/analysis/rule/20261116_144952`, `secondary/20261116_145004` |
| **(new)** A6 feature cache | `bash scripts/v09_a6.sh prep` (never overwrites an existing cache) | 2 s | `data/features/hv2bench/train_s2_within.npz`; checks in `runs/20261116_170611_v09_a6_prep/results` |
| **(new)** A6 unit tests | `bash scripts/v09_a6.sh unit` | 10 s | `runs/20261116_170630_v09_a6_unit_test` |
| **(new)** A6.4 equivalence | `bash scripts/v09_a6.sh test` | 5.4 min + 2 s | `results/v0.9/a6/tests/PASS.json` |
| **(new)** A6 permuted-label check | `bash scripts/v09_a6.sh smoke` | 3.1 min + 2 s | `results/v0.9/a6_smoke/` (code check only) |
| **(new)** A6 fits (G1, G2) | `bash scripts/v09_a6.sh fit` (needs PASS) | **0.95 h** (4 workers; longest 3,420 s) | `results/v0.9/a6/units`, `models` |
| **(new)** A6.2 rule and A6.3 tables | `bash scripts/v09_a6.sh analysis` | 2 s | `results/v0.9/a6/analysis/rule/20261116_181942` |
| **(new)** S2 mask-zero check | `.venv/Scripts/python.exe scripts/run_hv2bench.py --name a6_s2_mask_zero_check --purpose "<text>" -- hv2bench/scripts/check_s2_mask_zeros.py --data-dir data/HYPERVIEW2 --split train --out {out}` (exact command in the run's `config.json`) | 1.5 s | `runs/20261117_094825_a6_s2_mask_zero_check/results` |

| **(new, 19 Nov)** A7 feasibility check | `.venv/Scripts/python.exe scripts/run_hv2bench.py --name a7_feasibility_check --purpose "<text>" -- hv2bench/scripts/check_a7_inputs.py …` (exact command in the run's `config.json`) | 1.2 s | `runs/20261118_095030_a7_feasibility_check/results` |
| **(new, 19 Nov)** A7 unit tests | `… run_hv2bench.py --name v10_a7_unit_test … -- hv2bench/tests/test_a7.py` | 22 s | `runs/20261118_114942_v10_a7_unit_test` |
| **(new, 19 Nov)** A7 pre-step (P0, P1, P2) | `… run_hv2bench.py --name v10_a7_prestep … -- hv2bench/scripts/run_v10_a7.py --out results/v0.10/a7 --log-dir {out} --workers 4` (resumable: finished files are skipped) | **2.77 h** (4 workers) | `results/v0.10/a7/{p0_checks, lob_cal_units, test_copy_units}` |
| **(new, 19 Nov)** A7 pre-step completeness check | `… -- hv2bench/scripts/check_a7_prestep.py --pre results/v0.10/a7 --run runs/20261118_115604_v10_a7_prestep --out {out}` | 35 s | `runs/20261119_091637_v10_a7_prestep_check/results` |
| **(new, 19 Nov)** A7 permuted-label check | `… -- hv2bench/scripts/analysis_v10_a7.py --out results/v0.10/a7 --smoke` | 64 s | `results/v0.10/a7/analysis/smoke/20261119_091721` (code check only) |
| **(new, 19 Nov)** A7 rule (real run) | `… -- hv2bench/scripts/analysis_v10_a7.py --out results/v0.10/a7` | 160 s | `results/v0.10/a7/analysis/rule/20261119_103025` |
| **(new, 19 Nov)** A7 reporting items | `… -- hv2bench/scripts/report_v10_a7.py --analysis results/v0.10/a7/analysis/rule/20261119_103025 --out results/v0.10/a7/analysis/report` | 3 s | `results/v0.10/a7/analysis/report/20261119_103419` |
| **(new, 19 Nov)** Paper tables and figures | `bash scripts/v11_paper.sh <stage>` or `all` (stages `mt1`–`mt4`, `mf1`–`mf5`) | ≤ 2 s per stage; `mf2` about 30 s (loads one saved model) | `results/v0.11/paper/<stage>/<timestamp>` (§9.8) |

A7 needs no refit: the pre-step only predicts with saved models, and a rerun into the same folder skips every
finished file. A rerun of the analysis or report writes a new dated folder.

As for A3, the A5 and A6 fit launchers skip every unit already on disk, so running them again today does nothing;
a true reproduction needs a new output folder and the user's approval. Times are the `seconds` of each run's
`status.json` (verified, files).

Notes:

- All launchers set `PYTHONIOENCODING=utf-8` and use `.venv/Scripts/python.exe`.
- Needed inputs that are not in git: `data/HYPERVIEW2`, `data/features/hv2bench`, `data/literature/water_optics`,
  `data/Lobell_2002`, `data/Sentinel2_SRF`, and for the analyses the 34 GB of saved B models. A5 and A6 add
  `results/v0.9/a5/models` (53 GiB) and `results/v0.9/a6/models` (11 GiB) (verified, files: `du -sh`).
- A re-run of an analysis stage creates a second dated folder (§10.4). To compare it with the pinned one, use
  `hv2bench/scripts/compare_outputs.py --pair <name>=<old>::<new> --out <folder>`.
- The usage line printed by `scripts/v08_a3b.sh` for a wrong argument lists only `budget|lobfit|lobpred|lobell|smoke`;
  the stages `lobdesc`, `elob`, `bands`, `lobboot` and `diag` are accepted too (the `case` branch above it).

---

## 12. Spaces and units

Every row was checked in the code at the cited line. "log" means the natural logarithm of the value in mg/kg.

| Quantity | Space / unit | Where (verified, code) |
|---|---|---|
| Labels in `train_gt.csv`, `Bundle.y` | mg/kg | `data.py:load_bundle (130)` |
| Reflectance (PRISMA, S2) | fraction 0–1 | `data.py:_plot_features (30)` |
| HySpex reflectance | stored × 10⁴, scaled to 0–1 on load | `data.py:SENSORS (19)` |
| Training target of B's trees; band-pick correlation; RFE; k choice; grid search | mg/kg (no log) | `models_classical.py:fit_infold (434, 439, 442-458)` |
| B's point prediction (`raw`) | mg/kg | `conformal.py:base_outputs (226-230)` |
| nMSE, RMSE, MAE, R², RPIQ | mg/kg | `metrics.py:element_metrics (12-25)`; `analysis_v08_a3.py:nmse (121-122)` |
| A3.0 (f) accuracy; A3.8 (a) moisture change | nMSE in mg/kg | `analysis_v08_a3.py:stage_tables (228-249)` |
| Target-space prediction μ | log (of the mg/kg prediction, floored at 1e-12) | `conformal.py:base_outputs (231)` |
| σ̂ (per-tree SD) | log (each tree's prediction is logged first) | `conformal.py:base_outputs (237-238)` |
| Tree quantiles (method `none`) | log | `conformal.py:base_outputs (239-240)` |
| Conformal residuals R, normalised scores, β | log (scores are unitless ratios of log quantities) | `analysis_v08_a3.py:coverage_frames (372-374)`, `four_methods (355-356)` |
| Interval bounds `lo_z`, `hi_z` | log | `analysis_v08_a3.py:frame (210-211)` |
| Coverage | computed in log; identical in mg/kg because exp keeps order | `analysis_v08_a3.py:frame (211)`; v0.4 code also stores `cov_mgkg`, `conformal.py:interval_metrics (186)` |
| Interval width in the A3.1, A3.3 and E_Lob tables | **mg/kg** (`exp(hi) − exp(lo)`) | `analysis_v08_a3.py:frame (208-209)`, `pool (148)` |
| Interval width in A3.5 (c) | **log** (`hi_z − lo_z`); the transfer file also stores the mg/kg width | `analysis_v08_a3b.py:stage_lobell (779, 788, 805-811)` |
| M2 regression of log(score) on o·I_P | log of a unitless score | `analysis_v08_a3.py:calib_fold (746-749)` |
| A3.4 covered / not covered | log scores against the log-space quantile | `analysis_v08_a3.py:calib_fold (753-755)` |
| Budget-curve error | **log** ((z − μ)²) | `run_budget.py:rankings (54)` |
| A3.5 (b) drift D | difference of log predictions, shown as percent `100·(exp(D) − 1)` | `analysis_v08_a3b.py:stage_lobell (700, 704, 708)` |
| A3.7 importance and Δ nMSE | mg/kg | `analysis_v08_a37.py:stage_reliance` (uses the mg/kg predictions `P`) |
| A3.7 "change in prediction" | log | `analysis_v08_a37.py:stage_reliance (205)` |
| A4 coalition value v, Shapley φ | nMSE in mg/kg; shares from SSE in (mg/kg)² | `analysis_v08_a4.py:stage_shapley (199-207)` |
| Post-hoc diagnostic residual, scale, score | log | `analysis_v08_a3b.py:stage_diag (1380, 1390)` |
| MARMIT film thickness L | mm (converted to cm inside) | `simulate.py:marmit (98)` |
| MARMIT coverage ε | fraction 0–1 | `simulate.py:marmit (100)` |
| Water absorption α | 1/cm | `simulate.py:water_tables (52)` |
| Kubelka–Munk w | cm | `simulate.py:km_wet (134-143)` |
| Laboratory moisture SMC | vol% (column `SMCv`; volumetric, confirmed 19 Nov from the workbook's own definition, §2.9) | `analysis_v08_a3b.py:lob_data (263)`; relation to `SMCg` checked in `stage_lobfit (402)` |
| Transfer-fit rate c | per vol% | `analysis_v08_a3b.py:C_GRID (100)` |
| Moisture indices | unitless (ratio of reflectances) | `analysis_v08_a3.py:idx_from (469-473)` |
| Wavelengths | nm | `data.py:load_wavelengths (57-60)` |
| Generic benchmark models: ridge, PLSR, SVR | trained on log (Cu, Zn, Fe, S) then z-scored labels; predictions back-transformed and clipped to the training range | `models_classical.py:TargetTransform (31-55)`, `SPECS (115-122)` |
| Generic benchmark models: RF, ExtraTrees, boosting | trained on raw mg/kg (`log=False`, `standardize_y=False`), still clipped to the training range | `models_classical.py:SPECS (123-139)` |
| **(new)** F1, F2, G1, G2 training target, predictions | mg/kg (B's `fit_infold`, no log) | `models_classical.py:fit_infold (434)`; `run_v09_a5.py:run_unit (121-131)`; `run_v09_a6.py:run_unit (102-103)` |
| **(new)** F2 block-PCA components | reflectance, centred, not scaled (as B's PRISMA PCA) | `models_classical.py:fit_transformers (401-402)` |
| **(new)** G1 columns (SD, P25, P75) | S2 reflectance, fraction 0–1; appended unscaled | `data.py:s2_within_plot (159-165)`; `models_classical.py:design (418)` |
| **(new)** G2 columns | non-soil mean: S2 reflectance (0 in this dataset, §2.7); soil-pixel fraction: unitless 0–1 | `data.py:s2_within_plot (166-168)` |
| **(new)** A5 damage D, D_KM, D_Lob, ΔD | difference of nMSE values computed in mg/kg | `analysis_v09_a5.py:fold_nmse (159-171)`, `damages (174-183)` |
| **(new)** A5 reduction R and its interval | unitless ratio of mean damages | `analysis_v09_a5.py:rule_table (211, 215-216)` |
| **(new)** A5.4 coverage, interval bounds | intervals built in log (A3 code path); coverage the same in mg/kg; widths in mg/kg (`frame`) | `analysis_v09_a5.py:ref_frames (303-320)`, `boot_cells (362)` |
| **(new)** A6 fold nMSE, d, per-S2-group nMSE | mg/kg; per group, MSE over the group's test plots / mean squared distance of those labels from the whole training-fold mean | `analysis_v09_a6.py:fold_table (107-111)` |
| **(new)** Multi-element oracle nMSE; B nMSE beside it | mg/kg | `diag_multielement.py:main (157-167)` |
| **(new)** Multi-element step-3 residual | mg/kg (observed − predicted); the CSV also holds the log residual `log y − μ` | `diag_multielement.py:main (161-162)` |
| **(new)** Multi-element label correlations | mg/kg (Spearman, Pearson) and log–log (Pearson) | `diag_multielement.py:main (132-135)` |
| **(new)** Mask-zero check | raw stored values compared with 0 (no scaling; for S2 the scale is 1.0 anyway, `data.py:SENSORS (16-20)`) | `check_s2_mask_zeros.py:scan (29-33)` |
| **(new, 19 Nov)** A7 pre-step outputs | `raw` mg/kg; `mu` and `sd` log (as `conformal.base_outputs`) | `run_v10_a7.py:outputs (129-132)`, docstring (6-19) |
| **(new, 19 Nov)** A7a scores, A7b s_wet and σ_tot, β | log (s_wet = SD of log predictions; scores are unitless ratios of log quantities) | `analysis_v10_a7.py:a7a_scores (102-104)`, `s_wet (112-117)`, `sigma_tot (120-121)` |
| **(new, 19 Nov)** A7 coverage | computed in log, the same in mg/kg | `analysis_v10_a7.py:fold_frames (248-251)` |
| **(new, 19 Nov)** A7 widths and interval score | mg/kg (`exp(hi) − exp(lo)`; Gneiting–Raftery score of the mg/kg bounds); the ratios to the reference are unitless | `analysis_v10_a7.py:fold_frames (248-252)`; `report_v10_a7.py:fold_extras (45-64)` |
| **(new, 19 Nov)** Paper tables | as their sources (nMSE in mg/kg; coverage; width ratios unitless; Shapley shares in % of the SSE change in (mg/kg)²) | `paper_v11.py` stages (§9.8) |

**Check against HANDOFF.md §4.** The table "Which space each quantity of B uses" in HANDOFF has seven rows with
13 `file:line` citations. All 13 were opened and each supports its row. One addition from this audit: the
A3.5 (c) transfer output stores widths in both spaces (`width_z` and `width_mgkg`), and the summary ratios use
the log width.

---

## 13. Discrepancies and risks

Reported only. Nothing was changed, and none of these is resolved here.

**Status column (added 2026-11-17).** Each earlier item is marked **fixed** (with the commit), **still open**, or
**no longer relevant**, as checked at commit `993e582`. Items D15–D19 and S12–S14 are new. Counts: fixed 1 (D3);
no longer relevant 2 (D7, D8: declared deviations); still open 33 of the 36 earlier items; new 8.

**Status update (2026-11-17, documentation-only commit after `2d9268c`; nothing run).** Fixed in documents: D1, D2,
D4, D10, D11 (earlier items) and D15, D16, D17, D18 (new items), in docs/HANDOFF.md, CLAUDE.md and a
"Record corrections (17 Nov 2026)" note at the end of PREREGISTRATION.md (additions only). The §0 summary and the
glossary now state B's band removal as 44 + 6 = 50 removed, 180 kept. Counts now: earlier items fixed 6 (D1, D2, D3,
D4, D10, D11), no longer relevant 2, still open 28 of 36; new items fixed 4 (D15–D18), still open 4 (D19, S12–S14).

**Status update (2026-11-18, documentation only; nothing run).** D2 also stated in hv2bench/README.md; D4 gets B's own
row in a PREREGISTRATION addendum (18 Nov 2026); §0 and the glossary state B's 50 removed bands as the union of 44
and 30 (overlap 24); D12 documented under CLAUDE.md rule 12; D19 marked STALE in both paper files (rewrite open).
Counts now: earlier items fixed 7 (D1–D4, D10–D12), no longer relevant 2, still open 27 of 36; new items fixed 4,
marked 1 (D19), still open 3 (S12–S14). `__version__` stays "0.6.0.dev0" (D5; to be fixed at the Zenodo release).

**Status update (2026-11-19, this update; documentation only, nothing run).** What the two documentation commits of
18 Nov closed (verified, files: `git show --stat`): **f6cc7a2** finished D4 (B's own row Cu 0.534, Zn 0.372 in the
PREREGISTRATION addendum of 18 Nov) and added the D2 statement to `hv2bench/README.md` (374 = 368 + 6); **05a7adb**
closed D12 (note under CLAUDE.md rule 12) and marked D19 (a "STALE" first line in `docs/paper/methods.tex` and
`spaces_table.tex`). On 19 Nov the last open part of D4, the wording of the M-T1 rows, was decided by the user and
applied (§9.8), so D4 is fully closed. No item was reopened. D13 gained one more manual edit (nine existing rows
prefixed "SUPERSEDED by …" on 19 Nov), and S12 gained three more cases (A7 pre-step, permuted check, report). New in
this update: D20, D21 (documents vs files) and S15 (values typed into the paper code).

Counts now: earlier 36 items: fixed 7 (D1–D4, D10–D12), no longer relevant 2 (D7, D8), still open 27; items added
17 Nov: fixed 4 (D15–D18), marked 1 (D19), still open 3 (S12–S14); items added 19 Nov: 3, all open.

**Open items on 2026-11-19** (D-numbers kept; details in the tables below):

| Group | Still open | Fixed or closed | Note |
|---|---|---|---|
| Documents vs code or files (D) | D5, D6, D9, D13, D14, D19 (marked, rewrite open), **D20**, **D21** | D1, D2, D3, D4, D10, D11, D12, D15, D16, D17, D18; D7, D8 no longer relevant | D19's rewrite is the paper's Methods section, now in the writing phase |
| Silent defaults and hard-coded values (S) | S1–S14, **S15** | – | S3 and S12 extended on 19 Nov |
| Nondeterminism (N) | N1–N5 | – | A7 used inference only; its checks matched to ≤ 4.4e-15 |
| Dependencies (P) | P1–P6 | – | A7 and the paper code needed no new package (`requirements.txt` unchanged since `3457d8c`) |

### 13.1 The v0.7 per-group table: Cu and Zn both show 0.891 [0.855, 0.921]

**Finding: not a copy error. The two cells are different numbers that agree to three decimals.**

Trace (verified, data):

1. The cells are in `results/v0.7/conformal_groups/20261111_115545/table.md`, lines 16 (Cu) and 24 (Zn):
   normalised CV+, 90%, S2 one-pixel group.
2. They are formatted by `analysis_v07.py:wide_table (112-125)` from `coverage_mean.csv`, which holds
   (rows 57 and 81):

   | Element | Coverage | CI low | CI high | Mean width (mg/kg) |
   |---|---|---|---|---|
   | Cu | 0.8912655971479501 | 0.855232302850569 | 0.9209362967942397 | 1.007 |
   | Zn | 0.8912655971479501 | 0.8552480858076615 | 0.9209200208973929 | 3.302 |

3. `coverage_mean.csv` is the mean over repeats (`mean_over_repeats (96-106)`) of `coverage_per_repeat.csv`:

   | Repeat | Cu covered / 374 | Zn covered / 374 |
   |---|---|---|
   | 0 | 331 | 337 |
   | 1 | 335 | 333 |
   | 2 | 334 | 330 |
   | Sum | **1,000** | **1,000** |

4. The same counts come out of `results/v0.4/conformal/intervals.parquet` when the coverage is recomputed from
   the saved interval bounds (read-only check for this report). The Cu and Zn intervals are different arrays,
   and the two elements disagree on whether a plot is covered for 62, 64 and 66 plots in repeats 0, 1 and 2.
5. The same per-repeat rows are in the published `results/v0.4/conformal/pooled_coverage.csv`, and
   `check_conf (133-139)` compares against that file (reported largest difference about 1e-16).

So both elements have exactly 1,000 covered one-pixel plots out of 3 × 374 = 1,122, by coincidence. The mean
coverage is therefore identical (1000/1122 = 0.89127). The interval bounds differ from the fifth decimal on,
because the per-repeat counts differ. The widths in the same rows differ (1.01 vs 3.30 mg/kg), which also rules
out a copied row.

### 13.2 Documents vs code or files

| # | What the documents say | What the code or files show | Evidence | Status on 2026-11-17 (19 Nov changes marked) |
|---|---|---|---|---|
| D1 | HANDOFF §4: the B refit saved "106 joblib files" | `results/v0.8/a3/models/` holds 105 `.joblib` files: 90 for B and 15 for the repeat-0 comparison models. That is what `run_v08_a3.py:fit_units (84-88)` and `saves_model (103-104)` produce | verified (files) | **fixed** 17 Nov 2026 (HANDOFF §4 now says 105: 90 for B, 15 comparison models) |
| D2 | "S2 one-pixel plots (374)" (HANDOFF §2; PREREGISTRATION item 4) | the rule is `n_soil_s2 <= 2` (`data.py:89`): 368 plots with one soil pixel and 6 with two | verified (data) | **fixed** in HANDOFF §2 on 17 Nov 2026 (at most 2 S2 soil pixels: 368 + 6); README `Subsets` row added 18 Nov 2026 (374 = 368 + 6); CLAUDE.md has no such statement; PREREGISTRATION item 4 is not edited (additions only); stated correctly in "A6 outcome" ("at most 2 S2 soil pixels (374 plots)", PREREGISTRATION 2104-2105) and in `docs/paper/methods.tex (34)` |
| D3 | HANDOFF §5 gives the A4 table as `…/shapley/20261113_115606` | the folder on disk, the RUNS.md row and PREREGISTRATION ("A3 outcome, part 2" table) are `20261113_115607` | verified (files) | **fixed** in 993e582 (HANDOFF line 140: "…_115607 … path corrected 17 Nov 2026") |
| D4 | PREREGISTRATION A3.0 (f): the benchmark's "winner row is the v0.4.1 model"; HANDOFF §4 labels the 0.538 / 0.374 / 0.422 row "v0.4.1 winner (benchmark row…)" | `runs/20261031_150634_phase0_final/tables/table1_main_benchmark.csv`: the winner row is run `20261029_120422_hv2v2_B2_hs_infold`, version v0.2, score 0.4220, Cu 0.5364, Zn 0.3754. HANDOFF §5 (Friedman note) says the same as the file | verified (files); the two documents disagree with each other | **fixed** 17 Nov 2026: HANDOFF §4 (table label and the benchmark note: v0.2 row Cu 0.536, Zn 0.375; v0.4.1 Cu 0.538, Zn 0.374) and PREREGISTRATION "Record corrections (17 Nov 2026)" (a), with B's own row (Cu 0.534, Zn 0.372) added in the addendum of 18 Nov 2026 (f6cc7a2); **closed 19 Nov 2026**: the M-T1 rows are labelled "Model B (used in all moisture analyses)" and "best benchmark configuration (v0.2 in-fold run)", v0.4.1 to the supplement (user's decision; `paper_v11.py:stage_mt1 (167-219)`; §9.8) |
| D5 | outputs and documents speak of v0.7 and v0.8 | `hv2bench/__init__.py:6` is `__version__ = "0.6.0.dev0"`; that string is printed in every A3 and A4 table header and stored in every unit file | verified (code) | **still open**; the A5 and A6 tables and units carry the same string while their folders are `v0.9` (e.g. `analysis_v09_a5.py:stage_rule (283)`, `run_v09_a6.py:main (248)`); on 19 Nov the A7 outputs (folder `v0.10`) carry it too (`results/v0.10/a7/analysis/rule/20261119_103025/meta.json`: `"version": "0.6.0.dev0"`; verified, files) |
| D6 | A3.0: "B = the in-fold winner with the rule applied" | the model reads the constant `PRISMA_DROP_AUDIT`; `prep_a3.py:check_bandrule` only checks that the rule gives the same list (check `removed_equals_audit_list`). Equal today; not linked in code | verified (code) | **still open** (unchanged; A5 and A6 also use the constant, `run_v09_a5.py (87, 91)`, `run_v09_a6.py (70)`) |
| D7 | A3.5 (a): file grid "400–2500 nm" | the file runs 350–2490 nm; model fits use 400–2490 nm; the transfer fit uses 350–2490 nm. Declared as deviation 1 in "A3 outcome, part 2" | declared | **no longer relevant** (declared deviation; nothing new) |
| D8 | A3.6: file hashes go into "the run's config.json" | the record is in the run's log and RUNS.md. Declared in "A3 outcome, part 2" | declared | **no longer relevant** (declared deviation; nothing new) |
| D9 | `scripts/run_hv2bench.py` docstring (line 7) gives the path `hv2bench/hv2bench/scripts/run_benchmark.py` | the scripts are in `hv2bench/scripts/` | verified (code) | **still open** (file unchanged since `3457d8c`) |
| D10 | `CLAUDE.md` project layout lists `data/`, `scripts/`, `runs/`, `reports/` | `hv2bench/`, `results/` and `docs/` are not in that table, although most code and all outputs since v0.4 live there | verified (files) | **fixed** 17 Nov 2026 (CLAUDE.md layout now lists `hv2bench/`, `results/`, `docs/`, `docs/paper/`, `PREREGISTRATION.md`) |
| D11 | `CLAUDE.md` rule 6: each run writes its results (`metrics.json` / CSVs) to `runs/<timestamp>_<name>/` | since v0.4 the results go to `results/…` through `--results`; the run folder holds the record, and its `metrics.json` has an empty leaderboard for A3/A4 runs | verified (files) | **fixed** 17 Nov 2026 (note under CLAUDE.md rule 6: since v0.4 results go to `results/`, `runs/` holds the record; read-only checks may keep results in the run folder). A5 and A6 follow the same pattern; the A6 prep and the mask-zero check are the exceptions |
| D12 | `CLAUDE.md` rule 12: "put settings in config files rather than hard-coded values" | there is one config file (`scripts/phase0_final_config.json`). Other settings are command-line arguments in launchers and module-level constants (thresholds, seeds, band lists). They are recorded per run in `meta.json` / `config_*.json` | verified (files) | **fixed** (documented) 18 Nov 2026: note under CLAUDE.md rule 12 says how settings are actually kept; the code is unchanged. Earlier note: A5 and A6 add module constants (`analysis_v09_a5.py (78-83)`, `analysis_v09_a6.py (68-70)`, `run_v09_a5.py (68-73)`), recorded in each `meta.json` / `config_*.json` |
| D13 | RUNS.md is described as "one line per run" | true, but rows are appended at the end of a run, so they are not in start order; ten rows were added by hand on 11 Nov for runs that died without a status | verified (code and file) | **still open**, with two new kinds of edit: 8d28899 rewrote the whole file with LF line endings (243 lines added, 239 removed; ignoring line endings the change since `3457d8c` is 31 added rows and no removed row), and b7447a0 changed two existing failed rows by prefixing "SUPERSEDED by …" (verified, files: `git diff --ignore-cr-at-eol`). On 19 Nov nine paper rows were prefixed the same way after layout-only reruns (7373a30, 02938b0), and two "tooling" rows without a run folder were added by hand for the scripts `check_a7_inputs.py` and `backup_outputs.py` (b1d684b) |
| D14 | PREREGISTRATION cites code by `file:line` (for example A3.0 (g): `models_classical.py:345-378`) | the file is frozen, so its line numbers refer to the code at the time of the tag. Some no longer match the current file (the `elements` option moved lines) | verified (code) | **still open**, and wider: since 8d28899 and 4a0fd71 every `models_classical.py` line after 314 has moved again (see D15). The A6 outcome's own citations (`data.py:155`, `:166`) match today |
| D15 (new) | HANDOFF §4, table "Which space each quantity of B uses": `models_classical.py:365, :374-389` | those lines are now the A6 `_raw` code (364-372) and the S2 split / start of `fit_transformers` (374-389); the cited content (target `y`, RFE to final fit) is at `fit_infold (434, 442-458)` | verified (code) | **fixed** 17 Nov 2026 (HANDOFF §4 cites `:434`, `:442-458`) |
| D16 (new) | HANDOFF §5, A5 paragraph (line 98): "State: registered; implementation started 16 Nov 2026" | A5 is done; HANDOFF §6 item 7 and "A5 outcome" say so. HANDOFF §6 also opens with "State on 14 Nov 2026" although its items run to 17 Nov | verified (files) | **fixed** 17 Nov 2026 (A5 state "done"; §6 "State on 17 Nov 2026") |
| D17 (new) | HANDOFF §7 "Where things live" | rows for the multi-element diagnostic, A6 and the mask-zero check, but none for the A5 code and outputs (`run_v09_a5.py`, `analysis_v09_a5.py`, `results/v0.9/a5/`) | verified (files) | **fixed** 17 Nov 2026 (row "A5 code and outputs" added) |
| D18 (new) | commit 8d28899: "A5 code …, committed before any real A5 fit"; A5.6: "Code committed before the real run" | true for the real fits (they recorded 348f8cf). The A5 unit tests (11:25, 11:26) and the A5.6 equivalence fit and check (11:26–11:29) ran **before** 8d28899 was committed (11:29:49) and recorded git 5693117 (`results/v0.9/a5/config_test_20261116_112603_pid23508.json`). No registered rule is broken; the code that passed A5.6 cannot be shown from git to equal 8d28899. A6 did not have this gap (its checks recorded the fix commits) | verified (files) | **fixed** (on record) 17 Nov 2026: PREREGISTRATION "Record corrections (17 Nov 2026)" (b); the procedure gap itself cannot be undone |
| D19 (new) | `docs/paper/methods.tex`, `spaces_table.tex` "Source: docs/IMPLEMENTATION_REPORT.md (commit 5ff9c24)" | they predate A5, A6 and the S2 zero finding and mention none of them; they need updating if A5 or A6 enter the paper | verified (files) | **marked** 18 Nov 2026: both files now start with the line "% STALE: predates A5, A6 and the S2 non-soil zero finding; rewrite before use."; the rewrite itself is still open, and the files also predate A7 and the units note (§2.9) |
| D20 (new, 19 Nov) | PREREGISTRATION A7.1 (2194): "The pre-step is logged as its own run (runs/<timestamp>_a7_inference/, RUNS.md row)" | the pre-step run is `runs/20261118_115604_v10_a7_prestep` (name `v10_a7_prestep`), with its own RUNS.md row and separate from the analysis run; only the name differs. Not mentioned in the A7 outcome note | verified (files) | **still open** (naming only; the registered substance, a separate logged run, holds) |
| D21 (new, 19 Nov) | `CLAUDE.md` project layout: `results/` holds "`results/v0.4/` … `results/v0.9/`" (line 52) | `results/v0.10/` (A7) and `results/v0.11/` (paper) exist since 18–19 Nov | verified (files) | **still open** |

### 13.3 Silent defaults and hard-coded values

| # | Item | Detail | Status on 2026-11-17 (19 Nov changes marked) |
|---|---|---|---|
| S1 | Unused seed | Runners pass a per-repeat seed to the winner (`run_conformal.py:129`, `seed=args.seed + r`). `registry.build (18-20)` does not forward it, and `HypeSpectral.__init__ (210-212)` stores `seed` but every estimator uses `random_state=1`. The three repeats differ only through the folds. HANDOFF §3 states `random_state=1`, so the documents are right; the unused argument can mislead a reader | **still open** (unchanged; the A5 / A6 launchers do not pass `seed` at all) |
| S2 | Results pasted into code | `analysis_v08_a3b.py`: `O_SIM` (103) and `v2 = {"I_P": False, "I_P2": False, "I_S2": True}` (472) are outcomes of the index run. `simulate.py:KM_LEVELS (119)` is pasted from a results file. `LOB_SHA`, `SRF_SHA` (95, 97) are file hashes. If an upstream stage were re-run with another outcome, these would not follow | **still open** (unchanged); the multi-element diagnostic's `B_PUBLISHED` (`diag_multielement.py (73)`) is a further pasted result, used only as a stop rule |
| S3 | Hard-coded run and folder names | `scripts/v08_dev6.sh` (the eight dated folders it compares); `scripts/posthoc_friedman.sh` (`runs/20261031_150634_phase0_final`); `prep_a3.py:AUDIT_JSON (210)`; `scripts/phase0_final_config.json` (by design) | **still open**; new fixed paths to B's outputs: `run_v09_a5.py:B_UNITS, B_LOB (66-67)`, `analysis_v09_a5.py:B_DIR (74)`, `run_v09_a6.py:B_UNITS (59)`, `analysis_v09_a6.py:B_DIR (64)` |
| S4 | Hard-coded paths | `run_conformal.py:git_info (47)` falls back to `C:\Program Files\Git\cmd\git.exe`; `simulate.py:WATER_DIR (29)` and the default `--data-dir`, `--cache-dir`, `--units-dir` of the A3 scripts are fixed relative to the repository root; `scripts/wsl_run.sh`, `wsl_setup.sh` use `/root/hv2/.venv-wsl` | **still open**; the A5, A6 and diagnostic analyses have the same kind of defaults (`analysis_v09_a5.py:main (452-454)`, `analysis_v09_a6.py:main (240-242)`, `diag_multielement.py:main (98-101)`) |
| S5 | Default cache folder | `run_conformal.py:main (376)` and `run_benchmark.py` fall back to `<data-dir>/../features_cache` when `--cache-dir` is not given, a different folder from the one all launchers pass (`data/features/hv2bench`) | **still open**; `run_v09_a5.py --cache-dir` defaults to none (216), and then `load_bundle` reads the raw cubes without any cache (`data.py:load_bundle (105)`); the launcher passes the folder, so the runs used the cache |
| S6 | "Latest folder" lookups | §10.4. Six places take the last dated folder without a message or an argument to pin it | **still open**; three more since `3457d8c` (§10.4), all in checks |
| S7 | Two meanings of "smoke" | synthetic-data run (v0.1–v0.3, `run_v08_a3.py --smoke`) and permuted-label check (A3, A4). Run names use the same word for both | **still open**; A5, A6 and the diagnostic use only the permuted-label meaning, and the diagnostic also permutes Cu and Zn against the other four labels (`diag_multielement.py:main (115-119)`) |
| S8 | Run and result timestamps differ | the run folder is stamped when the wrapper starts, the analysis folder when the stage starts, 1–2 s later (run `…_155359_v08_a3_tables` → `tables/20261112_155401`). D3 is a slip of this kind | **still open** (e.g. run `20261116_144941_v09_a5_rule` → `rule/20261116_144952`, 11 s later) |
| S9 | Quantities computed on all 1,876 plots | inputs only, never labels: the band rule (`prep_a3.py:check_bandrule`), the Kubelka–Munk level matching (`simulate.py:km_solve_w`, `KM_LEVELS`), and the index orientation o (`analysis_v08_a3.py:index_validation (519-522)`). They include the plots of every test fold | **still open** (unchanged); nothing new of this kind: A5's SWIR-1 set is fixed by wavelength from A4, and A6's columns are computed per plot from that plot's pixels only |
| S10 | Empty-cell reading | `analysis_v08_a3.py:stage_calib (836)`: an empty (bin × level) cell counts as a miss. Recorded in "A3 outcome, part 1"; it decides the Cu result on E_KM | **still open** (unchanged; concerns A3 only) |
| S11 | Launcher usage text | `scripts/v08_a3b.sh` prints a usage line that omits five accepted stages | **still open** (unchanged; the new launchers list all their stages) |
| S12 (new) | "dirty" flag in the run records | `git_info` records `git_dirty = True` whenever the working tree differs from HEAD. Because `runs/RUNS.md` is tracked and every logged run appends to it, the flag is True after almost every run, whether or not code was uncommitted (e.g. A6 test at ba9689c: dirty True; A5 fits at 348f8cf: dirty False). To know which code ran, compare the recorded hash with the code commit (as in D18) | **still open**; on 19 Nov: the A7 pre-step config recorded 88d7509 dirty (`meta_prestep_20261118_115605.json`), the permuted-label check 5e68f94 dirty and the report run d2def40 dirty, while the real A7 rule run recorded c007c4e clean (`meta.json` files; verified, files). Between 88d7509 and c007c4e only documents and the read-only `check_a7_prestep.py` changed (`git log`), so the analysis code that ran is 88d7509's |
| S13 (new) | k grid with wider designs | A6 kept B's k grid (24–36) while G1 adds 36 columns (up to 76) and G2 13 (up to 53); at most 36 columns can ever be selected (`HS_K_GRID (281)`, `fit_infold (445-446)`). Consistent with "everything else identical to B" (A6.1); not mentioned in the outcome note | **still open** (point to state) |
| S14 (new) | Fourth copy of the Nadeau–Bengio code | `analysis_v09_a5.py:nb_stats (87-100)` and `holm (103-115)` join `summarize.py:nadeau_bengio`, `run_v06_a2.py:nb_stats` and `analysis_v08_a3.py:nb_ci`. `test_a5.py:test_stats (128-142)` checks that it equals `nb_ci` | **still open** (consistency is tested, duplication remains) |
| S15 (new, 19 Nov) | Values typed into the paper code | `paper_v11.py` holds values that come from elsewhere: B's recorded mean ± SD and the 0.536 of T1 as stop checks (`stage_mt1 (175-178, 183-184)`); the expected A7 and earlier verdicts as stop checks (`stage_mt2`, `stage_mt3`); the M-F1 box text with plot counts (1,876; 1,502; 374) and tag topics (`BOXES (704-715)`, `TAG_TOPIC (699-703)`); the band-group wavelength ranges (`GROUP_WL (650-651)`); and every source folder (`(76-90)`, `(648)`, the S3 kind). The checks stop on a mismatch, but the figure text would not follow a change upstream | **still open** (point to state) |

### 13.4 Nondeterminism

| # | Item | Detail | Status on 2026-11-17 (19 Nov changes marked) |
|---|---|---|---|
| N1 | Tree models | all ExtraTrees have a fixed `random_state`; results do not depend on `n_jobs` or on the joblib backend. Fits use `--backend threading` because the process-based backend broke on Windows (FIXES K4). Saved models are checked to reproduce their predictions to 1e-9 mg/kg | **still open** as a note; the A5.6 and A6.4 refits match B's saved predictions to 3.6e-15 and 2.7e-15 mg/kg (not bit-identical, inside tolerance; §4.5) |
| N2 | PCA | the two PRISMA PCAs use the exact solver (`svd_solver="full"`). The S2 PCA uses the default `"auto"`; for a 1,500 × 12 input scikit-learn 1.9.1 documents that `"auto"` selects an exact solver, and FIXES K5 says the same. This holds for this library version; it is not fixed in the project's code | **still open** (`fit_transformers (391)` unchanged); the F2 block PCAs use the exact solver |
| N3 | Deep models on the GPU | `models_deep.py` seeds PyTorch and NumPy (365-366, 405) but sets no deterministic cuDNN flag (none found in the file). RUNS.md records that two identical fits of one unit differed (run `20261030_180102_v03_untuned_equivalence`: 0.540607 vs 0.559510). This affects the Phase-0 deep rows only, not B | **still open** (Phase 0 only; unchanged) |
| N4 | Exit crash | with the GRU model on CUDA, Python crashes at exit after all results are saved (FIXES K1); the wrapper records it as a warning (`run_hv2bench.py:main (97-102)`) | **still open** (Phase 0 only; unchanged) |
| N5 | Floating point across machines | exact-match tolerances are 1e-9 mg/kg; byte-identity of tables was shown on this PC only | **still open** (A5, A6 and A7 also ran on this PC only; A7's checks matched to ≤ 4.4e-15) |

### 13.5 Dependencies

| # | Item | Detail | Status on 2026-11-17 (19 Nov changes marked) |
|---|---|---|---|
| P1 | Pinning | `requirements.txt` pins every package with `==` (116 lines). There is no lock file with hashes | **still open** (`requirements.txt` unchanged since `3457d8c`; A5 and A6 needed no new package) |
| P2 | PyTorch | `torch==2.14.1+cu130` needs the PyTorch wheel index; the install command is only in a comment on that line | **still open** (unchanged) |
| P3 | WSL | `requirements-wsl.txt` points `mamba-ssm` at a local file path (`/root/hv2/src/mamba_ssm-2.3.2.post1`), which exists only in that WSL installation | **still open** (unchanged) |
| P4 | File format | `requirements.txt` starts with a UTF-8 byte-order mark and has mixed line endings | **still open** (unchanged) |
| P5 | Test runner | pytest is not installed; tests run as scripts | **still open**; `test_a5.py` and `test_a6.py` are scripts too and need the real data and B's saved outputs |
| P6 | External data | Lobell spectra, S2 response file, water tables and LUCAS are not in git and cannot be redistributed; a new machine needs them placed by hand (hashes are checked in code for the first two) | **still open**; A5 also needs the Lobell spectra and S2 response file (through `lob_setup`) |

### 13.6 Unused or legacy code

| Item | Where | Note |
|---|---|---|
| `starter_pack.py` | repository root | organisers' notebook; not imported |
| `build_phase0_report.py`, `build_phase0_report_v2.py` | `scripts/` | superseded by `build_phase0_final.py`; their run folders are kept |
| `features.matrix(add_meta=…)` | `features.py (25-29)` | no caller passes `add_meta` |
| `metrics.cu_rounding_floor` | `metrics.py (40-42)` | no caller |
| `HypeSpectral.use_rfe` | `models_classical.py (210-212, 252-253)` | never set to `False` by any caller |
| `HypeSpectral.seed` | `models_classical.py (210-212)` | stored, never used (S1) |
| `draw_moisture(mode="path")`, `select_objective` | `epo.py (50-53, 134)` | only the defaults (`"box"`, `"clean+wet"`) are used by the runners |
| EPO projection classes | `epo.py:EPO`, `MarmitEPO`, `select_k` | used by the A2 pilot only (result: not success); B and `aug_only` run with `use_epo=False` |
| Methods `none`, `split`, `cqr`, Mondrian `G_PR` | `run_conformal.py:fold_intervals` | v0.4.1 winner only; not recomputed for B |
| `proxies.py`, `bottleneck.py`, `usgs.py`, `fig_v05.py` | package | A1 only |
| `models_deep.py`, WSL scripts | package, `scripts/` | Phase 0 only |
| **(new)** G2 fallback "B's soil mean if no masked pixel" | `data.py:s2_within_plot (166)` | never triggered: 0 plots without a masked S2 pixel (§2.8) |
| **(new)** `--no-inner-models` | `run_v09_a5.py:main (223)`, `run_unit (138)` | not passed by the launcher; every inner model was saved |

### 13.7 Limits of this audit

- The A1 and A2 sections of PREREGISTRATION.md (lines 120–722) were read by heading only; A3, the E_Lob
  amendment, A4, both A3 outcome notes, the tag-slip note and the gap-closure note were read in full.
- Read in full: `data.py`, `cv.py`, `features.py`, `models_classical.py`, `metrics.py`, `conformal.py`,
  `simulate.py`, `epo.py`, `registry.py`, `run_conformal.py`, `run_v08_a3.py`, `analysis_v08_a3.py`,
  `summarize.py`, `runlog.py`, `run_hv2bench.py`. Read in part (the stages cited): `analysis_v08_a3b.py`,
  `analysis_v08_a37.py`, `analysis_v08_a4.py`, `analysis_v07.py`, `prep_a3.py`, `run_budget.py`, `ossl.py`,
  `run_v06_a2.py`. Read by docstring and function list only: all other files (A1, A2, Phase 0, downloads).
- No result was recomputed except the coverage counts of §13.1 and the dataset counts of §2.

**Update of 2026-11-17 (commit `993e582`).** Nothing was run, loaded with a model, or recomputed; the update read
files, run folders and git only.

- Read in full: `hv2bench/scripts/run_v09_a5.py`, `analysis_v09_a5.py`, `run_v09_a6.py`, `analysis_v09_a6.py`,
  `prep_a6.py`, `check_s2_mask_zeros.py`, `diag_multielement.py`; the launchers `scripts/v09_a5.sh`, `v09_a6.sh`,
  `v09_diag_multielement.sh`; the whole diff of `data.py` and `models_classical.py` since `3457d8c`, and
  `models_classical.py` lines 303-461 (`HypeSpectralInFold`) as they are now; PREREGISTRATION.md lines 1880-2140
  (tag-slip note, gap closure, A5, A5 outcome, A6, A6 outcome); docs/HANDOFF.md (all); the 31 new RUNS.md rows.
- Read in part: `tests/test_a5.py` and `tests/test_a6.py` (docstrings, test list, seeds, `test_old_pickle`; the test
  bodies were not checked line by line); `docs/paper/methods.tex` (header, Data subsection, section list),
  `spaces_table.tex` and `refs_todo.md` (headers only).
- Read in saved outputs (no recomputation): `status.json` and `config.json` of the new runs; `config_*.json` of
  the A5 / A6 fits and tests; `meta.json` of the A5, A6 and diagnostic analyses (git hashes only); both
  `tests/PASS.json`; the mask-zero `table.md`; the A6 prep `table.md`.
- Not read: `docs/paper_assets.md` (changed in 993e582), the A5 / A6 / diagnostic `table.md` and CSV files beyond
  the lines quoted (verdicts and numbers in §9.4–§9.6 are copied from PREREGISTRATION.md and HANDOFF.md, labelled
  "from the docs").
- The GitHub repository's visibility ("private") was not re-checked from outside; it is taken from HANDOFF §8
  item 6. That `main` and the tags are on the remote was checked with `git ls-remote` (§15.1).

**Update of 2026-11-19 (commit `02938b0`).** Nothing was run, refitted or recomputed with a model. Read-only
actions: one load of `data/Lobell_2002/raw/Lobell_2002.csv` and one read of the workbook's `ReadMe` sheet (§2.9);
`Get-Partition` for the drive-to-disk map (§15.2); reading the worst differences out of the 75 P0 and 75 P2 files
(§9.7).

- Read in full: `run_v10_a7.py` (stages, checks, worker), `analysis_v10_a7.py`, `report_v10_a7.py` (docstring,
  `fold_extras`, `main` in outline), `tests/test_a7.py` (test list and log), `paper_v11.py`;
  PREREGISTRATION.md lines 2173-2280 and 2335-2403 (A7 header to A7.4, decisions, reporting note, outcome,
  clarification, units); lines 2281-2334 (A7.5–A7.8, procedure) and 2142-2172 (record corrections) in part.
- Read in part: `check_a7_inputs.py`, `check_a7_prestep.py`, `time_a7_inference.py`, `scripts/backup_outputs.py`
  (docstrings, function list, the lines cited).
- Read in saved outputs: `status.json` and `config.json` of the 12 A7 and backup runs; `check.json` of the
  feasibility and completeness checks; `meta.json` of the A7 rule, smoke and report folders and of the pre-step;
  `pass_map.csv`, `cell_summary.csv`, `secondary_is2_quintiles.csv`, the diagnostic pass maps (real and smoke); the
  backup logs; `check_repredict.csv` of M-F2. Every A7 number in §9.7 comes from these files, not from HANDOFF.
- Not re-read: the A3–A6 sections (unchanged code); `docs/paper_assets.md` beyond §13; `report.md` of the A7 report
  (its CSVs were read instead).

---

## 14. Glossary

| Term | Meaning in this project |
|---|---|
| α (alpha) | miscoverage level: 0.1 for a 90% interval, 0.2 for 80%. Also the absorption of water in MARMIT (context makes it clear) |
| A5, A6 | the two amendments registered on 16 Nov 2026: A5 tests moisture-robust input changes (F1, F2), A6 tests extra within-plot S2 columns (G1, G2); neither succeeded (§9.5, §9.6) |
| A7 | the amendment registered on 18 Nov 2026 (tag `prereg-v1-a7`): moisture-aware calibration per plot, methods A7a and A7b; both "partial"; the last registered analysis (§9.7) |
| A7a ("max score") | interval method of A7: each calibration plot's score is the largest normalised error over its as-observed state and its 15 wet copies (W_s), each state scaled by its own σ̂; test side as the reference (§9.7) |
| A7b ("spread in the scale") | interval method of A7: the reference with σ̂ replaced by σ_tot, which adds the spread s_wet of the predictions over the input's own wet copies (§9.7) |
| As observed | the HYPERVIEW2 spectrum as delivered; its field moisture is unknown |
| AUSE | area under the sparsification error: how far a ranking by uncertainty is from the ranking by true error (lower is better) |
| β (beta) | a small constant added to σ̂ in normalised scores: 0.1 × median σ̂ of the calibration points |
| Bundle | the object holding all per-plot spectra, wavelengths and labels (`data.py:Bundle`) |
| Block PCA | F2's way of compressing PRISMA: one PCA on the 32 SWIR-1 bands (3 components) and one on the other 148 bands (17), instead of one PCA on all 180 (§4.5) |
| Calibration set | the plots whose out-of-fold errors set the interval width; here the outer training fold |
| CLR | centred log-ratio: log of the reflectance minus its mean over bands |
| Clopper–Pearson | exact confidence interval for a proportion such as coverage |
| Coalition | in A4, a set of band groups that are made wet together |
| Conformal prediction | a family of methods that turn past errors into prediction intervals with a coverage guarantee |
| Coverage | share of true values that fall inside their interval |
| CQR | conformalised quantile regression (v0.4 only) |
| CV | cross-validation |
| CV+ | cross-validation-plus: intervals built from K refits, each calibrated on the fold it did not see |
| d (A6) | per fold, nMSE of the candidate minus nMSE of B; negative = the candidate is better |
| D, D_KM, D_Lob (A5) | moisture damage: nMSE on a wet copy minus nMSE as observed, per fold and element; D_KM averages k1–k4, D_Lob the 16 Lobell-transfer copies. "E_KM / E_Lob damage" means the same |
| Direct route | giving resampled laboratory spectra straight to the model (A3.5) |
| E_KM, E_Lob, E_M, E_stress, E_obs | evaluation sets: Kubelka–Munk k1–k4; Lobell-transfer copies; MARMIT m1–m4; MARMIT m5–m7; as-observed plots |
| EPO | external parameter orthogonalisation: projecting out the spectral directions caused by moisture (A2 pilot) |
| Equivalence test | a refit of a candidate with its change switched off, which must reproduce B's saved predictions on one fold to 1e-9 mg/kg before the real fits may start (A5.6, A6.4) |
| ε (epsilon) | in MARMIT, the share of the surface covered by the water film |
| ExtraTrees | extremely randomised trees: a forest of decision trees with random split points |
| F1, F2 | the A5 candidates: F1 "no SWIR-1" (B without the 32 SWIR-1 bands, 148 bands); F2 "block PCA" (§4.5) |
| Fold | one of the 5 parts of a cross-validation split |
| Friedman test | rank test of whether several models differ across folds |
| Full-mask | S2 group of 1,502 plots with 11–18 soil pixels |
| γ (gamma) | in M2, the fitted slope of log score against the moisture index |
| Group | plots that must stay together in a split (same labels or same PRISMA spectrum) |
| Held-out soil | in A7, the Lobell soil left out of a fold's calibration set; the test copies of that fold are made with its transfer factors only, so the method is judged on a soil it has not seen. Four folds, one per soil (leave-one-soil-out) |
| G_S2, G_PR | Mondrian groupings: by S2 group; by PRISMA visibility (V0 vs V1+) |
| G1, G2 | the A6 candidates: G1 = B + 36 S2 soil-pixel statistics (SD, 25th and 75th percentile per band); G2 = B + 12 S2 non-soil means and the soil-pixel fraction (§4.5) |
| Holm | step-down correction for several tests |
| HySpex | the airborne hyperspectral sensor in HYPERVIEW2 (430 bands; not used by B) |
| I_P, I_P2, I_S2 | the three moisture indices (§8) |
| Interval score | Gneiting & Raftery (2007) score of an interval: its width plus 2/α times the distance by which the true value falls outside it; lower is better; in mg/kg. The A7 tables give it relative to the reference on the same rows (`conformal.winkler`; same as "Winkler score") |
| Inner fold / inner model | a split of the training fold; the model fitted without that part |
| K–M | Kubelka–Munk wet-soil model (§7.2) |
| L | in MARMIT, the thickness of the water film (mm) |
| Lobell-transfer | moisture response of four laboratory soils applied as a factor to HYPERVIEW2 spectra |
| M1, M2 | the two moisture-aware calibration methods (§6.4, §6.5) |
| m0–m7, k0–k4 | fixed moisture levels of MARMIT and Kubelka–Munk |
| MARMIT | wet-soil reflectance model with a thin water film (§7.1) |
| Mask | per-pixel flag; `True` = not bare soil |
| Mehlich-3 | the soil extraction method of the labels (from the docs) |
| Model B | the main model: the in-fold winner with 50 PRISMA bands removed and 180 kept; the 50 are the union of the winner's 44 water-window bands and the 30 audit-list bands (overlap 24: 99–107, 144–158; the audit list adds 142, 143, 226–229) (§2.5) |
| Mondrian | conformal calibration done separately inside predefined groups |
| Nadeau–Bengio | t-test corrected for the overlap of training sets in repeated cross-validation |
| Non-soil (masked) pixel | a pixel the mask marks `True`; in the S2 files every such pixel is stored as 0 (§2.7) |
| NINSOL, NSMI | published moisture indices; I_P follows NINSOL, I_P2 follows NSMI with one band moved |
| nMSE | mean squared error divided by the squared error of the training-fold mean; 1.0 = no skill |
| o | orientation sign of an index, so that larger o × index means wetter |
| One-pixel | S2 group of 374 plots with at most 2 S2 soil pixels |
| One-sided upper bound | mean difference + t(0.95, 14) × corrected SE; used for "not worse by more than" rules (A5.3 (a), A6.2 other element) |
| Over-covered | in the A7 reporting, a fold whose 97.5% plot-bootstrap lower bound of coverage is above 0.95: the intervals are wider than needed. Descriptive label, not part of the rule (`report_v10_a7.OVER`) |
| Oracle (multi-element diagnostic) | a model given the true labels of B, Fe, S, Mn as inputs; shows how much those labels could explain at best; not usable for prediction |
| OSSL | Open Soil Spectral Library (laboratory spectra) |
| Patch mean | mean spectrum over all pixels of a plot, mask ignored |
| PCA | principal component analysis: replaces many correlated bands by a few combined variables |
| Permuted-label check | running an analysis with shuffled labels to test the code without seeing a real result |
| PRISMA | the satellite hyperspectral sensor (230 bands here) |
| Reference method | Mondrian normalised CV+ by S2 group |
| Reduction R (A5) | 1 − mean damage of the candidate / mean damage of B; 0.25 = a quarter less damage, the registered target |
| Repeat | one complete 5-fold split; there are 3 |
| RFE | recursive feature elimination: drop the least important feature, refit, repeat |
| S2 | Sentinel-2 (12 bands here) |
| Score | mean nMSE over the six elements (challenge metric) |
| SG | Savitzky–Golay smoothing derivative of the spectrum |
| Shapley value | a fair split of a total effect among players, averaged over all orders of adding them |
| σ̂ (sigma-hat) | spread of the single-tree predictions for one plot, in log space |
| σ_tot (sigma-tot) | A7b's scale: √(σ̂² + s_wet²), in log space |
| s_wet | A7b: standard deviation (ddof 0) of the log predictions of one inner model over the 15 wet copies (W_s) of an input as presented; measures how sensitive the prediction is to further wetting, not how wet the soil is |
| SMC | soil moisture content, vol% in the laboratory data (column `SMCv`, volumetric; §2.9) |
| SNV | standard normal variate: each spectrum centred and scaled by its own mean and SD |
| Soil-pixel (masked) mean | mean spectrum over the unmasked pixels of a plot |
| Soil-pixel fraction | soil pixels / all pixels of the S2 patch; G2's only varying column |
| SRF | spectral response function: the sensitivity curve of a sensor band |
| Superseded run | a failed run kept in RUNS.md and marked "SUPERSEDED by …" after a fixed rerun |
| SWIR-1 | PRISMA 1273–1808 nm (zones Z5–Z8), 32 of B's 180 bands; A4 group carrying most of the moisture damage |
| τ (tau) | index threshold above which a spectrum would be flagged "too wet to trust" |
| Target space | the space in which intervals are built: log for Cu and Zn |
| Transfer route | applying the Lobell-transfer factor to HYPERVIEW2 plots |
| Unit | one saved `.npz` file holding the outputs of one fit or one prediction job |
| V0, V1, V2 | plots with 0, 1 or 2 PRISMA soil pixels |
| V1, V2, V3 (index checks) | within-plot, across-plot and measured-moisture checks of an index (§8.2) |
| VIS, NIR, SWIR-1, SWIR-2 | the four PRISMA band groups of A4: 400–700, 700–1273, 1273–1808 and 2040–2500 nm |
| Wet copy | a spectrum after a moisture model has been applied |
| W_s | A7's copy set for held-out soil s: the 3 saved MARMIT calibration copies plus the Lobell-transfer copies of the other 3 soils at their 4 levels (15 copies); soil s is never in it |
| Winner / Hype-Spectral | the method that won HYPERVIEW2; "in-fold winner" is its leak-free version |
| Winkler score | interval score: width plus a penalty for misses (v0.4 tables) |
| Zero bands | the 15 PRISMA bands with an exact zero in some pixel |

**Zones Z1–Z13** (A3.7; wavelength range and number of B's input bands; the counts are asserted in
`analysis_v08_a37.py:zone_list (88)`):

| Zone | nm | Bands | Zone | nm | Bands |
|---|---|---|---|---|---|
| Z1 | 400–700 | 37 | Z8 | 1758–1808 | 3 |
| Z2 | 700–850 | 14 | Z9 | 2040–2090 | 6 |
| Z3 | 850–950 | 10 | Z10 | 2090–2120 | 4 |
| Z4 | 950–1273 | 31 | Z11 | 2120–2260 | 17 |
| Z5 | 1273–1323 | 5 | Z12 | 2260–2400 | 20 |
| Z6 | 1518–1568 | 5 | Z13 | 2400–2500 | 9 |
| Z7 | 1568–1758 | 19 | S2-VNIR / S2-SWIR | B01–B09 / B11–B12 | 10 / 2 |

The ranges are from PREREGISTRATION A3.7. Zones carry no soil-feature name: the band-to-feature assignments are
not verified (HANDOFF §8, item 3).

---

## 15. Environment

| Item | Value | Source |
|---|---|---|
| Operating system | Windows 11 (10.0.26300) | `runs/20261112_103834_v08_a3_fit_w1/env.json` |
| Python | 3.12.15, in `.venv` (created with `uv`) | same file; CLAUDE.md rule 10 |
| CPU | Intel64 Family 6 Model 183 | same file |
| GPU | NVIDIA GeForce RTX 4060, 8 GB | same file |
| numpy | 2.5.4 | `requirements.txt (40)`; verified by import |
| scikit-learn | 1.9.1 | `requirements.txt (90)`; verified by import |
| scipy | 1.18.1 | `requirements.txt (91)`; verified by import |
| pandas | 3.0.6 | `requirements.txt (43)`; verified by import |
| joblib | 1.6.0 | `requirements.txt (26)`; verified by import |
| pyarrow | 26.0.0 | `requirements.txt (51)` |
| matplotlib | 3.11.2 | `requirements.txt (32)` |
| torch | 2.14.1+cu130 | `requirements.txt (101)` |
| xgboost / lightgbm | 3.4.1 / 4.7.0 | `requirements.txt (112-113)` |
| openpyxl | 3.1.5 | `requirements.txt (115)` |
| psutil | 7.2.2 | `requirements.txt (49)` |
| playwright | 1.64.0 | `requirements.txt (47)` |

**What uses the GPU.** Only the deep models of Phase 0 (`models_deep.py:TorchModel`, device chosen at line 345).
Model B, the intervals and every A3–A7 analysis and paper stage run on the CPU with scikit-learn.

**Windows and WSL.**

| Part | Runs on | Why |
|---|---|---|
| Everything except the fast Mamba scan | Windows, `.venv` | the single project environment |
| Phase-0 Mamba runs with `--scan fast` and the scan-equivalence test | WSL2 Ubuntu, `/root/hv2/.venv-wsl` | `mamba_ssm` is Linux-only; the one approved exception to the one-environment rule (`scripts/wsl_setup.sh`, header comment) |

Launchers are Bash scripts run from Git Bash on Windows; two older ones are PowerShell
(`v04_orchestrate.ps1`, `v05_site_shift.ps1`). All set `PYTHONIOENCODING=utf-8` because the Windows console
uses another encoding.

**A5, A6 and the diagnostic ran in the same environment** (verified, files: `env.json` of
`runs/20261116_172229_v09_a6_fit_w1`: Python 3.12.15, Windows 11 10.0.26300, the same CPU and GPU, numpy 2.5.4,
pandas 3.0.6, scipy 1.18.1, scikit-learn 1.9.1). `requirements.txt` is unchanged since `3457d8c`.

**A7 and the paper code ran in the same environment** (verified, files: `env.json` of
`runs/20261118_115604_v10_a7_prestep`: Python 3.12.15, Windows 11 10.0.26300, the same CPU and GPU, numpy 2.5.4,
pandas 3.0.6, scipy 1.18.1, scikit-learn 1.9.1, matplotlib 3.11.2). `requirements.txt` is still unchanged
(`git diff 993e582 02938b0 -- requirements.txt` is empty). The palette validator of the figure guidance needs
Node.js, which is not installed; the paper figures use a fixed documented palette plus distinct markers instead
(from the docs: HANDOFF §6 item 16).

### 15.1 Git remote (new)

| Item | Value | Source |
|---|---|---|
| Remote | `origin` = `https://github.com/YazhiniRaja27/Soil-CuZn-Hyperspectral.git` | `git remote -v` (verified, files) |
| Visibility | **private** (an unauthenticated API request returned 404) | from the docs: HANDOFF §8 item 6; not re-checked for this report |
| Since | 2026-11-16; first push recorded at 11:09:03 (commit 58c33e1) | `git reflog refs/remotes/origin/main` (verified, files) |
| Pushed | branch `main` (head `02938b0` before this update; local `main` tracks `origin/main`) and all nine tags `prereg-v1` … `prereg-v1-a7`, each pointing to the commit listed in §10.5 | `git ls-remote --heads --tags origin`; `git status -sb` (verified, files) |
| Push habit | 17 pushes between 16 Nov 11:09 and 17 Nov 09:58, each within seconds of its commit (f58ece1 went out with 1cdf470; the first push carried all earlier history); 45 pushes in all up to 19 Nov 23:14:54 (`02938b0`) | `git reflog refs/remotes/origin/main` (verified, files) |
| Not pushed | everything in `.gitignore`: `data/` (HYPERVIEW2, LUCAS, Lobell spectra, S2 response file, feature caches), `results/` (units, tables, and the fitted models: 34 GB for A3 from the docs, 53 GiB for A5 and 11 GiB for A6 by `du`), `runs/*` except `runs/RUNS.md`, and all `*.npz`, `*.parquet`, `*.pdf`, `*.pptx`, `*.docx`, `*.zip`; also `.venv/` and `.claude/` | `.gitignore` (verified, files) |
| Why it matters | keeps the HYPERVIEW2 (non-commercial), LUCAS (no wholesale redistribution) and Lobell / S2 response (no redistribution) terms; the numbers of record (run folders, `results/`) exist only on this PC and in the local backups (§15.2) | from the docs: HANDOFF §8 item 6, §9 |

### 15.2 Backups (new, 19 Nov)

The outputs of record are git-ignored (§15.1), so they are copied by `scripts/backup_outputs.py` (commit e8cdf45):
`results/`, `runs/` and `PREREGISTRATION.md`, with models copied last (`--models`); a SHA-256 manifest is written
as the copy proceeds, so an interrupted backup resumes; a file at the destination that the manifest does not list
is never overwritten (the script stops); `--verify` re-reads every copy and compares its hash (docstring 1-15; `main (50-115)`;
verified, code).

| Copy | Run | Files, size | Manifest | Read-back check | Physical disk | Real backup? |
|---|---|---|---|---|---|---|
| `D:\Backup_Path\hv2bench_20261118\` | `runs/20261118_095306_backup_outputs` (2,176 s) | 8,754 files, 107.7 GB, models included | `MANIFEST.sha256` (present) | 0 mismatches | disk 0, the **same disk as the project** (D:) | **no**: a disk failure loses both |
| `C:\Backup_hv2bench\` | `runs/20261118_105901_backup_outputs_C` (792 s) | 8,761 files, 107.7 GB, models included | `MANIFEST.sha256`, 8,761 lines | 0 mismatches | disk 2 (C:) | **yes**, on another physical disk of the same PC |

Sources: the last line of each run's `log.txt` and its `status.json`; the drive-to-disk map from `Get-Partition`
(C: → disk 2, D: → disk 0); both manifests exist (verified, files). The C: copy has 7 more files because RUNS.md rows
and run folders were added between the two backups (from the docs: HANDOFF §7). Neither copy holds anything made
after 18 Nov 11:12 (A7 pre-step and analysis, paper outputs); both are on this one PC.
