<!-- DRAFT of an amendment section for PREREGISTRATION.md. Not registered, not committed, nothing run.
     Drafted 2026-11-13 after the A3.7 results. It is copied into PREREGISTRATION.md (additions only) only
     after the user's approval; the [DECISION Dn] blocks are then resolved and removed, and the date becomes
     the commit date. No code for A4 exists yet. -->

### A4 (exploratory; [DECISION D0: date of the commit]; tag `prereg-v1-a4` [DECISION D1: tag name])

**Shapley attribution of the whole-spectrum moisture effect of the main model B over six band groups.**

**Status: exploratory and descriptive.** A4 has no hypothesis, no threshold and no success criterion. Nothing in it
can support a claim that a band group "causes" the loss of accuracy under moisture, and nothing in it changes the
A3.7 labels, the A3.3 and A3.4 status (exploratory), the main model B or any registered threshold. No new model
family; no fit. Every prediction is made with the saved fitted models of the 15 full B fits (A3.0 (h)).

**What was known when A4 was written.** Everything in "A3 outcome, part 1", and the later A3 runs that are not yet
in an outcome note: A3.0 (h), A3.5, E_Lob, and the A3.7 reliance analysis
(runs/20261113_110117_v08_a37_reliance; results/v0.8/a3/analysis/reliance/20261113_110119/table.md) with its
follow-up (runs/20261113_111511_v08_a37_top3). From A3.7:

- every one of the 15 zones passes both 0.02 thresholds for Cu and Zn, so the two labels do not single out a zone;
- the single-zone wet perturbations are far from additive: the 15 single-zone changes in nMSE at m4 sum to 7.25
  (Cu) and 6.19 (Zn), against 0.47 and 0.61 for the whole-spectrum copy.

**Reason for A4.** A3.7 (b) wets one zone and leaves the rest as observed. B reads its PRISMA input through a PCA
over all 180 bands (hv2bench/hv2bench/models_classical.py:340-341, :346-349), so a spectrum that is wet in one zone
only has a shape the PCA never saw, and the single-zone numbers cannot be added up to the effect of wetting the
whole spectrum. A4 asks a narrower question that does have an additive answer: **how is the whole-spectrum change
in nMSE at MARMIT m4 split between six band groups**, when every order in which the groups could be wetted is
given the same weight. That is the Shapley value (Shapley 1953) of a game whose players are the band groups.

**A4.1 Groups (players).** Six groups that together hold every input the Cu and Zn models read: the 180 PRISMA
bands of B's input (A3.0) and the 12 S2 bands. Zones as in A3.7.

| Group | A3.7 zones | nm | Input bands |
|---|---|---|---|
| VIS | Z1 | 400–700 | 37 |
| NIR | Z2–Z4 | 700–1273 | 55 |
| SWIR-1 | Z5–Z8 | 1273–1323 and 1518–1808 | 32 |
| SWIR-2 | Z9–Z13 | 2040–2500 (to band 225, 2463 nm) | 56 |
| S2-VNIR | S2-VNIR | B01–B09 | 10 |
| S2-SWIR | S2-SWIR | B11, B12 | 2 |

Groups are identified by wavelength range only; no feature name is attached (A3.7).

[DECISION D2: grouping.] The six groups above are the user's (13 Nov 2026). The result depends on the grouping:
another split of the same bands gives other values. Stated as a limitation; no second grouping is run.

**A4.2 Value of a coalition.** For an outer fold (r, f), an element t (Cu, Zn) and a set S of groups:

- *Input:* the test plots' own inputs (PRISMA patch mean, S2 soil-masked mean). The wet copy is MARMIT at m4
  (L = 0.052 mm, ε = 1) applied to the spectra clipped at 0, exactly as in A3.7 (b) and A3.1. The columns of the
  groups in S are replaced by their wet values; every other column stays as observed.
- *Value:* v(S) = nMSE(inputs with S wet) − nMSE(as observed), with nMSE = MSE / MSE of the training-fold mean
  (item 1), on the test plots of the fold. v(∅) = 0.
- v(all six groups) is the whole-spectrum change of A3.1 / A3.7: the 50 PRISMA bands outside the six groups are
  not read by the Cu and Zn models, so wetting them changes no prediction (checked, A4.5).
- 2⁶ = 64 coalitions per fold, 63 of them new predictions; 15 folds (grouped 5×3); the full fit of each fold.

**A4.3 Shapley value.** For group i among the n = 6 groups N:

φ_i = Σ over S ⊆ N∖{i} of |S|! (n − |S| − 1)! / n! · [v(S ∪ {i}) − v(S)]

computed exactly from the 64 values (no sampling, no random seed). Per fold, element and plot subset. By
construction Σ_i φ_i = v(N) (efficiency).

**A4.4 Report** (Cu and Zn; all test plots, S2 full-mask, S2 one-pixel):

- φ_i per group: mean ± sample SD over the 15 folds, and φ_i / v(N) as a share (mean of the per-fold shares is not
  used; the share is the ratio of the two fold means);
- next to it, the two extreme terms of the same sum: v({i}), the group wetted alone, and v(N) − v(N∖{i}), the
  group wetted last; and v(N);
- the number of folds (of 15) in which each group has the largest φ_i;
- per S2 group: the same with the nMSE of that group's test plots (numerator and denominator on those plots; the
  training-fold mean is that of the whole training fold, as in A3.7). nMSE is a mean over plots divided by a
  constant, so the values of a subset are again an exact Shapley split of that subset's whole-spectrum change.

No threshold, no "relied on" or "sensitive" label, no ranking rule. A negative φ_i is reported as it is (wetting
that group lowers the error on average over the orders).

[DECISION D3: per-group denominator.] As written, a subset's nMSE uses the MSE of the training-fold mean on the
subset's own test plots (the A3.7 convention; mean denominators: Cu 0.219 full-mask, 0.156 one-pixel; Zn 3.96,
4.84 (mg/kg)²). The alternative is the all-plots denominator for every subset, which makes the two S2-group
values add up to the all-plots value when weighted by plot share. Proposal: keep the A3.7 convention, and write
the per-plot squared-error sums to the output so the other form can be read off.

[DECISION D4: only m4.] As asked: MARMIT m4 only. Not included: m2, the Kubelka–Munk levels, the Lobell-transfer
copies. Each would be another 63 × 15 predictions per level.

**A4.5 Checks (all must hold, else stop and report).**

- *Saved models:* each of the 15 models reproduces its stored as-observed predictions and its stored
  whole-spectrum m4 predictions with all six groups wet (max |difference| ≤ 1e-9 mg/kg; A3.0 (h)).
- *Additivity:* per fold, element and subset, |Σ_i φ_i − v(N)| ≤ 1e-9. With v(N) tied to the stored unit by the
  first check, the six values sum to the whole-spectrum change of A3.1.
- *Formula:* a unit test on synthetic games, written before the run: an additive game returns each player's own
  term; a player that changes nothing gets 0; two interchangeable players get equal values.
- *Agreement with A3.7:* the whole-spectrum change v(N) per fold equals the "whole-spectrum copy" column of the
  A3.7 interaction table (max |difference| ≤ 1e-9); for VIS, S2-VNIR and S2-SWIR, v({i}) equals the single-zone
  value of A3.7 (b) for Z1, S2-VNIR and S2-SWIR.
- *Permuted-label check, before the real labels are used:* the analysis is run once with the labels permuted
  (fixed seed 12345, repeat 0), as for A3.1–A3.7. It must run to the end and pass the additivity check; its numbers
  are not a result. The code is committed before the run on the real labels.

**A4.6 Order, cost and logging.** (1) unit test; (2) predictions: 63 coalitions × about 375 test plots × 15 saved
models, no label used, one resumable file per fold (*estimate, unverified:* about 20 s per fold from the A3.7 run,
which made 333 input variants in 95–100 s per fold); (3) permuted-label check; (4) the analysis. Every run is
logged (runs/<timestamp>_<name>/, one line in runs/RUNS.md) and writes to a new folder
(results/v0.8/a4/). No earlier output is overwritten.

**Limitations, stated with every A4 result.**

- An attribution device, not a physical state: a coalition is a spectrum that is wet in some groups and dry in
  others, which does not occur (as in A3.7 (b)). The Shapley value averages over such inputs.
- It attributes the change in *error of this model* to groups of *inputs*; it says nothing about which soil
  property or absorption feature is involved.
- Exact for these six groups only; groups differ in size (2 to 56 bands), and the value of a group is not
  divided by its number of bands.
- One moisture model at one level (MARMIT m4), simulated on plots whose own field moisture is unknown.
- Fold SDs describe the spread over 15 folds that share plots; no test is attached.

**References added by A4** (DOIs checked against Crossref on 2026-11-13, reports/web_cache/refs/):

- Shapley (1953). A value for n-person games. In *Contributions to the Theory of Games II* (AM-28), pp. 307–317.
  https://doi.org/10.1515/9781400881970-018 (title and DOI checked; page numbers from memory, *unverified*;
  content not read: the formula above is the standard one)
- Štrumbelj, Kononenko (2014). Explaining prediction models and individual predictions with feature
  contributions. *Knowl. Inf. Syst.* https://doi.org/10.1007/s10115-013-0679-x (Shapley values for model
  explanation; title and DOI checked, content not read)
- *Unsourced:* applying the Shapley value to groups of spectral bands with a wet / as-observed switch and the
  change in nMSE as the value. Search terms: "grouped Shapley" "Shapley effects" spectral bands robustness; Owen
  values; Lundberg & Lee 2017 (SHAP).
