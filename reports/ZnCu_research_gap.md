# Research gap: deep-learning regression of soil Zn and Cu from PRISMA (HYPERVIEW2)

> **Purpose:** map what has been published, what the data show, and where a novel, publishable **deep-learning regression** contribution can sit. Constraints: PRISMA only, Zn + Cu, efficient, novelty in model/method, a bilinear decomposition as preprocessing, target = AI conferences.
> **Companion:** data facts in [ZnCu_PRISMA_data_report.md](ZnCu_PRISMA_data_report.md).
> **Literature evidence:** raw search results in [lit_cache/](lit_cache/):
> - [_results_gap.md](lit_cache/_results_gap.md): 28 topic queries
> - [_results_gap2.md](lit_cache/_results_gap2.md): 12 follow-up queries
> - [_results_verify.md](lit_cache/_results_verify.md): exact-title checks of cited works
>
> Runs: `runs/*_lit_search/`. Script: [lit_search.py](../scripts/lit_search.py).

---

## 0. Bottom line

1. **Only one HYPERVIEW2 paper turned up, and it is PRISMA-only:** PhISM (Gawrysiak & Krawiec, *IEEE GRSL* 2026). It is a self-supervised physics-inspired autoencoder plus a random forest, with a 6-element score of 0.389 ± 0.095 on its own split. **It is the direct baseline.** It is not end-to-end deep learning, has no uncertainty, and has no special handling of the plot/pixel mismatch.
2. **The literature treats each plot as "one averaged spectrum".** No work found models the fact that a HYPERVIEW2 plot is **smaller than a PRISMA pixel** (31% of plots have no soil pixel at all) while the label belongs to the plot. Our data show that **using neighbouring pixels helps** (plots with 0 soil pixels are predicted *better*). This is the clearest gap.
3. **Bilinear/unmixing decompositions are mature but are used separately from property regression.** They serve as unsupervised preprocessing, or are unfolded for *other* tasks (change detection). No work found **trains the decomposition end-to-end for soil-property regression**, and our data show the unconstrained decomposition is not physical.
4. **Cu (spectrally inactive) is treated like any other target.** The indirect mechanism (metals bound to Fe/Mn oxides and organic matter) has been known since 2002, but no deep architecture found encodes it. Data: Cu's best single-band |ρ| is 0.21, and Zn–Cu r = 0.42.
5. **Generic ML tools exist but have not been applied here:** imbalanced regression, contrastive regression, calibrated uncertainty. Contrastive regression *has* been applied to hyperspectral data (Dhaini et al., ICASSP 2024), so it is **not** a gap by itself.

**Most defensible novelty:** a **physics-structured, mixing-aware set model** that learns to regress plot-level Zn and Cu from mixed 30 m PRISMA pixels. Its preprocessing is a constrained bilinear decomposition that is **refined end-to-end by the regression loss**. Frame it as a general ML problem: *learning aggregate labels from coarse, mixed, set-structured observations under a physical mixing model*. That framing fits AI venues.

---

## 1. How the search was done (and its limits)

| Item | Detail |
|---|---|
| Sources used | arXiv API (preprints, ML/CV) and Crossref API (journals and proceedings with DOIs, including IEEE, Elsevier, MDPI, AAAI, IJCAI) |
| Sources that failed | Semantic Scholar (HTTP 429 on every call); OpenAlex (asked to wait about 14 h; daily quota); DBLP (JavaScript bot check); Google Scholar (CAPTCHA, [web_cache](web_cache/scholar_google_com_scholar_q_22HYPERVIEW2_22_hl_en.txt)) |
| Queries | 40 topic queries + 21 exact-title checks, ≤ 8 hits per source |
| Politeness | 1 request at a time, ≥ 3.5 s apart, batches of 5 with 10 s pauses, all responses cached (CLAUDE.md rule 4) |
| **Limitation** | Crossref keyword search is noisy and both indexes miss some workshop papers. **"Not found" means "not found in arXiv + Crossref on 2026-10-21", not "does not exist".** Do the manual checks in §7 before claiming novelty in a paper. |

---

## 2. Map of prior work

### 2.1 HYPERVIEW / HYPERVIEW2 papers
| Work | Data | Method | Relevance | Ref |
|---|---|---|---|---|
| **PhISM**: Gawrysiak & Krawiec, *IEEE GRSL* 2026 | **HYPERVIEW2 PRISMA** + HYPERVIEW1 | self-supervised autoencoder, decoder = 5 skew-normal basis functions per pixel; latent averaged per plot; **random forest** per element | **direct baseline** (0.389 ± 0.095, split 1,000/124/752) | doi:10.1109/LGRS.2026.3678651; [verify:143](lit_cache/_results_verify.md#L143); details [PhISM text:553-608](web_cache/arxiv_org_html_2508_21618v2.txt#L553-L608) |
| Hype-Spectral (challenge winner), blog 2026 | HYPERVIEW2 PRISMA + S2 | Extra-Trees, field means, PCA, recursive feature elimination | strong classical reference | [blog:62](web_cache/connect_helmholtz_imaging_de_blog_gallery_blogpost_13.txt#L62) |
| Nalepa et al., *IEEE GRSM* 2024; ICIP 2022 | HYPERVIEW1 | benchmark + challenge outcome | dataset citation | doi:10.1109/MGRS.2024.3394040; [gap:9](lit_cache/_results_gap.md#L9) |
| Kuzu et al., ICIP 2022 | probably HYPERVIEW1 *(dataset not checked)* | DL, satellite HSI soil properties | earlier DL on the same family | doi:10.1109/icip46576.2022.9897254; [gap2:92](lit_cache/_results_gap2.md#L92) |
| Zelenka et al., ICIP 2022 | HYPERVIEW1 | SpectralNet3D + RNN | earlier DL | doi:10.1109/icip46576.2022.9897889; [gap:7](lit_cache/_results_gap.md#L7) |
| Sanità et al., ISPRS Archives 2025 | HYPERVIEW1 | ML combination | classical | doi:10.5194/isprs-archives-xlviii-g-2025-1315-2025; [gap:13](lit_cache/_results_gap.md#L13) |
| Ayuba et al., *Remote Sensing* 2025; SpecBPP (arXiv 2025) | soil HSI; SpecBPP uses EnMAP *(datasets not checked in full text)* | hybrid DL; self-supervised band-permutation pretraining (SOC) | self-supervised soil HSI | doi:10.3390/rs17152568 [verify:124](lit_cache/_results_verify.md#L124); arXiv:2507.19781 [gap:64](lit_cache/_results_gap.md#L64) |
| Zaigrajew et al., arXiv 2024 | HYPERVIEW1 | red-teaming models with XAI | XAI angle | arXiv:2403.08017; [gap:6](lit_cache/_results_gap.md#L6) |

**Gap signal:** apart from PhISM, no HYPERVIEW2 paper turned up in arXiv or Crossref. The EASi 2025 workshop proceedings (Springer CCIS) may contain more; check manually (§7).

### 2.2 Cu / Zn from hyperspectral data (domain)
| Work | Sensor | Method | Ref |
|---|---|---|---|
| Kemper & Sommer, *ES&T* 2002 | lab/field spectra | heavy metals via spectrally active proxies (classic) | doi:10.1021/es015747j; [verify:6](lit_cache/_results_verify.md#L6) |
| McKenzie, *Aust. J. Soil Res.* 1980 | — | heavy metals adsorb on Mn and Fe oxides (mechanism) | doi:10.1071/sr9800061; [gap:104](lit_cache/_results_gap.md#L104) |
| Sun et al., *Sci. Total Environ.* 2022 | hyperspectral | Zn prediction and mapping | doi:10.1016/j.scitotenv.2022.153766; [gap:54](lit_cache/_results_gap.md#L54) |
| Ding et al., *Comput. Electron. Agric.* 2025 | **GF-5 satellite** | Zn with soil-moisture mitigation | doi:10.1016/j.compag.2025.110318; [gap:55](lit_cache/_results_gap.md#L55) |
| Sun et al., *J. Hazard. Mater.* 2026 | **GF-5 satellite** | heavy metals + environmental covariates + data augmentation | doi:10.1016/j.jhazmat.2026.142821; [gap:77](lit_cache/_results_gap.md#L77) |
| Cui et al., *Fractal Fract.* 2025 | spaceborne HSI | Cu via fractional-derivative three-band index | doi:10.3390/fractalfract9080523; [gap:45](lit_cache/_results_gap.md#L45) |
| Guo et al., *Remote Sens.* 2024 | HSI | Cu with kernel PCA | doi:10.3390/rs16162914; [gap:43](lit_cache/_results_gap.md#L43) |
| Zhong et al., *Sci. Total Environ.* 2024 | HSI | Cu in soil–wheat systems | doi:10.1016/j.scitotenv.2023.168104; [gap:49](lit_cache/_results_gap.md#L49) |
| Annam & Singla, ICIIP 2021 | HSI | **spectral unmixing** of heavy metals in agricultural soil | doi:10.1109/iciip53038.2021.9702646; [verify:137](lit_cache/_results_verify.md#L137) *(content not yet read)* |
| Wang et al., *Environ. Technol. Innov.* 2025 (project base paper) | ZY-1(02D) | multiscale CNN, Cu/Zn classes | [context doc §1](../TEEP_Research_Context%20(1).md#L27) |

**Gap signal:** domain papers mostly use **spectral indices, derivatives and classical regressors**, or CNNs on **pixel maps with interpolated labels** (the base paper). None was found that handles plot labels at sub-pixel scale, or that uses PRISMA for Cu or Zn.

### 2.3 Deep learning for soil spectroscopy
| Work | Idea | Ref |
|---|---|---|
| Padarian et al., *Geoderma Regional* 2019 | 2-D CNN on spectra (spectrograms) | doi:10.1016/j.geodrs.2018.e00198; [verify:111](lit_cache/_results_verify.md#L111) |
| Tsakiridis et al., *Geoderma* 2020 | localised multi-channel 1-D CNN, multi-output | doi:10.1016/j.geoderma.2020.114208; [verify:105](lit_cache/_results_verify.md#L105) |
| Tsimpouris et al., *Geoderma* 2021 | autoencoder compression of spectra | doi:10.1016/j.geoderma.2021.114967; [verify:106](lit_cache/_results_verify.md#L106) |
| Zhao et al., *IEEE GRSL* 2023 (professor's paper 3) | multi-task 1-D CNN + ECA + adaptive loss weights | [context doc §3.2](../TEEP_Research_Context%20(1).md#L145) |
| Kakhani et al., *IEEE TGRS* 2024 (SSL-SoilNet) | transformer + self-supervised, SOC | [verify:130](lit_cache/_results_verify.md#L130) |
| Barkov et al., arXiv 2026; Hollmann et al., *Nature* 2025 | tabular foundation models (TabPFN) for soil spectra / small data | arXiv:2608.00608 [gap:186](lit_cache/_results_gap.md#L186); doi:10.1038/s41586-024-08328-6 [verify:117](lit_cache/_results_verify.md#L117) |

**Gap signal:** these models assume **clean lab spectra or one spectrum per sample**. None addresses mixed-pixel satellite input with sub-pixel labels. TabPFN-style models are a strong **deep** small-data baseline worth including, since they fit the "DL only" requirement.

### 2.4 Bilinear decomposition and unmixing
| Work | Idea | Ref |
|---|---|---|
| Tauler, *Chemom. Intell. Lab. Syst.* 1995 | MCR-ALS: bilinear X = C·Sᵀ with constraints (the chemometric "bilinear decomposition") | doi:10.1016/0169-7439(95)00047-x; [verify:83](lit_cache/_results_verify.md#L83) |
| Halimi et al., *IEEE TGRS* 2011 | **generalised bilinear model (GBM)**: linear mixing + pairwise interaction terms | doi:10.1109/tgrs.2010.2098414; [verify:21](lit_cache/_results_verify.md#L21) |
| Altmann et al., *IEEE TIP* 2012 | polynomial post-nonlinear mixing | doi:10.1109/tip.2012.2187668; [verify:87](lit_cache/_results_verify.md#L87) |
| Yokoya et al., IGARSS 2012; Li et al., *Remote Sens.* 2018 | GBM via semi-NMF; band-wise GBM | [gap:126, 129](lit_cache/_results_gap.md#L126) |
| Palsson et al., *IEEE Access* 2018; Qian et al., *IEEE TGRS* 2020 | autoencoder unmixing; mixture-model-inspired networks | [verify:99, 93](lit_cache/_results_verify.md#L93) |
| Zhang et al., *Remote Sens.* 2022 | **deep autoencoder for GBM** nonlinear unmixing | doi:10.3390/rs14205167; [gap:130](lit_cache/_results_gap.md#L130) |
| Monga et al., *IEEE SPM* 2021 | algorithm unrolling (general) | doi:10.1109/msp.2020.3016905; [verify:52](lit_cache/_results_verify.md#L52) |
| Han et al., *Signal Process.* 2026 (LBNet) | deep-unfolded unmixing | doi:10.1016/j.sigpro.2026.110714; [gap:151](lit_cache/_results_gap.md#L151) |
| Bai et al., *Neurocomputing* 2026 | **task-driven** deep-unfolded unmixing for **change detection** | doi:10.1016/j.neucom.2026.134305; [gap2:70](lit_cache/_results_gap2.md#L70) |
| Ampas et al., MIGARS 2025 | unmixing for bare-soil detection, a step toward SOC | doi:10.1109/migars67156.2025.11231939; [gap2:50](lit_cache/_results_gap2.md#L50) |
| Ortiz, *IEEE JSTARS* 2026 | decomposition of hyperspectral reflectance to detect soil C, N, minerals | [gap2:95](lit_cache/_results_gap2.md#L95) *(content not yet read)* |
| PhISM 2026 | learned continuous basis functions (it says it "diverges" from unmixing) | [PhISM:279](web_cache/arxiv_org_html_2508_21618v2.txt#L279) |

**Gap signal:**
- Decomposition is either **unsupervised** (MCR, GBM, autoencoders, PhISM) or **task-driven for a different task** (change detection).
- No work found **unfolds a bilinear or GBM decomposition and trains it with a soil-property regression loss**.
- No work found **uses decomposition abundances or residuals to decide how to pool pixels** for a sub-pixel label.

### 2.5 Sets / multiple-instance regression (one label per bag of pixels)
| Work | Idea | Ref |
|---|---|---|
| Wang et al., *IEEE TGRS* 2012 | mixture model for multiple-instance regression (crop yield, aerosol) | doi:10.1109/tgrs.2011.2171691; [gap2:31](lit_cache/_results_gap2.md#L31) |
| Uriot, arXiv 2019 | set learning for multiple-instance regression in remote sensing | arXiv:1903.07745; [gap2:28](lit_cache/_results_gap2.md#L28) |
| Du & Zare, *IEEE TGRS* 2019 | multiple-instance Choquet-integral fusion and regression | doi:10.1109/tgrs.2018.2876687; [gap2:30](lit_cache/_results_gap2.md#L30) |
| Lee et al., ICML 2019 (Set Transformer) | attention-based permutation-invariant networks | arXiv:1810.00825; [verify:58](lit_cache/_results_verify.md#L58) |

**Gap signal:** multiple-instance regression exists in remote sensing (so "bag of pixels" alone is **not** novel). It has not been combined with **(a) a soil mask that is unreliable, (b) a physical mixing model, (c) hyperspectral soil chemistry**.

### 2.6 Regression methods from ML (candidate building blocks)
| Topic | Key works | Already used on hyperspectral data? | Ref |
|---|---|---|---|
| Imbalanced regression | Yang et al. ICML 2021 (LDS/FDS); RankSim 2022; ConR 2023; Xiong & Yao CVPR 2024 | not found for soil HSI | arXiv:2102.09554 [gap:241](lit_cache/_results_gap.md#L241); [gap:239-253](lit_cache/_results_gap.md#L239-L253) |
| Contrastive regression | Rank-N-Contrast, NeurIPS 2023 | **yes:** Dhaini et al., ICASSP 2024; WHISPERS 2025 | [verify:45](lit_cache/_results_verify.md#L45); doi:10.1109/icassp48485.2024.10447980 [gap2:112](lit_cache/_results_gap2.md#L112) |
| Evidential uncertainty | Amini et al. 2019/NeurIPS 2020; **critique**: Meinert et al., AAAI 2023 | not found for soil HSI | [verify:28, 37](lit_cache/_results_verify.md#L28) |
| Aleatoric/epistemic uncertainty | Kendall & Gal, NeurIPS 2017 | — | [verify:149](lit_cache/_results_verify.md#L149) |
| Conditioning layers | FiLM, AAAI 2018 | — | doi:10.1609/aaai.v32i1.11671; [verify:66](lit_cache/_results_verify.md#L66) |
| Mixture of experts | MambaMoE (*Inf. Fusion* 2026), PhA-MOE (*Remote Sens.* 2025) | yes (mostly classification; one regression) | [gap:333, 335](lit_cache/_results_gap.md#L333) |
| Concept bottlenecks | Koh et al., ICML 2020 *(original not returned by search; unverified)*; Margeloiu et al. 2021 | not found for soil | [verify:72](lit_cache/_results_verify.md#L72) |

---

## 3. What the data add (facts that create the gaps)

From [ZnCu_PRISMA_data_report.md](ZnCu_PRISMA_data_report.md):

| # | Data fact | Evidence |
|---|---|---|
| D1 | A plot (~1,500 m²) is smaller than two 30 m PRISMA pixels. Soil pixels per plot: 0 (31%), 1 (68%), 2 (1%). | [extra_checks.json:26-30](../runs/20261021_172640_audit_extra_checks/extra_checks.json#L26-L30) |
| D2 | **Plots with 0 soil pixels (patch mean) are predicted better** than 1-pixel plots (Zn 0.56 vs 0.71). The neighbourhood carries signal. | [analysis.json:178-198](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L178-L198) |
| D3 | Cu: best single-band \|ρ\| = 0.21; Zn: 0.43 (in the blue, possibly a scene effect) | [analysis.json:90-125](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L90-L125) |
| D4 | Zn–Cu r = 0.42; both correlate with Fe (0.31 and 0.32) | [analysis.json:72-88](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L72-L88) |
| D5 | The top 5% of plots produce 40% (Zn) / 36% (Cu) of the baseline MSE | [analysis.json:53, 70](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L53-L70) |
| D6 | 91% of plots have NDVI < 0.3 (mostly bare). Mixing is with neighbouring surfaces more than with canopy. | [analysis.json:126-144](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L126-L144) |
| D7 | Unconstrained bilinear decomposition (NMF, k = 3) gives a non-physical component | [analysis.json:149-172](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L149-L172) |
| D8 | 3 / 6 principal components explain 95 / 99% of the spectral variance, so tiny models are enough | [analysis.json:173-177](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L173-L177) |
| D9 | Only 1,876 labelled plots; 7,824 unlabelled test pixels | [analysis.json:145-148](../runs/20261021_180828_zn_cu_prisma_analysis/analysis.json#L145-L148) |

---

## 4. The gaps

Confidence = how sure we are that no one has done it (based on §1's limited search) **and** that it matters for this data.

| ID | Gap | What exists | What is missing | Data evidence | Confidence |
|---|---|---|---|---|---|
| **G1** | **Plot/pixel support mismatch** in satellite hyperspectral soil regression | plot-mean spectra (PhISM, winners); multiple-instance regression in remote sensing (§2.5); geostatistical change of support (Belmonte et al., *Remote Sens.* 2022, [gap2:80](lit_cache/_results_gap2.md#L80)) | a DL model that learns **how much each mixed pixel in the patch belongs to the plot**, using the mask only as a soft prior | D1, D2 | **High** |
| **G2** | **Decomposition trained for the regression task** | MCR-ALS, GBM, autoencoder/unfolded unmixing (unsupervised); task-driven unfolding for change detection; PhISM (self-supervised, decoupled RF head) | bilinear/GBM decomposition **unfolded and trained end-to-end with a Zn/Cu loss**, with soil-abundance-aware pooling | D6, D7 | **High** (the closest work is for another task) |
| **G3** | **Proxy-mediated architecture for spectrally inactive metals** | the mechanism is known (Kemper & Sommer 2002; McKenzie 1980); DL treats Cu as a black-box target | a network whose structure routes Cu (and Zn) through **latent soil-constituent factors** (Fe-oxide, clay, organic-matter–like) learned from the spectra, without extra labels | D3, D4 | **Medium–high** |
| **G4** | **Tail-aware (imbalanced) regression** for soil trace elements | deep imbalanced regression methods in ML (§2.6) | applying and adapting them where the **metric is tail-dominated** and the labels are **quantised** (Cu in 0.1 steps) | D5 | **Medium**: novel in the domain, but a weaker contribution alone |
| **G5** | **Calibrated uncertainty** for plot-level trace-element estimates from satellite hyperspectral data | generic deep uncertainty methods; evidential regression and its critique | uncertainty that reflects **mixing level and pixel support** (e.g. higher when the plot has no soil pixel) | D1, D2 | **Medium** |
| **G6** | **Efficiency** | PhISM encoder ≈ 1.2M parameters + RF; HSI architectures are built for images | a model with ≤ 10⁵ parameters that matches or beats PhISM, with the parameter count and run time reported (on-board processing is a stated HYPERVIEW theme: [overview page:27](web_cache/platform_ai4eo_eu_hyperview2.txt#L27)) | D8 | **Medium** (adds value, not novelty alone) |
| **G7** | **Protocol:** PRISMA-only Zn/Cu benchmark | PhISM: a single 1,000/124/752 split, 6 elements; leaderboard: multiple sensors | repeated grouped CV, Zn/Cu metrics, open code; PhISM re-run under the same protocol | D9 | **High** (a necessary contribution, but not the headline) |

**Not gaps (already done; don't claim them):**
- contrastive regression on hyperspectral data (Dhaini 2024/2025);
- a GBM autoencoder (Zhang 2022);
- deep-unfolded unmixing in general (Qian 2020, LBNet 2026);
- multiple-instance regression in remote sensing (Wang 2012, Uriot 2019);
- physics-inspired self-supervised spectral modelling on HYPERVIEW2 (PhISM);
- MoE for hyperspectral data (MambaMoE);
- Mamba (excluded by you).

---

## 5. Turning gaps into a novelty claim for AI venues

AI venues (e.g. AAAI, IJCAI, ECAI, which hosted the EASi workshop where HYPERVIEW2 ran: [EASi page:29](web_cache/ai4eo_eu_portfolio_easi_workshop_hyperview2.txt#L29)) reward a **general learning problem plus a method**, with the application as evidence. A suitable abstract framing:

> *Learning plot-level targets from coarse, mixed, set-structured spectral observations, where the label's support does not align with the sensor's pixels and the physics of mixing is (bi)linear.*

This generalises beyond soil (crop traits, water quality, air quality from coarse satellites). It is G1 + G2 combined, and it uses the suggested bilinear decomposition as a **trainable, structured layer** rather than fixed preprocessing.

**Candidate directions, each tied to gaps** (the detailed 10 plans build on these):

| # | Direction | Gaps covered |
|---|---|---|
| A | Mixing-aware set network: pixel tokens = spectrum + bilinear abundances + mask; learned soft membership weights; physics-consistent pooling | G1, G2, G6 |
| B | Unrolled, task-driven bilinear (GBM / MCR) decomposition layer trained with the regression loss | G2, G6 |
| C | Proxy-bottleneck head: latent soil-constituent factors, Zn and Cu read out from them, Cu sharing Zn's factors | G3 |
| D | Support-aware uncertainty: predictive variance conditioned on membership/mixing | G5, G1 |
| E | Tail-aware objective for quantised, skewed targets (a distribution-smoothed loss adapted to 0.1-step Cu) | G4 |
| F | Physics-guided augmentation: re-mix soil and neighbour components with the bilinear model to create label-preserving training samples | G1, G2, D9 |
| G | Rigorous PRISMA-only Zn/Cu protocol + efficient model (≤ 10⁵ parameters) | G6, G7 |

**Recommended core paper:** **A + B (+ D as the trustworthiness add-on)**, evaluated with G's protocol against PhISM, a 1-D CNN, multi-task CNN (Zhao 2023), TabPFN, and RF/PLSR as classical references.

---

## 6. Risks to the novelty claim

| Risk | Mitigation |
|---|---|
| An unseen HYPERVIEW2 paper (EASi proceedings) already does mixing-aware pooling | manual check (§7) before writing |
| Reviewers see "set network + unmixing" as a combination of known parts | show the **learning-problem formulation** (§5), give a theoretical or diagnostic argument (D2: neighbours help, so hard masking is wrong), and include ablations that remove each part |
| Gains are small because the signal is weak (D3) | report per-element results, significance over ≥ 5 seeds, and calibration/efficiency gains as co-equal contributions |
| The blue-band Zn signal is a scene artefact | test robustness: drop the < 450 nm bands and compare; report it |

---

## 7. Manual checks for you (sources that I could not search automatically)

1. **Google Scholar:** search `"HYPERVIEW2"`, `"HYPERVIEW 2" soil`, `PRISMA zinc copper soil deep learning`, `multiple instance regression hyperspectral soil`. Google blocked the automated query ([web_cache](web_cache/scholar_google_com_scholar_q_22HYPERVIEW2_22_hl_en.txt)).
2. **EASi 2025 proceedings** (Springer *Communications in Computer and Information Science*): table of contents for HYPERVIEW2 papers.
3. **DBLP:** dblp.org, search `HYPERVIEW`, `unmixing regression`, `multiple instance regression`. The API is behind a bot check.
4. **Read in full:** Annam & Singla 2021 (unmixing + heavy metals), Bai et al. 2026 (task-driven unfolded unmixing), Ortiz 2026 (decomposition for soil properties), Zhang et al. 2022 (GBM autoencoder), Uriot 2019 (set-based multiple-instance regression in remote sensing). These are the five works closest to the recommended direction.
