# FIXES.md: changes to hv2bench and known issues

Rule: benchmark logic (splits, metrics, preprocessing, model definitions) is not changed to improve
scores. Only crash fixes are allowed, and each is the smallest possible change, listed here.

## Code changes to hv2bench

### v0.1.0

None. Every run in Phase 0 (smoke test and steps 1–4) used the hv2bench code exactly as unzipped,
including all 6 deep models in models_deep.py.

### v0.2.0 (round 2, requested changes A1–A3; folds, metric, spectrum averaging, band removal and seeds unchanged)

| # | File | What changed | Why |
|---|---|---|---|
| V1 | hv2bench/__init__.py | `__version__` 0.1.0 → 0.2.0 | Version tag for every v0.2 row. |
| V2 | scripts/run_benchmark.py | Writes `hv2bench_version` into config.json. | Report rows must state their version. |
| A1 | hv2bench/models_classical.py `TargetTransform` | `fit()` stores the per-element training-fold min and max; `inverse()` clips predictions to that range. | Fair comparison: stops linear and deep models from extrapolating (v0.1: ridge S nMSE > 3,000 under band removal). Applies to SkModel (plsr, ridge, svr, rf, et, hgb, xgb, lgbm) and TorchModel; HypeSpectral does not use TargetTransform. Unit test: hv2bench/tests/test_clip.py. |
| A2a | hv2bench/models_classical.py | New `HypeSpectralInFold(HypeSpectral)` and `pick_bands()`. Raw bands: per element, rank by \|Pearson r\| on the training fold (all 230 bands for B and Mn, winner-filtered bands otherwise; PRISMA patch mean), greedily take the top 7 with full-numbering index distance ≥ 6 (≥ 5 bands between picks; user choice), then always add band 191 (2214.34 nm, from wavelengths.json), which the winner chose from domain knowledge. k: RFE to 1 feature (ExtraTrees, rfe_trees trees, max_features 0.8, step 1) gives a full ranking; k ∈ {24, 28, 32, 36} by inner grouped 3-fold CV with 300-tree ExtraTrees (sklearn defaults otherwise, random_state 1). Hyperparameters: inner grouped 3-fold GridSearchCV over the winner's grid (max_depth [None, 25, 30], min_samples_leaf [1, 2, 4], max_features [0.6, 0.75, None], bootstrap False), 500 trees; refit with hs_trees trees. Choices per fold saved as `info`. | Removes the leakage of choices (bands, k, hyperparameters) that the winner made on all plots. The band rule is OUR READING of the winner's method, not their code. Note: the RFE ranking is computed on the whole training fold and then reused inside the inner CV for k, so the inner k-CV is slightly optimistic; the test fold is never seen. |
| A2b | hv2bench/registry.py | Registers `hypespectral_infold` (prisma+s2 only); passes `scan` to TorchModel. | New model / A3 option. |
| A2c | scripts/run_benchmark.py | `hypespectral*` models skip non-prisma+s2 inputs (was `== "hypespectral"`); each part also stores the model's `info` JSON, and `collect()` writes `model_info.json`. | Needed for the new model; records the in-fold choices. |
| A3a | scripts/run_benchmark.py | New `--scan {ref,fast}` (default ref), recorded in config.json. | Fast Mamba kernel. |
| A3b | hv2bench/models_deep.py | `scan()` dispatcher (module flag set by `TorchModel(scan=...)`) and `selective_scan_fast()`, which calls `mamba_ssm.ops.selective_scan_interface.selective_scan_fn` with u, dt → (b,d,l), Bm, Cm → (b,n,l), A (d,n), D (d), delta_softplus=False. `MambaBlock.forward` calls `scan()` instead of `selective_scan()`. The model definition is unchanged. | Same model, different kernel. Equivalence test: hv2bench/tests/test_scan_equivalence.py (max abs diff < 1e-3, outputs and gradients). |

### v0.2.0: environment for `--scan fast` (no hv2bench code change)

| Item | Detail | Why |
|---|---|---|
| WSL2 environment | Ubuntu 26.04 (WSL2) with `/root/hv2/.venv-wsl` (uv, Python 3.12.16, torch 2.14.1+cu130, numpy/scipy/pandas/scikit-learn at the same versions as the Windows `.venv`). Built by scripts/wsl_setup.sh; package list in requirements-wsl.txt. | mamba_ssm is Linux-only. This is the one approved exception to CLAUDE.md rule 10 (one environment). Only B5 (`--scan fast`) runs here. |
| CUDA compiler 13.3 | Extensions are compiled with nvcc 13.3. CUDA 13.0 headers clash with Ubuntu 26.04's glibc 2.43 (`rsqrtf` exception specification). torch stays cu130 (same CUDA major); the Windows driver 610.88 supports CUDA 13.3. | Build only. |
| mamba-ssm 2.3.2.post1 and causal-conv1d 1.7.0 built from the PyPI sdists, with build-flag changes only | `-std=c++17` → `-std=c++20` in both setup.py files (torch 2.14 headers require C++20); mamba-ssm compiled for sm_89 (RTX 4060) only instead of its 9 hard-coded architectures. Kernel sources unchanged. | No prebuilt wheel for torch 2.14 + CUDA 13; compile time. |
| A3 equivalence test | **PASS** (runs/20261030_115835_hv2v2_A3_scan_equivalence): fast vs ref, float32, 6 shapes including the real model sizes (b 64, L 200/51, d_inner 96, d_state 16); outputs and gradients of u, dt, A, Bm, Cm, D all within 1e-3 absolute. Largest difference: grad_A 9.77e-4 at (64, 200, 96, 16), where grad_A itself is up to 762, so the relative error is 1.3e-6 (all shapes ≤ 1.3e-6 relative). | Requirement before any `--scan fast` run. |

### v0.3.0 (round 3, Part 1: deep-model tuning; folds, metric, spectrum averaging, band removal, clipping, architecture structure and seeds unchanged)

| # | File | What changed | Why |
|---|---|---|---|
| V1 | hv2bench/__init__.py | `__version__` 0.2.0 → 0.3.0 | Version tag for every v0.3 row. |
| V2 | scripts/run_benchmark.py | Each part stores `version`; `collect()` adds a `hv2bench_version` column to fold_metrics.csv, robustness.csv, runtime.csv and model_info.json. | Version recorded per row, not only per folder. |
| T1 | hv2bench/models_deep.py `Net`, `RNN`, `SFormer` | `Net(..., width=None, dropout=None)`: `width` sets the backbone's main hidden size `d` (depth unchanged); `dropout` sets the head dropout and, for rnn and sformer only, the GRU / Transformer dropout. `RNN` and `SFormer` take a `dropout` argument (default 0.1, the old fixed value). With both None the network is the v0.2 network. | Constructor-level way to pass tuned settings without changing the default architecture. |
| T2 | hv2bench/models_deep.py `TorchModel` | New arguments `tune`, `tune_seed`, `width`, `dropout`. The training loop moved into `_train()` (same steps, same RNG order: `torch.manual_seed(seed)` immediately before building each network). With `tune=N > 0`: `sample_configs(N, tune_seed)` draws lr log-uniform [3e-4, 3e-3], weight decay log-uniform [1e-5, 1e-3], dropout {0, 0.1, 0.2, 0.3}, batch {32, 64, 128}, width {32, 48, 64, 96}; each is trained on 85% of the training-fold groups with early stopping on the other 15% (`inner_split(groups, 0.15, tune_seed)`); the lowest validation MSE (z-space, all six elements) wins; it is refitted on the whole training fold with the usual grouped 10% early-stopping split. `info` holds the chosen config, every trial (config, val MSE, epochs, seconds) and `epochs_run` of the refit; untuned models also record `epochs_run` and their default config. | Part 1A. In v0.1/v0.2, `--tune` was ignored by the deep models. |
| T3 | hv2bench/registry.py | Deep models receive `tune`, plus `tune_seed`, `wd`, `width`, `dropout` when given. | Pass-through for T2. |
| T4 | scripts/run_benchmark.py | `build(..., tune_seed=seed + 100·repeat + fold)`. | Configurations are sampled per outer fold (seeded by fold). |

Within-fold caveat (T2): the target transform and input standardisation are fitted on the whole training fold, including the 15% inner validation groups, before the trials. No test-fold data is used, but the inner validation MSE is very slightly optimistic.

Untuned models unchanged by v0.3 (checked): rnn reproduces v0.2 exactly on all 5 folds of repeat 0 (runs/20261030_174922_hv2v3_regression_untuned). sformer differed in the third decimal on folds 1–3 of that run; runs/20261030_180102_v03_untuned_equivalence trained sformer r0f1 once with the v0.2 fit() (copied verbatim) and twice with the v0.3 fit(): scores 0.5428 (v0.2), 0.5406 and 0.5595 (v0.3, two identical calls). The two v0.3 calls disagree with each other, so the difference is GPU run-to-run non-determinism, not the code change. Both checks ran while another job shared the GPU; in v0.1 → v0.2 (GPU not shared) sformer was bit-identical.

### v0.4.0 (week 1 of the approved plan, 2026-11-04; folds, metric, spectrum averaging, band removal, clipping, model definitions and seeds unchanged; no v0.3 result file touched; new outputs in results/v0.4/)

| # | File | What changed | Why |
|---|---|---|---|
| P0 | PREREGISTRATION.md (project root) | Pre-registration committed and tagged `prereg-v1` (commit aeca577) before any v0.4 analysis. The project folder became a git repository on 2026-11-04 (Git for Windows 2.56; baseline commit b45bc5d = v0.3.0 code). Code and docs are tracked; data/, runs/, results/ and binaries are not (.gitignore). | Task 0. |
| V1 | hv2bench/__init__.py | `__version__` 0.3.0 → 0.4.0 | Version tag for every v0.4 row. |
| C1 | hv2bench/conformal.py (new) | Target-space helpers (log for LOG_TARGETS in models_classical.py, raw for B and Mn), exact order-statistic indices (rational arithmetic), interval methods none / split / cqr / cvplus / cvplus_norm / mondrian, merge rule (< 150 calibration plots), Clopper-Pearson, Winkler score, AUSE, and adapters that read per-tree predictions from ExtraTrees `estimators_` (HypeSpectral / HypeSpectralInFold / SkModel). No existing model is changed: the winner still trains on raw mg/kg; target space = log of its output (PREREGISTRATION.md item 3). | Task 1. |
| C2 | scripts/run_conformal.py (new) | Resumable runner: 7 cached fits per outer fold (full, split 80/20, 5 CV+ inner refits of the whole pipeline); intervals and metrics computed from the cache. Inner CV+ folds: `repeated_folds(groups_tr, 5, 1, seed=10000 + 100 r + f)`; split: `inner_split(groups_tr, 0.2, seed=20000 + 100 r + f)`. Checks the outer folds against an earlier folds.csv and the point predictions against an earlier predictions.csv. | Task 1. |
| C3 | tests/test_conformal.py (new) | Synthetic coverage, Mondrian, CV+ index and back-transform tests (ridge base). | Task 1 tests. |
| W1 | scripts/run_hv2bench.py (project wrapper, not hv2bench) | `--results DIR` puts results outside the run folder; a `run_summary.txt` written by the script becomes the RUNS.md summary. | v0.4 outputs live in results/v0.4/. |

| X1 | hv2bench/proxies.py (new) | The nine pre-registered proxies (item 5), audit water-band list, per-plot validity (finite, > 0), upper-hull band depth, plus S2 B12/B11 (extra, not pre-registered). | Task 2. |
| X2 | scripts/check_proxies.py (new), tests/test_proxies.py (new) | Descriptive Spearman / partial Spearman with grouped bootstrap CIs; no model fitting. | Task 2. |
| I1 | hv2bench/features_invariant.py (new) | snv / cr / sgd1 / clr per spectrum inside fit() and predict() (`Transformed` wrapper); audit-dropped PRISMA bands set to 0 after the transform; S2 transformed for snv and clr only. `SkModelProxies`, `HypeSpectralInFoldProxies`: the 9 proxies appended as features (winner: before RFE). | Task 3. |
| I2 | hv2bench/robustness.py | Added `additive_offset` (PRISMA and S2, clipped at 0), `contiguous_dropout` (one seeded contiguous run of usable bands, interpolated) and `V04_TESTS` (offset ±0.01/±0.02, gain 0.9/0.95/1.05/1.1 via the existing PRISMA-only `brightness`, random and contiguous removal 10/30/50%). `DEFAULT_TESTS` unchanged. | Task 3. |
| I3 | scripts/run_invariant.py (new) | Resumable runner; raw models refitted for repeat 0 only (robustness) and checked against v0.2 B1/B2 predictions; their 15-fold accuracy comes from v0.2. | Task 3. |

Note: the brief says the target transforms are in data.py; they are in models_classical.py (`LOG_TARGETS`, `TargetTransform`). conformal.py imports `LOG_TARGETS` from there.

### v0.4.0: run settings and known issues (2026-11-04)

| # | Item | Detail |
|---|---|---|
| R1 | Timing (stop rule b) | One in-fold winner fit (r0f0, whole outer training set) took 1,290 s (runs/20261104_153955_v04_conformal_time_winner), vs 500–660 s in v0.2 B2 with the same package versions. Windows was updated in between (build 22631 → 26300); cause not established. The fit used ~1.7 of 24 cores on average (2,184 CPU-s / 1,290 s), so fits are run side by side. |
| R2 | Parallel workers | User-approved 2026-11-04: Task 1 runs as 3 identical worker processes sharing units through lock files (`--claim`); Task 3 starts with 1 worker, a 2nd after the Task 1 debug run ends, 3rd and 4th after the Task 1 fits end. Every fit is deterministic (fixed random_state), so the split of work across processes does not change any number. |
| R3 | `--backend threading` | Used for all v0.4 Task 1 (except the loky unit r0f0/full from the timing run) and Task 3 fits, with `--n-jobs 6` per job, run by scripts/v04_orchestrate.ps1. Reason: K4. Equivalence: the r0f0/full unit refitted with threads is compared with the loky unit (results/v0.4/equiv_threading/comparison.json). With 4–5 jobs side by side the machine runs at ~25 busy cores (was ~1.7 per lone fit). |
| K4 | loky worker pool on Windows | `BrokenProcessPool` (worker: `OSError: [WinError 6] The handle is invalid` in the call-queue semaphore) inside the winner's GridSearchCV: twice in Task 3 smoke fits, then repeatedly when 3–4 winner jobs ran side by side, also with n_jobs 6 and 12 GB free (so not memory; a first round with n_jobs −1 also had a worker killed). Retrying in the same process failed again. The tuned-ET debug run (searches back to back) never failed. Not root-caused. Action: threading backend (R3); `fit_with_retry` kept as a safety net; attempts saved per unit (`fit_attempts`). |
| N1 | Zero reflectance | PRISMA cached means contain values ≤ 0 only in audit-dropped bands (495 patch / 1,611 soil-pixel values); retained bands are ≥ 0.0072. The −0.02 offset perturbation (clipped at 0) can create zeros in retained bands; `clr` then uses the floor 1e-6, so clr rows under −0.02 offset should be read with that in mind. |

### v0.4.1 (2026-11-05): deterministic Hype-Spectral PCA (user decision: fix and restart)

| # | File | What changed | Why |
|---|---|---|---|
| K5 | hv2bench/models_classical.py `HypeSpectral.fit_transformers` | Both PRISMA PCAs use `svd_solver="full"` (exact SVD). The S2 PCA is unchanged (scikit-learn already picks the deterministic `covariance_eigh` solver for 12 bands). | With the default `"auto"`, scikit-learn 1.9 picks the randomized solver for a 1,500 × 230 matrix, without a seed: two fits differed by up to 2e-3 in the components, which changed the in-fold band ranking, k and grid-search choices. Fold 0 of repeat 0, three runs of identical code: Cu nMSE 0.5744 (v0.2), 0.5707, 0.5769; Zn 0.3266, 0.3232, 0.3290. Present since v0.1 (affects `hypespectral` and `hypespectral_infold`); v0.2/v0.3 winner rows carry this run-to-run noise (15-fold means were unaffected to 3 decimals: the unseeded v0.4.0 run gave Cu 0.537, Zn 0.375, score 0.422 vs v0.2 0.536, 0.375, 0.422). Test: tests/test_pca_determinism.py. |
| V2 | hv2bench/__init__.py | 0.4.0 → 0.4.1 | Rows made with the seeded PCA are tagged 0.4.1. |
| A1 | results/v0.4/_unseeded_pca/ | All v0.4.0 winner outputs (Task 1: 105 units; Task 3: 24 parts; threading equivalence fit; worker logs) moved here, not deleted. Not used for final tables. | Keep v0.4.0 and v0.4.1 outputs apart. |
| I4 | scripts/run_invariant.py | Winner reference for the Task 3 statistics = v0.4.1 Task 1 full-fold fits (`load_ref`); ExtraTrees reference stays v0.2 B1 (the Task 1 debug run reproduced its predictions to 1e-13 mg/kg). | The v0.2 winner rows are not reproducible (K5). |
| W2 | scripts/run_hv2bench.py | `leaderboard()` returns nothing for a fold_metrics.csv without model/inputs/target columns. | The wrapper crashed after the conformal script had written all its outputs (debug run and v0.4.0 assembly). |

The threading-vs-loky comparison of 2026-11-04 is void: its difference came from K5. With the seeded PCA every fit is deterministic; run-to-run identity is checked by comparing the Task 3 `winner_raw` repeat-0 refits with the Task 1 full-fold fits (reproduction_check.json).

### v0.5.0 (week 2 of the approved plan, from 2026-11-07; folds, metric, spectrum averaging, band removal, clipping, model definitions and seeds unchanged; no v0.4 output touched; new outputs in results/v0.5/)

| # | File | What changed | Why |
|---|---|---|---|
| V1 | hv2bench/__init__.py | `__version__` 0.4.1 → 0.5.0 | Version tag for every v0.5 row. |
| P1 | PREREGISTRATION.md | Amendment A1 (A1.1–A1.9) appended under "Amendments", dated 2026-11-07, committed and tagged `prereg-v1-a1` before any OSSL or simulation result. Text above "Amendments" byte-identical to tag `prereg-v1` (checked). Note: the Task 4 site-shift assembly (coverage results) ran at 15:34 on 2026-11-07, after the classifier result (14:41) that A1.9 records and before this commit, at the user's instruction. | Task 0. |
| L1 | hv2bench/FIXES.md | Line endings restored to LF. Commit b8bb504 had rewritten the whole file with CRLF (Python text-mode write on Windows); content unchanged. | Clean diffs. |
| E1 | requirements.txt | `pypdfium2==5.15.0` added to .venv (uv) to render PDF pages of the MARMIT thesis; not used by hv2bench code. | Reading equations from page images. |
| S1 | scripts/run_site_shift.py (new) | Site-shift test: winner fitted on the 1,502 S2 full-mask plots (unit `full`) plus 5 CV+ refits (`inner0-4`, folds `repeated_folds(groups[source], 5, 1, seed=40000)`), cached and resumable with lock-file workers (R2/R3 settings); CV+, normalised CV+, weighted CV+ (`weighted_cvplus`), local recalibration on n target plots (200 draws, seed 50000); shift classifier (logistic regression on the winner's 52 PCA features, C by 5-fold stratified grouped CV, seed 60000). Weighted CV+ = Tibshirani et al. 2019 weighted quantile applied to the CV+ bounds, by analogy with JAW (Prinster et al. 2022, arXiv:2207.10716, proved for jackknife+ only). | Task 4. |
| S3 | scripts/run_site_shift.py | Weighted CV+ is no longer computed in the assembly; rows carry status "not applicable: no covariate overlap (out-of-fold AUC 1.000, weights unbounded)" (PREREGISTRATION.md A1.9, user decision 2026-11-07). Added `descriptive_check`: out-of-fold AUC per PCA block (same C selection), the 3 largest standardised classifier coefficients, and a source-vs-target mean ± 1 SD spectra figure; the refitted classifier must reproduce the saved weights. | Stop rule (d) met: AUC 1.000. |
| S2 | tests/test_site_shift.py (new) | Weighted CV+ with equal weights equals CV+ exactly; under a known Gaussian shift, oracle weights restore coverage. | Task 4 tests. |
| U1 | hv2bench/usgs.py (new), scripts/select_endmembers.py (new) | Reader for USGS splib07a ASCII spectra and the A1.8 endmember selection rule (instrument range, no deleted channels in 400-2500 nm, purity c/d excluded, mixtures excluded, title-token classes); writes results/v0.5/endmembers/. | Task 0 (A1.8). |
| O1 | hv2bench/ossl.py (new) | OSSL v1.2 loader for the CC-BY rows (KSSL.SSL, ICRAF.ISRIC; licence checked on load), spectra with every 2-nm value in 400-2500 nm, cached in data/features/ossl/; Gaussian resampling to the PRISMA centres (FWHM = local band spacing or fixed), responses truncated to 400-2500 nm and renormalised; additive noise with sigma_b = median band reflectance / SNR (A1.4). | Task 1. |
| O2 | scripts/validate_proxies.py (new) | Task 1 validation: constituent proxies (Spearman, bootstrap CI, 5-fold CV R², by dataset and clay tercile) and Fe-oxide mixtures with the A1.8 spectra, at FWHM spacing/14 nm x SNR 100/200; decision at primary FWHM; if SNR 100 and 200 disagree the proxy is left undecided and reported. Resumable cache in results/v0.5/validation/cache/. | Task 1. |
| M1 | hv2bench/simulate.py (new), tests/test_simulate.py (new) | MARMIT (thesis eqs. 2.17, 2.18, 3.1-3.5; theta 15 deg; r12 = 1 - t12), water tables spliced as in the official MARMIT README (Segelstein n; Buiteveld / Kou / Wieliczka alpha), levels m0-m7 (A1.5); linear cover mixing (A1.6); `parallel_proxies` (proxies.py on row chunks in processes, same numbers). Tests: eps = 0 returns the dry spectrum, normal-incidence Fresnel, diffuse air-water reflectance ~0.066, monotonic darkening with L. | Task 2. |
| M2 | scripts/run_mixing.py (new) | Task 2 runner: moisture, vegetation and residue cover one at a time, vegetation x moisture (moisture on the soil component, then mixing), per A1.8 spectrum and median; failure levels (A1.7); NDVI_P / CAI at each cover; proposed applicability rule (not applied). MARMIT on the 2-nm grid, then resampling; mixing done after resampling (both linear). Noise sigma_b from Task 1. Cached per block (float32). | Task 2. |
| G1 | scripts/check_proxies_subgroups.py (new) | Task 3: week-1 `all_stats` and the same grouped bootstrap within S2 groups, plots not flagged by the proposed rule, and the two components of a 2-component GaussianMixture (standardised OM_vis, OM_relslope, NDVI_P, CAI; n_init 10, random_state 0); subgroups run in parallel processes (same seeds). | Task 3. |
| N1 | hv2bench/bottleneck.py (new), scripts/run_bottleneck.py (new) | Task 6: f(c) = HGB (benchmark hgb search space, RS-12, inner grouped 3-fold) with monotonic_cst from A1.3 and NDVI_P, CAI, NDVI_S2 unconstrained; g(x) = `HypeSpectralInFoldResidual.fit_targets`, which repeats the per-element body of HypeSpectralInFold.fit (unchanged) for Cu and Zn with residual targets (the winner can take a residual target, so the ExtraTrees fallback is not used); lambda by the residual-share rule; resumable lock-file units; NB / Wilcoxon / Holm reused from run_invariant / summarize. Note: g_oof for lambda uses residuals from f_oof computed over the whole training fold, so the inner g fits see residuals whose f models were trained with the held-out inner fold (second-order, inside the training fold only). Permuted-concept refits reuse the unpermuted fold's hyperparameters. | Task 6. |
| R1 | scripts/run_robustness_v05.py (new) | Task 7: repeat-0 refits of winner_raw / _proxies / _sgd1 / _clr and the bottleneck (g refitted to the Task 6 residuals; clean predictions checked against Task 6); perturbations V04_TESTS, MARMIT moisture at band centres (PRISMA + S2; PRISMA only and S2 only reported), one-window band removal for each proxies.WINDOWS entry; bottleneck six-element score uses winner_raw for B, Fe, S, Mn; hypotheses by mean-over-levels Δ score difference with tie |D| < 0.02. | Task 7. |
| B1 | scripts/run_budget.py (new) | Sampling-budget curves (remaining MSE after lab-testing the top-k% plots) and AUSE from results/v0.4/conformal/intervals.parquet; reuses `conformal.sparsification` / `conformal.ause`. No fitting. | Task 5. |
| B2 | scripts/v05_bottleneck.sh, scripts/v05_robustness.sh (new) | Launchers: 3 (Task 6) / 4 (Task 7) claiming workers, n_jobs 6, threading backend, then assembly/analysis. Task 7 uses kappa 0.5: no kappa was non-inferior for both Cu and Zn in Task 6 (results/v0.5/bottleneck/table_bottleneck.md), so the pre-stated fallback (lowest mean (Cu+Zn)/2 nMSE, variant a) applies; kappa 0.5 and 1 tie exactly (lambda = 1 in every fold), the smaller is used. | Tasks 6–7. |
| F1 | hv2bench/fig_v05.py (new), scripts/redraw_robustness_v05.py (new), scripts/run_robustness_v05.py | Task 7 figure code moved unchanged in content to hv2bench.fig_v05 (run_robustness_v05.py imports it). Window-removal ticks now show the full window name and range (e.g. 'Fe1_hull 450–650 nm'; before: first word only, so names repeated); window panel wider; offset/gain levels plotted in numeric order. redraw_robustness_v05.py redraws from an existing robustness.csv without loading data or refitting; it imports no scikit-learn (Windows Smart App Control, enforcement mode since 2026-11-09, blocks unsigned scikit-learn .pyd files; Code Integrity events 3033/3077). Original output results/v0.5/robustness/fig_robustness_v05.png kept. | User request 2026-11-09. |

### v0.5.1 (2026-11-09): week-2 diagnostics D1–D5 (diagnostics only; no regression model refitted; no v0.5 output edited; new outputs in results/v0.5.1/diagnostics/)

| ID | File | Change | Reason |
|---|---|---|---|
| V2 | hv2bench/__init__.py | `__version__` 0.5.0 → 0.5.1. | User request (v0.5.1 diagnostics). |
| Q1 | scripts/diagnostics_v051.py (new) | Checks D1–D5 and the summary file. Reads the published Task 2, 4, 6 and 7 outputs and results/v0.4/conformal/intervals.parquet; reuses the Task 4 and Task 7 functions (`run_site_shift.shift_classifier`, `pca_features`, `DRAW_SEED`; `run_robustness_v05.perturbations`; `conformal.*`). The only model fitted is the D1 logistic shift classifier (same C grid, StratifiedGroupKFold seed 60000). Per-plot mask statistics are cached in data/features/hv2bench_v051/mask_stats.parquet. Recomputed values are asserted equal to the published ones (PCA features, nMSE, interval coverage, local draws). | User request 2026-11-09. |
| Q2 | scripts/diagnostics_v051.py | Formatting fixes during the session: `\|` escaped in markdown cells (pandas 3 string dtype), D5 "at" column, D4 figure title ("only the upper tail leaves the training range"). D4 and D5 were re-run into the same folders; the superseded runs' full tables stay in their runs/*/log.txt. | Table rendering; title must match the result. |
| Q3 | (text correction, no code) | Week-2 summary sentences on OM_vis robustness corrected (D5, results/v0.5.1/diagnostics/D5_reconcile_rho/table.md). "Median \|ρ\| ≥ 0.60 everywhere" was wrong (lowest median 0.596, 80 % green cover on m4 soil, SNR 100); "≥ 0.70 when wet" was moisture alone on bare soil (one ρ per level, lowest 0.703 at m4, not at the wettest level m7 = 0.719). Correct sentence: "In the Task 2 simulation, \|ρ\| between OM_vis and organic carbon stayed ≥ 0.70 under moisture alone (lowest 0.703, at m4); the median across endmember spectra stayed ≥ 0.69 under green cover alone and ≥ 0.73 under residue alone, and fell to 0.596 for 80 % green cover on moist soil (m4, SNR 100). No condition's median fell below 0.5, but one green-vegetation spectrum (record 20930, blue-spruce needles) did: 0.42 at 80 % cover, 0.22 with moisture." The published Task 2 output is unchanged. | D5. |

### v0.5.2 (2026-11-09): checks C1–C6 (no regression model refitted; no published output edited; new outputs in results/v0.5.2/checks/, one timestamped folder per run)

| ID | File | Change | Reason |
|---|---|---|---|
| V3 | hv2bench/__init__.py | `__version__` 0.5.1 → 0.5.2. | User request (v0.5.2 checks). |
| Y1 | scripts/checks_v052.py (new), scripts/v052_check.sh (new) | Checks C1–C6 and checks_summary.md. Refuses an existing non-empty output folder; the launcher gives every run a new timestamped folder. Reuses the D1 mask statistics (diagnostics_v051) and caches test-set mask statistics and per-band PRISMA zero flags in data/features/hv2bench_v052/. Only model fitted: the D1 / Task 4 logistic shift classifier in C2 (training plots only), applied to test inputs. | User request 2026-11-09. |
| Y2 | hv2bench/fig_v05.py | New function `figure_v2` (paper legend names, clean point in offset and gain panels, markers only in the window panel, optional Cu + Zn metric). The existing `figure` is unchanged. | C6. |
| Y3 | scripts/checks_v052.py | C4: per-element table of zero-band picks added; C4 re-run into a new folder, first C4 run marked SUPERSEDED. | The source-level summary mixed elements. |

### v0.5.3 (2026-11-09): Part A checks A1–A3 (no model refitted; saved predictions only; outputs in results/v0.5.3/, one timestamped folder per run)

| ID | File | Change | Reason |
|---|---|---|---|
| V4 | hv2bench/__init__.py | `__version__` 0.5.2 → 0.5.3. | User request (v0.5.3). |
| Z1 | scripts/checks_v053.py (new), scripts/v053_check.sh (new) | A1 group-mean baseline, A2 between/within-group decomposition (v0.4.1 winner units; v0.2 B1 tuned ExtraTrees predictions, folds asserted equal to the benchmark folds), A3 fold-level Cu + Zn deltas from the Task 7 units (asserted equal to robustness_folds.csv), checks_summary.md. Refuses an existing non-empty output folder. | User request 2026-11-09. |
| Z2 | hv2bench/fig_v05.py | `figure_v2`, metric "cuzn": uses d_cuzn_mean / d_cuzn_std (± SD) when the table has them; otherwise unchanged (no error bars). | A3. |

## Known issue K3 (no code change)

| # | Where | Issue | Effect | Action |
|---|---|---|---|---|
| K3 | sformer (Transformer encoder) on CUDA when another process shares the GPU | Not bit-reproducible run to run (one fold: 0.5406 vs 0.5595 for two identical fits). Likely non-deterministic attention/GEMM kernels whose reduction order depends on GPU scheduling. | Fold-level noise in sformer rows produced on a shared GPU. | The final v0.3 Windows deep run (hv2v3_T12_deep_tuned) ran with the GPU to itself. |

## Known issues (no code change)

| # | Where | Issue | Effect | Action |
|---|---|---|---|---|
| K1 | models_deep.py `RNN` (bidirectional GRU) on CUDA, torch 2.14.1+cu130, cuDNN 9.24, Windows 11 | Python exits with 0xC0000409 (3221226505) at interpreter shutdown, after `collect()` has written every output. Reproduced in isolation: `--models rnn` exits with -1073740791; ridge, cnn1d, sformer, gmamba and edl exit 0. | None on results: every part, CSV and summary is written before the crash. | No hv2bench change. The project run logger (scripts/run_hv2bench.py) records it as a warning when the `collected N units` line was printed. |
| K2 | lightgbm 4.7.0 on Windows | `import lightgbm` alone fails (lib_lightgbm.dll cannot find vcomp140.dll). | None in hv2bench: models_classical.py imports scikit-learn first, which loads vcomp140.dll. | None. |

## Run-setting changes (not code)

| Step | Change | Reason |
|---|---|---|
| 3 | s2mamba and gmamba run with REDUCED settings: repeat 0 only (5 folds); gmamba `--epochs 50 --patience 10` on prisma and prisma+s2; s2mamba `--epochs 20 --patience 10` on prisma+s2 only. | Pure-PyTorch scan: s2mamba took 168 s/epoch and gmamba 23 s/epoch on the real data. At full settings that is at least 43 h and at least 6 h. Approved by the user on 2026-10-28. |
| v0.3 1B | Deep tuning budget: `--tune 12` (as requested). A first Windows attempt (hv2v3_T_deep_tuned) was stopped during its first fold because the timing estimate was over 10 h. That estimate was inflated by the WSL Mamba run sharing the GPU (rnn trials 23–69 s shared vs 5–18 s alone). The user first chose `--tune 8` (hv2v3_T8_deep_tuned, stopped after rnn), then, with the corrected estimate (≈ 5.7 h alone), switched back to `--tune 12`. Final rows: Windows hv2v3_T12_deep_tuned and WSL hv2v3_T_mamba_tuned, both `--tune 12`. | Run time; 10 h limit. |
| 2-4 | `--cache-dir data/features/hv2bench` added | Reuses the per-plot feature cache already built from the same raw files (project layout: derived features live in data/features/). It does not change any number. |
