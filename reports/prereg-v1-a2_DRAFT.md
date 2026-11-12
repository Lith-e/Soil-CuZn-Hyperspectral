# DRAFT: Amendment A2 to PREREGISTRATION.md (tag `prereg-v1-a2`)

**Status: draft for review. Not committed, not tagged, not appended to PREREGISTRATION.md.**
Items marked **[DECISION]** need your choice before this text is final. On approval, the text below the line is
appended to the Amendments section of PREREGISTRATION.md, committed, and tagged `prereg-v1-a2`.

Draft facts are taken from the published outputs named in each item; file references are for review and can
be dropped from the final text.

---

### A2 ([DECISION: date = the real commit date], after the week-2 results; tag `prereg-v1-a2`)

Code at the time of writing: hv2bench 0.5.3. Items 1–12 and amendment A1 are unchanged except as stated
here. Unlike A1, this amendment is written **after** the results of v0.5 Tasks 4–7 and the v0.5.1–v0.5.3
diagnostics were seen. Items A2.1–A2.3 change the framing and reporting only; they do not change any
registered test, threshold or verdict. Item A2.4 adds one sensitivity analysis whose result is not yet known
at the time of writing.

**A2.1 Application of the pre-registered fallback (item 12) to E4.** E4 (the physics-guided,
brightness-invariant readout = the constrained concept bottleneck, items 7 and 9) did not meet its criteria:

- Non-inferiority (item 2): no κ was non-inferior to the in-fold winner for Cu or Zn, in the constrained or
  the unconstrained variant. Best κ (0.5; κ = 1 identical, λ = 1 in every fold): Δ nMSE Cu +0.069
  (one-sided 95% Nadeau–Bengio upper bound +0.100), Zn +0.073 (+0.099)
  (results/v0.5/bottleneck/table_bottleneck.md).
- Moisture (item 9, "better under moisture"): worse than both simple fixes, D = +0.250 vs SG first
  derivative and +0.412 vs CLR (results/v0.5/robustness/table_hypotheses.md).
- Other item-9 hypotheses at κ = 0.5: gain tie vs SG derivative (as predicted), worse vs CLR; additive offset
  worse vs SG derivative, better vs CLR (D = −0.031, where a tie was predicted); window-specific band removal
  tie with both (worse was predicted). Site shift and multispectral sensors were not tested with the
  bottleneck.

Item 12's trigger is "the bottleneck adds no robustness beyond the simple-fix baseline under the hypotheses
in item 9". **[DECISION]** Confirm the reading: the bottleneck is not better than the *better* of the two
simple fixes in any tested family (the only "better" result, offset vs CLR, is outweighed by SG derivative,
D = +0.183 vs it), so the trigger is met. Non-inferiority (item 2) also failed, but item 12 does not name it;
it is stated here as a second, independent reason.

Consequence: the paper is framed as (i) the benchmark, (ii) calibrated uncertainty (conformal intervals,
coverage, sparsification), (iii) robustness of the benchmark models to gain, offset, moisture and band
removal, and (iv) E4 reported in full as a negative result. **[DECISION]** Item 12 also names proxy
validation (OSSL, v0.5 Tasks 1–2) as part of the fallback framing; keep it as a fifth component (proposed),
or fold it into (iv)?

**A2.2 Name of the item-10 analysis.** "Site shift" is renamed "S2-coverage subpopulation shift" everywhere
in the paper and in later outputs. Reason: the downloaded data hold no scene, acquisition-date, tile or batch
field (results/v0.5.2/checks/C1_metadata/20261109_102905/table.md); the two groups are defined only by the
number of Sentinel-2 soil pixels (≤ 2 vs > 2; hv2bench/hv2bench/data.py:88-89), so there is no evidence that
they are different sites. The design of item 10, the A1.9 decision and all numbers are unchanged; the
published v0.5 output files keep their old names.

**A2.3 Moisture reporting.** The MARMIT levels (A1.5) are described by their parameters, water-film
thickness L and wet-surface fraction ε, not by soil moisture content:

| Level | L (mm) | ε | Role |
|---|---|---|---|
| m1 | 0.021 | 0.48 | main range |
| m2 | 0.033 | 0.75 | main range |
| m3 | 0.042 | 0.91 | main range |
| m4 | 0.052 | 1.00 | main range |
| m5 | 0.103 | 1.00 | stress test |
| m6 | 0.161 | 1.00 | stress test |
| m7 | 0.205 | 1.00 | stress test |

m1–m4 are reported as the main range and m5–m7 as a stress test. **[DECISION]** Proposed reason for the
split (please confirm or replace): m1–m4 are the levels at which the wet-surface fraction rises to full
cover; from m4 on ε = 1 and only L grows, the visible drop is constant (28.5% at 546 nm, PRISMA training
plots) and the extra darkening is in the SWIR only (results/v0.5.2/checks/C3_moisture_levels/
20261109_102935/table.md). For the one soil the levels come from (Lob02 Entisol, thesis Fig. 3.5b, p. 54),
m1–m4 match 5–23 vol% and m5–m6 match 35–44 vol%, above the 23–36 vol% field-capacity range the thesis gives
for clay soils (p. 11); m7 is from another soil and has no SMC. SMC values are a one-soil illustration only,
since the thesis finds the film-thickness–SMC relation soil-specific (p. 61).

The registered item-9 moisture verdict (D averaged over m1–m7, Task 7) stays the primary result.
**[DECISION]** The m1–m4 and m5–m7 summaries are reported as descriptive splits next to it, not as new
verdicts (proposed). Note: this split is chosen after seeing the Task 7 results.

**A2.4 Sensitivity analysis: in-fold winner without the zero-affected PRISMA bands.** Reason: exact-zero
PRISMA values occur in bands 100–103 (1361–1394 nm), 149–156 (1859–1923 nm) and 227–229 (2477–2490 nm),
in about 94% of the full-mask training plots and in none of the one-pixel plots; bands 227–229 pass the
winner's water-band removal, all 15 bands enter its all-band PCA block, and the in-fold winner picked some
of them as raw features for Mn, Zn and S (results/v0.5.1/diagnostics/D1_shift_classifier/table.md;
results/v0.5.2/checks/C4_prisma_zeros/20261109_103027/table.md). This may be an acquisition shortcut.

- Model: the in-fold winner (hypespectral_infold, v0.4.1 seeded PCA) with these 15 bands removed from every
  PRISMA input: both PCA blocks (all-band PCA on 215 bands; winner-filtered PCA on the 183 bands kept by the
  winner set minus 227–229), the in-fold raw-band candidates, and therefore the RFE design. S2 inputs, the
  domain band (191), the hyperparameter grids and every other setting are unchanged. The default winner is
  not changed (new option, checked to reproduce the v0.4.1 predictions when the band list is empty).
- Design: the same grouped 5×3 folds (cv.repeated_folds(groups, 5, 3, 0)), the same seeds.
- Report: six-element score, Cu and Zn nMSE (mean ± SD over 15 folds); per-group nMSE for the S2 full-mask
  and one-pixel plots (within-group nMSE relative to the group's own training-fold mean, as in v0.5.3 A2;
  **[DECISION]** also relative to the overall training-fold mean?); paired tests against the v0.4.1 winner on
  the 15 fold-level differences: Nadeau–Bengio corrected t (n_test/n_train = 0.25) and Wilcoxon signed-rank,
  Holm across Cu, Zn and the score.
- Decision rule: if the Cu or the Zn nMSE gets worse by more than 0.02, the paper reports the winner both
  with and without these bands and discusses the shortcut. **[DECISION]** "Worse by more than 0.02" =
  the mean fold-level difference (without-bands − winner) > 0.02 (proposed), or the one-sided 95% NB upper
  bound > 0.02 (stricter; with fold SDs near 0.03 it can exceed 0.02 even when the mean change is zero)?
  **[DECISION]** Otherwise (proposed): the main results keep the v0.4.1 winner, and the sensitivity result is
  reported in the supplement.

**A2.5 E1 (wavelength-aware encoder).** **[DECISION: cut or keep — pending the supervisor's decision.]**
[Placeholder: decision, date and reason.]
