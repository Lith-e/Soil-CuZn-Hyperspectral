# HYPERVIEW2 for PRISMA-only Zn / Cu regression: data report

> **Scope:** how the HYPERVIEW2 dataset is organised and what the data look like for *this* project: **deep-learning regression of Zn and Cu from PRISMA hyperspectral images only**.
> **Companion documents:** full dataset description in [HYPERVIEW2_dataset_guide.md](HYPERVIEW2_dataset_guide.md); research gap in [ZnCu_research_gap.md](ZnCu_research_gap.md).
> **Evidence:** every number links to a logged run:
> - [audit](../runs/20261021_172339_audit_hyperview2/), output in [audit/summary.json](audit/summary.json)
> - [extra checks](../runs/20261021_172640_audit_extra_checks/extra_checks.json)
> - [Zn/Cu analysis](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json), script [zn_cu_prisma_analysis.py](../scripts/zn_cu_prisma_analysis.py)

---

## 0. Summary

| | |
|---|---|
| Task type | **Regression**, one continuous value per plot for each element. There are **no classes**. |
| Targets used | **Zn** and **Cu** (mg/kg), 2 of the 6 label columns |
| Input used | **PRISMA** image patch of the plot: 230 bands × (1–3) × (1–3) pixels + a soil mask |
| Labelled samples | **1,876 plots** (train). The 1,888 test plots have **no labels**. |
| Total PRISMA data | 7,710 pixels (train) + 7,824 (test); 6.8 MB + 6.9 MB on disk |
| Hardest facts | Plots are smaller than a PRISMA pixel (31% have **no** soil pixel). **Cu has almost no direct spectral signal** (max \|ρ\| = 0.21). |
| Bar to beat | Best leaderboard (all sensors): Zn **0.318**, Cu **0.462**. PhISM (PRISMA only, own split): 0.389 averaged over all 6 elements. |

---

## 1. How the dataset is organised

The dataset isn't sorted into classes. It is organised on **three levels**:

```
split  →  sensor  →  one file per plot (sample_index)
```

### 1.1 The folder tree

```
data/HYPERVIEW2/
├── train/                          1,876 labelled plots
│   ├── hsi_airborne/   0000…1875.npz   airborne HySpex (430 bands), only for train   [not used]
│   ├── hsi_satellite/  0000…1875.npz   PRISMA (230 bands)                              [USED]
│   └── msi_satellite/  0000…1875.npz   Sentinel-2 (12 bands)                           [not used]
├── test/                           1,888 unlabelled plots
│   ├── hsi_satellite/  0000…1887.npz   PRISMA                                          [USED, no labels]
│   └── msi_satellite/  0000…1887.npz   Sentinel-2                                      [not used]
├── train_gt.csv                    labels for the 1,876 training plots
├── wavelengths.json                band centre wavelengths per sensor
├── catalog.v2.parquet              list of all files with size + checksum
├── submission.csv                  example submission (all 6 elements, 1,888 rows)
├── starter_pack.py                 organisers' example code
└── README.md (+ README.md-71197)   dataset card
```
Counts verified in [audit/summary.json:3-287](audit/summary.json#L3-L287).

### 1.2 What is inside each folder

| Folder | Files | One file = | Array shape | Type | Values | Labels |
|---|---|---|---|---|---|---|
| `train/hsi_satellite` | 1,876 | one plot seen by PRISMA | `data (230, H, W)` + `mask (230, H, W)`, H, W ∈ {1, 2, 3} | float32 | reflectance 0–0.58 | in `train_gt.csv`, same `sample_index` |
| `test/hsi_satellite` | 1,888 | one plot seen by PRISMA | same | float32 | reflectance 0–0.60 | **none (hidden)** |
| `train/hsi_airborne` | 1,876 | one plot, airborne | `(430, 14–19, 14–19)` | int16 | reflectance × 10,000 | same rows |
| `*/msi_satellite` | 1,876 / 1,888 | one plot, Sentinel-2 | `(12, 2–7, 2–7)` | float32 | reflectance | same rows |

- **How files are linked:** by file name. `train/hsi_satellite/0042.npz` ↔ row `sample_index = 42` of `train_gt.csv` ↔ `train/msi_satellite/0042.npz`.
- **Numbering restarts in each split**, so test plot 42 is a different plot from train plot 42 ([HYPERVIEW2_dataset_guide.md §2](HYPERVIEW2_dataset_guide.md)).

### 1.3 The label file `train_gt.csv`

```
sample_index,B,Cu,Zn,Fe,S,Mn
0,0.8,2.1,5.0,186.6,12.0786403063,110.7
1,0.6000000000000001,3.5,7.3,255.6,12.1996729487,75.7
```
([train_gt.csv:1-3](../data/HYPERVIEW2/train_gt.csv#L1-L3))

- One row per training plot, 6 laboratory-measured elements, no missing values.
- This project uses only the **`Zn`** and **`Cu`** columns.
- Values such as `0.6000000000000001` are floating-point noise from the 0.1 mg/kg reporting step. Round them to 1 decimal.

### 1.4 How the samples are "classified"
- **By split:** train (labelled) and test (unlabelled). The leaderboard's "validation" set is a random half of test, not a folder ([dataset guide §3](HYPERVIEW2_dataset_guide.md)).
- **By sensor:** folder name. This project reads only `hsi_satellite` (PRISMA).
- **By plot:** file name = `sample_index`.
- **No class labels** exist. If a paper wants classes (e.g. low/medium/high Zn), they must come from an external agronomic standard, with a citation.

---

## 2. Anatomy of one PRISMA sample

```python
import numpy as np
with np.load("data/HYPERVIEW2/train/hsi_satellite/0042.npz") as z:
    data, mask = z["data"], z["mask"]   # both (230, H, W); mask True = NOT soil
soil = ~mask[0]                          # (H, W) boolean, identical in all 230 bands
```

A plot is about 40 × 40 m (~1,500 m²), while one PRISMA pixel is 30 × 30 m. So a plot covers parts of a few pixels:

```
 PRISMA 2×2 patch (60 × 60 m)         soil mask (typical)        what the label refers to
 ┌───────┬───────┐                    ┌───┬───┐
 │ px 1  │ px 2  │                    │ . │ . │   . = not soil     ┌──── ~40 m plot ────┐
 ├───────┼───────┤                    ├───┼───┤   # = soil          one lab value per element
 │ px 3  │ px 4  │                    │ . │ # │                     (Zn, Cu) for the whole plot
 └───────┴───────┘                    └───┴───┘
```

| Patch shape (train) | Plots | | Soil pixels per plot (train) | Plots |
|---|---|---|---|---|
| 2×2 | 1,510 | | **0** | **578 (31%)** |
| 2×3 / 3×2 | 210 | | 1 | 1,283 (68%) |
| 1×2 / 2×1 | 126 | | 2 | 15 (1%) |
| 3×3 | 16 | | | |
| 1×1 | 14 | | | |

Source: [extra_checks.json:26-30, 61-70](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L26-L70). Test is the same (598 test plots have 0 soil pixels).

**Consequences:**
- Each sample is essentially a **short list of 1–9 spectra plus a mask**, not an image. Spatial convolution, patch transformers and superpixels have nothing to work with.
- 31% of plots need a rule for "no soil pixel". This matters less than expected; see §7.

---

## 3. The regression task as defined for this project

| Item | Definition |
|---|---|
| Input | PRISMA `data` + `mask` of one plot. Use **200 of 230 bands**, dropping the low-signal bands 99–107 (1,350–1,438 nm), 142–158 (1,794–1,941 nm) and 226–229 (2,469–2,490 nm) ([extra_checks.json:114-159](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L114-L159)). |
| Output | 2 continuous values: Zn and Cu (mg/kg) |
| Training data | 1,876 labelled plots. Evaluate with k-fold cross-validation (≥5 seeds), keeping the 9 duplicate-label pairs in the same fold ([dataset guide §5](HYPERVIEW2_dataset_guide.md)). |
| Unlabelled data | 1,888 test plots (7,824 pixels). Usable for self-supervised pretraining; state it as transductive. |
| Main metric | **MSE / MSE(training mean)** for each element, the same per-element ratio as the official score ([starter_pack.py:170-189](../data/HYPERVIEW2/starter_pack.py#L170-L189)). Report Zn, Cu and their average. |
| Extra metrics | RMSE, MAE, R², RPIQ (soil spectroscopy standard); for uncertainty: NLL, interval coverage |
| Not used | airborne (training only), Sentinel-2 (different bands and resolution, excluded by project decision) |

Note: the official score averages **6** elements. A Zn + Cu score is a new protocol, so the paper must say so. Exact comparison is only possible with the per-element leaderboard columns (§9).

---

## 4. The Zn and Cu targets

![Zn and Cu distributions](zn_cu/zn_cu_distributions.png)

| | **Zn** | **Cu** | Source |
|---|---|---|---|
| Median (IQR) | 4.5 (3.5–6.0) | 2.5 (2.3–2.8) | [analysis.json:38-70](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L38-L70) |
| 1st–99th percentile | 1.8–11.5 | 1.8–3.9 | ″ |
| Distinct values | 111 | **28** | ″ |
| Reporting step | 0.1 | 0.1 | ″ |
| Skew → after log | 1.17 → **−0.04** | 0.81 → 0.25 | ″ |
| IQR outliers | 52 | 75 | ″ |
| **Share of baseline MSE from the top 5% of plots** | **40%** | **36%** | [analysis.json:53, 70](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L53-L70) |

What this means for regression:
- **Zn is log-normal-like:** a log transform makes it symmetric. Predicting in log space and converting back needs a bias correction, because exp(mean of log) underestimates the mean.
- **Cu is narrow and stepped:** half of all plots fall between 2.3 and 2.8 mg/kg, in 0.1 steps. Its target is close to discrete, with 28 levels.
- **The metric is driven by the tail.** The 5% highest-concentration plots produce ~40% of the baseline error. A model that is good on typical plots but shrinks extremes toward the mean will score poorly. This is a deep **imbalanced regression** setting (Yang et al., ICML 2021, "Delving into Deep Imbalanced Regression", arXiv:2102.09554; [_results_gap.md:241](lit_cache/_results_gap.md#L241)).

**Zn and Cu together:**

![Zn vs Cu](zn_cu/zn_vs_cu.png)

- Zn–Cu Pearson r = **0.42**, Spearman ρ = 0.35 ([analysis.json:72-74](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L72-L74)). That is moderate: they share some signal but are far from redundant.
- Other elements are not inputs, but they show what drives Zn and Cu ([analysis.json:75-88](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L75-L88)):
  - Zn: B (0.38), Fe (0.31), S (−0.21)
  - Cu: Fe (0.32), S (0.26), Mn (0.20)

  Fe co-varies with both, which fits the known mechanism (§5).

---

## 5. What PRISMA "sees" of Zn and Cu

![Band correlation](zn_cu/band_correlation.png)

Strongest Spearman correlation between any single PRISMA band and the log target, over 1,876 plots ([analysis.json:90-125](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L90-L125)):

| Representation | Zn: max \|ρ\| (where) | Cu: max \|ρ\| (where) |
|---|---|---|
| Reflectance | **0.43** (419 nm, blue) | 0.15 (1,967 nm) |
| 1st derivative | 0.36 (1,273 nm) | **0.21** (660 nm, red edge of Fe-oxide absorption) |
| Continuum removed | 0.29 (1,950 nm) | 0.13 (555 nm) |

- **Cu has almost no direct spectral signal:** no band explains more than ~4% of its rank variance. This fits the literature view that trace metals have **no absorption features of their own**. They are detected indirectly, through Fe-oxides, organic matter and clay that bind them. Kemper & Sommer (2002, *Environ. Sci. Technol.*, doi:10.1021/es015747j; verified in [_results_verify.md:6](lit_cache/_results_verify.md#L6)) used this proxy idea. Heavy metals adsorb onto Fe and Mn oxides (McKenzie 1980, *Aust. J. Soil Res.*, doi:10.1071/sr9800061; [_results_gap.md:104](lit_cache/_results_gap.md#L104)). This is also why every leaderboard team scored worst on Cu (§9).
- **Zn has moderate signal,** but the strongest band is in the blue (400–450 nm). Blue is the most sensitive to atmospheric correction, and the plots may come from several PRISMA scenes or dates. **Part of the blue correlation could be a scene effect rather than soil chemistry** *(unverified; acquisition metadata is not provided)*.
- Correlations spike at the edges of the dropped water bands (~1,340, ~1,950, ~2,440 nm). These edges are noisy, so treat such spikes with suspicion.
- **Implication:** single bands or simple indices won't work. The model must combine many weak, indirect cues, with Cu probably borrowing strength from Zn (shared signal r = 0.42).

---

## 6. Mixing in PRISMA pixels and the bilinear decomposition

**Vegetation cover is low.** The NDVI of the plot spectra has a median of 0.20; **91% of plots are below 0.3** (bare or sparse) and only 0.6% are above 0.6 ([analysis.json:126-144](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L126-L144)). The samples seem to have been collected on mostly bare fields. Mixing in the 30 m pixels is therefore mainly **soil with neighbouring surfaces** (other fields, field edges, roads, some vegetation), not soil under a crop canopy.

![NDVI](zn_cu/ndvi.png)

**Bilinear decomposition preview.** Plain non-negative factorisation X ≈ C·Sᵀ (NMF) on the 7,710 training pixels ([analysis.json:149-172](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L149-L172)):

| Components k | 2 | 3 | 4 | 5 | 6 | 8 |
|---|---|---|---|---|---|---|
| Relative reconstruction error | 5.4% | **2.5%** | 2.2% | 1.9% | 1.6% | 1.4% |

![NMF preview](zn_cu/bilinear_preview_nmf.png)

- 3 components already reconstruct 97.5% of the signal; the elbow is at k = 3.
- With k = 3 there is one vegetation-like component (NDVI 0.87) and one soil-like component (NDVI 0.13). The third (NDVI −0.95) is **not physical**: an SWIR-heavy shape that compensates for the others.
- **So an unconstrained bilinear decomposition does not give physical endmembers on this data.** It needs constraints: abundance sum-to-one, endmember priors, or supervision from the regression task. That is a methodological opening (see the research-gap document).
- The abundance histogram in the figure uses NMF weights rescaled to sum to 1. **It is not a physical fraction** because NMF has a scale ambiguity. Use it only qualitatively.

---

## 7. Do plots with 0 soil pixels hurt?

Diagnostic probe: ridge regression on log targets, 5-fold CV, 200 bands. For plots with no soil pixel, the spectrum is the **mean of all pixels in the patch**. Scores are MSE ratios (lower is better) ([analysis.json:178-212](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L178-L212)):

| Soil pixels | Plots | Zn | Cu | Mean Zn / Cu |
|---|---|---|---|---|
| 0 (patch mean used) | 578 | **0.558** | **0.650** | 4.82 / 2.56 |
| 1 (single soil pixel) | 1,283 | 0.707 | 0.727 | 4.85 / 2.60 |
| 2 | 15 | (too few) | (too few) | 6.09 / 2.62 |
| all | 1,876 | 0.663 | 0.712 | |

- **Surprise: plots with *no* soil pixel are predicted *better*.** Their input is an average of ~4 pixels, while 1-pixel plots use a single noisy 30 m pixel. The neighbouring pixels carry useful (spatially correlated) information, and averaging reduces noise.
- The target means are the same in both groups, so this is not a difference in the labels.
- **Implication:** the soil mask should not be used as a hard filter. A model should **learn how much to weight each pixel in the patch**. This is a concrete, data-driven design target. *(The probe is a diagnostic, not a proposed method. Its absolute scores are not comparable to the leaderboard: they come from a back-transformed log model.)*

---

## 8. Size and efficiency facts

| Fact | Value | Source |
|---|---|---|
| PRISMA pixels, train / test | 7,710 / 7,824 (1,313 / 1,315 soil) | [analysis.json:145-148](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L145-L148) |
| PRISMA data on disk | 6.8 MB train, 6.9 MB test | [summary.json:91, 210](audit/summary.json#L91) |
| PCA components for 95 / 99 / 99.9% of variance (plot spectra) | **3 / 6 / 34** | [analysis.json:173-177](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L173-L177) |

- **The data are tiny and highly redundant.** The whole PRISMA training set fits in GPU memory many times over. A model with 10⁴–10⁵ parameters is plenty, and larger backbones mainly add overfitting risk with n = 1,876.
- The Zn and Cu signal is weak, so it probably sits in **low-variance directions**. PCA to a few components would discard it. Efficient compression should be **supervised**, learned for the task, not plain PCA.
- Preprocessing (band removal, decomposition) can be computed once and cached. The full training set processes in seconds on a CPU.

---

## 9. Reference numbers

| Source | Input | Protocol | Zn | Cu | Note |
|---|---|---|---|---|---|
| Leaderboard #1 "Yo" | any sensors | hidden test | **0.318** | **0.462** | [hyperview2_leaderboard.csv](hyperview2_leaderboard.csv) |
| Leaderboard #2 Hype-Spectral (overall winner) | PRISMA + S2, Extra-Trees | hidden test | 0.340 | 0.489 | ″ ; method in [blog:62](web_cache/connect_helmholtz_imaging_de_blog_gallery_blogpost_13.txt#L62) |
| PhISM (IEEE GRSL 2026) | **PRISMA only**, self-supervised + RF | own split, 1,000/124/752 | — | — | 6-element mean **0.389 ± 0.095**; per element not reported in the arXiv text ([PhISM:553-608](web_cache/arxiv_org_html_2508_21618v2.txt#L553-L608)) |
| Our random forest (PRISMA, 230 bands) | PRISMA | 5-fold CV, 1,876 | 0.609 | 0.722 | [summary.json:536-548](audit/summary.json#L536-L548) |
| Our ridge (PRISMA, 230 bands) | PRISMA | 5-fold CV | 0.626 | 0.708 | [summary.json:508-520](audit/summary.json#L508-L520) |

The gap between our simple PRISMA baselines (~0.61 Zn / ~0.71 Cu) and the leaders (~0.32 / ~0.46) is large. The leaders used more sensors and feature engineering, and a different test set, so the numbers are **not directly comparable**. PhISM shows that a well-designed PRISMA-only model can come close to the leaders.

---

## 10. Data-handling recommendations for the project

1. **Bands:** drop the 30 low-signal bands (§3), leaving 200. Optionally flag the detector seam at 940/943 nm ([dataset guide §6.2](HYPERVIEW2_dataset_guide.md)).
2. **Targets:** train on log(Zn). For Cu use log, or raw with care for its 0.1 steps. Correct the bias when converting back.
3. **Pixels:** keep **all** patch pixels plus the mask as input; let the model learn the weighting (§7).
4. **Evaluation:** k-fold CV on the 1,876 plots, ≥5 seeds, duplicate-label pairs grouped. Report the per-element MSE ratio, RMSE, R² and RPIQ.
5. **Baselines:** the mean predictor, PLSR and random forest (classical references), a 1-D CNN (simple DL), and **PhISM** (the direct PRISMA-only prior work).
6. **Unlabelled test pixels** may be used for self-supervised pretraining. Say so explicitly (transductive) and add an ablation without them.

## 11. Unknowns to state in the report

- Plot locations, PRISMA acquisition dates and the number of scenes (no metadata). This affects the blue-band caveat in §5 and makes spatial CV impossible.
- Sampling depth and lab method for Zn and Cu (not in the dataset; ask the organisers or check the HYPERVIEW2 dataset paper if one appears).
- Whether the leaderboard values are the public half or the full test set ([dataset guide §12](HYPERVIEW2_dataset_guide.md)).
