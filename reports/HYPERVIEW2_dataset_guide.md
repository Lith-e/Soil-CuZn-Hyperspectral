# HYPERVIEW2 dataset guide

> **What this is:** a complete description of the HYPERVIEW2 dataset as downloaded to [data/HYPERVIEW2/](../data/HYPERVIEW2/). Every number comes from inspecting the files, unless it is marked *(from docs)* or *(unverified)*.
> **Inspected:** 2026-10-21. All 9,409 files present (3 have a stale catalog checksum, see §9).
> **Evidence:** audit run [runs/20261021_172339_audit_hyperview2/](../runs/20261021_172339_audit_hyperview2/) → [audit/summary.json](audit/summary.json); follow-up checks [runs/20261021_172640_audit_extra_checks/extra_checks.json](../runs/20261021_172640_audit_extra_checks/extra_checks.json); scripts [audit_hyperview2.py](../scripts/audit_hyperview2.py), [audit_extra_checks.py](../scripts/audit_extra_checks.py).

---

## 0. In one minute

- **Task:** predict 6 soil trace-element concentrations (**B, Cu, Zn, Fe, S, Mn**, mg/kg) for each agricultural plot from remote-sensing images. There is **one label vector per plot** (no pixel labels).
- **Data:** **1,876 training plots** (labels + 3 image types) and **1,888 test plots** (2 satellite image types, **no labels**).
- **Image types:**
  - **Airborne HySpex hyperspectral**: 430 bands, **training only**.
  - **PRISMA satellite hyperspectral**: 230 bands, 30 m.
  - **Sentinel-2 multispectral**: 12 bands, 10 m.
- **Each plot is small:** about 1,500 m² (roughly 40 × 40 m). In PRISMA that is **0–2 soil pixels** (31% of plots have none). In Sentinel-2 it is ~15 pixels, or exactly 1 pixel for 20% of plots. In airborne it is ~156 pixels.
- **Metric:** mean over the 6 elements of MSE(model) / MSE(predict-the-training-mean). Lower is better: 1.0 = trivial baseline, 0 = perfect.
- **Benchmark:** the best leaderboard score is **0.364**. Our quick 5-fold baselines on training data reach **0.545** (satellite) and **0.525** (airborne).
- **Licence:** non-commercial research only. You must cite Nalepa et al., *IEEE GRSM* 2024 (§1).

---

## 1. Origin, licence, citation

| Item | Value | Source |
|---|---|---|
| Organisers | KP Labs, MI² (Warsaw Univ. of Technology), Poznań Univ. of Technology, ESA Φ-lab | [README.md:7](../data/HYPERVIEW2/README.md#L7) |
| Challenge | HYPERVIEW2, part of the EASi workshop at ECAI 2025 (Bologna). Ran 21 May – 12 Oct 2025; **now closed** | [web_cache: overview page](web_cache/platform_ai4eo_eu_hyperview2.txt#L15) |
| Hosting | EOTDL, dataset name `HYPERVIEW2`, catalog version 2 | [catalog.v2.parquet](../data/HYPERVIEW2/catalog.v2.parquet) |
| Licence | "Non-commercial use" | [README.md:3](../data/HYPERVIEW2/README.md#L3); [data page:31](web_cache/platform_challenges_philab_esa_int_hyperview2_data.txt#L31) |
| Required citation | J. Nalepa et al., "Estimating Soil Parameters From Hyperspectral Images: A benchmark dataset and the outcome of the HYPERVIEW challenge," *IEEE GRSM*, 2024, doi:10.1109/MGRS.2024.3394040 | [data page:33-47](web_cache/platform_challenges_philab_esa_int_hyperview2_data.txt#L33-L47) |
| Challenge rule | "No other datasets might be used … However, pre-trained models are allowed." | [rules page:57](web_cache/platform_challenges_philab_esa_int_hyperview2_rules.txt#L57) |

Location: there are no coordinates. Every catalog entry has an all-zero bounding box (verified in the catalog). The organisers' first HYPERVIEW dataset was Polish farmland *(from docs, HYPERVIEW1; unverified for HYPERVIEW2)*.

---

## 2. Folder layout

```
data/HYPERVIEW2/                       327 MB total, 9,409 files
├── README.md                          dataset card (contains a train/test count error, see §3)
├── README.md-71197                    older copy of the README (only a typo differs)
├── catalog.v2.parquet                 STAC catalog: every file's path, size, SHA-1, download URL
├── wavelengths.json                   band centre wavelengths for the 3 sensors
├── train_gt.csv                       labels: 1,876 rows × (sample_index, B, Cu, Zn, Fe, S, Mn)
├── submission.csv                     example submission (constant mean prediction), 1,888 rows
├── starter_pack.py                    organisers' loading/baseline/scoring script
├── train/
│   ├── hsi_airborne/   0000–1875.npz  1,876 files, 305.1 MB   HySpex, 430 bands, int16
│   ├── hsi_satellite/  0000–1875.npz  1,876 files,   6.8 MB   PRISMA, 230 bands, float32
│   └── msi_satellite/  0000–1875.npz  1,876 files,   4.1 MB   Sentinel-2, 12 bands, float32
└── test/
    ├── hsi_satellite/  0000–1887.npz  1,888 files,   6.9 MB   PRISMA
    └── msi_satellite/  0000–1887.npz  1,888 files,   4.1 MB   Sentinel-2
```
Sizes and counts: [audit/summary.json:3-287](audit/summary.json#L3-L287).

- **Indices:** within a split, all modalities share the same 4-digit `sample_index`, and every index is present (contiguous; [summary.json:294-299](audit/summary.json#L294-L299)).
- **Indices restart at 0 in each split.** `test/…/0005.npz` is **not** the same plot as `train/…/0005.npz`. Comparing spectra, only one test plot matches a training plot exactly (§8).
- The **root [starter_pack.py](../starter_pack.py) is byte-identical** to [data/HYPERVIEW2/starter_pack.py](../data/HYPERVIEW2/starter_pack.py).

---

## 3. Splits

| Split | Plots | Labels | Image types | Notes |
|---|---|---|---|---|
| **Train (T)** | **1,876** | ✅ [train_gt.csv](../data/HYPERVIEW2/train_gt.csv) | airborne + PRISMA + Sentinel-2 | |
| **Test (Ψ)** | **1,888** | ❌ hidden | PRISMA + Sentinel-2 | airborne is **not** released for test ([README.md:14](../data/HYPERVIEW2/README.md#L14)) |
| "Validation" (V) | 944 | ❌ | — | **not a separate folder.** It is a random 50% of the test set, used for the public leaderboard ([data page:149-151](web_cache/platform_challenges_philab_esa_int_hyperview2_data.txt#L149-L151)) |

⚠️ **The README has the train and test counts swapped.** It says 1,888 train / 1,876 test ([README.md:20-22](../data/HYPERVIEW2/README.md#L20-L22)). The files and the official data page ([data page:70-72](web_cache/platform_challenges_philab_esa_int_hyperview2_data.txt#L70-L72)) both say **1,876 train / 1,888 test**, and 1,876 + 1,888 = 3,764, the stated total.

**Consequence:** you cannot compute test scores yourself. Research results must come from **cross-validation on the 1,876 training plots** unless the organisers re-open scoring (§12).

---

## 4. File format

Every image is a NumPy `.npz` with two arrays:

| Key | Shape | Meaning |
|---|---|---|
| `data` | `(bands, H, W)` | image cube, channels first |
| `mask` | `(bands, H, W)` bool | **`True` = NOT soil (excluded), `False` = soil pixel of the plot** (NumPy masked-array convention) |

The organisers load it as a masked array ([starter_pack.py:49-50](../data/HYPERVIEW2/starter_pack.py#L49-L50)):

```python
import numpy as np
with np.load("data/HYPERVIEW2/train/hsi_satellite/0377.npz") as npz:
    arr = np.ma.MaskedArray(**npz)              # masked where mask == True
field_spectrum = arr.mean(axis=(1, 2))          # mean over soil pixels -> (bands,)
```

- The mask is the same in every band, except for 2 airborne files (1071, 1648) where a few saturated pixels are masked only in the affected bands ([extra_checks.json:2-11](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L2-L11)).
- Pixels outside the mask hold **real neighbouring data** (not zeros or NaN). Use the mask; don't rely on fill values.
- No NaN or inf anywhere ([summary.json:41](audit/summary.json#L41) and equivalents).
- ⚠️ **PRISMA plots with 0 soil pixels:** `arr.mean()` returns a masked/empty result. The audit falls back to averaging all pixels in the patch for these plots ([audit_hyperview2.py:75](../scripts/audit_hyperview2.py#L75)). You need a deliberate policy for them (§6.2).

---

## 5. Labels: [train_gt.csv](../data/HYPERVIEW2/train_gt.csv)

Columns: `sample_index, B, Cu, Zn, Fe, S, Mn`. 1,876 rows, no missing values. The order in [submission.csv](../data/HYPERVIEW2/submission.csv) is different (`Fe, Zn, B, Cu, S, Mn`), so always match columns by name.

| Element | Mean | SD | Min | Median | Max | CV | Skew | Skew of log | Distinct values |
|---|---|---|---|---|---|---|---|---|---|
| **B** | 0.85 | 0.23 | 0.3 | 0.8 | 1.9 | 0.27 | 0.27 | −0.47 | **16** |
| **Cu** | 2.59 | 0.45 | 1.6 | 2.5 | 4.3 | 0.18 | 0.81 | 0.25 | **28** |
| **Zn** | 4.85 | 2.03 | 1.5 | 4.5 | 14.4 | 0.42 | 1.17 | −0.04 | 111 |
| **Fe** | 216.3 | 59.3 | 97.3 | 204.1 | 481.7 | 0.27 | **1.57** | 0.58 | 1,152 |
| **S** | 26.5 | 12.9 | 6.7 | 24.9 | 96.8 | 0.49 | 1.34 | −0.10 | 1,867 |
| **Mn** | 89.4 | 21.7 | 21.3 | 87.4 | 167.6 | 0.24 | 0.45 | −0.42 | 746 |

Units are mg/kg *(from docs)*. Source: [summary.json:310-383](audit/summary.json#L310-L383); histograms below.

![Target histograms](audit/targets_hist.png)

**What this means:**
- **B and Cu are coarse.** They are reported in 0.1 mg/kg steps, so there are only 16 and 28 distinct values. The resulting error floor is small: for B, rounding noise adds (0.1²/12) / 0.055 ≈ **1.5% of the baseline MSE**.
- **S is the only element stored with many decimal places**, which suggests it was calculated or converted rather than read directly *(interpretation)*. Its distribution is two-peaked (around 12 and 25 mg/kg).
- **Zn, Fe and S are right-skewed.** A log transform makes Zn and S almost symmetric (skew → −0.04 and −0.10). Fe stays slightly skewed (0.58).
- **The elements are only weakly correlated** (Spearman |ρ| ≤ 0.38; strongest Zn–B 0.38, Cu–Zn 0.35, Fe–B −0.30; [summary.json:384-433](audit/summary.json#L384-L433)). Multi-task learning has less shared signal to exploit than with strongly coupled targets.
- **Plot numbering is random.** The correlation between neighbouring indices is ≈ 0 for every element ([summary.json:321](audit/summary.json#L321) etc.), so the index order carries no spatial information.
- **9 pairs of plots have identical label vectors** (all 6 values, including S with 10+ decimals), so they most likely share one lab sample. Their airborne spectra are also closer than random pairs (7 of 9 in the closest 25%; [extra_checks.json:174-247](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L174-L247)). **Keep each pair in the same CV fold.**

![Correlation between elements](audit/target_correlation.png)

---

## 6. The three image types

| | Airborne HSI | PRISMA HSI | Sentinel-2 MSI |
|---|---|---|---|
| Folder | `train/hsi_airborne` | `{train,test}/hsi_satellite` | `{train,test}/msi_satellite` |
| Available for | **train only** | train + test | train + test |
| Sensor *(from docs)* | HySpex VS-725, plane at 2,760 m ([README.md:14](../data/HYPERVIEW2/README.md#L14)) | PRISMA (Italian Space Agency) ([README.md:16](../data/HYPERVIEW2/README.md#L16)) | Sentinel-2, all bands resampled to 10 m ([README.md:15](../data/HYPERVIEW2/README.md#L15)) |
| Bands | **430** | **230** | **12** (README says 13; see §6.3) |
| Range | 414–2,357 nm | 402–2,490 nm | 443–2,190 nm |
| Band spacing | 3.2 nm up to 970 nm, 5.44 nm above | 3.1–11.9 nm | — |
| Data type | **int16** | float32 | float32 |
| Value range in soil pixels | −249 … 15,000 (**reflectance × 10,000**) | 0 … 0.60 (reflectance) | 0.013 … 0.48 (reflectance) |
| Pixel size | ≈ 3.1 m *(estimate, §7)* | 30 m *(from docs)* | 10 m *(from docs)* |
| Patch size (H×W) | 14–19 px | mostly 2×2 (1×1 to 3×3) | mostly 5×5 to 7×7, or 2×2 |
| Soil pixels per plot | 145–160 (median 156) | **0: 31%, 1: 68%, 2: 1%** | ~15 (11–18) **or exactly 1 (20%)** |

Sources: [summary.json:3-293](audit/summary.json#L3-L293), [extra_checks.json:13-173](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L13-L173), [wavelengths.json](../data/HYPERVIEW2/wavelengths.json).

The scale claim (airborne = reflectance × 10,000) is inferred from the data: the median airborne spectrum (~2,500) matches PRISMA's (~0.25–0.3) divided by 10,000. See the figure below.

![Median field spectra per sensor, train vs test](audit/mean_spectra.png)

![One plot in all three sensors](audit/example_field.png)

![Soil pixels per plot](audit/soil_pixels_per_field.png)

### 6.1 Airborne (HySpex), training only
- Clean, high-resolution cubes of about 156 soil pixels per plot. The mask is a fixed-size polygon, often a 45°-rotated square (diamond) on the image grid.
- **Two detectors:** band spacing switches from 3.2 nm to 5.44 nm after band 174 (970 nm) ([extra_checks.json:168-173](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L168-L173)). Expect a small step in the spectrum there.
- The water-absorption regions (~1,400 and ~1,900 nm) **do not drop to zero** as they do in PRISMA. There is a sharp artefact near 2,000 nm. This suggests the airborne data was smoothed or interpolated over those regions *(interpretation; unverified)*.
- **Saturation:** plots 1071 and 1648 contain values of exactly 15,000 (26 and 13 pixel-bands), which are masked only in those bands. 47 plots contain small negative values (sensor noise in dark bands).

### 6.2 PRISMA (satellite hyperspectral)
- **This is the main problem for modelling.** A ~1,500 m² plot is smaller than two 30 m pixels (900 m² each). After masking:
  - **578 training (31%) and 598 test (32%) plots have no soil pixel**;
  - most others have exactly one.

  ([extra_checks.json:26-30, 43-47](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L26-L47))

  So the PRISMA spectrum of a plot is usually **one mixed 30 m pixel, or only neighbouring pixels**. Spatial models (patches, superpixels, transformers over pixels) have almost nothing to work with. Treat PRISMA as a **1-D spectrum per plot**.
- **Bands to drop or down-weight** (median reflectance < 0.05; [extra_checks.json:114-159](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L114-L159)):

  | Bands | Wavelength | Reason |
  |---|---|---|
  | 99–107 | 1,350–1,438 nm | water-vapour absorption; often exactly 0 (bands 100–102 are zero in 565–744 plots; [summary.json:95-120](audit/summary.json#L95-L120)) |
  | 142–158 | 1,794–1,941 nm | water-vapour absorption |
  | 226–229 | 2,469–2,490 nm | noisy end of the sensor range; often exactly 0 |
  | (1) | 411 nm | just dark blue reflectance, **not** a defect; keep |

  The winning team excluded the "PRISMA bands affected by atmospheric water absorption" ([Hype-Spectral blog:62](web_cache/connect_helmholtz_imaging_de_blog_gallery_blogpost_13.txt#L62)). The base paper in this project removed water-absorption bands too ([context doc §1.1](../TEEP_Research_Context%20(1).md#L31)).
- **Detector seam:** bands 59 (939.9 nm) and 60 (943.0 nm) are only 3.1 nm apart. This is where PRISMA's two detectors meet ([extra_checks.json:160-167](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L160-L167)), so expect a small jump there.

### 6.3 Sentinel-2 (satellite multispectral)
- **12 bands, not 13:** B01, B02, B03, B04, B05, B06, B07, B08, B8A, B09, B11, B12 ([wavelengths.json](../data/HYPERVIEW2/wavelengths.json)). **B10 (1,375 nm cirrus band) is missing.** That band "does not see the ground (Water Vapour band)" ([sentiwiki:471](web_cache/sentiwiki_copernicus_eu_web_s2_mission.txt#L471)), so dropping it is sensible. The README's "13 bands" ([README.md:15](../data/HYPERVIEW2/README.md#L15)) refers to the sensor, not the files.
- **Plot sizes fall into two groups:** most plots have 12–18 soil pixels (≈ 1,200–1,800 m²). **374 training / 381 test plots (20%) have exactly 1–2 soil pixels in a 2×2 or 3×2 patch.** For those same plots the airborne mask is still full size (median 157 px), and PRISMA masking is no different ([extra_checks.json:107-113](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L107-L113)). The 1-pixel Sentinel-2 masks therefore look like a **processing artefact, not small plots** *(interpretation)*. Their Sentinel-2 spectrum is a single pixel and is noisier.
- B01, B09 (60 m) and B05–B07, B8A, B11, B12 (20 m) were resampled to 10 m *(from docs, [README.md:15](../data/HYPERVIEW2/README.md#L15))*. So neighbouring 10 m pixels in those bands are not independent.

---

## 7. What a "plot" is

The README calls each sample a "field" ([README.md:9](../data/HYPERVIEW2/README.md#L9)), but the masks show **a fixed-size plot around a soil sample**, not a whole field:
- Airborne soil-pixel counts are almost constant (145–160) for all 1,876 plots ([extra_checks.json:14-25](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L14-L25)). Real fields would vary far more.
- Sentinel-2 median of 15 soil pixels × 100 m² ⇒ **~1,500 m²**, about 40 × 40 m ([summary.json:300-308](audit/summary.json#L300-L308)).
- Dividing that area by ~156 airborne pixels gives an **implied airborne pixel size of ~3.1 m** *(estimate)*.

**Unverified:** how the plot polygon was drawn (e.g. a buffer around a sampling point, or the sampling grid cell) and how a soil sample relates to the plot (single core vs composite). Search "HYPERVIEW2 dataset paper" or the EASi 2025 proceedings (Springer CCIS, 2026), or ask the organisers (§12).

---

## 8. Leakage and train/test shift checks

| Check | Result | Meaning |
|---|---|---|
| Identical PRISMA spectra within train | 0 | no duplicated training plots ([summary.json:435-448](audit/summary.json#L435-L448)) |
| Identical Sentinel-2 spectra within train | 0 | ″ |
| Test plots with a PRISMA spectrum identical to a training plot | **1** (test 1575 = train 1517) | two neighbouring plots share one 30 m pixel; their Sentinel-2 spectra differ ([extra_checks.json:248-253](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L248-L253)) |
| Identical label vectors in train | 9 pairs (18 plots) | probably the same lab sample → **group them in CV** (§5) |
| Can a classifier tell train from test? (random forest on PRISMA + Sentinel-2 means; ROC-AUC, 0.5 = indistinguishable) | **0.42** | train and test look the same; consistent with a random split ([summary.json:449](audit/summary.json#L449)). The median spectra overlap (figure in §6). |
| Random vs contiguous-index 5-fold CV | same scores (±0.004) | index order is random; contiguous blocks are **not** a spatial split ([summary.json:450-675](audit/summary.json#L450-L675)) |

**Spatial leakage can't be tested.** There are no coordinates (§1), and neighbouring plots (like test 1575 / train 1517) clearly exist. Random-split CV may therefore be slightly optimistic. State this limitation in any paper.

---

## 9. Data-quality issues (quick reference)

| # | Issue | Affected | Severity | What to do |
|---|---|---|---|---|
| 1 | README swaps the train/test counts | docs | low | trust the files: 1,876 / 1,888 |
| 2 | PRISMA plots with 0 soil pixels | 31% train, 32% test | **high** | choose a policy: use the unmasked patch mean (current), a distance-weighted mix, or rely on Sentinel-2 for these plots; report it |
| 3 | PRISMA water-vapour and end bands (≈30 bands) near zero | all PRISMA | medium | drop bands 99–107, 142–158, 226–229 |
| 4 | Sentinel-2 plots with a 1-pixel mask | 20% train, 20% test | medium | add "number of soil pixels" as a feature or weight; or use the whole patch |
| 5 | Sentinel-2 has 12 bands, README says 13 | docs | low | B10 is absent on purpose (cirrus band) |
| 6 | Airborne saturation (value 15,000) | plots 1071, 1648 | low | already masked per band; fine with masked means |
| 7 | 9 duplicate label pairs | 18 training plots | low–medium | grouped CV |
| 8 | Airborne at train only | test | design | use only as extra training-time information (teacher, auxiliary task), never as a test input |
| 9 | Catalog SHA-1 wrong for 3 files | `train/hsi_airborne/0885, 1235, 1746.npz` | none | the server sends byte-identical files; the size matches and the files load correctly. Only the catalog checksum is stale ([download run](../runs/20261021_172000_download_hyperview2/)). |
| 10 | No coordinates or dates | all | medium | spatial CV impossible; state the limitation |

---

## 10. Evaluation metric

From the official data page ([data page:95-103](web_cache/platform_challenges_philab_esa_int_hyperview2_data.txt#L95-L103)) and implemented in [starter_pack.py:170-189](../data/HYPERVIEW2/starter_pack.py#L170-L189):

$$\text{Score} = \frac{1}{6}\sum_{e \in \{B,Cu,Zn,Fe,S,Mn\}} \frac{\text{MSE}_e(\text{model})}{\text{MSE}_e(\text{training mean})}$$

- Lower is better. **1.0** = no better than always predicting the training mean; **0** = perfect.
- Each element is normalised by its own baseline MSE, so **all six count equally**, whatever their units.
- The public leaderboard used a random 50% of the test set (V); the final ranking used the full test set ([data page:149-151](web_cache/platform_challenges_philab_esa_int_hyperview2_data.txt#L149-L151)).
- The overall challenge ranking also included an **XAI (explainability) assessment**: the final rank was the average of the score rank and the XAI rank ([data page:140-144](web_cache/platform_challenges_philab_esa_int_hyperview2_data.txt#L140-L144)).
- Submission format: CSV with `sample_index` + the 6 element columns, 1,888 rows ([starter_pack.py:201-203](../data/HYPERVIEW2/starter_pack.py#L201-L203)); example: [submission.csv](../data/HYPERVIEW2/submission.csv).

Our CV implementation of the same score: [audit_hyperview2.py:139](../scripts/audit_hyperview2.py#L139).

---

## 11. Reference results

### 11.1 Official leaderboard (top 5 of 20)
Saved from the challenge site: [hyperview2_leaderboard.csv](hyperview2_leaderboard.csv). It is not stated whether these are the public 50% or the final full-test scores *(unverified)*.

| Rank | Team | Score | B | Cu | Zn | Fe | S | Mn |
|---|---|---|---|---|---|---|---|---|
| 1 | Yo | **0.364** | 0.273 | 0.462 | 0.318 | 0.305 | 0.488 | 0.339 |
| 2 | Hype-Spectral | 0.377 | 0.287 | 0.489 | 0.340 | 0.306 | 0.492 | 0.347 |
| 3 | TelePIX | 0.379 | 0.279 | 0.481 | 0.337 | 0.309 | 0.511 | 0.358 |
| 4 | X-Plain | 0.389 | 0.284 | 0.521 | 0.336 | 0.319 | 0.525 | 0.350 |
| 5 | PUTential | 0.390 | 0.293 | 0.513 | 0.346 | 0.321 | 0.509 | 0.358 |

- **Hype-Spectral won overall** (prediction + XAI). Their method was **Extremely Randomized Trees on per-plot mean spectra**, PCA on both satellite sources, per-element recursive feature elimination, and PRISMA water bands removed. PRISMA contributed more than Sentinel-2 ([blog:62, 79](web_cache/connect_helmholtz_imaging_de_blog_gallery_blogpost_13.txt#L62-L79)).
- **Cu and S are the hardest elements** for every team (≈ 0.46–0.53). **B and Fe are the easiest** (≈ 0.27–0.32).

### 11.2 Our quick baselines (5-fold CV on the 1,876 training plots, seed 0, per-plot mean spectra, no tuning)
Source: [summary.json:450-675](audit/summary.json#L450-L675), [quick_baselines.csv](audit/quick_baselines.csv).

| Features | Model | Score | B | Cu | Zn | Fe | S | Mn |
|---|---|---|---|---|---|---|---|---|
| Sentinel-2 | Ridge | 0.690 | 0.619 | 0.794 | 0.728 | 0.706 | 0.627 | 0.667 |
| Sentinel-2 | Random forest | 0.544 | **0.426** | **0.669** | **0.549** | 0.509 | **0.586** | 0.525 |
| PRISMA | Ridge | 0.585 | 0.478 | 0.708 | 0.626 | 0.525 | 0.632 | 0.540 |
| PRISMA | Random forest | 0.570 | 0.487 | 0.722 | 0.609 | 0.477 | 0.614 | 0.511 |
| PRISMA + Sentinel-2 | Random forest | **0.549** | 0.463 | 0.699 | 0.594 | **0.453** | 0.597 | **0.491** |
| Airborne *(train-only)* | Ridge | 0.525 | 0.441 | 0.665 | 0.551 | 0.424 | 0.573 | 0.494 |
| Airborne *(train-only)* | Random forest | 0.542 | 0.426 | 0.682 | 0.548 | 0.485 | 0.575 | 0.533 |

What the baselines show:
- Simple models already reach ~0.55, and the leaders are at ~0.36. Most of the gap is likely **feature engineering and tuning** (the winners used trees too), not model architecture. These are CV scores on training data, while the leaderboard is on the test set, so the two are **not directly comparable**.
- **Airborne data helps only slightly** (0.525 vs 0.545 for satellite), even though it has far better spatial and spectral resolution. Using it as a training-time "teacher" therefore has **limited upside**, so test that early before committing to it.
- Sentinel-2 + random forest beats PRISMA for B, Cu, Zn and S. PRISMA wins for Fe and Mn. **Combining them is worth it.**

---

## 12. Open questions (please verify)

| Question | Why it matters | Where to look |
|---|---|---|
| Does the platform still score submissions now the challenge is closed? | decides whether you can claim SOTA on the official test set | HYPERVIEW2 forum (platform-challenges.philab.esa.int/hyperview2/forum) or ai4eo.eu/contact. HYPERVIEW1 kept a permanent leaderboard; HYPERVIEW2's page says "Challenge closed". |
| Is the leaderboard the public 50% (V) or the final full-test result? | which number to compare against | same forum; EASi 2025 proceedings (Springer CCIS); search "HYPERVIEW2 final ranking" |
| How were plots and masks defined, and why do 20% of Sentinel-2 masks have 1 pixel? | data cleaning, interpretation | a HYPERVIEW2 dataset paper (search "HYPERVIEW2 Nalepa 2025/2026"); ask the organisers |
| Sampling depth, lab method, acquisition dates for each sensor | physical interpretation, the XAI part | as above; Nalepa et al. GRSM 2024 for HYPERVIEW1 conventions |
| Region of the plots | related work, domain knowledge | as above |

---

## 13. How to reproduce

```powershell
# environment (Python 3.12, uv) – see CLAUDE.md rule 10 and requirements.txt
.venv\Scripts\python.exe scripts\download_hyperview2.py          # verifies SHA-1 + size, fetches only missing files
.venv\Scripts\python.exe scripts\audit_hyperview2.py             # scans all files, checks, baselines, figures
.venv\Scripts\python.exe scripts\audit_extra_checks.py           # follow-up quality checks
```
All three resume from their caches and log a run folder under [runs/](../runs/) ([RUNS.md](../runs/RUNS.md)). Cached per-plot mean/std spectra for modelling are in `data/features/<split>_<sensor>.npz`.
