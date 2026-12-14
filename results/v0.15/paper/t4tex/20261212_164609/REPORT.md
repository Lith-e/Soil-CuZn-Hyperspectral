# v0.15-t4tex: LaTeX for the Shapley table (Table 6, M-T4)

Output folder: `results/v0.15/paper/t4tex/20261212_164609`. Table body: `results/v0.15/paper/t4tex/20261212_164609/T-IV_shapley.tex` (Markdown twin `T-IV_shapley.md`).
Read-only block: no model run, no fit, no new Shapley computation; saved per-fold values are re-aggregated only as a check.

## Result in brief

- The table is built from saved A4 values; no cell needed [CHECK].
- Additivity holds in every column (max |Σφ − whole| = 1.1e-16; per-fold max over all 540 saved cases 2.2e-16).
- Manuscript cross-check: 9 MATCH, 1 MISMATCH (details below).
- Compile: pdflatex, 0 errors, 0 overfull boxes, tabular natural width 451.7586 pt (limit 522, aim ≤ 500).
- Deviation from the request: the share printed is the saved, registered share (pooled over folds on squared-error sums), not value ÷ whole-spectrum change; see 'Share definition'.

## 1. Sources (sha256)

| path | role | bytes | sha256 |
|---|---|---|---|
| results/v0.11/paper/mt4/20261119_231302/table_mt4.md | M-T4 table (condensed, the table in our reports) | 1293 | 86a67a1d31f5394d900094d0decadc1c8ee05871c44d572a602269ebdf52a2d2 |
| results/v0.11/paper/mt4/20261119_231302/table_mt4.csv | M-T4 folder | 381 | 0483c78b5f4316c0e0b1ccb4603f1b538180ef16a86f8b4c62dee6d99e98017c |
| results/v0.11/paper/mt4/20261119_231302/table_mt4_full_all_plots.csv | M-T4 folder | 2666 | b26d5f96f4c79c26cbb1e3fc626d560477462d87a29653d3c151b1a068f525ee |
| results/v0.11/paper/mt4/20261119_231302/table_mt4.tex | M-T4 folder | 1312 | ee6767be3f637a2b406422af0e92eb825a4b4c76d0bf3a46e756d1f39fbe1b15 |
| results/v0.11/paper/mt4/20261119_231302/meta.json | M-T4 folder | 782 | ff0942961e00789476e9ca0b07736f2500f04dce6d29bad3aeb754cc56dea726 |
| runs/20261119_231300_v11_paper_mt4/config.json | M-T4 run record | 1460 | 7d8675a146f5d4a9e415c91da48ba61b496abdb509ddb9ca92e19942baf3d8f5 |
| runs/20261119_231300_v11_paper_mt4/env.json | M-T4 run record | 485 | 836f7935373d68044b3bac6a39b375d19b426b563ca2b2fa845b00fefe13866a |
| runs/20261119_231300_v11_paper_mt4/log.txt | M-T4 run record | 1717 | 9d3ebe39c5edc6d228b140ee23ec11bcea19a68097be5013abcdc3a43c64172b |
| runs/20261119_231300_v11_paper_mt4/metrics.json | M-T4 run record | 179 | b1a54c3afd1c05f77b586bb9992eeec6b1946aa5a32438e3cea9430145f50a59 |
| runs/20261119_231300_v11_paper_mt4/status.json | M-T4 run record | 131 | 4f81b9f691a705c26309a356a0ee366c62f688e7d1c6628f91e42ff812a15ed9 |
| results/v0.8/a4/analysis/shapley/20261113_115607/additivity.csv | A4 Shapley output (values used: shapley_mean.csv; checks: per_fold, additivity, coalitions_sse) | 63455 | b85f78ef5395f5949f6b778c5433d66918a2c91abb60319103a6aafad437e7e6 |
| results/v0.8/a4/analysis/shapley/20261113_115607/coalitions_sse.csv | A4 Shapley output (values used: shapley_mean.csv; checks: per_fold, additivity, coalitions_sse) | 1834605 | 04f6ac5e741a41cb99031d365dea1f6cfd4302211d6300e59d251ed52f8e96be |
| results/v0.8/a4/analysis/shapley/20261113_115607/meta.json | A4 Shapley output (values used: shapley_mean.csv; checks: per_fold, additivity, coalitions_sse) | 2321 | 6d8d4f1e82300b107858c2dd8e116b9f9d6fa55dd882b7f8884ca1b013ac997c |
| results/v0.8/a4/analysis/shapley/20261113_115607/per_fold.csv | A4 Shapley output (values used: shapley_mean.csv; checks: per_fold, additivity, coalitions_sse) | 603849 | 105cb53a367af34e5bfaff54169f48cab963d6c18851569858f39549dd28c9e8 |
| results/v0.8/a4/analysis/shapley/20261113_115607/shapley_mean.csv | A4 Shapley output (values used: shapley_mean.csv; checks: per_fold, additivity, coalitions_sse) | 55869 | 107d65acd54bbeff8d745b8eba1fca42c80ab085ae22367a056e4f91c173f76c |
| results/v0.8/a4/analysis/shapley/20261113_115607/table.md | A4 Shapley output (values used: shapley_mean.csv; checks: per_fold, additivity, coalitions_sse) | 26298 | 19680fc7730d1609f27d320a2762064a550013c9aa41cd6ea9305e4155762380 |
| results/v0.8/a4/analysis/shapley/20261113_115607/table_lob23.csv | A4 Shapley output (values used: shapley_mean.csv; checks: per_fold, additivity, coalitions_sse) | 3130 | 80b8255ba16470fc03fba66268eb4d2b3944ab59cf8fdb96f2581982cfe9962f |
| results/v0.8/a4/analysis/shapley/20261113_115607/table_m4.csv | A4 Shapley output (values used: shapley_mean.csv; checks: per_fold, additivity, coalitions_sse) | 3122 | 75e3035e1f85c28205af2024929f16a6670546098cac94c98198132ac671069b |
| runs/20261113_115605_v08_a4_shapley/config.json | A4 run record | 1725 | 267ad8707c758ee54cb29c4c83d084d4040327ba1ecfc5e0b4f8e25296670835 |
| runs/20261113_115605_v08_a4_shapley/env.json | A4 run record | 485 | 836f7935373d68044b3bac6a39b375d19b426b563ca2b2fa845b00fefe13866a |
| runs/20261113_115605_v08_a4_shapley/log.txt | A4 run record | 26603 | a8a6b76ce2dc50d25a04d2f654e71b6d5eae5e48da76c2c47da5e0c24edcf7fc |
| runs/20261113_115605_v08_a4_shapley/metrics.json | A4 run record | 175 | c11504252698a221a9d549d6b378b9b1cc6e6bb1113c1d05cdd31bfb7e54dee5 |
| runs/20261113_115605_v08_a4_shapley/status.json | A4 run record | 131 | 17ae1b4da4bd8ab8a7e4c99414ffedbd40151b90dbfb053d8ee5f6be8aae6354 |
| data/HYPERVIEW2/wavelengths.json | band centres | 19445 | 384b0407b10437d30509fc245ca82e3aecce7437cc4889231bf9f09bc04426c0 |
| hv2bench/scripts/analysis_v08_a4.py | code (working tree) used for region columns | 22160 | 50bb2a8727afc4e95e5fefa6d2ea6f29a415b7261fd858a9cd6c6cbcf6fb59d1 |
| hv2bench/scripts/analysis_v08_a37.py | code (working tree) used for region columns | 25823 | 034c82fd79343371777fbe18098776aaae144b028176cd1f1d37ef53918ace37 |
| hv2bench/scripts/analysis_v07.py | code (working tree) used for region columns | 37987 | 3e8afd300a58c5d4bdd00ce80e4ff2dbdfe34619d87f636c08825da7b8be1506 |
| hv2bench/hv2bench/data.py | code (working tree) used for region columns | 9904 | 04449bb1893979054c1bc8f2f7867a69c93faf6fab4c4f790bc84f45e0dcaa20 |
| git prereg-v1-a4:PREREGISTRATION.md (commit 29d62e2047133e0f5818a75a1114a70c596486ed) | A4 registration (A4.1 region table) | 121509 | c8c345ccbb98c87194a8212f144d3e84be147c19f60951c64e765bcf57d460a9 |

Plus 15 A4 prediction units `results/v0.8/a4/units/B__r*f*__a4.npz` (hashes in sources.csv; only their stored 'groups' field was read, and it equals the region columns below for all of them).

A4 run status: {'status': 'ok', 'started': '2026-11-13T11:56:05', 'ended': '2026-11-13T11:56:08', 'seconds': 2.4, 'error': None}. A4 output meta: git bef71d8db574099937e43b559d35f32b1f8687c1, tag prereg-v1-a4, dirty False.
Code used for the region columns, working tree vs the A4 commit: {'hv2bench/scripts/analysis_v08_a4.py': True, 'hv2bench/scripts/analysis_v08_a37.py': True, 'hv2bench/scripts/analysis_v07.py': True, 'hv2bench/hv2bench/data.py': False}.

**Structure (verified from the files):** 15 outer folds (repeat × fold) in per_fold.csv; coalitions per case [64] (masks 0–63) in coalitions_sse.csv; games ['lob23', 'm4', 's1v23', 's2v23', 's3v23', 's4v23'].

**Aggregation (from the code, verified on the saved files):**
- Over folds, Shapley value and whole-spectrum change: **mean of the 15 per-fold values** (nMSE). Code: `analysis_v08_a4.py` stage_shapley, `phi=("phi","mean")`, `vN=("vN","mean")` (hv2bench/scripts/analysis_v08_a4.py, lines 253–256). Re-aggregated from per_fold.csv: max |diff| 0.0e+00.
- Over folds, share: **pooled**: Σ over folds of the Shapley value on the change in the sum of squared errors ÷ Σ over folds of the whole-spectrum change in that sum (lines 255, 257; docstring lines 23–24). Re-aggregated: max |diff| 7.1e-15 percentage points.
- Laboratory transfer 23 vol%: **mean of per-soil values** over the four soils (s1v23 … s4v23), in each fold, for the Shapley values and for every coalition value; then the mean over folds (registration A4.2 at the tag; code lines 208–215; docstring line 25). Checked on per_fold.csv: lob23 rows = mean of the four soil rows, max |diff| 1.1e-13. So it is not a pooled four-soil fit; for the SSE share the soil-averaged SSE Shapley values are summed over folds.

## 2. Regions

| region | sensor | zones | wavelengths | band_centre_min | band_centre_max | bands | registered_nm | registered_bands | registration_line |
|---|---|---|---|---|---|---|---|---|---|
| VIS | PRISMA | Z1 | 400–700 | 402.44 | 699.1 | 37 | 400–700 | 37 | 1482 |
| NIR | PRISMA | Z2–Z4 | 700–1273 | 709.0 | 1262.33 | 55 | 700–1273 | 55 | 1483 |
| SWIR-1 | PRISMA | Z5–Z8 | 1273–1323, 1518–1808 | 1273.31 | 1784.44 | 32 | 1273–1323 and 1518–1808 | 32 | 1484 |
| SWIR-2 | PRISMA | Z9–Z13 | 2040–2500 | 2044.42 | 2462.81 | 56 | 2040–2500 (to band 225, 2463 nm) | 56 | 1485 |
| S2-VNIR | S2 | S2-VNIR | 443–945 | 443.0 | 945.0 | 10 | B01–B09 | 10 | 1486 |
| S2-SWIR | S2 | S2-SWIR | 1610–2190 | 1610.0 | 2190.0 | 2 | B11, B12 | 2 | 1487 |

Wavelengths = registered zone edges for PRISMA (from `analysis_v08_a37.zone_list`, equal to the A4.1 table at the tag; `registration_line` = line in `git show prereg-v1-a4:PREREGISTRATION.md`), band centres for S2 (wavelengths.json). Bands = columns read by the model (after the 180-band rule; asserted in `analysis_v08_a4.group_cols`). The expected list in the request is correct, with one precision: SWIR-1 is 1273–1323 and 1518–1808 nm (the 1323–1518 nm water band is not an input), and S2-VNIR is B01–B08, B8A, B09 (10 bands).
S2 band centres: {'S2-VNIR': [443.0, 490.0, 560.0, 665.0, 705.0, 740.0, 783.0, 842.0, 865.0, 945.0], 'S2-SWIR': [1610.0, 2190.0]}.

## 3. Additivity and share sums

| column | whole_vN_mean | sum_phi_mean | additivity_abs | additivity_ok | share_sum_exact | share_sum_printed | perfold_additivity_max_abs |
|---|---|---|---|---|---|---|---|
| Cu, MARMIT m4 | 0.472773591567229 | 0.472773591567229 | 0.0 | True | 100.0 | 100 | 1.1102230246251563e-16 |
| Cu, lab. transfer 23 vol% | 0.5455756603561307 | 0.5455756603561308 | 1.1102230246251563e-16 | True | 100.0 | 99 | 1.1102230246251563e-16 |
| Zn, MARMIT m4 | 0.609436286283645 | 0.609436286283645 | 0.0 | True | 100.0 | 100 | 1.1102230246251563e-16 |
| Zn, lab. transfer 23 vol% | 0.6357876583944583 | 0.6357876583944583 | 0.0 | True | 100.0 | 100 | 1.1102230246251563e-16 |

### Share definition

The request asks for share = value ÷ whole-spectrum change. The saved share (registered, used by M-T4 and by the manuscript) is pooled over folds on squared-error sums, so it differs slightly from (mean value) ÷ (mean whole change). The table prints the saved share and the notes say how it is defined. Cells where the two would round differently:

| element | game | region | phi | share | phi_over_vN_pct |
|---|---|---|---|---|---|
| Cu | m4 | S2-SWIR | 0.0158 | 3.5245 | 3.3421 |
| Cu | lob23 | S2-VNIR | 0.1778 | 32.4066 | 32.5889 |
| Zn | m4 | VIS | 0.1144 | 18.3862 | 18.7667 |
| Zn | m4 | SWIR-1 | 0.2995 | 47.8464 | 49.1378 |
| Zn | m4 | SWIR-2 | -0.0261 | -3.4397 | -4.2748 |
| Zn | m4 | S2-SWIR | -0.0045 | -0.2362 | -0.7427 |
| Zn | lob23 | SWIR-1 | 0.3289 | 50.422 | 51.7362 |
| Zn | lob23 | S2-SWIR | -0.0002 | 0.563 | -0.0238 |

With value ÷ whole, the manuscript's Zn SWIR-1 shares (48%, 50%) would not be reproduced. One visible consequence: Zn, lab. transfer, S2-SWIR prints a value of −0.000 with a share of +1% (the pooled SSE share is +0.56%, the mean nMSE value is −0.00015).

## 4. Cross-check against the manuscript text

| statement | saved | result |
|---|---|---|
| SWIR-1 share 66% (Cu, MARMIT m4) | 66.45% -> 66% | MATCH |
| SWIR-1 share 72% (Cu, lab. transfer 23 vol%) | 72.07% -> 72% | MATCH |
| SWIR-1 share 48% (Zn, MARMIT m4) | 47.85% -> 48% | MATCH |
| SWIR-1 share 50% (Zn, lab. transfer 23 vol%) | 50.42% -> 50% | MATCH |
| S2-VNIR share 26–34% | Cu MARMIT m4 26.1, Cu lab. transfer 23 vol% 32.4, Zn MARMIT m4 31.4, Zn lab. transfer 23 vol% 33.7 -> 26–34% | MATCH |
| visible PRISMA (VIS) share 9–18% | Cu MARMIT m4 17.0, Cu lab. transfer 23 vol% 9.4, Zn MARMIT m4 18.4, Zn lab. transfer 23 vol% 11.8 -> 9–18% | MATCH |
| whole-spectrum change in nMSE 0.473–0.636 | Cu MARMIT m4 +0.473, Cu lab. transfer 23 vol% +0.546, Zn MARMIT m4 +0.609, Zn lab. transfer 23 vol% +0.636 | MATCH |
| SWIR-1 largest in 14/15 folds (Cu) | MARMIT m4 14, lab. 23 vol% 14 of 15 | MATCH |
| SWIR-1 largest in 11–12/15 folds (Zn) | MARMIT m4 12, lab. 23 vol% 11 of 15 | MATCH |
| SWIR-1 share ranges 26–103% over folds | Cu MARMIT m4 26 to 103; Cu lab. transfer 23 vol% 31 to 111; Zn MARMIT m4 24 to 108; Zn lab. transfer 23 vol% 22 to 107; all four columns 22–111%; the stated range is that of Cu MARMIT m4 only | MISMATCH |

The manuscript was not changed.

## 5. LaTeX file

`results/v0.15/paper/t4tex/20261212_164609/T-IV_shapley.tex`: one booktabs tabular inside a group with `\footnotesize` and `\tabcolsep` = 4 pt, then the notes paragraph; no table environment, caption or label. Commands used: booktabs rules, `\cmidrule(lr)`, `\multicolumn`, `\makecell` (header cells), `\textbf`. Bold = largest share per column: Cu m4: SWIR-1, Cu lob23: SWIR-1, Zn m4: SWIR-1, Zn lob23: SWIR-1.
Lobell and Asner (2002) is written as plain text; replace it with `\cite{lobell2002}` if that key is in the bibliography (docs/paper/refs_todo.md line 22).

## 6. Compile check

```
{
 "compiled": true,
 "pdflatex": "C:/Users/PC_09/AppData/Roaming/TinyTeX/bin/windows/pdflatex.exe",
 "version": "pdfTeX 3.141592653-2.6-1.40.29 (TeX Live 2026)",
 "returncodes": [
  0,
  0
 ],
 "errors": [],
 "overfull": [],
 "underfull": [],
 "warnings": [],
 "tabular_width_pt": 451.7586,
 "pdf": "results/v0.15/paper/t4tex/20261212_164609/test/test_T-IV.pdf"
}
```

Width measured in Computer Modern (article class default); the journal font may give a slightly different width.
