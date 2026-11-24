# 03 Gaps list (v0.14 paper report)

Every MISMATCH, [UNTRACED], MISSING, [ASK] and [CHECK] in docs/paper_report/, with what closes it.

## Mismatches

| ID | Item | Detail | To close |
|---|---|---|---|
| G-M1 | Share of full-mask wet copies outside the real I_S2 range | expected "60–98%"; stored minimum 59.47% (Lobell set; results/v0.12/shift/20261121_141427/shift_outside_real_range.csv) | use "59–98%" or "59.5–98.0%" in the paper; no data change |

No mismatch in any accuracy or coverage headline number (01_verified_numbers.md).

## Untraced

| ID | Claim | Where used | To close |
|---|---|---|---|
| G-U1 | The organisers refused acquisition dates / coordinates on 10 Nov 2026 | PAPER_REPORT 2.9 item 2 | the user adds a dated record (e.g. a note in docs/HANDOFF.md or DATA_LICENCES.md quoting the reply). Recorded now: only the 10 Nov Mehlich-3 communication (docs/HANDOFF.md §2) and that the files have no date/coordinate field (results/v0.5.2/checks/C1_metadata/20261109_102905/table.md:3) |
| G-U2 | The 21 Nov "when to trust" idea | PAPER_REPORT 2.8 | point to its committed source. If it exists only in the uncommitted A8 draft, the paper can state the v0.13 finding without referring to the earlier idea |
| G-U3 | Run folder for the 10 figures in reports/audit and reports/zn_cu | 00_inventory.md §5.2 | probably runs 20261021_172339_audit_hyperview2 and 20261021_180828_zn_cu_prisma_analysis (no results_dir recorded); none of these figures is planned for the paper |
| G-U4 | Commit of runs before meta.json existed (v0.4–v0.7 era) | 00_inventory.md §5.1 | marked "(inferred)"; no action unless a reviewer asks |

## Missing

None of the planned items is missing (00_inventory.md §3). M-F6 was re-rendered (results/v0.14/report/20261124_163607/figures/
fig_mf6_budget_v2.pdf). Formatting work still to do (not new analysis): a LaTeX version of the conditional-coverage table and of the
refcheck table; R²/RMSE/RPIQ columns added to M-T1.

## Ask the user

| ID | Question |
|---|---|
| G-A1 | **[ASK: seven base papers]** Which seven papers must be cited? The repo records one original base paper (Wang et al. 2025, doi:10.1016/j.eti.2025.104031) and five papers from the professor (MSGTN, enhanced MambaHSI, Mul-ECAN-IALW, HyperEDL, TMCANet; TEEP_Research_Context (1).md §3) = six, and none of the five has a DOI recorded |
| G-A2 | Author order and roles (CRediT): "Yazhini Raja, Lee; supervisor Dr. Arunkumar Sangaiah". Is "Lee" a co-author's full name, and is the supervisor last / corresponding author? Affiliations (the context file only infers YunTech from IEEE Xplore stamps, TEEP_Research_Context (1).md:14) |
| G-A3 | Title change from the A2 title ("Physically Guided, Coverage-Calibrated …") to "… under Varying Soil Moisture": add a dated note to PREREGISTRATION.md (additions only)? |
| G-A4 | Placement of the refcheck table and the conditional-coverage table (main or supplement) |

## Check

| ID | Item | What to check |
|---|---|---|
| G-C1 | JSTARS page limit / overlength charges | not stated on https://www.grss-ieee.org/publications/jstars-information-for-authors/ (fetched 24 Nov 2026, no revision date on the page). Found there: APC US $1,800 for submissions from 1 Jan 2025 (after acceptance); abstract 150–250 words; double column. Confirm the page limit in the ScholarOne instructions or with the editorial office |
| G-C2 | JSTARS data / code statement | no requirement found on the author page; optional Code Ocean submission on the journal page. Check the ScholarOne submission form |
| G-C3 | JSTARS figure format | author page: at least 600 dpi (400 dpi for colour); accepted EPS, PS, TIFF, PDF (and Office graphics); GIF/JPEG/WMF/BMP not acceptable; PNG not listed. Submit the vector PDFs; the v0.11–v0.13 PNGs are 300 dpi (only M-F6 is 600 dpi) |
| G-C4 | Permission for M-F2 panel (a) | the Lobell-transfer copies are derived from Lobell spectra (not raw). Ask S. Jacquemoud whether a figure of derived copies is within "do not redistribute" (open since docs/paper_assets.md §13.1 item 2) |
| G-C5 | HYPERVIEW2 licence for sharing derived features / per-plot predictions | README says "Non-comercial use" only (README.md:3); ask the organisers or check the EOTDL / ai4eo terms |
| G-C6 | HYPERVIEW2 citation text | README gives no citation; the dataset guide records Nalepa et al. 2024, doi:10.1109/MGRS.2024.3394040 (reports/HYPERVIEW2_dataset_guide.md:32). Check whether a HYPERVIEW2-specific paper now exists |
| G-C7 | Reference details | none of the 33 keys in docs/paper/refs_todo.md is confirmed from a PDF; 7 are "from memory" (Geurts 2006, Guyon 2002, Pedregosa 2011, Friedman 1937, Wilcoxon 1945, Holm 1979, plus water tables without DOI); professor's five papers need DOIs; PhISM DOI to confirm |
| G-C8 | Agronomic / contamination framing of Cu and Zn in the introduction | no source in the repo; search "soil copper zinc micronutrient deficiency toxicity review" (e.g. Alloway, *Heavy Metals in Soils*, Springer) |
| G-C9 | Keywords | match against the IEEE Taxonomy |
| G-C10 | methods.tex is marked STALE (predates A5, A6, A7) | rewrite Methods from PAPER_REPORT 2.6; the code line references there were re-checked on 24 Nov 2026 |

## Wording risks found while writing

| ID | Risk | Recommendation |
|---|---|---|
| G-W1 | Contribution 3 is phrased "fixes plain CV+ under-coverage", but its evidence (conditional coverage) is post hoc, and in one-pixel Cu the reference's top-σ̂ quintile is still 0.835 [0.707, 0.923] | write "covers 0.90 [0.86, 0.93] where plain CV+ covers 0.80 [0.75, 0.84]" and name the one-pixel Cu exception |
| G-W2 | "Full-mask Cu is below target at mild moisture" (required hero caption): true for MARMIT m1–m2 and the Lobell 5–9 vol% levels, but in the K-M copies full-mask Cu is also below at k3 and k4 (reference_by_level.csv) | keep the caption (it describes the hero, which shows Lobell levels only) and state the K-M exception in the text or the refcheck table |
| G-T2 | "Group R² < pooled R²" is not true for full-mask Cu (0.505 > 0.466) | use the one-sentence explanation with the exception (PAPER_REPORT R1) |
| G-W3 | The abstract says the calibrations "trade width for coverage rather than fixing it" | consistent with the registered "partial" verdict; keep "partial" in the results text |
| G-W4 | "Silent failure" combines registered coverage numbers with post-hoc analyses (shift, flags) | say "we observed"; keep the post-hoc label in the Results and in the supplement captions |

## Data / permission flags (Lobell)

Every Lobell-derived file is marked in 00_inventory.md (§3, §4, §5.2). No figure shows raw Lobell spectra. The refcheck folder
(results/v0.13/refcheck/20261123_105009) was in no backup before this report; it is in the 24 Nov backup (step 6).
