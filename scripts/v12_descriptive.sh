#!/usr/bin/env bash
# v0.12: post-hoc descriptive reporting (hv2bench/scripts/descriptive_v12.py). No refit, no rule, no threshold.
# One logged run per stage (runs/<timestamp>_v12_<stage>/); outputs in results/v0.12/<stage>/<timestamp>/.
#   bash scripts/v12_descriptive.sh testpred|shift|metrics|condcov|tradeoff
# testpred is resumable (one file per model in results/v0.12/testpred/units).
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
declare -A WHAT=(
  [testpred]="Step 3, post-hoc descriptive: inference on the 1,888 unlabelled test plots with B's 15 saved outer models (no refit), re-prediction check on saved held-out plots"
  [shift]="Step 3, post-hoc descriptive: label-free covariate-shift comparison of I_S2, sigma-hat and predictions, train vs test vs wet copies, by S2 group"
  [metrics]="Step 4, post-hoc descriptive: R2, RMSE, RPIQ and nMSE for the M-T1 rows from saved out-of-fold predictions, with nMSE check against M-T1"
  [condcov]="Step 5, post-hoc descriptive: 90% coverage and width by sigma-hat and predicted-value quintile, as-observed plots, 4 methods"
  [tradeoff]="Step 6, post-hoc descriptive: A7a and A7b vs reference, coverage difference, width and interval-score ratios with plot-bootstrap CIs; M-F4 effect-size data and figure"
)
case "$1" in
  testpred|shift|metrics|condcov|tradeoff)
    mkdir -p "results/v0.12/$1"
    $PY scripts/run_hv2bench.py --name "v12_$1" --purpose "${WHAT[$1]}" --results "results/v0.12/$1" \
      -- hv2bench/scripts/descriptive_v12.py --stage "$1" --out {out};;
  *) echo "usage: $0 testpred|shift|metrics|condcov|tradeoff"; exit 2;;
esac
