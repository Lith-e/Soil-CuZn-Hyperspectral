# TEEP Internship Research Planning: Consolidated Context

> **Purpose:** One reference document with everything discussed so far: the original base paper, the first research plan and its critique, the five papers from the professor, the switch to the HYPERVIEW2 dataset, the candidate research directions, and the open questions.
> **Status:** Plan **not yet finalised**. It is waiting on confirmation of the HYPERVIEW2 data structure (§7.4) and the target venue (§10).
> **Last updated:** 2026-10-21

---

## 0. Quick summary (TL;DR)

| Item | Current state |
|---|---|
| Programme | TEEP (Taiwan Experience Education Program) internship, **80 days** |
| Host | Probably National Yunlin University of Science and Technology (YunTech). This is inferred from the IEEE Xplore download stamps on the PDFs; please confirm. |
| Goal | IEEE-level paper; the professor expects **SOTA** results |
| Original direction | Concentration-aware ordinal multi-task learning for soil Cu/Zn mapping, using the Wang et al. (2025) Baoding dataset |
| Why it changed | The base-paper data is **not shareable**, and its interpolated labels **leak** between training and test |
| New dataset | **HYPERVIEW2** (ESA Φ-lab / KP Labs): estimate 6 soil trace elements (B, Cu, Zn, Fe, S, Mn) from airborne hyperspectral, PRISMA and Sentinel-2 images |
| Dataset access | Hosted on **EOTDL** as `HYPERVIEW2` (confirmed). Not downloaded yet: the cloud sandbox blocks eotdl.com. |
| Recommended direction | **Uncertainty-aware multi-task regression of the 6 trace elements**: strong spectral backbone, a branch per element, evidential (uncertainty) heads, and adaptive loss balancing. Airborne→PRISMA transfer is an optional extension. |
| Biggest open risk | Whether the **test labels or a leaderboard** exist. This decides how SOTA can be claimed. |

---

## 1. Original base paper

**Wang, H., Xiao, S., Shen, R., Cheng, Q., Zhang, S. (2025).** "Rapid detection of soil heavy metal pollution using hyperspectral data and multiscale spatial network." *Environmental Technology & Innovation*, 37, 104031. https://doi.org/10.1016/j.eti.2025.104031

### 1.1 Data
- **Study area:** Baoding City, Hebei Province, China. A mixed farming and industrial zone.
- **Imagery:** one ZY-1(02D) scene acquired 7 Oct 2020. L1A product, 166 bands (400–2500 nm), **152 usable bands** after removing water-absorption bands. 30 m pixels; spectral resolution 10 nm (VNIR) and 20 nm (SWIR). Processed in ENVI 5.6 with radiometric calibration, FLAIR atmospheric correction and RPC orthorectification.
- **Ground truth:** **116 soil samples** taken in October 2020 at 5–10 cm depth. Each was analysed for Cu, Zn and As.

| Element | n | Min (mg/kg) | Max | Mean | SD | CV |
|---|---|---|---|---|---|---|
| Zn | 116 | 78 | 639 | 225.73 | 115.13 | 0.51 |
| Cu | 116 | 13 | 261 | 83.80 | 58.51 | 0.70 |
| As | 116 | 8.40 | 11.90 | 9.80 | 0.70 | 0.07 (excluded: low variability, below limits) |

- **Labels:** the 116 point values were **interpolated with IDW** (inverse-distance weighting) onto a 30 m grid of **300 × 200 = 60,000 pixels**. Every class label comes from this interpolated surface.
- **Data availability:** "The authors do not have permission to share data."

### 1.2 Model
- Pipeline: PCA, then patches, then **3 conv layers**, max-pooling, **7 cascade blocks**, GAP and softmax.
- **Each cascade block** contains:
  - a residual connection;
  - a multiscale spatial module with 4 branches: 1×1 conv; 1×1→3×3 conv; avg-pool→1×1; and 1×1→3×3→3×3 dilated (d = 2). Each branch has 32 kernels and BN; outputs are concatenated to 128 channels.
  - channel attention: GAP and GMP, each through an FC layer (128→32), fused by multiplication, then FC (32→128) with a hard sigmoid, then reweighting.
- Patch size appears to be **5×5** (from Table 1). The number of PCA components is **not reported**.
- **Training:** categorical cross-entropy; SGD (lr 0.01, momentum 0.9, decay 1e-4); batch 32; about 20 epochs; Keras/TensorFlow; run on a laptop CPU (i5-5200U, 8 GB).
- **Split:** stratified random sampling. **10% of pixels for training, 90% for testing.**

### 1.3 Results
**Binary pollution map** (Cu ≥ 100 mg/kg; Zn ≥ 250 mg/kg):

| | OA | AA | Kappa×100 | Recall | F1 |
|---|---|---|---|---|---|
| Cu | 97.24 | 97.23 | 94.41 | 96.54 | 96.88 |
| Zn | 97.68 | 97.38 | 94.48 | 95.63 | 96.13 |

**Six-level classification** (natural breaks; Cu ≤50/50–100/100–150/150–200/200–250/≥250 mg/kg; Zn ≤150/150–300/300–400/400–600/600–750/≥750 mg/kg):

| | OA | AA | Kappa×100 | F1 |
|---|---|---|---|---|
| Cu | **92.37** | 88.13 | 89.04 | 88.55 |
| Zn | **94.81** | 88.68 | 91.02 | 88.81 |

- **Six-class gains in OA:**
  - Cu: +4.84 vs 2DCNN, +2.56 vs 3DCNN, +4.59 vs DCCNN, +7.29 vs HybridSN, +9.08 vs RSSAN.
  - Zn: +3.63 vs 2DCNN, +2.15 vs 3DCNN, +3.87 vs DCCNN, +6.13 vs HybridSN, +12.03 vs RSSAN.
- **Class imbalance:** Zn class 5 has only 503 pixels (50 used for training).
- **Ablation (binary Cu OA):** without the multiscale module 72.54; without attention 96.98; without residual 95.15; without cascade 94.81; full model 97.24.

### 1.4 Weaknesses identified
1. **Effective n = 116.** The ~60k pixel labels are an IDW surface, not independent measurements.
2. **Spatial leakage.** Random pixel splits with overlapping 5×5 patches on a smooth interpolated surface inflate accuracy. The authors admit this in §4.1, citing Hänsch et al. 2017 and Lange et al. 2018.
3. **Discretisation.** Continuous concentrations are binned into classes, losing information, and the natural-breaks thresholds have no regulatory meaning.
4. **Reproducibility gaps.** The PCA dimension is missing, there are minor table typos ("N1 AM"), and there is no public code or data.
5. **Physical basis.** Cu and Zn are detected indirectly, through Fe-oxides, organic matter and clay, and the paper doesn't model this. The authors list soil properties and interpretability as future work.

---

## 2. First research plan (student's draft)

- **Title:** *A Concentration-Aware Spectral-Spatial Multi-Task Deep Learning Framework for Multi-Level Soil Heavy Metal Pollution Mapping Using Hyperspectral Imagery*
- **Problem:** the base paper turns continuous Cu/Zn values into 6 classes. This loses within-class information and ignores the order of the classes.
- **Gap claimed (stated modestly and correctly):** the novelty is the **combination** of three things for heavy-metal mapping, not multi-task learning or ordinal learning alone:
  - continuous concentration regression;
  - ordinal 6-level classification;
  - consistency between the two outputs.
- **Method:** ZY-1(02D) (152 bands), a shared spectral-spatial backbone (initially the base paper's network), a regression head plus an ordinal head, and a joint loss of regression + ordinal + consistency terms. Outputs a Cu/Zn concentration map and a level map.
- **Evaluation:** reproduce the baseline first. Report OA, AA, Recall, F1, Kappa and confusion matrices, plus RMSE, MAE and R². Ablate each loss term.
- **Expected outcomes:** classification better than or equal to the base paper, continuous maps, better ordering between neighbouring levels. The 92.37% / 94.81% figures were treated as references, not targets.

### 2.1 Strengths
- Positions the contribution as a learning formulation, not "another CNN block".
- States its novelty modestly, as a combination.
- Well-motivated problem (information loss, ordered classes).
- Sound structure: reproduce, then controlled experiments, then ablations.

### 2.2 Critique (most serious first)
| # | Issue | Why it matters | Fix proposed |
|---|---|---|---|
| A | **Data access** | The base paper's data can't be shared, so the plan can't run without the host lab's data | Confirm access or switch dataset. **Resolved by switching to HYPERVIEW2.** |
| B | **Interpolated labels and leakage** | RMSE/R² against the IDW grid measures how well the model reproduces IDW, not real soil | Spatial block CV or leave-one-sample-out at the 116 real points. **Avoided with HYPERVIEW2's lab-measured labels.** |
| C | **Fragile novelty** | A reviewer will ask: "Why not regress and then threshold?" | Must beat regression→threshold and ordinal-only baselines. Define the consistency loss exactly, e.g. soft cumulative probabilities σ((ŷ − t_k)/τ) aligned with a CORAL/CORN ordinal head using BCE or KL. |
| D | **Metrics can't show an ordinal benefit** | OA and Kappa treat all errors as equal | Add MAE on class index, quadratic-weighted Kappa, off-by-one accuracy, severe-error rate (\|error\| ≥ 2), ≥5 seeds, McNemar/Wilcoxon tests |
| E | **Arbitrary class boundaries** | Natural breaks are specific to this dataset | Use levels with regulatory or agronomic meaning, e.g. GB 15618-2018 risk-screening values |
| F | **Smaller gaps** | — | Imbalance handling; task-loss balancing (fixed λ, uncertainty weighting, GradNorm); unreported base-paper settings; joint Cu+Zn learning not used; no timeline |

**Verdict on the first plan:** publishable direction (fits IEEE JSTARS / GRSL / IGARSS), but it inherited the base paper's evaluation flaw and didn't yet show the ordinal + consistency idea is needed.

---

## 3. Five papers supplied by the professor

All were downloaded via YunTech's IEEE Xplore access. Four of the five are **land-cover classification on standard benchmarks**; only paper 3 is **soil property regression**.

### 3.1 Summary table
| # | Paper | Venue | Core idea | Data / protocol | Relevance to HYPERVIEW2 |
|---|---|---|---|---|---|
| 1 | **MSGTN**: Multiscale Graph Transformer Network with Dynamic Superpixel Pyramid (Wang T., Sun Y., Hu Y.) | IEEE JSTARS 18 (2025) 13438 | Trainable SSN superpixels in feature space at several scales, multiscale GCN, transformer over superpixels | UP, IP, SA, WHU-HongHu; 1/5/1/1% training; 5 runs | **Medium.** Superpixel or graph pooling to summarise a field. Heavy compute. |
| 2 | **Effective Spatial–Spectral Feature Representation (enhanced MambaHSI)** (Tao Y., Yu D., et al.) | IEEE TGRS 63 (2025) 4421815 | DualGroupMamba (within- and between-group spectral modelling), HCA channel attention, HFE multiscale spatial block | PaviaU, Houston, HanChuan, HongHu; 30 training + 10 validation per class; 10 seeds | **High as a spectral backbone.** Linear cost suits 230–430 bands. |
| 3 | **Mul-ECAN-IALW**: multi-task soil property estimation with attention and loss-weight balancing (Zhao W., Wu Z., Li D., Yin Z.) | IEEE GRSL 20 (2023) 3002705 | Shared 1-D CNN, a separate ECA attention branch + CNN per property, improved adaptive loss weighting | LUCAS 2009, AfSIS; 50/25/25 random split; 10 runs | **Very high. Methodological template** for 6-element multi-task regression. |
| 4 | **HyperEDL**: spectral–spatial evidential deep learning for cross-scene HSI classification (Feng Y., et al.) | IEEE TGRS 63 (2025) 5508316 | Evidential (Dirichlet) uncertainty, multi-order spectral-spatial interaction (SS-Moga), domain-enhance layer | Houston 2013→2018, PaviaU→PaviaC, HyRANK Dioni→Loukia | **High.** Uncertainty and generalisation to new sensors or scenes. Needs adapting to regression. |
| 5 | **TMCANet**: spectral–spatial transformer with multiscale convolutional attention (Chen J., Li W., El-Askary H.) | IEEE JSTARS 18 (2025) 24223 | Four-layer conv feature module (CFEM), cross spatial–spectral attention (HSSC = LSA + STA), tokenisation transformer with cross-layer fusion, enhanced focal loss | IP, PaviaU, Houston; official splits; **single run, seed 42** | **Medium.** Baseline or backbone, and its imbalance-handling idea. |

### 3.2 Paper details

**Paper 1: MSGTN (JSTARS 2025)**
- A 3-layer conv stem (64→128→64 channels, GroupNorm, ReLU), then differentiable SSN superpixels computed in feature space.
- Pixel–superpixel association Q = exp(−‖F_p − S_q‖²) with iterative centre updates. Only the 9 nearest superpixels are considered per pixel.
- A superpixel pyramid feeds a multiscale GCN; a transformer then models the superpixel tokens globally.
- Results: UP 99.01% (abstract) vs **99.10% (conclusion), inconsistent**; IP 96.94; SA 99.43; WHHH 97.95 / 97.96.
- Settings: lr 1e-3, cosine schedule with warm-up, 200 epochs, FusedAdam with mixed precision, 2× RTX 4090, 5-fold averaging, PyTorch 2.1. Code: github.com/w-tingting/MSGTN.
- Authors' stated limitations: compute overhead, sensitivity to superpixel initialisation, static scenes only.

**Paper 2: Enhanced MambaHSI (TGRS 2025)**
- Pipeline: embedding, spatial–spectral representation module ×2 (spatial and spectral branches with learnable weights w_spa, w_spe), DualGroupMamba, HCA, HFE, classifier.
- Takes the **whole image** as input (batch size 1); cross-entropy on labelled pixels.
- Settings: Adam lr 3e-4, D = 128, G = 4 spectral groups, A100 GPU.
- Average OA 95.64%, +1.89 over MambaHSI. Logs: github.com/Tomyaya/EFR.
- Why it matters here: band-group modelling fits long, highly correlated spectra (airborne 430 / PRISMA ~230 bands).

**Paper 3: Mul-ECAN-IALW (GRSL 2023)** ← closest to the task
- **Shared module:** 3 conv layers (128, 64, 32 kernels, size 5), each followed by max-pool 5.
- **Each property branch:** ECA (efficient channel attention) on the raw spectrum, ω_m = σ(Conv_γ(W_m x)), then x̃_m = ω_m·x, concatenated with the shared features, then 2 conv layers (64, 32).
- **Loss (IALW):** L = Σ_s Σ_m [ (1/(2η_m) + r_m)(y_m − ŷ_m)² + log η_m ].
  - η_m is a learned task uncertainty (Kendall-style weighting).
  - r_m is the normalised inverse of Σ_c |corr(x_c, y_m)|, which up-weights properties weakly correlated with the spectra.
- **Data:**
  - LUCAS 2009: 19,036 samples, 4,200 bands, 400–2499.5 nm.
  - AfSIS: 1,157 samples, 3,578 MIR features, 7497.56–599.76 cm⁻¹.
- **Training:** 50/25/25 random split; inputs normalised to [0, 1]; Adam lr 0.01; 100 epochs; batch 64; 10 repeats. ECA kernel γ = 7 (LUCAS) / 5 (AfSIS).
- **Baselines:** SVR, PLSR, CNN, ECAN, each also in a multi-task version.
- **Findings:** multi-task learning did **not** improve every property, and some dropped with plain multi-task models. It **helped the hard properties** (CEC, P). IALW was best on most properties.
- **Weaknesses:**
  - lab spectra, not imagery;
  - random split only;
  - the text reverses the P result ("R² … from 0.157 on MuL-ECAN to 0.368 on ECAN");
  - the authors list deeper modelling of interactions between properties as future work.

**Paper 4: HyperEDL (TGRS 2025)**
- Train on a source scene, test on an unseen target scene.
- **SSDEL** creates augmented source data; **SS-Moga** aggregates low-, middle- and high-order spectral-spatial context.
- **EDL head:** predicts evidence e, sets Dirichlet α = e + 1, and computes uncertainty u = M/S.
- **Settings:** patch 13×13; Adam lr 1e-3; batch 256 / 256 / 128 (Houston / Pavia / HyRANK); 80/20 split on the source; metrics CA, OA, Kappa.
- **Stated limitation:** cannot handle land-cover classes that appear only in the new scene.
- **Use for us:** move to **deep evidential regression** (Normal-Inverse-Gamma head, Amini et al., NeurIPS 2020) to get a concentration plus uncertainty for each element. Its cross-scene framing suits **airborne→PRISMA** transfer.

**Paper 5: TMCANet (JSTARS 2025)**
- **Architecture:** CFEM (4 hierarchical conv layers), HSSC (local spatial attention + spectral tokenisation attention), SSTT with adaptive cross-layer fusion, and an enhanced focal loss for imbalance.
- **Results:** OA IP 94.91, PaviaU 95.49, Houston 89.89.
- **Settings:** 300 epochs, Adam 1e-3, batch 100, RTX A6000.
- **Single trial with seed 42.** This is a weak protocol; don't copy it.
- **Stated limitations:** compute cost, few-sample and noise sensitivity.
- **Regression analogue of focal loss:** concentration distributions are skewed, so use label-distribution smoothing or re-weighting (Yang et al., ICML 2021, "Delving into Deep Imbalanced Regression").

### 3.3 Cross-paper observations
- Papers 1, 2, 4 and 5 add **architecture to saturated benchmarks** (OA 90–99%) with random pixel splits. Another backbone tweak will not be a strong contribution on its own.
- So the contribution should combine **a strong backbone (for SOTA numbers)** with **a principled learning formulation (for novelty)**.
- How each paper maps to the HYPERVIEW2 pipeline:
  - **Backbone:** paper 2 (Mamba band grouping) or paper 5 (CNN + transformer).
  - **Per-element branches and loss balancing:** paper 3.
  - **Uncertainty and cross-sensor robustness:** paper 4.
  - **Field-level spatial pooling:** paper 1.
  - **Imbalance handling:** paper 5's focal-loss idea, converted to a regression version.

---

## 4. Switch to HYPERVIEW2: rationale

| Earlier issue | With HYPERVIEW2 |
|---|---|
| Base-paper data not shareable | Public benchmark on EOTDL ✅ |
| 116 points interpolated to 60k pixels, causing leakage | **Lab-measured label per field**; a fair held-out evaluation is possible ✅ |
| Cu, Zn from the base paper | Cu and Zn are both targets, so the base paper stays as motivation and related work ✅ |
| Two tasks (regression + classification) | **Six correlated element regressions**, so multi-task learning is natural ✅ |
| Six natural-breaks classes for the ordinal head | **No classes in the dataset.** Ordinal learning only works if agronomic sufficiency levels (e.g. low/medium/high) come from a justified source. Otherwise drop it. ⚠️ |
| Pixel classification | **Image-level (field-level) multi-output regression** with variable-size masked patches ⚠️ |

---

## 5. HYPERVIEW2 dataset: what is known

### 5.1 Verified or well-sourced
- **Organisers:** ESA Φ-lab with KP Labs, Warsaw University of Technology and Poznań University of Technology. It ran as part of the EASi workshop at ECAI 2025 (Bologna, 25–30 Oct 2025).
- **Task:** estimate topsoil concentrations of **six trace elements: B, Cu, Zn, Fe, S, Mn**. All six are weighted equally.
- **Image sources:** **airborne hyperspectral**, **Sentinel-2 multispectral (13 bands)** and **PRISMA satellite hyperspectral**.
- **Labels are given per image patch (field), not per pixel** (stated in arXiv 2508.21618, which also uses HYPERVIEW2).
- **Scoring:** prediction quality **plus** an explainability/robustness (XAI) part.
- **First place, "Hype-Spectral" (Helmholtz Imaging):** reported that **PRISMA features contributed most** to predictions.
- **On EOTDL as `HYPERVIEW2`:** confirmed in EOTDL's own tutorial notebooks (`eotdl datasets list`). The first edition is also there as `SeeingBeyondTheVisible`.

### 5.2 Reported but **unverified** (check after download)
- Splits: **1,876 train / 944 validation / 1,888 test** fields.
- Airborne hyperspectral: **430 bands, training split only**.
- PRISMA: **~230 bands** (the sensor nominally has ~240 VNIR+SWIR channels).
- Exact scoring formula. HYPERVIEW1 used the mean over targets of MSE_model / MSE_baseline; HYPERVIEW2 may be similar.
- A third-party leaderboard lists a HYPERVIEW2 test score of **0.389** with no context.
- One unofficial GitHub list says HYPERVIEW2 has about 150 bands and K/Mg/P₂O₅/pH targets. This is **probably mixed up with HYPERVIEW1**; ignore it.

### 5.3 HYPERVIEW1, for reference (verified, KP Labs)
- 2,886 patches: 1,732 training, 1,154 test. **Test ground truth is hidden.**
- 150 bands, 462–942 nm, 3.2 nm spectral resolution, 2 m GSD; patches average about 60×60 pixels with varying sizes.
- Targets: K, P₂O₅, Mg, pH. Polish farmland. CC-BY licence.
- Evaluation is through a **permanently open leaderboard** (platform.ai4eo.eu/seeing-beyond-the-visible-permanent).
- Dataset paper: Nalepa et al., *IEEE GRSM* 12(3):35–63, 2024, doi:10.1109/MGRS.2024.3394040.

### 5.4 Access and download
- The cloud sandbox **cannot reach** `www.eotdl.com` or `api.eotdl.com`; the network policy denies them. arxiv.org and the ESA challenge portals are blocked too.
- **Option A: allow the hosts.** In the cloud environment menu in the session title bar, choose Edit, then Network access. Add `eotdl.com`, `www.eotdl.com` and `api.eotdl.com` under Allowed domains, and keep "Allow package managers" ticked. Add any storage host that a later error names. Docs: https://code.claude.com/docs/en/cloud-environments#network-access
- **Option B: download locally.** Syntax checked against the EOTDL CLI source:
  ```bash
  pip install eotdl
  eotdl auth login                                          # sign in via the printed URL
  eotdl datasets get HYPERVIEW2 --path data -a --verbose    # -a downloads the STAC assets (images), not just metadata
  # options: -v <version>  -f (force re-download)
  ```

### 5.5 Questions the download must answer (blocking)
1. Which image sources are in **each split**? Is airborne really training-only? Are PRISMA and Sentinel-2 in all splits?
2. Are the **test labels included**, or is there an **open leaderboard**?
3. Field counts, patch shapes, band wavelengths, mask format, file formats.
4. Distributions of the six targets (skew, outliers, correlations between elements).
5. Licence and required citations.

---

## 6. Constraints from the student and professor

| Constraint | Value | Implication |
|---|---|---|
| Duration | **80 days** | Scope has to be tight: one core contribution plus at most one extension |
| Venue | **IEEE** (specific journal not chosen) | GRSL (4-page letter) is realistic within 80 days; JSTARS or TGRS would likely be submitted after the internship |
| Expectation | **SOTA** | Needs strong baselines and a credible comparison protocol (§9) |

---

## 7. Candidate research directions

### 7.1 Direction 1 (RECOMMENDED CORE): uncertainty-aware multi-task trace-element estimation
**Working title (draft):** *Uncertainty-Aware Spectral Multi-Task Learning for Joint Estimation of Soil Trace Elements from Hyperspectral Satellite Imagery*

- **Input:** a masked field patch from PRISMA (± Sentinel-2; ± airborne during training).
- **Backbone (for SOTA performance):** spectral band-group Mamba (paper 2) or a CNN–transformer hybrid (paper 5), followed by masked field-level pooling. Superpixel or attention pooling (paper 1) is an option.
- **Per-element branches:** ECA-style spectral attention for each element (paper 3), so each element can focus on its own bands.
- **Heads:** **deep evidential regression** (Normal-Inverse-Gamma) for each element, giving a prediction plus aleatoric and epistemic uncertainty (paper 4's EDL moved to regression).
- **Loss:** evidential NLL + regulariser for each element; **adaptive balancing across the six tasks** (paper 3's IALW, uncertainty weighting or GradNorm); imbalanced-regression re-weighting for skewed targets (label-distribution smoothing).
- **Optional:** a regulariser that encodes correlations between elements, e.g. Fe–Mn or Cu–Zn co-variation.
- **Why it is novel:** it combines multi-task regression, evidential uncertainty and adaptive balancing for **satellite-hyperspectral trace-element** estimation, and uses the uncertainty for the challenge's explainability/robustness requirement.
- **Hypotheses to test:**
  - H1: multi-task learning improves hard elements (e.g. B, S) over single-task models.
  - H2: evidential heads give calibrated uncertainty (errors grow with predicted uncertainty).
  - H3: the full model beats the strongest re-implemented baselines on the common protocol.

### 7.2 Direction 2 (EXTENSION, only if the data allows): airborne→PRISMA cross-sensor transfer
- If airborne hyperspectral exists only in training: train with airborne + PRISMA and test with PRISMA only.
- Approaches: knowledge distillation from an airborne "teacher" to a PRISMA "student" (learning with privileged information), or domain alignment (paper 4's cross-scene framing).

### 7.3 Direction 3 (OPTIONAL): field-level spatial modelling
- Superpixel or graph pooling inside a field (paper 1) instead of plain averaging, to handle mixed soil, crops or residue within a field.

### 7.4 Ordinal component (carried over from the first plan): conditional
- Keep it only if justified agronomic sufficiency classes exist for these micronutrients, e.g. Polish advisory classes. The source still needs to be found and checked.
- If kept: CORAL/CORN head plus a regression–ordinal consistency loss, as designed in §2.2(C).
- Otherwise drop it. Direction 1 stands on its own.

---

## 8. Evaluation protocol (draft)

**Metrics (for each element and averaged):**
- RMSE, MAE, R², and RPIQ/RPD (common in soil spectroscopy).
- The **official HYPERVIEW-style score** (relative MSE to baseline) if it can be reproduced.

**Uncertainty metrics:**
- NLL, calibration (regression reliability diagrams, ECE for intervals), prediction-interval coverage (PICP), sparsification/error-retention curves.

**Protocol:**
- Fixed, published train/validation/test split, or k-fold cross-validation if the test labels are hidden.
- **≥5 seeds**; report mean ± SD; Wilcoxon signed-rank tests between methods.
- If coordinates or field IDs allow, add **spatial block CV** to avoid neighbouring-field leakage.

**Baselines:**
- Classical: PLSR, RF/XGBoost on spectra plus engineered features (common in HYPERVIEW1 winning solutions).
- Deep: 1-D CNN; paper 3 (Mul-ECAN-IALW); paper 5 (TMCANet); paper 2 (Mamba backbone); the HYPERVIEW2 winning approach (Hype-Spectral) if described in enough detail.
- Single-task versions of the proposed model.

**Ablations:**
- Multi-task vs single-task.
- With vs without per-element attention.
- Evidential vs plain MSE heads.
- Balancing strategy: fixed λ vs uncertainty weighting vs IALW vs GradNorm.
- Image sources: PRISMA only vs + Sentinel-2 vs + airborne teacher.
- Backbone choice.

**Explainability:** band-importance analysis (attention weights, integrated gradients), linked to known absorption features (Fe-oxides, clay, organic matter). This supports the XAI side of the challenge.

---

## 9. How to claim SOTA (depends on §5.5 Q2)

| Scenario | How SOTA is claimed |
|---|---|
| Test labels public **or** an open leaderboard exists | Report the official test score against the published leaderboard and winners |
| Test labels hidden **and** no leaderboard | Re-implement strong baselines (winners + papers 2/3/5) on a **fixed, published split** of the labelled data; state this clearly. IEEE reviewers accept it if transparent. |

---

## 10. 80-day timeline (draft)

| Days | Phase | Deliverables |
|---|---|---|
| 1–10 | Data and baselines | Download; data audit (§5.5); preprocessing (masks, band cleanup, normalisation); PLSR/RF/1-D CNN baselines; fixed split and CV protocol |
| 11–25 | Strong baselines | Re-implement paper 3 (Mul-ECAN-IALW), paper 5 (TMCANet) and the paper 2 backbone; reproduce winner-style feature pipelines |
| 26–45 | Proposed model | Multi-task + per-element attention + evidential heads + adaptive balancing; tune hyperparameters |
| 46–55 | Extension (optional) | Airborne→PRISMA distillation **or** field-level graph pooling, chosen by data and remaining time |
| 56–65 | Experiments | Ablations, ≥5 seeds, significance tests, uncertainty calibration, explainability analysis |
| 66–80 | Writing | Paper draft (GRSL letter or JSTARS article), figures, code release |

Milestone gates:
- **Day 10:** data audit complete; SOTA strategy fixed (§9).
- **Day 45:** proposed model beats all baselines on validation, or the plan changes.
- **Day 65:** experiments frozen.

---

## 11. Risks and mitigations

| Risk | Likelihood | Mitigation |
|---|---|---|
| Test labels hidden, no leaderboard | Medium–High | Fixed-split re-implementation protocol (§9) |
| Airborne not available at test time | Likely | Use it only as privileged training information (Direction 2), or ignore it |
| Weak spectral signal for some elements (B, S) gives low R² | High | Expected; this is where multi-task learning helps (paper 3). Report it honestly. |
| Skewed or outlier concentrations | High | Log transform, label-distribution smoothing, robust losses |
| Small dataset (~2–3k fields) and overfitting with large backbones | Medium | Lightweight backbones, strong augmentation, early stopping, cross-validation |
| 80-day time limit | High | One core contribution; extensions only if ahead of schedule |
| Network or data-access delays | Medium | Download locally (Option B, §5.4) |

---

## 12. Open questions for the next session

1. HYPERVIEW2 structure: image sources per split, test labels or leaderboard, counts, formats (§5.5).
2. Which IEEE venue the professor prefers: GRSL, JSTARS or TGRS.
3. Does the professor accept "SOTA on a re-implemented fixed-split protocol" if no leaderboard exists?
4. Does the professor want an architecture contribution in addition to the learning formulation? The default plan uses an existing strong backbone and puts the novelty in the formulation.
5. Is there an agronomic class scheme for B/Cu/Zn/Fe/S/Mn to justify the ordinal component?
6. Compute available at the host lab (GPU type and memory).

---

## 13. Key references

**Base and related work**
- Wang H. et al., "Rapid detection of soil heavy metal pollution using hyperspectral data and multiscale spatial network," *Environ. Technol. Innov.*, 37, 104031, 2025.
- Nalepa J. et al., "Estimating Soil Parameters From Hyperspectral Images: A benchmark dataset and the outcome of the HYPERVIEW challenge," *IEEE GRSM*, 12(3):35–63, 2024.
- Nalepa J. et al., "The Hyperview Challenge: Estimating Soil Parameters from Hyperspectral Images," *IEEE ICIP*, 2022.
- "Physics-Informed Spectral Modeling for Hyperspectral Imaging," arXiv:2508.21618, 2025 (uses HYPERVIEW1/2).

**Professor's five papers**
1. Wang T., Sun Y., Hu Y., "Multiscale Graph Transformer Network With Dynamic Superpixel Pyramid for HSI Classification," *IEEE JSTARS*, 18:13438, 2025. doi:10.1109/JSTARS.2025.3570267
2. Tao Y., Yu D., et al., "Effective Spatial–Spectral Feature Representation for HSI Classification," *IEEE TGRS*, 63:4421815, 2025. doi:10.1109/TGRS.2025.3628253
3. Zhao W., Wu Z., Li D., Yin Z., "Estimation of Soil Property Content With Vis–NIR Spectra by Multitask Deep Learning Based on Attention Mechanism and Loss-Weight Balancing," *IEEE GRSL*, 20:3002705, 2023. doi:10.1109/LGRS.2023.3304749
4. Feng Y., et al., "HyperEDL: Spectral–Spatial Evidence Deep Learning for Cross-Scene HSI Classification," *IEEE TGRS*, 63:5508316, 2025. doi:10.1109/TGRS.2025.3549419
5. Chen J., Li W., El-Askary H., "Spectral–Spatial Transformer With Multiscale Convolutional Attention for HSI Classification," *IEEE JSTARS*, 18:24223, 2025. doi:10.1109/JSTARS.2025.3608699

**Methods to cite in the proposed approach**
- Kendall A., Gal Y., Cipolla R., "Multi-task learning using uncertainty to weigh losses," CVPR 2018.
- Chen Z. et al., "GradNorm," ICML 2018.
- Amini A. et al., "Deep Evidential Regression," NeurIPS 2020.
- Sensoy M. et al., "Evidential Deep Learning to Quantify Classification Uncertainty," NeurIPS 2018.
- Yang Y. et al., "Delving into Deep Imbalanced Regression," ICML 2021.
- Cao W. et al., "Rank consistent ordinal regression (CORAL)," *Pattern Recognit. Lett.*, 2020; Shi X. et al., "CORN," 2021. Needed only if the ordinal component is kept.
- Hänsch R. et al., 2017; Lange J. et al., 2018: sampling or leakage in hyperspectral evaluation.

**Web sources consulted**
- HYPERVIEW2 data page: https://platform-challenges.philab.esa.int/hyperview2/data
- HYPERVIEW2 platform: https://platform.ai4eo.eu/hyperview2
- ESA Φ-lab Challenges announcement: https://philab.esa.int/a-bold-new-chapter-for-ai4eo-with-esa-%CF%86-lab-challenges/
- EASi Workshop // HYPERVIEW2: https://challenges.philab.esa.int/portfolio/easi-workshop-hyperview2/
- Hype-Spectral (winner) write-up: https://connect.helmholtz-imaging.de/blog_gallery/blogpost/13
- KP Labs AI-datasets: https://github.com/kplabs-pl/AI-datasets
- EOTDL: https://github.com/earthpulse/eotdl ; https://eo4society.esa.int/2025/03/26/eotdl-an-open-repository-of-training-datasets-and-ml-models-for-eo/
