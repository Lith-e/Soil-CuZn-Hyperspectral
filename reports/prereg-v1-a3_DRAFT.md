<!-- FINAL TEXT of amendment A3, prepared 2026-11-12 with the user's decisions D0-D7 applied. NOT registered until the
     user approves it and it is appended to PREREGISTRATION.md (additions only), committed and tagged prereg-v1-a3.
     The user's answers of 2026-11-12 (band 1, S2 response file, Lobell permission, comparator intervals) are applied.
     The earlier draft with the decision blocks is kept unchanged as reports/prereg-v1-a3_DRAFT_v1_decisions.md.
     No Lobell & Asner file and no LUCAS file was opened. -->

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
