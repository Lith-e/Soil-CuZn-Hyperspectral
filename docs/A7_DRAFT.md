# DRAFT: Amendment A7, moisture-aware calibration per plot (not registered; not committed, tagged or pushed)

Drafted 2026-11-18; the user's decisions on the six [DECISION] items of the first draft are recorded in "Decisions
recorded" at the end (18 Nov 2026). Nothing below is registered. No A7 code exists.

Basis: feasibility check run `runs/20261118_095030_a7_feasibility_check` (script
`hv2bench/scripts/check_a7_inputs.py`, commit c2cff66; table `runs/20261118_095030_a7_feasibility_check/results/table.md`)
= **CASE B**: Lobell-transfer (and K-M) predictions on the calibration plots do not exist; all 75 inner models and 15
outer models of B are saved, so the missing predictions can be made by inference only.

## A7.0 Motivation

The reference method (Mondrian normalised CV+ by S2 group on model B; `analysis_v08_a3.py:REF (99)`) calibrates on
as-observed plots only. Under real-derived moisture (Lobell-transfer copies, E_Lob) it under-covers the full-mask
group and over-covers the one-pixel group (A3 outcome, part 2: plot-bootstrap table, PREREGISTRATION.md 1726-1742).
M1 (MARMIT copies pooled into the calibration set, Mondrian bins on index terciles within S2 group) did not meet the
A3.3 rule on E_Lob with I_P, I_P2 or I_S2 (PREREGISTRATION.md 1744-1755). A7 tests two calibrations that use each
calibration plot's **own** wet copies instead of index bins.

## A7.1 Pre-step (CASE B): missing predictions, by inference only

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

## A7.2 Methods (both Mondrian by S2 group, on model B; 90% only)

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

## A7.3 Calibration moisture set and test sets (fixed)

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

## A7.4 Comparators

Plain CV+ (`cvplus`), the reference (`mondrian_cvplus_norm_G_S2`) and M1, on the same outer folds, held-out-soil
folds, copies and test sets as A7a and A7b. M1 = M1 with I_S2 (the only validated index; o = +1) on the same
calibration moisture set W_s, so that the contrast with A7a and A7b is the method, not the copies. The registered M1
(MARMIT copies, I_P) is reported alongside.

## A7.5 Metrics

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

## A7.6 Success rule (per method, A7a and A7b separately)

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

## A7.7 Secondary (descriptive; direction stated in advance)

For the as-observed plots: the reference method's 90% coverage by I_S2 quintile within each S2 group, with
Clopper–Pearson 95% intervals (per repeat, bounds averaged over the 3 repeats, as in §5.3 of the implementation
report). Quintile edges per S2 group over all 1,876 as-observed plots (inputs only). Expected direction: lower
coverage at the wet end in the full-mask group. I_S2 stays a sensitivity index. Across plots it mixes soil type with
moisture: pooled ρ +0.70 against 0.98–1.00 within each Lobell soil (lobfit table
`results/v0.8/a3/analysis/lobfit/20261113_094438/table.md`, line 49; PREREGISTRATION.md 1648-1649). So this result
is descriptive only.

## A7.8 Outputs

Tables (coverage, width ratio, interval score, worst slab; per cell, fold and level), the pass map (4 cells × rules
(a)-(c) × 2 methods), and the hero figure: coverage against level, by S2 group, for plain CV+, the reference, M1,
A7a and A7b, all on the same held-out-soil folds.

## Procedure

Register (PREREGISTRATION.md, additions only) and tag before any A7 code. Then commit the code; run the pre-step
(P0, then P1 and P2) as its own logged run; then the permuted-label check; then the real run. B stays the main model
whatever the result.

## Decisions recorded (user, 18 Nov 2026)

| # | Decision | Choice |
|---|---|---|
| 1 | A7b test-side s_wet | option (ii): copies of the input as presented; calibration plots the same (symmetric); wetted wet inputs are not physical levels, s_wet is a prediction-sensitivity measure |
| 2 | A7a scale | each state normalised by its own σ̂, then max over states; β = 0.1 × median as-observed σ̂ (as the reference); A7b likewise with σ_tot (β = 0.1 × median σ_tot of the calibration plots) |
| 3 | ddof of s_wet | 0 |
| 4 | seed of the test-plot MARMIT copies | 150000 + 100 r + f; the same 3 draws for all 21 inputs of a test plot |
| 5 | M1 comparator | M1 with I_S2 on W_s; registered M1 (I_P, MARMIT copies) alongside |
| 6 | K-M fold coverage for rule (b) | mean over k1–k4 |
| + | pre-step | P0 reload check of the as-observed calibration predictions ≤ 1e-12 before the Lobell inference, STOP otherwise; inference logged as its own run |
