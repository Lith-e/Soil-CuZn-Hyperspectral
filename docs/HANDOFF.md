# Handoff: hv2bench (state on 2026-11-11)

For a new session or collaborator. Read this, then CLAUDE.md (working rules) and PREREGISTRATION.md
(registered analysis, amendments A1 and A2). Code: `hv2bench/` (package), `hv2bench/scripts/` (runners),
`scripts/` (wrappers, downloads). Environment: `.venv` only (Python 3.12, uv).

## 1. Goal and title

Estimate soil copper and zinc from satellite data (PRISMA hyperspectral + Sentinel-2), with calibrated
uncertainty, on the HYPERVIEW2 benchmark. Working title (fixed in A2): **"Physically Guided,
Coverage-Calibrated Estimation of Soil Copper and Zinc from PRISMA and Sentinel-2"**. Background:
`TEEP_Research_Context (1).md`, `Revised-Plan--SoilEstimationUsingHSI.pdf`.

## 2. Data and labels

- **HYPERVIEW2** (`data/HYPERVIEW2/`, never edit): 1,876 training plots with labels B, Cu, Zn, Fe, S, Mn
  (`train_gt.csv`); 1,888 test plots without public labels (never used for tuning). Inputs used: PRISMA
  patch mean (230 bands) and S2 soil-masked mean (12 bands). Cached features: `data/features/hv2bench/`.
- **Labels are Mehlich-3** (organisers, personal communication, J. Nalepa, 10 Nov 2026; not stated in the
  README). Cu and Zn are reported in 0.1 mg/kg steps (Cu has 28 distinct values).
- Known artefacts: 15 PRISMA bands with exact zeros (`epo.ZERO_BANDS`); S2 "one-pixel" plots (374) form a
  separate subpopulation (A2.2: "S2-coverage subpopulation shift").

## 3. Evaluation protocol

- Grouped CV: `cv.make_groups` (identical label vectors / identical PRISMA spectra share a group; 1,788
  groups), `cv.repeated_folds(groups, 5, 3, seed=0)` → 5 folds × 3 repeats (rng seed 0 + 1000·r).
- Primary endpoints: Cu and Zn nMSE (MSE / MSE of the training-fold mean); six-element score secondary.
- Non-inferiority and paired tests: Nadeau–Bengio corrected t (n_test/n_train = 0.25), Wilcoxon, Holm.
- Fixed seeds in use: winner `random_state=1` and seeded PCA (v0.4.1); conformal inner folds 10000+100r+f;
  MARMIT-EPO wet copies 60000+100r+f; A2.8 subsets 80000+f.

## 4. Main model: the v0.4.1 in-fold winner

`HypeSpectralInFold` (models_classical.py): PCA blocks + in-fold raw-band picks + RFE + grid-searched
5,000-tree ExtraTrees, all choices inside each training fold. Grouped 5×3 (results/v0.4/conformal/):

| | Cu | Zn | Score |
|---|---|---|---|
| nMSE (mean ± SD, 15 folds) | 0.538 ± 0.032 | 0.374 ± 0.031 | 0.422 ± 0.014 |
| R² | 0.461 | 0.624 | – |
| CV+ 90% coverage (pooled) | 0.908 | 0.909 | – |

Reference points: tuned ExtraTrees score 0.488, best deep model (Grouped Mamba) 0.547 (Phase-0 report,
runs/20261031_150634_phase0_final).

## 5. Pre-registration and amendments (tags `prereg-v1`, `prereg-v1-a1`, `prereg-v1-a2`)

**prereg-v1 (2026-11-04):** items 1–12 (endpoints, non-inferiority, coverage, Mondrian groups, proxies,
bottleneck, simple-fix transforms CLR / SG derivative, robustness hypotheses, site shift, fallback).

**A1 (2026-11-07), decisions and outcomes:**
- A1.1 Fe-oxide proxies validated by simulation only → **failed** (Fe_BD1/2 |ρ| < 0.5).
- A1.2 OSSL CC-BY subset only (KSSL, ICRAF); A1.3 proxy map; A1.4 Gaussian resampling, FWHM = band
  spacing (no PRISMA FWHM available); A1.5 moisture by MARMIT from the published equations, levels m0–m7;
  A1.6–A1.8 cover endmembers and splib07 selection rule; A1.7 applicability rule proposed, not applied.
- Proxy validation: **only OM_vis passed** (ρ = −0.75 with organic carbon) → concept set = OM_vis.
- A1.9 weighted conformal **not applicable** (domain classifier AUC 1.000).
- E4 variant 1 (constrained concept bottleneck): **failed** non-inferiority (Δ nMSE Cu +0.069, Zn +0.073)
  and was worse than CLR and the SG derivative under moisture. Reported as a negative result.

**A2 (2026-11-10, after the week-2 results):**
- A2.1–A2.2: title fixed; bottleneck reported as negative; "site shift" renamed; m1–m4 main range,
  m5–m7 stress test.
- **A2.3 zero-band sensitivity → supplement.** Mean fold difference (without − with bands): Cu −0.004,
  Zn +0.003 (both < 0.02). Main results keep the v0.4.1 winner.
- A2.4–A2.5 E4 variant 2 (MARMIT-EPO): pilot, repeat 0, three variants vs "winner without zero bands";
  SUCCESS needs Δ Cu, Δ Zn ≤ +0.02, held-out moisture loss reduced ≥ 40 %, and loss below winner + CLR by
  > 0.02. **Outcome: NOT SUCCESS.** Proposed variant "augmentation only": Δ Cu +0.0198, Δ Zn +0.0148,
  reduction 21.2 % (< 40 %), D vs CLR −0.120. Descriptive finding: more robust than winner + CLR, but
  below the 40 % threshold. EPO + augmentation and EPO only were not eligible (Δ Cu +0.029 / +0.034).
- A2.6 full run: **not run** (only on SUCCESS). A2.7 E1 unchanged.
- **A2.8 learning curve → flattened.** nMSE(0.8) − nMSE(1.0): Cu +0.017 ± 0.013, Zn +0.010 ± 0.012.
- A2.9 LUCAS lab ceiling (VisNIR from OSSL LUCAS.SSL + LUCAS Heavy Metals, aqua regia): **waiting for
  the LUCAS file**; not run.

## 6. Direction from here

Because A2 is not SUCCESS, **the supervisor's alternative direction applies (the plan's fallback)**: a
benchmark paper + coverage-calibrated uncertainty (conformal, v0.4) + interpretability and robustness
analysis (proxies, bottleneck as negative result, moisture / offset / gain / window tests, S2-coverage
subpopulation shift). The title stays. The MARMIT-EPO pilot is reported descriptively. Do **not** start
A2.6.

## 7. Where the results live

| What | Location |
|---|---|
| Run index (one line per run) | runs/RUNS.md; each run in runs/<timestamp>_<name>/ |
| Phase-0 benchmark | runs/20261031_150634_phase0_final/ |
| Conformal (v0.4.1 winner) | results/v0.4/conformal/ (accuracy.csv, pooled_coverage.csv, table_conformal.md) |
| Transforms, proxies-as-features | results/v0.4/invariant/ |
| v0.5 Tasks 1–7 | results/v0.5/{validation, mixing, proxies_subgroups, site_shift, budget, bottleneck, robustness}/ |
| v0.5.1–v0.5.3 checks | results/v0.5.1/diagnostics/, results/v0.5.2/checks/, results/v0.5.3/ |
| v0.6 prep (timing, KM levels, tests) | results/v0.6/prep/prep_summary.md |
| Inventories (OSSL, DS 801, plots, estimates) | results/v0.6/prep/inventory_summary.md |
| **A2 runs (A2.3, pilot, A2.8)** | results/v0.6/a2/analysis/20261110_232124/summary.md; units in results/v0.6/a2/units/ |

## 8. Open items

1. LUCAS Heavy Metals file (ESDAC) → then run A2.9 (estimate ≈ 0.2–1.3 h). Needs the A1.2 licence
   confirmation.
2. Lobell & Asner (2002) data permission → optional extra moisture test (A2.4); not needed otherwise.
3. Sentinel-2 / EnMAP / Landsat-9 spectral response functions and PRISMA FWHMs: not obtained (unverified).
4. USGS DS 801 (public domain, total Cu/Zn, 0–5 cm, 2007–2011): candidate for a later satellite test; not
   part of A2 (inventory 4b).
5. OSSL v1.2 has no sample with both VisNIR and Mehlich-3 Cu/Zn (inventory 4a).
6. Untracked drafts: reports/prereg-v1-a2_DRAFT.md, reports/prereg-v1-a2_DRAFT_v0.6.md (A2 is final in
   PREREGISTRATION.md). Tags are local; nothing has been pushed.

## 9. Data licences

- HYPERVIEW2: non-commercial use only; cite as its README asks.
- LUCAS (JRC licence): non-commercial research; **no redistribution**; use only after written confirmation
  (A1.2).
- OSSL: CC-BY subsets used (KSSL.SSL, ICRAF.ISRIC); licence per dataset in inventory 4a.
- MARMIT repository: **no licence → not used** (no code, no databases). `simulate.marmit` was written from
  the published thesis equations (Bablet 2018); only the *names* of the water tables follow its README.
- Lobell & Asner (2002) data: **permission pending**.
- USGS DS 801 and splib07: public domain (USGS). Water tables: OMLC compilation (licence not checked).

## 10. Standing rules (from the user; full list in CLAUDE.md)

- Every run gets a **new run folder** (`runs/<timestamp>_<name>/`, via scripts/run_hv2bench.py) and a line
  in **runs/RUNS.md**; failed or superseded runs stay and are marked.
- **No edits to published outputs**; corrections are new runs.
- **Ask before any refit not covered by the pre-registration.** Pre-registration wording and decisions go
  to the user ([DECISION] markers); never commit or tag unapproved choices.
- Cite a source for every claim (or mark it unsourced); file:line references; gentle web access; commit
  code changes; one environment (.venv).
- Gotchas: run scripts with PYTHONIOENCODING=utf-8 (cp1252 console); pytest is not installed (tests run
  as `python hv2bench/tests/test_x.py`); Python `write_text` on Windows writes CRLF (PREREGISTRATION.md is
  LF).
