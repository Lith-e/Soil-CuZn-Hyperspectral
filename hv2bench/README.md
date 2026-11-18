# hv2bench: Phase-0 baseline benchmark for HYPERVIEW2 (Cu/Zn focus)

Reproducible baselines for soil B, Cu, Zn, Fe, S and Mn estimation on HYPERVIEW2. Every model is run
under the same repeated grouped cross-validation. Results are reported per element, for the six-element
HYPERVIEW score, and per plot-visibility group, with significance tests and robustness tests.

## Install

```
pip install numpy scipy pandas scikit-learn tabulate
pip install torch            # deep models only
pip install xgboost lightgbm # optional; picked up automatically if installed
```

Tested here with Python 3.13, scikit-learn 1.9, numpy 2.5. The deep models were not executed in the
build environment because PyTorch could not be installed there. Run the smoke test (step 0) on your
machine first.

## Data

Point `--data-dir` at the downloaded `HYPERVIEW2/` folder, which contains `train/`, `test/`,
`train_gt.csv` and `wavelengths.json`. Per-plot spectra are cached in `<data-dir>/../features_cache/`
on the first run.

- **Mask convention:** `mask == True` means *not soil*.
- **PRISMA policy:** with `--prisma-policy masked` (the default), each plot uses the mean of its soil
  pixels, falling back to the patch mean for the 31% of plots with no soil pixel. With `patch`, the
  patch mean is always used. That is what the winner did: its loader reads `arr.data`, which ignores
  the mask.
- **Bands removed:** for PRISMA, `audit` drops bands 99–107, 142–158 and 226–229 (median reflectance
  below 0.05). `winner` drops bands 97–114 and 144–169.

## Run order

```bash
# 0. Smoke test on synthetic data in the real file layout (2-5 min)
python tools/make_synthetic.py --out /tmp/hv2_synth/HYPERVIEW2 --wavelengths data/HYPERVIEW2/wavelengths.json --label-noise 0.1
python scripts/run_benchmark.py --data-dir /tmp/hv2_synth/HYPERVIEW2 --out /tmp/hv2_smoke \
    --models ridge et cnn1d s2mamba edl --inputs prisma+s2 --folds 3 --repeats 1 --epochs 20

# 1. Confirm the winner reproduction under ITS protocol (target 0.3959; Cu 0.5057, Zn 0.3433)
python scripts/reproduce_hypespectral.py --data-dir data/HYPERVIEW2 --out results/repro

# 2. Classical benchmark, leakage-free (5-fold x 3 repeats, grouped)
python scripts/run_benchmark.py --data-dir data/HYPERVIEW2 --out results/phase0_classical \
    --models hypespectral plsr ridge svr rf et hgb --inputs prisma s2 prisma+s2 air --robustness

# 3. Deep benchmark (GPU recommended)
python scripts/run_benchmark.py --data-dir data/HYPERVIEW2 --out results/phase0_deep \
    --models cnn1d rnn sformer s2mamba gmamba edl --inputs prisma prisma+s2 --robustness

# 4. Leakage check: the same models under random (ungrouped) folds and the winner's PRISMA policy
python scripts/run_benchmark.py --data-dir data/HYPERVIEW2 --out results/phase0_random --cv random --models et ridge
python scripts/run_benchmark.py --data-dir data/HYPERVIEW2 --out results/phase0_patch --prisma-policy patch --models et ridge

# 5. Tables and statistics (reference = winner, re-run leakage-free)
python scripts/summarize.py results/phase0_classical results/phase0_deep --ref hypespectral:prisma+s2
```

Runs can be resumed: every (model, inputs, repeat, fold) unit is saved in `<out>/parts/`. Add
`--tune 30` to give every classical model the same random-search budget, run in an inner grouped CV.

## Protocol

| Item | Setting |
|---|---|
| Splits | 5-fold × 3 repeats. Plots are grouped by identical label vectors (9 pairs) and identical PRISMA patch spectra, and groups never cross folds. Saved in `folds.csv`. |
| Preprocessing | Fitted inside each training fold: scalers, PCA, RFE, PLS components, target transforms, early-stopping split. |
| Targets | Linear, SVR and deep models use log for Cu, Zn, Fe and S, then z-scores. Tree models use raw targets, as the winner did. |
| Metrics | nMSE = MSE / MSE(training-fold mean) per element (challenge definition), the six-element score, RMSE, MAE, R² and RPIQ in mg/kg |
| Subsets | `vis_V0` (no PRISMA soil pixel); `vis_V1+` (one or more; V2 has under 30 plots, so it is merged by a rule fixed in advance); `s2_1px` (at most 2 S2 soil pixels, `n_soil_s2 <= 2`, `data.py:89`: 374 plots, 368 with one soil pixel and 6 with two) and `s2_full` (the other 1,502) |
| Statistics | Friedman test across configurations. Each configuration is compared with the reference by Wilcoxon signed-rank and by the Nadeau–Bengio corrected resampled t-test, with Holm adjustment. |
| Robustness | On repeat 0: random PRISMA band removal (10–50%), blocks removed (red-edge, SWIR1, clay window), Gaussian noise, ±10% brightness. Removed bands are re-filled by interpolation over wavelength. |
| Reproducibility | Fixed seeds, `config.json`, `env.json`, fold-level predictions, runtimes |

## Models

| Name | What it is | Source |
|---|---|---|
| `hypespectral` | HYPERVIEW2 winner: per-element ExtraTrees on PCA20(PRISMA) + PCA12(S2) + chosen raw bands, with RFE and the winner's tuned hyperparameters | a-banze/hyperview2_hype-spectral |
| `plsr` | PLS regression; the number of components is chosen by inner grouped CV | chemometrics standard |
| `ridge` | Ridge regression with the alpha path | |
| `svr` | RBF SVR, one per element | |
| `rf`, `et`, `hgb` (+`xgb`, `lgbm`) | Tree ensembles, one per element | |
| `cnn1d` | Multitask 1D-CNN with per-task ECA | Zhao et al. 2023 [4] |
| `rnn` | Bidirectional GRU over bands | RNNPlus [9] |
| `sformer` | Group-wise band tokens + Transformer | SpectralFormer (Hong et al. 2022) |
| `s2mamba` | Bidirectional spectral selective-SSM scan | S²Mamba BSS branch (Wang et al. 2025) |
| `gmamba` | Intra/inter-group spectral Mamba | improved MambaHSI [3] |
| `edl` | Multi-order aggregation + deep evidential regression head | HyperEDL [5] + Amini et al. 2020 |

Spatial modules (S²Mamba patch scanning, MSGTN superpixels, HyperEDL spatial branches) are omitted
because a PRISMA plot covers only 0–2 pixels. The paper should report this as a finding.

## Outputs (`<out>/`)

`fold_metrics.csv`, `predictions.csv`, `robustness.csv`, `runtime.csv`, `folds.csv`, `config.json`,
`env.json`; after summarize: `summary.md`, `leaderboard.csv`, `stats.csv`, `visibility.csv`,
`robustness_delta.csv`.
