<!-- DRAFT of amendment A3, written 2026-11-11. NOT registered. To be appended to PREREGISTRATION.md (additions only)
     after the user's approval; [DECISION Dn] blocks are then resolved and removed, and the date becomes the commit
     date. Nothing in PREREGISTRATION.md has been changed. No Lobell & Asner file and no LUCAS file was opened. -->

### A3 ([commit date], after the A2 runs and the v0.7 analyses; tag `prereg-v1-a3`)

Supervisor's decision (11 Nov 2026): the alternative direction applies (A2.1, A2.5). The priority is a rigorous and
honest contribution, not accuracy. Central research question: **"Can we reliably estimate soil Cu/Zn from satellite
spectra under varying soil moisture, while quantifying when and why predictions become unreliable?"** The title
(A2) does not change. No new model family is introduced: A3 adds calibration, diagnostics and descriptive analyses
around the existing in-fold winner.

Code at the time of writing: hv2bench 0.6.0.dev0 (commit caf57e8). Items 1–12, A1 and A2 stay as they are unless
A3 changes them.

**What was known when A3 was written.** All results up to v0.7: the A2 outcome (pilot NOT SUCCESS; point-error
increase under MARMIT m5–m6 and Kubelka–Munk k1–k4 for seven models, repeat 0), the per-S2-group conformal table of
the v0.4.1 winner on unperturbed plots (results/v0.7/conformal_groups/20261111_115545/table.md), the band-pick
table (results/v0.7/interpretability/20261111_115548/table.md), and one label-free band check made for this
amendment (results/v0.8/prep/nsmi_bands/20261111_160259/table.md; A3.2). **Not known:** any interval coverage under
simulated moisture, any value of a moisture index on simulated wet copies, any reliance result, anything from the
Lobell & Asner data or the LUCAS files (none of these files was opened before this amendment was committed).
Because the pilot already showed that point error rises under moisture, a drop in coverage under moisture is
expected; A3.1 measures its size, it does not test whether it exists.

Names used below: *as-observed* = the HYPERVIEW2 spectra as delivered (their field moisture is unknown; "dry" in
A1–A2 means this state). *Wet copy* = a spectrum after a moisture model has been applied to it. Moisture models:
MARMIT (A1.5; levels m1–m7), Kubelka–Munk (A2.4; levels k1–k4), Lobell-transfer (A2.4 conditional test; A3.5).

**A3.0 Main model (post-hoc deviation from A2.3, labelled as such).**

A2.3 registered that the main results keep the v0.4.1 winner unless the zero-band sensitivity exceeded 0.02 nMSE.
It did not (Cu −0.004, Zn +0.003), so by A2.3 the v0.4.1 winner stays the main model. A3 deviates from this rule
**after seeing the results**:

- **Main model:** the in-fold winner **without** the 15 zero-affected PRISMA bands (A2.3 definition,
  `HypeSpectralInFold(drop_bands=ZERO_BANDS)`; unit name `nozero`).
- **Sensitivity check:** the v0.4.1 winner (with these bands), reported next to it.
- **Reason:** band 227 (2477 nm), a zero-artefact band tied to the S2 group (A2.3), is the highest-ranked Zn band
  pick in 15 of 15 outer-fold fits (mean rank 1.1; picked in 97 of 105 saved fits; v0.7 table). A model whose first
  Zn band is a data artefact is not a defensible basis for a paper about reliability, even though removing the
  bands changes accuracy by less than 0.02.
- **How it is reported:** as a deviation from A2.3 decided after the A2.3 result and the v0.7 pick table were seen.
  The A2.3 comparison (15 folds) is reported in full in the main text. Accuracy of the two models differs by less
  than the 0.02 tie band, so no accuracy claim depends on the choice.

*Saved outputs for the main model* (results/v0.6/a2/units/nozero__r{0,1,2}f{0–4}.npz; hv2bench/scripts/
run_v06_a2.py:121-134):

| What | Saved? |
|---|---|
| Point predictions, six elements, unperturbed, 15 folds | yes → accuracy: Cu 0.534 ± 0.035, Zn 0.377 ± 0.030, score 0.420 ± 0.014 (results/v0.6/a2/analysis/20261110_232124/summary.md) |
| Point predictions under MARMIT m1–m7, Kubelka–Munk k1–k4, offset, gain, window removal | repeat 0 only (5 folds) |
| Per-tree SD (σ̂), inner CV+ fits | **no** |
| Fitted models | **no** (no run of this project saved a fitted model) |

*What must be recomputed:* the per-S2-group conformal table (T9) and the sampling-budget curve (T10, F5) for the
main model. Both need σ̂ and the five inner CV+ fits per outer fold, so **a refit is needed**: 15 full fits + 75
inner fits (K = 5; inner folds seeded 10000 + 100 r + f, as in v0.4, so the inner folds are those of the v0.4.1
conformal run). The same units also store everything A3.1–A3.4 and A3.7 need (below), so this is the only refit
of the main model. The budget curve is then recomputed from the new intervals with the v0.5 Task 5 code; no
further fit. The split-conformal and CQR rows of T8 are not recomputed: they stay with the v0.4.1 winner in the
supplement.

*Main-model units* (new folder results/v0.8/a3/units/; resumable, one file per fit, as in v0.4):

- Each unit stores, for the test fold (and for an inner unit also its calibration fold), the prediction, the
  target-space prediction and σ̂ (items 3 and 11) for: the as-observed inputs; MARMIT m1–m7; Kubelka–Munk k1–k4;
  the calibration wet copies of A3.3; and, for the full units, the zone perturbations of A3.7.
- **Reproduction check and stop rule:** the unperturbed predictions of every new full unit must equal the saved
  A2.3 `nozero` predictions (max |difference| ≤ 1e-9 mg/kg). If not: stop and report.
- Sensitivity model (v0.4.1): its results on as-observed plots already exist (T7–T10, 15 folds) and its repeat-0
  point predictions under moisture exist (`winner_raw`). Its coverage under moisture is **not** computed.

[DECISION D0: which bands the main model drops.] The label-free band check made for A3.2 found that the argument
used against band 227 also applies to **band 143 (1803 nm)**. It lies inside the water-vapour absorption (median
reflectance 0.011 in the S2 full-mask plots, 0.083 in the one-pixel plots), it is in the benchmark's audit list,
the winner keeps it, and it is a Zn band pick in 15 of 15 outer-fold fits (102 of 105 saved fits; v0.7 table).
Removing only the zero bands leaves it in the main model. Two options:
- (A) *as instructed:* main model = winner without the 15 zero bands. Band 143 stays; A3.7 will then measure how
  much the model relies on it, and the paper says so. All saved A2.3 and pilot results apply unchanged.
- (B) main model = winner without the zero bands **and** without the three other audit-list bands the winner
  keeps: 142 (1794 nm), 143 (1803 nm), 226 (2469 nm) (hv2bench/hv2bench/data.py:23-25; median reflectance in
  full-mask plots 0.031, 0.011, 0.035). Cost: no extra fits (the 90 units are refitted anyway), but the saved
  A2.3 accuracy and the reproduction check no longer apply to it, the six-element score needs six-element fits
  (D1), and the A2 pilot comparator (8a) stays the A2.3 model, so main model ≠ comparator.
My recommendation: (B) is the more defensible model, (A) is the smaller deviation. The text above is written
for (A). [END D0]

[DECISION D1: fit Cu and Zn only.] The winner fits each element separately on shared PCA transformers
(models_classical.py:345-378), so fitting only Cu and Zn should give bit-identical Cu and Zn predictions at about
one third of the time. Proposed: add an `elements` option, fit Cu and Zn only in all A3 units (main-model units,
8a, Lobell, 8b), gated by an identity test: one repeat-0 fold per model refitted Cu/Zn-only must reproduce the
saved unit exactly (max |difference| = 0); if the test fails, all six elements are fitted. The six-element score
of the main model already exists for 15 folds (A2.3). *Unverified:* the one-third time (assumes equal fit time per
element). [END D1]

**A3.1 Coverage under simulated moisture.**

- Intervals: the four CV+ methods of T9: plain CV+, normalised CV+, Mondrian CV+ (G_S2) and Mondrian normalised
  CV+ (G_S2) (items 3, 4, 11; unchanged). They are calibrated on the **as-observed** training plots only. Mondrian
  normalised CV+ (G_S2) is called the **reference method** below.
- Test inputs: every test plot's PRISMA and S2 means are replaced by its wet copy (both sensors together, as in
  Task 7); the label does not change. Levels: MARMIT m1–m4 (main range), MARMIT m5–m7 (stress test), Kubelka–Munk
  k1–k4. Results are reported **separately per moisture model and never pooled across models**.
- Design: main model, grouped 5×3, all 15 folds. Per repeat every plot appears once per level.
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
NSMI named by Fabre et al. 2015, section 3.1, and the MARMIT thesis, pp. 29 and 75). NSMI on bands 143/179 is
therefore **not used**; its values are reported once, to document the failure.

*Indices registered:*

| Name | Formula | Bands | Source | Role |
|---|---|---|---|---|
| I_P | (R2076 − R2230)/(R2076 + R2230) | PRISMA 174 (2077.8 nm), 193 (2229.8 nm) | NINSOL, Fabre et al. 2015 (wavelengths 2.076 and 2.228 µm, both inside an atmospheric window; formula as in the MARMIT thesis, Table 2.1) | **primary** (the fallback band pair) |
| I_P2 | (R1756 − R2119)/(R1756 + R2119) | PRISMA 138, 179 | NSMI with its short band moved to the nearest usable band below 1803 nm outside the audit list (mechanical rule, prep_a3.py); *unsourced* as an index | sensitivity |
| I_S2 | (B11 − B12)/(B11 + B12) | S2 1610 nm, 2190 nm | the NSMI form on the two S2 SWIR bands; *unsourced* as a soil-moisture index (search: "Sentinel-2 SWIR normalised difference bare soil moisture B11 B12"; Sadeghi et al. 2017 use B12 for soil moisture in another form) | S2 version |

All are computed on the plot spectra the model uses (PRISMA patch mean; S2 soil-masked mean). Known limits, stated
with every result: the index wavelengths and the index–moisture relation depend on the soil (thesis p. 29; clay
dependence of NINSOL: Oltra-Carrió et al. 2015); band 174 lies next to the removed 1900 nm window and its level
differs between the S2 groups (table above), so every use of the index is made **within S2 group**; on the
as-observed plots I_P2 and I_S2 do not agree (Spearman ρ = −0.06; same run), which is expected if the two sensors
saw the fields on different days and is reported as a caution.

*Orientation:* o = the sign of the pooled Spearman ρ between the index and the water amount on the MARMIT copies
(below). "Wetter" means larger o × index. The sign must be the same on Kubelka–Munk and on Lobell & Asner.

*Validation rule (rank agreement with known moisture).* Water amount: MARMIT φ = L·ε over m0–m4; Kubelka–Munk w
over the as-observed state and k1–k4; Lobell & Asner: the measured SMC.

| Check | Data | Statistic | Threshold |
|---|---|---|---|
| V1 within plot | each training plot's copies, MARMIT m0–m4 and Kubelka–Munk k0–k4 | Spearman ρ between index and level, per plot | median \|ρ\| ≥ 0.9 and the same sign in ≥ 95% of plots |
| V2 across plots (the practical case: the dry state of a plot is unknown) | all plots × levels pooled, within each S2 group | Spearman ρ between index and water amount | \|ρ\| ≥ 0.5 (the item-6 threshold) in both S2 groups, for MARMIT and for Kubelka–Munk |
| V3 measured | Lobell & Asner spectra resampled to the PRISMA bands (A1.4 rule) and the S2 bands | Spearman ρ between index and measured SMC, per soil; and pooled over soils | per soil \|ρ\| ≥ 0.8 in at least 3 of the 4 soils; pooled \|ρ\| ≥ 0.5; sign as in simulation |

An index is **validated** if V1–V3 hold; **simulation-validated only** if V1–V2 hold and the Lobell & Asner data
are not usable; **not validated** otherwise. If I_P is not validated, A3.3 and A3.4 are still run and reported, but
as exploratory, and no success is claimed for them. Thresholds 0.9, 95% and 0.8 are *unsourced* (our choice).

[DECISION D2: primary index.] I_P (NINSOL pair) as primary and I_P2 as sensitivity, as written; or the reverse.
[END D2]

**A3.3 Moisture-aware calibration (a calibration method, not a new model).** The main model and its fits are
unchanged; only the conformal calibration set and its grouping change.

- **Calibration data: MARMIT only.** In each outer training fold every training plot gets C = 3 MARMIT wet copies,
  L ~ U(0, 0.052 mm), ε ~ U(0, 1) (the m0–m4 box of A2.4; both sensors; seed 90000 + 100 r + f; copy-major draws).
  Calibration scores come from the inner CV+ models as in item 11: a plot and its copies are scored by the inner
  model that did not see the plot. The calibration set is the as-observed plots plus their copies (4 states per
  plot). Kubelka–Munk, Lobell-transfer and MARMIT m5–m7 are never used for calibration, bin edges or thresholds.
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
- Always reported next to M1: the reference method on the same cells (the size of the problem), and M1 with I_P2
  and I_S2 (sensitivity).
- Limitations stated: the 4 states of one calibration plot are not independent, so the finite-sample conformal
  guarantee does not strictly hold for the mixed calibration set (*unsourced*; search: "conformal prediction
  hierarchical / clustered data"); coverage is therefore judged empirically on held-out plots. The as-observed
  plots already carry unknown field moisture; the simulation adds water on top of it.

[DECISION D3: width limits 1.25× (as-observed) and 2.0× (wet).] *Unsourced*, my proposal. Reference point: in the
S2-group transfer test normalised CV+ needed 1.7× (Cu) and 1.5× (Zn) the plain CV+ width to restore 90% coverage
(results/v0.5/site_shift/table_site_shift.md:36-39). [END D3]
[DECISION D4: the "11 of 12 cells, none below nominal − 0.05" rule.] Stricter alternative: all 12 cells. [END D4]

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
- **False-alarm limit:** at most 10% of the as-observed test plots are flagged. Above that the flag is reported as
  not usable in practice, whatever (i) and (ii) give.
- Reported: τ per fold, flag rate and coverage (with CI) of flagged and unflagged copies per level and model, for
  Cu and Zn; the same with I_P2 and I_S2.

[DECISION D5: levels 0.80 (trigger), 0.85 (unflagged coverage), 0.05 (gap), 10% (false alarms).] *Unsourced*, my
proposal. [END D5]

**A3.5 Lobell & Asner (2002) tests.** Data: the `Lobell_2002` database (four soils, spectra at measured SMC;
A2.4). **Used only after the user confirms in writing that permission to use the data has been obtained** (A2.4
data status: no licence). The files are opened only after this amendment is committed; their SHA-256 is recorded;
they are not committed or redistributed. Units of SMC are checked against the file (A2.4). "Driest" = each soil's
spectrum at its lowest measured SMC (it need not be oven-dry; the value is reported).

- **(a) Fit error of the two moisture models vs measured moisture.** For each soil and each wet spectrum, with the
  soil's driest spectrum as R_d: MARMIT fitted by least squares over (L, ε), L ∈ [0, 1 mm], ε ∈ [0, 1];
  Kubelka–Munk over w ∈ [0, 1 cm] (a fit at a bound is flagged). Report: RMSE in reflectance units per spectrum
  against SMC, on the file's own wavelength grid (400–2500 nm) and on the PRISMA bands the main model uses; the
  fitted L·ε and w against SMC (Spearman ρ per soil); which model fits better (paired, per spectrum). Descriptive;
  no threshold. This shows how far each simulated moisture model is from measured wet soil, and where (at which
  SMC) it breaks down.
- **(b) Prediction drift vs moisture for the same soil (no labels needed).** Models: the main model, augmentation
  only, winner + CLR, winner + SG derivative (the four models of A3.8a), trained on HYPERVIEW2 as in grouped CV
  (repeat 0, the five fold models). Two routes:
  - *direct:* the laboratory spectra, resampled to the 230 PRISMA centres (A1.4 rule) and to the 12 S2 bands
    (Sentinel-2 SRFs, A3.8b; if not obtained, Gaussian bands at the HYPERVIEW2 centres, stated), are given to the
    models;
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
- Fits: no fitted model is saved, so the Lobell & Asner predictions are made at fit time. If the data are prepared
  before the main-model units start, they are added to those units; otherwise the models are refitted on repeat 0
  (main model: 5 full + 25 inner fits; the other three models: 5 full fits each).

**A3.6 LUCAS lab ceiling: details added to A2.9.** A2.9 stays as registered; A3 adds:

- **Data handling.** Raw LUCAS files stay in data/LUCAS/ (git-ignored: `.gitignore` excludes `data/`), are never
  committed or redistributed, and are used only under A1.2 (the user's written confirmation of the JRC licence).
  The SHA-256, size and name of every LUCAS file are recorded in the run's config.json before the file is parsed.
  Published outputs contain only aggregate metrics and figures: no per-sample value, point id or coordinate.
- **Join rate.** Join by LUCAS point id (and survey year where the file gives it; A2.9). Reported: surface samples
  with a VisNIR spectrum; heavy-metal rows; joined samples; join rate from both sides; rows lost to each filter.
  The analysis runs only if at least 1,000 joined samples remain. If fewer than 80% of the heavy-metal rows are
  joined, the Cu and Zn distributions of joined and unjoined rows are compared (quantiles, two-sample KS statistic)
  and the ceiling is described as holding for the joined subset only.
- **Resampling.** PRISMA-like: the 230 PRISMA centres with the A1.4 FWHM rule; the model inputs are then the bands
  the main model uses. S2-like: the Sentinel-2 SRFs of A3.8b.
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

*Can the saved units do this without a refit? No.* The saved units hold arrays only (predictions, σ̂, band picks,
k and hyperparameters; run_conformal.py:134-144, run_v06_a2.py:129-133). They hold no fitted estimator and not
even the RFE-selected columns, so no new input can be predicted. The reliance predictions are therefore stored by
the 15 full main-model units of A3.0 (no additional fit).

*Zones, fixed here.* The 13 zones of the v0.7 table for the bands Cu and Zn can use (edges from
hv2bench/scripts/analysis_v07.py:265-283; the two removed water windows contain no input band), plus two S2
zones. Zones are identified by wavelength range only.

| Zone | nm | Zone | nm |
|---|---|---|---|
| Z1 | 400–700 | Z8 | 1758–1808 |
| Z2 | 700–850 | Z9 | 2040–2090 |
| Z3 | 850–950 | Z10 | 2090–2120 |
| Z4 | 950–1273 | Z11 | 2120–2260 |
| Z5 | 1273–1323 | Z12 | 2260–2400 |
| Z6 | 1518–1568 | Z13 | 2400–2500 (without the zero bands) |
| Z7 | 1568–1758 | S2-VNIR / S2-SWIR | B01–B09 / B11–B12 |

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
  training fold, not what the fitted model relies on. It is not used as evidence of reliance.
- **Band-to-feature labels.** A zone gets a feature name (organic matter, Fe oxides, Al–OH clay, carbonate, water)
  in a paper table or figure only after the assignment has been checked against the cited paper itself, with the
  page, table or figure recorded in docs/band_assignments.md. A label that is not verified is left out and the
  zone is shown by its wavelength range. Status on 2026-11-11:

  | Assignment | Status |
  |---|---|
  | Liquid-water absorption at 1440 and 1930 nm (weaker at 970, 1200 nm) | verified: MARMIT thesis p. 22; Fabre et al. 2015, section 3.1 |
  | NSMI and NINSOL wavelengths and their relation to the atmospheric windows | verified: thesis pp. 29, 75; Fabre et al. 2015, section 3.1 |
  | Organic matter in the visible; Fe oxides 480–550 and ~900 nm; Al–OH clay ~2200 nm; carbonate ~2340 nm | **not verified** (the v0.7 table quoted them from memory of Viscarra Rossel & Behrens 2010, Stenberg et al. 2010, Ben-Dor et al. 1997, Clark et al. 1990; these papers were not available to re-read) |

**A3.8 Analyses re-registered as descriptive** (both were inside A2.6, which ran only on SUCCESS). They are run
under the alternative direction, as descriptive analyses. **Nothing in them can change the A2.5 verdict (NOT
SUCCESS) or support a claim for a proposed model.**

- **(a) A2 pilot design on repeats 1–2.** Models: the comparator (winner without zero bands, A2.3), augmentation
  only, winner + CLR, winner + SG derivative (A2.4 definitions; wet-copy seeds 60000 + 100 r + f; folds
  cv.repeated_folds(groups, 5, 3, 0)). EPO + augmentation and EPO only are not repeated (not eligible in the
  pilot). 10 new folds per model, each storing predictions under every perturbation of the pilot. New folder; the
  repeat-0 units are reused, not refitted; the saved A2.3 units of repeats 1–2 (unperturbed predictions only) are
  not overwritten and must be reproduced by the new comparator units (max |difference| ≤ 1e-9 mg/kg; else stop).
  Report, over 15 folds: unperturbed Cu and Zn nMSE; the change in (Cu + Zn)/2 nMSE vs the model's own
  unperturbed predictions **per held-out moisture model** (part (a) MARMIT m5–m6; part (b) Kubelka–Munk k1–k4) and
  per level, mean ± SD; the fold-level difference of each model to the comparator with the two-sided 95%
  Nadeau–Bengio interval (n_test/n_train = 0.25). The averaged loss, reduction and D of A2.5 are given for
  completeness, marked as not a verdict.
- **(b) Cross-sensor test.** Main model only, repeat 0, 5 folds. The PRISMA input is replaced by PRISMA resampled
  to the target sensor's bands; the model is refitted; the S2 input stays (A2.6 design). Sensors: **EnMAP** and
  **Sentinel-2 MSI**. **Landsat-9 is dropped:** too few bands for the winner's 20-component PCA and its band picks.
  - Resampling: each PRISMA plot spectrum is interpolated linearly to a 1-nm grid over the kept bands and
    integrated against the target band's response function. Moisture perturbations are simulated at the PRISMA
    wavelengths first and resampled afterwards (A2.6).
  - Report: Cu and Zn nMSE (mean ± SD over 5 folds) next to the PRISMA-input main model on the same folds, and the
    change under MARMIT m1–m4 and Kubelka–Munk k1–k4. Limitation: PRISMA bands are no finer than EnMAP's, so the
    "EnMAP-like" input is interpolated and shows the effect of band positions and range only; noise, calibration
    and atmosphere of the other sensors are not simulated.
  - Response functions and licences (checked 2026-11-11):

    | Sensor | Source | Licence / status |
    |---|---|---|
    | Sentinel-2 MSI | ESA, "Sentinel-2 Spectral Response Functions 2024", COPE-GSEG-EOPG-TN-15-0007, version 4.0 (xlsx; SentiWiki S2 Documents, https://sentiwiki.copernicus.eu/web/s2-documents). S2A sheet; S2B as sensitivity (HYPERVIEW2 does not say which unit) | SentiWiki terms: non-commercial use, download and copy allowed, **no redistribution** → the file is downloaded, not committed, SHA-256 recorded |
    | EnMAP | No stand-alone official response-function file was found. Official values: band centres and FWHM in the metadata of an EnMAP L1B/L2A product (Gaussian bands; mission description: Storch et al. 2023) | *not obtained* (needs an EnMAP product; data portal registration). The table in the EnMAP-Box documentation (GPL-3.0) has 177 bands, 460–2409 nm, and does not match the 224-band operational configuration → **not used** |

[DECISION D6: Sentinel-2-like input.] With 12 bands the objection raised against Landsat-9 also applies to
Sentinel-2: the winner's PRISMA block uses 20 PCA components and 7 picks at least 6 bands apart. Proposed rule for
any target sensor with n bands: PCA components = min(20, n); minimum pick gap = max(1, round(6·n/230)) (EnMAP: 6;
Sentinel-2: 1); number of picks = min(7, n); domain band = the band nearest 2214 nm (Sentinel-2: B12); candidates
exclude the water-vapour bands B09 and B10. Alternative: drop Sentinel-2 as well and report EnMAP only. [END D6]
[DECISION D7: EnMAP band table.] 8b for EnMAP waits until an EnMAP product's metadata (centre wavelengths, FWHM)
is available; or use the EnMAP-Box table with its mismatch stated. [END D7]

**A3.9 Priority order and estimated cost.** Order: (1) A3.8a, overnight → (2) main-model units, then A3.1–A3.4 →
(3) A3.5 Lobell & Asner → (4) A3.7 reliance (assembled from the same units) → (5) A3.6 LUCAS → (6) A3.8b
cross-sensor. A later item never waits for data that an earlier item lacks: if the Lobell & Asner permission or
the LUCAS file is missing, the order continues without it.

Estimates (run 20261111_160338_a3prep_EST; results/v0.8/prep/estimates/20261111_160337/table.md; 4 workers at
n_jobs 6; from saved unit times; the Cu/Zn-only column is *unverified*, D1; per-tree and zone predictions not
included; the A3.5 row and the last cell are computed here from the per-unit times of that table with its
formula, they are not rows of it):

| Item | Fits | Wall clock, six elements | Wall clock, Cu and Zn only |
|---|---|---|---|
| A3.8a A2 repeats 1–2 (four models) | 40 | 5.2 h | 1.7 h |
| Main-model units (15 full + 75 inner) | 90 | 7.2 h | 2.4 h |
| A3.5 refit, if needed: the other three models (15 fits), plus the main model's full and inner fits (30) if the data were not ready for the main-model units | 15–45 | 2.2–4.6 h | 0.7–1.5 h |
| A3.8b cross-sensor (2 sensors) | 10 | 0.8 h | 0.3 h |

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
- Storch et al. (2023). The EnMAP imaging spectroscopy mission towards operations. *Remote Sens. Environ.*
  https://doi.org/10.1016/j.rse.2023.113632
- Drusch et al. (2012). Sentinel-2: ESA's optical high-resolution mission for GMES operational services. *Remote
  Sens. Environ.* https://doi.org/10.1016/j.rse.2011.11.026
- ESA (2024). Sentinel-2 Spectral Response Functions, COPE-GSEG-EOPG-TN-15-0007, v4.0.
  https://sentiwiki.copernicus.eu/web/s2-documents (listing checked 2026-11-11; file not downloaded yet)
- Tóth, Hermann, Szatmári, Pásztor (2016a). Maps of heavy metals in the soils of the European Union and proposed
  priority areas for detailed assessment. *Sci. Total Environ.* https://doi.org/10.1016/j.scitotenv.2016.05.115;
  Tóth, Hermann, Da Silva, Montanarella (2016b). Heavy metals in agricultural soils of the European Union with
  implications for food safety. *Environ. Int.* https://doi.org/10.1016/j.envint.2015.12.017 (LUCAS heavy metals;
  titles checked; co-author lists from memory, *unverified*; to be replaced by the citation the file asks for)
- Bablet (2018), Lobell & Asner (2002), Clopper & Pearson (1934), Vovk (2013), Lei et al. (2018), Nadeau & Bengio
  (2003): already listed.
