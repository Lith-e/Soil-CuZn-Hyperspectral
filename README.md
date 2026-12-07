# Estimating Soil Copper and Zinc from PRISMA and Sentinel-2 under Varying Soil Moisture

> Manuscript in preparation for *IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing (JSTARS)*.

---

## The problem in one line

Satellites can estimate how much copper (Cu) and zinc (Zn) is in farm soil, and attach a "90% sure" range to each estimate.
**This project shows that when the soil is wetter than in the training images, those ranges quietly stop being trustworthy, and nothing in the data warns the user.**

## Why it matters

- Cu and Zn are crop micronutrients that become harmful in excess.
- Laboratory soil testing is slow and costly, so fields are sampled at only a few points.
- Satellite maps could cover whole farms cheaply, but only if their uncertainty can be trusted.
- Soil moisture changes soil colour, and moisture differs from field to field and day to day.

## What this project does

1. **Leakage-controlled benchmark.** 15 models, from linear and tree ensembles to CNN, GRU, Transformer, Mamba and evidential networks, are compared on identical grouped folds, with every data-dependent step inside the training fold.
2. **Moisture stress test.** Each plot is "wetted" in three independent ways: the MARMIT water-film model, the Kubelka–Munk model, and the measured moisture response of four real laboratory soils (leave-one-soil-out).
3. **Uncertainty audit.** Five conformal-prediction interval methods are checked for coverage, i.e. whether the true value really falls inside the 90% range.
4. **Pre-registered.** The plan and pass/fail rules for every analysis were fixed in [PREREGISTRATION.md](PREREGISTRATION.md) and tagged in git (`prereg-v1` … `prereg-v1-a7`) *before* the analysis was run. Later analyses are labelled post hoc.

## Key results

| Finding | Result |
|---|---|
| Dataset | HYPERVIEW2: 1,876 labelled plots, PRISMA (230 bands) + Sentinel-2 |
| Best model | In-fold Hype-Spectral (ExtraTrees), **best on all 15 folds** |
| Accuracy (R²) | Cu **0.466**, Zn **0.629** |
| Deep learning | Every deep model was worse than tuned ExtraTrees |
| Coverage on normal imagery | 0.907–0.914 (target 0.90) ✅ |
| Coverage under moisture | Falls to **0.79** for plots with >2 Sentinel-2 soil pixels ⚠️ |
| Can a user notice? | **No.** Inputs and predictions look normal; a simple input flag misses it |
| Moisture-aware fix | Restores 0.94–0.99 coverage, but intervals are 1.42–1.70× wider |
| Smart lab sampling | Testing the 20% most uncertain plots removes **37–44%** of error (vs 20% at random) |

**Takeaway:** operational satellite Cu/Zn mapping needs moisture information at acquisition time, or must accept wider intervals.

### Coverage of 90% intervals under moisture

![Coverage under laboratory-derived moisture](docs/paper_report/figures/fig3_v2.png)

### Uncertainty-guided laboratory sampling

![Share of error removed by sampling the most uncertain plots](docs/paper_report/figures/fig6.png)

## Pipeline

```
PRISMA + Sentinel-2 spectra
        │
        ▼
Benchmark (15 models, grouped 5-fold CV × 3 repeats)
        │
        ▼
Selected model: in-fold Hype-Spectral (ExtraTrees, 5,000 trees)
        │
        ▼
Wet copies: MARMIT · Kubelka–Munk · laboratory transfer (4 soils)
        │
        ▼
Conformal intervals: Plain CV+ · σ̂-scaled CV+ · M1 · A7a · A7b
        │
        ▼
Coverage · width · interval score · Shapley attribution · sampling gain
```

## Repository structure

```
├── hv2bench/                 # main Python package
│   ├── hv2bench/
│   │   ├── cv.py             #   grouped, leakage-controlled cross-validation
│   │   ├── models_classical.py  # ExtraTrees, XGBoost, LightGBM, RF, SVR, ridge, PLSR
│   │   ├── models_deep.py    #   Mamba, BiGRU, SpectralFormer, S²Mamba, 1-D CNN, EDL
│   │   ├── simulate.py       #   moisture models (MARMIT, Kubelka–Munk)
│   │   ├── conformal.py      #   conformal interval methods (CV+, σ̂-scaled, Mondrian)
│   │   └── metrics.py        #   nMSE, R², RMSE, MAE, RPIQ
│   ├── scripts/              #   experiment runners (benchmark, conformal, A1–A7 analyses)
│   └── tests/                #   unit tests
├── scripts/                  # launchers, dataset downloaders, audits
├── docs/
│   ├── paper/                #   LaTeX drafts
│   └── paper_report/         #   verified numbers, tables and final figures
├── reports/                  # data audit, exploratory analyses, literature gap
├── runs/RUNS.md              # log of every experiment run
├── PREREGISTRATION.md        # registered analysis plan and outcomes
└── requirements.txt
```

## Reproducibility

- Every experiment is logged with its config, environment, command and exit status ([runs/RUNS.md](runs/RUNS.md)).
- All random seeds are fixed; results are reported as mean ± SD over 15 grouped folds.
- Unit tests: `pytest hv2bench/tests`

## Data

The data are **not included** in this repository (see [docs/DATA_LICENCES.md](docs/DATA_LICENCES.md)).

- **HYPERVIEW2** is available from [EOTDL](https://www.eotdl.com/datasets/HYPERVIEW2) under a noncommercial licence.
- **Lobell & Asner (2002) laboratory moisture spectra** were obtained with permission via the MARMIT repository and cannot be redistributed. Please request them from their owners.

## Tech stack

Python · PyTorch · scikit-learn · XGBoost · LightGBM · NumPy · SciPy · pandas · Matplotlib

## Acknowledgements

Thanks to S. Jacquemoud for access to the Lobell & Asner spectra, and to J. Nalepa and the HYPERVIEW2 organisers for the dataset.
