# Paper report v3 (v0.14-touchup): "Estimating Soil Copper and Zinc from PRISMA and Sentinel-2 under Varying Soil Moisture"

**Version 3, 26 Nov 2026.** A copy of PAPER_REPORT_v2.md (26 Nov 2026, kept unchanged) with the abstract changed only. Built and checked by `hv2bench/scripts/touchup_v14.py --item abstract` (results/v0.14/touchup/20261126_151557/abstract/: checks.csv, v2_to_v3.diff). Analysis phase closed: no refit, no new analysis, no new prediction.

**Changes from v2**

| # | Where | Change |
|---|---|---|
| 1 | 2.1 abstract | "including the most uncertain fifth in the full-mask group, where plain CV+" → "including the most uncertain fifth of plots with more than two Sentinel-2 soil pixels, where plain CV+" (group label replaced by its definition in words) |
| 2 | 2.1 abstract | "the intervals under-cover plots with more than two Sentinel-2 soil pixels (full-mask group): for Zn" → "the intervals under-cover these plots: for Zn" (label removed; the definition moved to the first use in item 1, so this sentence refers back to it) **[DECISION]**, see below |
| 3 | 2.1 abstract heading | "Abstract draft v2 (248 words;" → "Abstract draft v3 (245 words;" |
| 4 | top | this block (title, version note, this list, old and new abstract) |

No other wording or number changed: the numbers in the abstract are the same tokens in the same order (13 numbers), and below the line the text equals PAPER_REPORT_v2.md except the abstract lines and its heading. The single-pixel plots are not named in the abstract (v2 did not name them either), so no wording for them was needed. The *Note (v2)* under the abstract ("full-mask group" used before its definition) is kept as written; it describes the v2 wording and no longer applies.

**[DECISION] word limit.** Replacing both labels word for word (item 1 as above, and "(full-mask group):" simply deleted in item 2) gives 251 words, over the 250-word limit. Item 2 therefore says "these plots", which refers to the group defined in item 1 and gives 245 words. If you prefer a different shortening, say which words to change.

**Abstract v2 (old, 248 words):**

> Satellite estimates of soil copper (Cu) and zinc (Zn) need honest uncertainty, but soil moisture changes reflectance and
> labelled wet-soil imagery is rare. We audit the prediction intervals of a tree-ensemble model for Mehlich-3 Cu and Zn on the
> HYPERVIEW2 benchmark (1,876 labelled plots; PRISMA hyperspectral and Sentinel-2 inputs) under simulated and laboratory-derived
> moisture. The model was trained on the delivered imagery, so the audit tests extrapolation. In grouped cross-validation the model
> reaches R² 0.466 (Cu) and 0.629 (Zn). Conformal intervals scaled by the per-plot tree spread (σ̂-scaled CV+) keep near-nominal
> coverage on the delivered plots, including the most uncertain fifth in the full-mask group, where plain CV+ covers only
> 0.73–0.80. Under moisture, the intervals under-cover plots with more than two Sentinel-2 soil pixels (full-mask group): for Zn
> across the moisture range and for Cu at mild moisture, down to 0.79 at a 90% target. The failure is silent. The under-covered
> wet inputs mostly lie inside the range of real spectra, predictions stay inside their normal range, and a simple out-of-range
> flag marks the inputs on which coverage is higher, not lower. Two pre-registered moisture-aware calibrations trade width for
> coverage rather than fixing it: worst-state calibration restores coverage at 1.42–1.70 times the width, spread-scaled
> calibration narrows intervals but keeps the under-coverage. Ranking plots by model uncertainty removes 37% (Cu) and 44% (Zn) of
> the squared log error when 20% of plots are sent to the laboratory, against 20% at random. Deployment therefore needs moisture
> information or wider intervals.

**Abstract v3 (new, 245 words):**

> Satellite estimates of soil copper (Cu) and zinc (Zn) need honest uncertainty, but soil moisture changes reflectance and
> labelled wet-soil imagery is rare. We audit the prediction intervals of a tree-ensemble model for Mehlich-3 Cu and Zn on the
> HYPERVIEW2 benchmark (1,876 labelled plots; PRISMA hyperspectral and Sentinel-2 inputs) under simulated and laboratory-derived
> moisture. The model was trained on the delivered imagery, so the audit tests extrapolation. In grouped cross-validation the model
> reaches R² 0.466 (Cu) and 0.629 (Zn). Conformal intervals scaled by the per-plot tree spread (σ̂-scaled CV+) keep near-nominal
> coverage on the delivered plots, including the most uncertain fifth of plots with more than two Sentinel-2 soil pixels, where plain CV+ covers only
> 0.73–0.80. Under moisture, the intervals under-cover these plots: for Zn
> across the moisture range and for Cu at mild moisture, down to 0.79 at a 90% target. The failure is silent. The under-covered
> wet inputs mostly lie inside the range of real spectra, predictions stay inside their normal range, and a simple out-of-range
> flag marks the inputs on which coverage is higher, not lower. Two pre-registered moisture-aware calibrations trade width for
> coverage rather than fixing it: worst-state calibration restores coverage at 1.42–1.70 times the width, spread-scaled
> calibration narrows intervals but keeps the under-coverage. Ranking plots by model uncertainty removes 37% (Cu) and 44% (Zn) of
> the squared log error when 20% of plots are sent to the laboratory, against 20% at random. Deployment therefore needs moisture
> information or wider intervals.

---

# Paper report v2 (v0.14-close): "Estimating Soil Copper and Zinc from PRISMA and Sentinel-2 under Varying Soil Moisture"

**Version 2, 26 Nov 2026.** A copy of PAPER_REPORT.md (24 Nov 2026, kept unchanged) with only the changes listed below. The
numbers in the changed passages were re-read from their sources by `hv2bench/scripts/close_v14.py --item report`
(results/v0.14/close/20261126_111053/report/report_checks.csv; the v1 → v2 diff is saved there as v1_to_v2.diff). Analysis phase closed:
no refit, no new analysis, no new prediction.

**Changes from v1**

| # | Where | Change |
|---|---|---|
| a | 2.1 abstract | "plots whose Sentinel-2 soil mask is complete" → "plots with more than two Sentinel-2 soil pixels (full-mask group)"; "The wet inputs mostly lie …" → "The under-covered wet inputs mostly lie …"; "including the most uncertain fifth" → "… in the full-mask group". Method names applied: "(σ̂-scaled CV+)", "worst-state calibration" (was "one"), "spread-scaled calibration" (was "the other"). To stay within 250 words: "however" and "whole" removed, "for Cu and 0.629 for Zn" → "(Cu) and 0.629 (Zn)", "the per-plot spread of the trees" → "the per-plot tree spread". Word count 248 (v1: 243; whitespace tokens, the v1 method). |
| b | 2.3 item 1 | five interval methods (plain CV+, reference, M1, A7a, A7b) plus the registered M1, not four |
| c | 2.3 item 3 | "covers" wording with numbers; the one-pixel Cu exception 0.835 [0.707, 0.923] named; the one-pixel Zn bin size (n ≈ 5) stated |
| d | 2.7 | new subsection R2b "Index-binned calibration (M1)" (user's text, names applied, every number checked against table_mt2.csv and cell_summary.csv) |
| e | 2.7 R2 | full-mask Cu also below target at K-M k3–k4 (refcheck); A7a over-covers the unwetted plots (full-mask 0.969–0.990). Wording rule: "not ruled" → "not evaluated against the pre-registered success rule" |
| f | 2.7 R4 | flag caption: "unflagged copies are covered less often than flagged ones in 10 of 12 cells" (replaces "are the ones on which …") |
| g | 2.7 R1 | group-R² sentence with the full-mask Cu exception: kept unchanged (already in v1) |
| h | 2.8 | paragraph "Correction of the 21 Nov 'when to trust' idea" deleted; the v0.13 flag finding stated on its own; "A7a gives near-nominal held-out coverage" → "A7a gives held-out coverage 0.937–0.990 in every fold, at 1.42–1.70 times the width, and over-covers unwetted plots"; A7b full-mask held-out coverage 0.764–0.871 added |
| i | 2.9 item 2 | the organisers' reply of 10 Nov 2026 cited (docs/HANDOFF.md §6 item 25, personal communication); test labels not released, so every accuracy and coverage result is grouped cross-validation on the 1,876 training plots |
| j | 2.2 item 1, R3 | full-mask Zn minimum "0.792 (soil 3, 9 and 16 vol%)" |
| k | R4 | shift numbers "59–98%": v1 already had "59–98%" (R4); no change needed, re-checked |
| l | 2.7 | captions point to docs/paper_report/figure_captions_v2.md; tables to docs/paper_report/tables/ (T-I, T-II, T-V, T-VI, S-ref, S-cond); figure files to the current v0.14-figfix / v0.14-close files |
| — | 2.5 | Lobell soil 3 range written "dry to 70 vol%" (user's rule for every mention); conventions: method names added |

Target: IEEE JSTARS. Authors: Yazhini Raja, Lee; supervisor Dr. Arunkumar Sangaiah ([CHECK] order and roles, 03_gaps.md).
Built 24 Nov 2026 from saved outputs only (analysis phase closed; final records commit 6a0021d; refcheck b1a9dbf, 5200080).
Every number is from 01_verified_numbers.md; every claim carries `[source: path]`. Wording strength per claim:
02_claims_matrix.md. Open items: 03_gaps.md.

Conventions used below:
- **B** = the main model (in-fold Hype-Spectral pipeline, 180 PRISMA bands + 12 S2 bands; docs/HANDOFF.md §4).
- **Reference method** = Mondrian normalised CV+ by S2 group (`analysis_v08_a3.py:99`, `REF`).
- **Full-mask / one-pixel** = S2 groups: one-pixel = at most 2 S2 soil pixels (`hv2bench/hv2bench/data.py:89`), 374 training
  plots; full-mask = the other 1,502.
- **Registered** = fixed in PREREGISTRATION.md before the run. **Post hoc** = v0.12 (21 Nov) and v0.13 (21–23 Nov) analyses
  (PREREGISTRATION.md lines 2405–2434): reported as estimates with intervals; no pass/fail or success words.
- Coverage targets are 90% (α = 0.1) unless stated.
- **Method names (v2, reader-facing):** plain CV+; σ̂-scaled CV+ (reference); index-binned calibration (M1); registered
  index-binned calibration (M1, I_P); worst-state calibration (A7a); spread-scaled calibration (A7b). Short code in brackets
  on first use per caption or table, the code alone after that. Unchanged v1 passages below still use the internal labels.

---

## 2.1 Title, abstract, keywords

**Title (as given):** Estimating Soil Copper and Zinc from PRISMA and Sentinel-2 under Varying Soil Moisture.
(The title registered in A2 was "Physically Guided, Coverage-Calibrated Estimation of Soil Copper and Zinc from PRISMA and
Sentinel-2", docs/HANDOFF.md §1; the change is a writing decision, not a registered item. [CHECK] whether to add a dated note.)

**Abstract draft v3 (245 words; JSTARS asks for 150–250, https://www.grss-ieee.org/publications/jstars-information-for-authors/):**

> Satellite estimates of soil copper (Cu) and zinc (Zn) need honest uncertainty, but soil moisture changes reflectance and
> labelled wet-soil imagery is rare. We audit the prediction intervals of a tree-ensemble model for Mehlich-3 Cu and Zn on the
> HYPERVIEW2 benchmark (1,876 labelled plots; PRISMA hyperspectral and Sentinel-2 inputs) under simulated and laboratory-derived
> moisture. The model was trained on the delivered imagery, so the audit tests extrapolation. In grouped cross-validation the model
> reaches R² 0.466 (Cu) and 0.629 (Zn). Conformal intervals scaled by the per-plot tree spread (σ̂-scaled CV+) keep near-nominal
> coverage on the delivered plots, including the most uncertain fifth of plots with more than two Sentinel-2 soil pixels, where plain CV+ covers only
> 0.73–0.80. Under moisture, the intervals under-cover these plots: for Zn
> across the moisture range and for Cu at mild moisture, down to 0.79 at a 90% target. The failure is silent. The under-covered
> wet inputs mostly lie inside the range of real spectra, predictions stay inside their normal range, and a simple out-of-range
> flag marks the inputs on which coverage is higher, not lower. Two pre-registered moisture-aware calibrations trade width for
> coverage rather than fixing it: worst-state calibration restores coverage at 1.42–1.70 times the width, spread-scaled
> calibration narrows intervals but keeps the under-coverage. Ranking plots by model uncertainty removes 37% (Cu) and 44% (Zn) of
> the squared log error when 20% of plots are sent to the laboratory, against 20% at random. Deployment therefore needs moisture
> information or wider intervals.

*Note (v2):* "full-mask group" is used in the sentence before the one that defines it, as the requested wording places it;
the authors may move the definition to its first use.

Every number in it: R² [source: results/v0.12/metrics/20261121_141336/metrics_summary.csv]; top-quintile plain CV+ 0.734–0.796
and reference [source: results/v0.12/condcov/20261121_140946/condcov_summary.csv; v0.13 bins Table A]; 0.79 [source:
results/v0.13/refcheck/20261123_105009/reference_by_level.csv]; flag [source: results/v0.13/flags/20261123_101123/
coverage_inside_outside.csv]; 1.42–1.70 [source: results/v0.10/a7/analysis/report/20261119_103419/cell_summary.csv]; budget
[source: results/v0.8/a3/analysis/budget/20261113_094430/table.md]. Wording check: "fixing" refers to the registered A7 verdict
"partial" (PREREGISTRATION.md 2371); the top-quintile and flag numbers are post hoc and stated as estimates.

**Keywords (IEEE style, 6):** Conformal prediction; heavy metals; hyperspectral imaging; PRISMA; soil moisture; uncertainty
quantification. ([CHECK] against the IEEE Taxonomy; "Sentinel-2" is a possible swap for "heavy metals".)

---

## 2.2 Main message

**Moisture-induced under-coverage is a silent failure.** It happens on full-mask plots at mild-to-moderate wetness, on inputs that
look normal, and neither the predictions nor a simple input check reveal it.

Evidence, in order (strength: 02_claims_matrix.md rows C1–C5):

1. **Where.** The reference method's 90% interval has a Clopper–Pearson 95% CI fully below 0.90 in 35 of 108 moisture-level rows,
   all in the full-mask group. One-pixel coverage is 0.939–0.989 at every level. Full-mask Zn is below target at every Lobell level,
   MARMIT m1–m5 and K-M k1–k3; full-mask Cu at MARMIT m1–m2, K-M k1, k3, k4 and Lobell s2v5, s3v5, s3v9, s3v16, s4v5, s4v9.
   Lowest: 0.792 (Zn, soil 3, 9 and 16 vol%) [source: results/v0.13/refcheck/20261123_105009/{reference_by_level.csv, sentences.md}].
   *Post hoc, descriptive* (read of the reference intervals of the registered A3/A7 runs).
2. **Inputs look normal.** At the mildest Lobell levels most copies lie inside the real 1–99% I_S2 range, yet coverage is low:
   full-mask Zn, soil 2 at 5 vol%: 97.1% of copies inside, coverage 0.802 [0.781, 0.821]; full-mask Cu, MARMIT m1: 92.9% inside,
   0.879 [0.861, 0.895] [source: reference_by_level.csv rows lobell/s2v5/s2_full/Zn, marmit/m1/s2_full/Cu]. *Post hoc.*
3. **Predictions look normal.** At most 0.78% of wet-copy predictions fall outside the 1–99% range of predictions on real plots,
   and the real test plots are not shifted from the training plots in I_S2 (KS D 0.016 full-mask, 0.044 one-pixel)
   [source: results/v0.12/shift/20261121_141427/{shift_outside_real_range.csv, shift_ks.csv}]. *Post hoc.*
4. **A simple input check does not find it.** A flag "I_S2 or σ̂ above the real-plot 99th percentile" marks ≈2% of real plots
   (train 1.96–2.13%, test 1.89–2.15%, in-sample). On wet copies the reference covers **less** inside the real range
   (0.725–0.975) than outside it (0.855–0.985; outside higher in 11 of 12 element × group × copy-type cells), and flagged copies
   are covered more often than unflagged ones in 10 of 12 [source: results/v0.13/flags/20261123_101123/{false_flag_real_plots,
   coverage_inside_outside, coverage_flagged_unflagged}.csv]. *Post hoc; one rule, chosen after v0.12, not tuned.*
5. **Not driven by accuracy.** Full-mask is the group with the better accuracy (R² Cu 0.505 vs 0.235; Zn 0.608 vs 0.545), yet its
   intervals are the ones that fail [source: metrics_summary.csv].

Why the reference behaves so differently in the two groups is described, not explained: in the registered post-hoc diagnostic the
wet full-mask Zn residuals grow slightly faster than the scale σ̂, while in the one-pixel group σ̂ grows faster than the residuals
[source: results/v0.8/a3/analysis/diag/20261113_120445/table.md; docs/HANDOFF.md §5 row "Post-hoc diagnostic"]. *Post hoc,
supplement.*

---

## 2.3 Contributions (five; evidence item in brackets)

1. **A moisture-stress audit of uncertainty for hyperspectral soil Cu/Zn.** One fixed model (B) and five interval methods
   (plain CV+, σ̂-scaled CV+ (reference), index-binned calibration (M1), worst-state calibration (A7a), spread-scaled
   calibration (A7b)) plus the registered index-binned calibration (M1, I_P), under
   three moisture models (MARMIT m1–m7, Kubelka–Munk k1–k4, Lobell transfer 5–23 vol% × 4 soils), with leave-one-soil-out folds and
   a pre-registered plan (A1–A7) [M-T2, M-F3; PREREGISTRATION.md A3.1 line 872, A7 line 2173].
2. **The silent-failure finding** (section 2.2) [M-F3, refcheck table, flag figure (supplement), shift table].
3. **σ̂-scaled CV+ (reference) vs plain CV+ on the most uncertain real plots.** On the as-observed full-mask plots in the
   highest σ̂ quintile, the reference covers 0.900 [0.862, 0.930] (Cu) and 0.894 [0.858, 0.924] (Zn), where plain CV+ covers
   0.796 [0.748, 0.839] and 0.734 [0.686, 0.779]. The exception is one-pixel Cu (n ≈ 53 plots per repeat and set): the
   reference covers 0.835 [0.707, 0.923] and plain CV+ 0.770 [0.633, 0.875], both points below 0.90. The one-pixel Zn bin holds
   n ≈ 5 plots and is not interpretable [source: results/v0.12/condcov/20261121_140946/condcov_summary.csv, by sigma_hat,
   quintile 5; results/v0.13/bins/20261123_101154/table_A, table_B; Table VI = docs/paper_report/tables/T-VI_most_uncertain.tex].
   *Post hoc, descriptive; "covers", not "fixes".*
4. **A measured coverage–width trade-off of A7a / A7b (a trade-off, not a fix).** Registered verdict: both "partial" (2 of 4
   cells) [PREREGISTRATION.md 2371]. Effect sizes (post hoc): A7a raises full-mask held-out coverage by +0.092 (Cu) and +0.130 (Zn)
   at 1.42× and 1.70× the width; A7b narrows (0.89–0.93×) but lowers full-mask coverage by 0.036–0.043 [M-F4 new, M-T2;
   source: results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv].
5. **Uncertainty-guided choice of plots for laboratory analysis.** Sending the 20% of plots with the highest σ̂ to the laboratory
   removes 37.2% (Cu) and 44.0% (Zn) of the squared log error; random selection removes 20.0% / 19.9%; the oracle 72.4% / 72.9%
   [M-F6; source: results/v0.8/a3/analysis/budget/20261113_094430/table.md]. Registered analysis (A3.0 h; docs/HANDOFF.md §5),
   descriptive (no threshold).

---

## 2.4 Introduction material

**Problem.** Cu and Zn are micronutrients and, in excess, contaminants; satellite mapping would cut sampling cost
([CHECK]: no source in the repo for the agronomic/contamination framing; search "soil copper zinc micronutrient deficiency
toxicity review", e.g. Alloway, *Heavy Metals in Soils*). Their spectral signal is indirect, through Fe/Mn oxides and organic
matter (Kemper & Sommer 2002, doi:10.1021/es015747j; McKenzie 1980, doi:10.1071/sr9800061; listed in
reports/ZnCu_research_gap.md lines 57–58).

**Why moisture.** Water darkens soil across the spectrum and adds absorption in the SWIR, the region model B relies on: in the A4
Shapley split SWIR-1 (1273–1808 nm) carries 48–72% of the moisture-induced error change [M-T4; source:
results/v0.11/paper/mt4/20261119_231302/table_mt4.md]. Moisture models: MARMIT (Bablet et al. 2018, doi:10.1016/j.rse.2018.07.031;
Dupiau et al. 2022, doi:10.1016/j.rse.2022.112951), Kubelka–Munk wet soil (Sadeghi et al. 2015, doi:10.1016/j.rse.2015.04.007),
lab spectra (Lobell & Asner 2002, doi:10.2136/sssaj2002.7220) [docs/paper/refs_todo.md; DOIs in PREREGISTRATION.md, checked by
scripts/verify_refs.py on 4 Nov 2026].

**Gap.** Satellite Cu/Zn studies report accuracy, and the GF-5 work handles moisture in the point estimate (Ding et al. 2025,
doi:10.1016/j.compag.2025.110318), but none found in the project's literature search audits interval coverage under moisture
[source: reports/ZnCu_research_gap.md lines 60–68; search logs reports/lit_queries_*.txt]. Conformal prediction gives finite-sample
coverage only under exchangeability (Barber et al. 2021, doi:10.1214/20-AOS1965; Lei et al. 2018,
doi:10.1080/01621459.2017.1307116); moisture breaks it.

**Related work already in the repository (each with a DOI in the repo):**

| Topic | Reference | Where recorded |
|---|---|---|
| Dataset | Nalepa et al., IEEE GRSM 2024, doi:10.1109/MGRS.2024.3394040 (required citation) | reports/HYPERVIEW2_dataset_guide.md:32 |
| HYPERVIEW methods | Kuzu et al. ICIP 2022, doi:10.1109/icip46576.2022.9897254; Zelenka et al. ICIP 2022, doi:10.1109/icip46576.2022.9897889; Sanità et al. 2025, doi:10.5194/isprs-archives-xlviii-g-2025-1315-2025; PhISM (Gawrysiak & Krawiec, GRSL 2026; DOI in reports/ZnCu_research_gap.md:43, [CHECK]) | reports/ZnCu_research_gap.md:43–48 |
| Cu/Zn from HSI | Sun et al. 2022, doi:10.1016/j.scitotenv.2022.153766; Ding et al. 2025 (GF-5, moisture), doi:10.1016/j.compag.2025.110318; Sun et al. 2026, doi:10.1016/j.jhazmat.2026.142821; Cui et al. 2025, doi:10.3390/fractalfract9080523; Guo et al. 2024, doi:10.3390/rs16162914; Zhong et al. 2024, doi:10.1016/j.scitotenv.2023.168104 | reports/ZnCu_research_gap.md:59–64 |
| Mechanism | Kemper & Sommer 2002; McKenzie 1980 (above) | reports/ZnCu_research_gap.md:57–58 |
| Original base paper | Wang et al. 2025, *Environ. Technol. Innov.* 37:104031, doi:10.1016/j.eti.2025.104031 | TEEP_Research_Context (1).md:27 |
| Professor's papers (5) | MSGTN (JSTARS 18, 2025, 13438); enhanced MambaHSI (TGRS 63, 2025, 4421815); Mul-ECAN-IALW (GRSL 20, 2023, 3002705); HyperEDL (TGRS 63, 2025, 5508316); TMCANet (JSTARS 18, 2025, 24223) — **no DOI recorded in the repo** | TEEP_Research_Context (1).md:115–126 |
| Conformal / statistics | Barber 2021; Lei 2018; Vovk 2013 doi:10.1007/s10994-013-5355-6; Papadopoulos 2011 doi:10.1613/jair.3198; Clopper–Pearson 1934 doi:10.1093/biomet/26.4.404; Nadeau–Bengio 2003 doi:10.1023/A:1024068626366; Winkler 1972 doi:10.1080/01621459.1972.10481224; Gneiting & Raftery 2007 doi:10.1198/016214506000001437; Ilg 2018 doi:10.1007/978-3-030-01234-2_40 | PREREGISTRATION.md 102–118, 2287; docs/paper/refs_todo.md |
| Moisture / water optics / indices | Bablet 2018; Dupiau 2022; Sadeghi 2015; Lobell & Asner 2002; Fabre 2015 doi:10.3390/s150203262; Haubrock 2008 doi:10.1080/01431160701294695; water tables (Segelstein 1981, Buiteveld 1994, Kou 1993, Wieliczka 1989: **no DOI in repo**, [CHECK]) | docs/paper/refs_todo.md |
| Attribution | Shapley 1953 doi:10.1515/9781400881970-018; Štrumbelj & Kononenko 2014 doi:10.1007/s10115-013-0679-x; Breiman 2001 doi:10.1023/A:1010933404324; Gregorutti 2015 doi:10.1016/j.csda.2015.04.002 | docs/paper/refs_todo.md |

**The professor's seven base papers: [ASK: seven base papers].** The repository records one original base paper (Wang et al. 2025)
and five papers supplied by the professor (TEEP_Research_Context (1).md §1 and §3) = six. Which seven papers must be cited is not
recorded anywhere; I did not guess. No .bib file exists in the repo; docs/paper/refs_todo.md lists 33 keys, none confirmed from a PDF.

---

## 2.5 Data

**HYPERVIEW2.** 1,876 labelled training plots and 1,888 unlabelled test plots, *verified from the files*
(data/HYPERVIEW2/train_gt.csv: 1,876 rows; test/hsi_satellite and test/msi_satellite: 1,888 files each). The README states the
reverse (data/HYPERVIEW2/README.md lines 19–21): the README swaps the counts. Labels B, Cu, Zn, Fe, S, Mn; Cu and Zn are Mehlich-3
extractable values in mg/kg (organisers, personal communication, J. Nalepa, 10 Nov 2026; not in the README; docs/HANDOFF.md §2), Cu
in 0.1 mg/kg steps. Inputs used: PRISMA patch mean (230 bands, 402–2490 nm, 30 m) and S2 soil-pixel mean (12 bands)
[docs/paper/methods.tex 20–31; hv2bench/hv2bench/data.py]. Test labels are hidden; every result is grouped cross-validation on the
1,876 training plots; the test plots were used only label-free (v0.12 test inference, covariate-shift check).
**S2 groups:** one-pixel = ≤ 2 S2 soil pixels (368 with one, 6 with two; data.py:89), 374 training / 381 test plots; full-mask 1,502
/ 1,507 [source: results/v0.12/shift/20261121_141427/report.md]. Every masked S2 pixel is stored as 0 (29,096 / 29,096;
runs/20261117_094825_a6_s2_mask_zero_check/results/table.md). No acquisition date, scene ID or coordinate exists in the files
(results/v0.5.2/checks/C1_metadata/20261109_102905/table.md:3). **Licence:** non-commercial use (README.md:3); cite Nalepa et al.
2024 (reports/HYPERVIEW2_dataset_guide.md:20, 32).

**LUCAS.** Licence confirmed 13 Nov 2026 (docs/DATA_LICENCES.md). The heavy-metals file has no point identifier or coordinate;
0 samples join the OSSL VisNIR spectra, so the registered LUCAS analysis (A3.6 / A2.9) was **not run**, and no LUCAS value
enters any result [source: results/v0.8/a36/analysis/join/20261113_161315/table.md; docs/HANDOFF.md §2]. Mention in Methods only
as "registered, not run (no join key)".

**Lobell & Asner (2002) laboratory spectra.** 4 soils, 41 spectra, 350–2490 nm at 1 nm, measured volumetric moisture: soil 1 Argic
Aridisol 0–32 vol%, soil 2 Xeric Andisol 0–58, soil 3 Ustic Mollisol dry to 70 vol% (14 spectra), soil 4 Aridic Entisol 0–44
[docs/HANDOFF.md §6 item 14; PREREGISTRATION.md 2261–2262]. Obtained from the MARMIT repository with written permission
(S. Jacquemoud, 10 Nov 2026; non-commercial research, cite, do not commit or redistribute; docs/HANDOFF.md §9). Cite Lobell & Asner
2002, Bablet et al. 2018, Dupiau et al. 2022. *Units, one sentence:* the workbook ReadMe swaps the SMCv and SMCg descriptions; the
data sheet's SMCg = SMCv × water density / bulk density holds on all 41 rows, so SMCv is volumetric (PREREGISTRATION.md 2399–2403).

**MARMIT parameters and permission.** MARMIT was implemented from the published equations (Bablet 2018 thesis); **no MARMIT
repository code is used** (docs/HANDOFF.md §9). Levels (L mm, ε): m1 (0.021, 0.48), m2 (0.033, 0.75), m3 (0.042, 0.91), m4 (0.052,
1.00), stress m5–m7 (0.103 / 0.161 / 0.205, 1.00) [hv2bench/hv2bench/simulate.py:23–26]. The repository has no licence (§9); only the
Lobell data are used under permission.

---

## 2.6 Methods (reproducible detail)

**Features.** PRISMA patch-mean spectrum minus 50 bands (44 water-vapour bands 1328–1512 and 1813–2036 nm, as the winning method;
30 low-signal audit bands, `data.PRISMA_DROP_AUDIT`, hv2bench/hv2bench/data.py:23; union 50) → 180 bands; S2 soil-pixel mean, 12
bands [docs/paper/methods.tex 41–52]. Pipeline inside each training fold: PCA of the 180 PRISMA bands (20 components); S2
standardised + PCA (12); 7 raw bands by |Pearson r| with ≥ 6-band spacing + 2214 nm; RFE with ExtraTrees (1,000 trees); number of
features k ∈ {24, 28, 32, 36} and depth / leaf / max-features grid by 3 inner grouped folds; final ExtraTrees of 5,000 trees on
mg/kg (no target transform) [methods.tex 88–126; `HypeSpectralInFold.fit_infold`, hv2bench/hv2bench/models_classical.py:303, :426].

**15 model families and how B was chosen.** The Phase-0 benchmark compared 15 configurations (tuned ExtraTrees, XGBoost, LightGBM,
random forest, SVR, HistGB with 20-draw random search; Grouped Mamba, BiGRU, EDL, SpectralFormer, S²Mamba, 1D-CNN with 12 draws;
untuned Ridge and PLSR; plus the in-fold Hype-Spectral configuration) on identical folds [M-T1; source:
results/v0.11/paper/mt1/20261119_230050/table_mt1.md]. The in-fold configuration had the lowest nMSE in every fold (Friedman mean
rank 1.0; post hoc, runs/20261114_104813_posthoc_friedman_phase0/results/table.md). B = that configuration with the 30 audit bands
removed, fixed as the analysis model in A3.0 (a post-hoc deviation from A2.3, reported as such; docs/HANDOFF.md §4). B was fitted
once (15 outer + 75 inner models); every later analysis uses its saved predictions.

**CV and leakage controls.** Plots with identical label vectors or identical PRISMA spectra are grouped (1,788 groups;
`cv.make_groups`, hv2bench/hv2bench/cv.py:37); grouped 5-fold × 3 repeats (`cv.repeated_folds`, cv.py:61; seeds 0 + 1000 r); all
data-dependent steps inside the training fold; tuning on inner grouped folds; label-free fixed choices (band list, K-M levels,
index orientation) computed once [methods.tex 61–83]. No spatial blocking is possible (no coordinates; reports/HYPERVIEW2_dataset_guide.md:215).

**Moisture simulations.**
- *MARMIT:* R_wet = ε R_w + (1 − ε) R_d, R_w = r12 + t12 t21 R_d T_w² / (1 − r21 R_d T_w²), T_w² = exp(−2 α_w L); 15° incidence;
  water tables Buiteveld / Kou / Wieliczka [`simulate.marmit`, hv2bench/hv2bench/simulate.py:90; constants :23–29; methods.tex 293–319].
  Calibration and augmentation draws: L ~ U[0, 0.052] mm, ε ~ U[0, 1] (`epo.draw_moisture`, hv2bench/hv2bench/epo.py:44).
- *Kubelka–Munk:* r = (1 − R)² / 2R; r_wet = r_dry + α_w w; R_wet = 1 / (1 + r_wet + √(r_wet² + 2 r_wet)); w = 0.0193, 0.0383, 0.0555,
  0.0710 cm, matched to m1–m4 by the median relative drop at 2199 nm (label-free) [`simulate.km_wet` :134; `KM_LEVELS` :119;
  methods.tex 321–335]. Held out of every calibration.
- *Lobell transfer:* per soil and wavelength R(λ, θ)/R_d(λ) = a_λ + (1 − a_λ) exp(−c_λ θ), fitted to the measured spectra; factors at
  θ = 5, 9, 16, 23 vol% resampled (PRISMA: Gaussian, FWHM = band spacing; S2: ESA SRF v4.0) and multiplied with the clipped
  as-observed plot spectra (16 copies per plot) [`lob_setup`, `transfer_bundle`, hv2bench/scripts/analysis_v08_a3b.py:282, :342;
  `SMC_LEVELS` :100; methods.tex 342–363]. The transfer assumption is the authors' (no source; [CHECK] limitation wording).

**I_S2.** I_S2 = (R_1610 − R_2190) / (R_1610 + R_2190) on the S2 bands nearest 1610 and 2190 nm, orientation o = +1
[hv2bench/scripts/analysis_v08_a3.py:466–472]. Validated as a moisture index on simulations and lab spectra (A3.2), but across plots
it mixes soil type and moisture: Spearman ρ with lab moisture +0.70 pooled vs 0.98–1.00 within each soil
[results/v0.8/a3/analysis/lobfit/20261113_094438/table.md line 49; PREREGISTRATION.md 2318–2321].

**Conformal methods** (target space z = log y; σ̂ = SD over the 5,000 trees of the log of each tree's prediction; intervals
back-transformed to mg/kg; `conformal.to_target`, hv2bench/hv2bench/conformal.py:39):
- *Plain CV+* (Barber 2021): R_i = |z_i − μ̂_{−k(i)}(x_i)|; bounds = ⌊α(n+1)⌋-th / ⌈(1−α)(n+1)⌉-th order statistics of
  μ̂_{−k(i)}(x) ∓ R_i over the n calibration plots; K = 5 inner models, each test plot predicted by all 5
  [`cvplus_interval`, conformal.py:96; `k_lower`/`k_upper` :57–64].
- *Reference (σ̂-scaled, Mondrian by S2 group):* S_i = R_i / (σ̂_{−k(i)}(x_i) + β), β = 0.1 × median σ̂; test bound uses
  S_i (σ̂_{−k(i)}(x) + β); computed within each S2 group, merging a group below 150 calibration plots
  [`mondrian_cvplus` :129, `merge_groups` :112; `ref_interval`, hv2bench/scripts/analysis_v10_a7.py:97]. Calibrated on as-observed
  plots only.
- *M1 variants:* calibration set = as-observed + 3 MARMIT copies per plot (seed 90000 + 100 r + f), Mondrian by S2 group × tercile of
  an oriented moisture index; registered M1 uses I_P (not validated), A7 comparator "M1 with I_S2 on W_s" uses I_S2 and the A7 copy set
  [methods.tex 243–264; `m1_interval`, analysis_v10_a7.py:130; PREREGISTRATION.md 2274–2279].
- *A7a (max score):* each calibration state c ∈ {as observed} ∪ W_s scored by its own σ̂: S_i = max_c |z_i − μ_c| / (σ̂_c + β);
  test side as the reference [`a7a_scores`, `a7a_interval`, analysis_v10_a7.py:102–110; PREREGISTRATION.md 2237–2243].
- *A7b (spread in the scale):* σ_tot = √(σ̂² + s_wet²), s_wet = SD (ddof 0) of μ over the 15 copies of the input in W_s; normalised
  CV+ with σ_tot [`s_wet`, `sigma_tot`, `a7b_interval`, analysis_v10_a7.py:112–128; PREREGISTRATION.md 2245–2250].
- *Calibration sets:* W_s for held-out soil s = 3 MARMIT copies + 12 Lobell copies of the other 3 soils; test sets = held-out soil's
  4 levels (leave-one-soil-out), K-M k1–k4, as observed (PREREGISTRATION.md 2256–2272).

**Metrics.** Coverage = share of test plots inside the interval, pooled within a repeat, mean over 3 repeats; Clopper–Pearson 95%
bounds per repeat, averaged [`clopper_pearson`, conformal.py:139; methods.tex 231–241]; A7 folds: 97.5% plot bootstrap (2,000
resamples, seed 130000, plots resampled within S2 group, copies and repeats kept together) [`boot_ci`, analysis_v10_a7.py:142;
:69]; trade-off effect sizes: 95% plot bootstrap, same seed [results/v0.12/tradeoff/20261121_141453/report.md]. Median width in
mg/kg. Interval score = (u − ℓ) + (2/α)(ℓ − z)₊ + (2/α)(z − u)₊ [`winkler`, conformal.py:146; Winkler 1972; Gneiting & Raftery 2007].
Accuracy: nMSE = Σ(ŷ−y)² / Σ(y − ȳ_train)², R², RMSE (mg/kg), RPIQ = IQR / RMSE [`element_metrics`, hv2bench/hv2bench/metrics.py:9].
Paired model comparisons: Nadeau–Bengio corrected t (n_test/n_train = 0.25), Wilcoxon, Holm [methods.tex 155–172].

**Pre-registration: registered vs post hoc.**
- Registered before the run (tags prereg-v1 … prereg-v1-a7): benchmark protocol, conformal methods, A3.1 coverage under
  MARMIT/K-M, A3.5 Lobell, A3.0 h budget, A4 Shapley (exploratory), A5, A6, A7 rule (A7.6) and the I_S2-quintile secondary
  (A7.7, direction stated in advance) [PREREGISTRATION.md].
- Post hoc, descriptive: Friedman ranks (14 Nov), multi-element diagnostic (14 Nov), tail diagnostic (13 Nov), v0.12 (test
  inference, covariate shift, extra metrics, conditional coverage, trade-off effect sizes), v0.13 (flag rule, under-covered bins,
  reference by level) [PREREGISTRATION.md 2405–2434; docs/HANDOFF.md items 19, 21, 22].
- Deviations to state: B's band rule (post hoc relative to A2.3); I_P not validated, so A3.3/A3.4 are exploratory; commit-order
  deviation 6 checked byte-identical (docs/HANDOFF.md §6 item 4).

---

## 2.7 Results (one subsection per table / figure)

### R1. Accuracy — M-T1
- **Claim.** B matches the best benchmark configuration and beats the other 14 families on Cu and Zn.
- **Numbers.** B nMSE Cu 0.534 ± 0.032, Zn 0.372 ± 0.029; best configuration 0.536 ± 0.034 / 0.375 ± 0.031; next best tuned
  XGBoost/LightGBM 0.618–0.621 / 0.471–0.475 (marked significant vs the best configuration, Wilcoxon and NB, Holm). R² pooled /
  full-mask / one-pixel: Cu 0.466 / 0.505 / 0.235; Zn 0.629 / 0.608 / 0.545; RMSE (mg/kg) Cu 0.332 / 0.329 / 0.343, Zn 1.238 /
  1.232 / 1.259; RPIQ Cu 1.51 / 1.52 / 1.16, Zn 2.02 / 1.70 / 2.22 [source: table_mt1.csv; metrics_summary.csv].
- **Why group R² can be below pooled R²** (one sentence): R² divides by the label variance of the rows scored, and the pooled
  variance includes the difference between the two groups' means, which the model captures; within a group that share is gone.
  Holds for Zn (both groups) and one-pixel Cu; full-mask Cu (0.505) is above pooled (0.466) (03_gaps.md G-T2).
- **Table and caption (v2).** Table I = docs/paper_report/tables/T-I_accuracy.tex (caption, footnotes and the post hoc
  R²/RMSE/RPIQ panel for model B in the file; checks in results/v0.14/close/20261126_111053/tables/checks_T-I_accuracy.csv).

### R2. Coverage under moisture — M-T2 and M-F3 (hero)
- **Claim.** The moisture audit is an **extrapolation test** of a model trained on the delivered (as-observed, treated as dry)
  imagery. On as-observed plots all σ̂-scaled methods are near 0.90; under moisture plain CV+ under-covers in every cell, and the
  reference under-covers the full-mask group and over-covers the one-pixel group.
- **Numbers (held-out soil, range over 4 folds).** Reference: Cu full-mask 0.849–0.907, Zn full-mask 0.797–0.868; Cu one-pixel
  0.943–0.964, Zn one-pixel 0.967–0.982. Plain CV+: 0.642–0.850. As observed: reference 0.907–0.914 [source:
  results/v0.11/paper/mt2/20261119_230052/table_mt2.md]. Hero (mean of 4 soils), reference full-mask Cu 0.859 / 0.878 / 0.901 /
  0.905 at 5 / 9 / 16 / 23 vol%; full-mask Zn 0.831 / 0.829 / 0.852 / 0.857 [source: results/v0.11/paper/mf3/20261119_231413/fig_mf3_data.csv].
- **Added in v2.** Full-mask Cu is below target not only at mild moisture: on the Kubelka–Munk copies the reference also
  under-covers at the wetter levels k3 and k4, 0.882 [0.865, 0.898] and 0.878 [0.861, 0.894] (CI entirely below 0.90) [source:
  results/v0.13/refcheck/20261123_105009/reference_by_level.csv rows km/k3, km/k4, s2_full, Cu; Table V]. Worst-state
  calibration (A7a) over-covers the unwetted plots: full-mask 0.969–0.990 [source: results/v0.10/a7/analysis/report/
  20261119_103419/cell_summary.csv obs_cov_min/max; Table II]. *Post hoc read of registered runs, descriptive.*
- **Strength.** Registered runs (A3.1, A7); the reference, plain CV+ and M1 are comparators and were not evaluated against the
  pre-registered success rule: describe, do not grade.
- **Files (v2).** Table II = docs/paper_report/tables/T-II_coverage_moisture.tex; Fig. 3 =
  results/v0.14/figfix/20261125_110234/mf3/fig_mf3_hero.pdf.
- **Caption (v2).** Fig. 3 in docs/paper_report/figure_captions_v2.md.

### R2b. Index-binned calibration (M1)
Index-binned calibration (M1), which pools wet calibration copies and bins them by a moisture index, lies closest to 0.90 on
the wet copies in Fig. 3, but it does not improve on σ̂-scaled CV+ (reference) once coverage on unwetted plots and interval
width are counted (Table II). M1 was a comparator and was not evaluated against the pre-registered success rule. In the
full-mask group its interval score equals the reference (ratio 1.00 for Cu and Zn); its higher wet-copy coverage for Zn comes
with 1.17-times wider intervals, and it over-covers the unwetted plots (0.931–0.944 for Cu, 0.950–0.958 for Zn). In the
one-pixel group its interval score is lower than the reference (0.93–0.94) because its intervals are narrower (0.74–0.83
times), but the narrowing under-covers the unwetted Zn plots (0.845–0.858), the condition the model was trained on, and its
coverage varies between held-out soils from 0.807 to 0.952. Spread-scaled calibration (A7b) reaches a similar one-pixel
interval score (0.92–0.97) while keeping coverage at 0.908–0.913 on unwetted plots and 0.910–0.960 on held-out-soil copies. M1
also needs a moisture index at prediction time, and I_S2 mixes soil type with moisture across plots. The registered
index-binned calibration (M1, I_P), binned on the unvalidated index I_P, shows the same pattern (unwetted one-pixel coverage
0.886 for Cu and 0.840 for Zn). In the full-mask group, no method improved the interval score on the reference (ratios
1.00–1.23).

[source: results/v0.11/paper/mt2/20261119_230052/table_mt2.csv (held-out-soil ratios `_is_ref_ho`, `_w_ref_ho`; ranges
`_ho_min`, `_ho_max`, `_obs`); results/v0.10/a7/analysis/report/20261119_103419/cell_summary.csv (as-observed ranges); "closest
to 0.90": mean |coverage − 0.90| over the 16 points of Fig. 3, M1 0.010, reference 0.052, A7b 0.058, A7a 0.078, plain CV+ 0.159
(results/v0.14/close/20261126_111053/report/report_checks.csv). Ratios quoted are on held-out-soil copies; on Kubelka–Munk copies the
full-mask ratios of the registered M1 are 0.99 (Cu, Zn). The 0.807–0.952 range spans Cu (0.807–0.944) and Zn (0.809–0.952).]
*Registered comparator, descriptive.*

### R3. Where the reference fails, by level — refcheck table (supplement or main, [CHECK] placement)
- **Claim / numbers.** 35 of 108 rows have a CP 95% CI fully below 0.90, all full-mask; one-pixel 0.939–0.989; minimum 0.792 (Zn,
  soil 3, 9 and 16 vol%); within a series, the median width is larger at the least in-range level than at the most in-range level in 23 of 24 series
  (ratio 1.01–1.43; exception full-mask Cu, soil 2, 0.97) [source: results/v0.13/refcheck/20261123_105009/{reference_by_level.csv,
  sentences.md}]. *Post hoc, descriptive.*
- **Tables (v2).** Main text: Table V = docs/paper_report/tables/T-V_reference_by_level.tex (full-mask only, compact).
  Supplement: Table S-ref = docs/paper_report/tables/S-ref_reference_by_level_full.tex (all 108 rows). Captions in the files.

### R4. The failure is silent — shift table and flag figure (supplement)
- **Numbers.** Section 2.2 items 2–4: KS D 0.016 / 0.044; wet copies outside the real I_S2 range full-mask 59–98%, one-pixel
  41–70%; predictions outside ≤ 0.78%; flag rate on real plots ≈2% (in-sample); wet-copy flag rates MARMIT 8.7–100%, K-M 12.1–100%,
  Lobell 0.8–100%; reference coverage inside 0.725–0.975 vs outside 0.855–0.985 (outside higher 11/12); flagged > unflagged 10/12.
  *Post hoc; P99 pool contains the test plots, so the 2% is not out of sample; copies of one plot are not independent, so pooled
  intervals are too narrow* (PREREGISTRATION.md 2425–2430).
- **Files.** results/v0.12/shift/20261121_141427/fig_supp_shift_is2_sigma.pdf; results/v0.13/flags/20261123_101123/fig_supp_flag_rate_vs_moisture.pdf.
- **Caption draft (flag figure).** *Fig. S-y. Share of wet copies flagged by the post-hoc rule "I_S2 or σ̂ above the 99th
  percentile of real plots", by moisture model and level, S2 group and element. The rule flags about 2% of real plots (in-sample)
  and most strongly wetted copies; unflagged copies are covered less often than flagged ones in 10 of 12 cells (Table S-ref).*

### R5. Most uncertain real plots — conditional-coverage table (contribution 3)
- **Numbers.** Section 2.3 item 3; 5 of 156 bins have a CI fully below 0.90 (Table A: four plain CV+ bins, one A7b bin), 31
  further bins have a point below 0.90 with a CI that includes it (Table B); minimum per method: plain CV+ 0.734 [0.686, 0.779],
  reference 0.835 [0.707, 0.923], A7a 0.861 [0.771, 0.925], A7b 0.816 [0.685, 0.910]; 4 bins have mean n < 20; one bin is empty
  by construction (Zn lowest predicted quintile, edge 3.622 mg/kg, below every one-pixel Zn prediction, 3.735)
  [source: results/v0.13/bins/20261123_101154/; results/v0.12/condcov/20261121_140946/condcov_summary.csv]. *Post hoc.*
- **Tables (v2).** Main text: Table VI = docs/paper_report/tables/T-VI_most_uncertain.tex (highest σ̂ quintile only).
  Supplement: Table S-cond = docs/paper_report/tables/S-cond_conditional_coverage.tex (all 156 bins, lists A and B marked).

### R6. Coverage–width trade-off of A7a / A7b — M-F4 (new effect-size version)
- **Claim.** Registered verdict: A7a partial, A7b partial (2 of 4 cells each; the one-pixel cells pass, A7a's one-pixel passes are
  over-covered, interval score 1.06–1.10× the reference) [PREREGISTRATION.md 2371–2379]. The effect sizes show a trade-off, not a fix.
- **Numbers.** 01_verified_numbers.md table "A7a / A7b against the reference". A7a full-mask: +0.092 / +0.130 coverage, width 1.42× /
  1.70×, interval score 1.19× / 1.17×; A7b full-mask: −0.036 / −0.043, width 0.91× / 0.89×, interval score 1.01× / 1.03×.
  Worst held-out fold: soil 3 (Ustic Mollisol) in 7 of 8 cells [source: pass_map.csv; tradeoff_effect_sizes.csv].
- **Files (v2).** Fig. 4 = results/v0.14/close/20261126_111053/mf4/fig_mf4_tradeoff.pdf (every point at its true value; M1 drawn on
  top); old M-F4 (coverage vs width, fold range) results/v0.11/paper/mf4/20261119_230304 → supplement.
- **Caption (v2).** Fig. 4 in docs/paper_report/figure_captions_v2.md.

### R7. I_S2 quintiles on real plots — M-F5
- **Numbers.** Zn full-mask highest I_S2 quintile 0.848 [0.803, 0.887] (direction stated in advance, A7.7); Cu full-mask flat
  (0.900 [0.861, 0.932]); one-pixel bins n = 74–75, inconclusive [source: secondary_is2_quintiles.csv; PREREGISTRATION.md 2383–2384].
  I_S2 mixes soil type and moisture across plots: a low value does not show that a plot is wet.
- **File (v2).** results/v0.14/figfix/20261125_110234/mf5/fig_mf5_is2_quintiles.pdf.
- **Caption (v2).** Fig. 5 in docs/paper_report/figure_captions_v2.md.

### R8. Where moisture acts in the spectrum — M-T4
- **Numbers.** SWIR-1 share 66% / 72% (Cu, MARMIT m4 / Lobell 23 vol%), 48% / 50% (Zn); S2-VNIR 26–34%; VIS 9–18%; whole-spectrum
  Δ nMSE +0.473 to +0.636 [source: results/v0.11/paper/mt4/20261119_231302/table_mt4.md]. *Registered as exploratory (A4).*
- **Caption.** as in table_mt4.md (keep "attribution is to input regions, not model features").

### R9. Registered attempts to improve the model — M-T3
- **Numbers.** No registered improvement met its rule: concept bottleneck NOT MET; robustness hypotheses NOT SUPPORTED; MARMIT
  augmentation pilot NOT SUCCESS; remove SWIR-1 and block PCA NOT MET; within-plot S2 statistics and S2 context NOT MET; learning
  curve FLATTENED; A7a/A7b PARTIAL [source: results/v0.11/paper/mt3/20261119_231259/table_mt3.md].

### R10. Uncertainty-guided laboratory sampling — M-F6
- **Numbers.** Section 2.3 item 5; AUSE σ̂ 0.428 (Cu), 0.324 (Zn) [source: budget table.md].
- **File (v2).** results/v0.14/figfix/20261125_110234/mf6/fig_mf6_budget.pdf.
- **Caption (v2).** Fig. 6 in docs/paper_report/figure_captions_v2.md.

### R11. Overview and spectra — M-F1, M-F2
- Files (v2): M-F1 results/v0.14/figfix/20261125_104258/mf1/fig_mf1_overview.pdf; M-F2
  results/v0.14/figfix/20261125_104258/mf2/fig_mf2_spectra.pdf. Captions (v2): Figs. 1 and 2 in
  docs/paper_report/figure_captions_v2.md. Description of the earlier M-F2 version (v1 text, kept):
- M-F2 results/v0.11/paper/mf2/20261119_231307/fig_mf2_spectra.pdf: (a) plot 1141 (full-mask, median dry mean reflectance, fixed rule)
  as observed, MARMIT m1–m7, K-M k1–k4 and Lobell-transfer copies; re-predicted with B r0f1, max difference 1.8e-15 mg/kg; (b) MARMIT
  fit error by moisture level. No raw Lobell spectrum is shown; panel (a)'s transfer copies are Lobell-derived ([CHECK permission]).

---

## 2.8 Discussion

**Practical implications.** σ̂-scaled intervals are adequate on delivered imagery (R5) but not when the soil may be wetter than in
training (R2, R3), and nothing in the input or output warns of it (R4). A deployment therefore needs moisture information: a field
probe at sampling, or satellite soil moisture where plot dates exist (not possible here: no dates or coordinates in HYPERVIEW2,
results/v0.5.2/checks/C1_metadata/20261109_102905/table.md:3). Without it, worst-state calibration (A7a) gives held-out coverage 0.937–0.990
in every fold, at 1.42–1.70 times the width, and over-covers unwetted plots, in the full-mask group (R6). Spread-scaled
calibration (A7b) is not a substitute: it narrows intervals and keeps the under-coverage (full-mask held-out coverage
0.764–0.871) [source: results/v0.11/paper/mt2/20261119_230052/table_mt2.csv `_ho_min`, `_ho_max`, `_w_ref_ho`; Table II].

**Wet-soil calibration (the supervisor's priority point).** What the data allow: A7a and A7b already calibrate with each plot's own
wet copies (MARMIT + Lobell transfer, held-out soil) — the verdict is partial, and the price of coverage is width. What they do not
allow: calibration on **labelled field spectra of wet soil**, which do not exist in HYPERVIEW2 or in the repository; LUCAS could not
be joined (no point ID); OSSL has no sample with VisNIR and Mehlich-3 Cu/Zn (docs/HANDOFF.md §8 item 5). Proposed next step (not
done): a small field campaign measuring Cu/Zn, moisture and reflectance on the same plots, or a dated satellite subset with
ERA5-Land/SMAP moisture. State that the soil-3 fold is the hardest (7 of 8 cells), so a calibration set should include soils of
its kind (Mollisol, widest moisture range).

**An input flag does not mark the failures.** A flag on I_S2 / σ̂ values above the 99th percentile of real plots finds
**out-of-range inputs**, not under-covered cases: on wet copies the reference covers less often inside the real range than
outside it (11 of 12 cells) and less often on unflagged than on flagged copies (10 of 12 cells). A rule that trusts unflagged
inputs would therefore trust the cases that fail [source: results/v0.13/flags/20261123_101123/{coverage_inside_outside,
coverage_flagged_unflagged}.csv]. *Post hoc, descriptive; one rule, chosen after v0.12, not tuned.*

---

## 2.9 Limitations

1. Moisture is simulated (MARMIT, K-M) or transferred from four laboratory soils; there are **no labelled field spectra of wet soil**.
   The transfer assumption (lab moisture response holds for field plots) is the authors'.
2. The organisers declined to release acquisition dates, coordinates and other metadata (removed during anonymisation) and the
   test labels (the challenge stays open) (J. Nalepa, personal communication, 10 Nov 2026; record in docs/HANDOFF.md §6 item 25;
   no date, scene or coordinate field exists in the files either, results/v0.5.2/checks/C1_metadata/20261109_102905/table.md:3).
   So no ERA5-Land / SMAP check was possible. Test labels are not released, so every accuracy and coverage result is grouped
   cross-validation on the 1,876 training plots.
3. One-pixel Cu is weak (R² 0.235) and its groups are small (374 plots; top-σ̂ quintile n ≈ 53).
4. v0.12 and v0.13 analyses are post hoc and descriptive; the flag rule was chosen after v0.12; its P99 pool contains the test plots;
   copies of a plot are not independent.
5. I_S2 mixes soil type and moisture (ρ +0.70 pooled vs 0.98–1.00 within soil).
6. As-observed imagery is treated as dry; its true field moisture is unknown.
7. No spatial cross-validation (no coordinates); the 15 folds are not independent.

---

## 2.10 Conclusion bullets

- B estimates Cu (R² 0.466) and Zn (R² 0.629) from PRISMA + S2 at the level of the best benchmark configuration.
- σ̂-scaled conformal intervals hold near 0.90 on delivered imagery, including the most uncertain fifth of plots.
- Under moisture they under-cover full-mask plots (Zn across the range, Cu at mild moisture), silently.
- Moisture-aware calibration trades width for coverage (A7a) or width for nothing (A7b); neither is a fix.
- σ̂ is still useful to choose plots for the laboratory (37–44% of error removed with 20% of plots).

---

## 2.11 Data and code availability (draft)

- **Can share:** code (hv2bench package, scripts, launchers; private GitHub repo now, docs/HANDOFF.md §8 item 6), pre-registration,
  out-of-fold predictions and interval tables on HYPERVIEW2 plots, the v0.12 test predictions — **[CHECK licence]** whether HYPERVIEW2
  derived features and per-plot predictions may be redistributed under "non-commercial use" (README.md:3).
- **Cannot share:** Lobell & Asner spectra and anything derived from them (permission: do not redistribute; this includes the cloud-safe
  exclusions, results/v0.13 entirely, and every Lobell-derived table in 00_inventory.md); LUCAS data (no wholesale redistribution);
  S2 SRF files (ESA terms).
- JSTARS offers an optional Code Ocean submission; no data statement requirement was found on the author page (03_gaps.md).

## 2.12 Supplement plan

| Item | Path |
|---|---|
| Full benchmark, significance, Friedman ranks | runs/20261031_150634_phase0_final/tables/; runs/20261114_104813_posthoc_friedman_phase0/results/ |
| v0.4.1 accuracy (0.538) | results/v0.4/conformal/accuracy.csv |
| Full A3.1 coverage (MARMIT/K-M, 4 methods, 80/90%) | results/v0.8/a3/analysis/coverage/20261112_155404/ |
| Lobell bootstrap by group; A3.5 drift/width | results/v0.8/a3/analysis/{lobboot/20261113_105619, lobell/20261113_095915, lobdesc/20261113_102420} |
| Reference by level (refcheck) | results/v0.13/refcheck/20261123_105009/reference_by_level.csv |
| Covariate-shift figure and tables | results/v0.12/shift/20261121_141427/ |
| Flag-rate figure and tables | results/v0.13/flags/20261123_101123/ |
| Conditional coverage, Tables A/B | results/v0.12/condcov/20261121_140946/; results/v0.13/bins/20261123_101154/ |
| Old M-F4 (coverage vs width, fold range) | results/v0.11/paper/mf4/20261119_230304/ |
| A7 per-fold tables, MARMIT-only check (A7a_M, A7b_M) | results/v0.10/a7/analysis/{rule/20261119_103025, report/20261119_103419} |
| Tail diagnostic (post hoc) | results/v0.8/a3/analysis/diag/20261113_120445/ |
| Full A4 Shapley table | results/v0.8/a4/analysis/shapley/20261113_115607/ |
| Index validation (I_P not validated) | results/v0.8/a3/analysis/index/20261112_155439/ |
| MARMIT / K-M level tables | results/v0.5.2/checks/C3_moisture_levels/20261109_102935/; results/v0.6/prep/C_km_levels/20261109_172003/ |
| A5, A6 rule tables; S2 mask-zero check | results/v0.9/a5/analysis/rule/20261116_144952/; results/v0.9/a6/analysis/rule/20261116_181942/; runs/20261117_094825_a6_s2_mask_zero_check/results/ |
| Multi-element diagnostic | results/v0.9/diag_multielement/20261114_152615/ |
| Everything else | as docs/paper_assets.md §12–13 |
