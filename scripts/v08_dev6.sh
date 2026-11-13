#!/usr/bin/env bash
# Deviation 6 check (A3 outcome, part 2): compare the re-runs of 13 Nov 2026 (committed code, saved predictions only)
# with the original outputs of the budget curve, the A3.5 analyses and the A3.7 top-3 table. No model, no label.
#   bash scripts/v08_dev6.sh
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
A=results/v0.8/a3/analysis
OUT=results/v0.8/dev6
mkdir -p $OUT
$PY scripts/run_hv2bench.py --name v08_dev6_compare \
  --purpose "deviation 6 check: file-by-file comparison of the re-runs from the committed code with the original outputs (budget, lobfit, lobell, top3); no model, no label" \
  --results $OUT -- hv2bench/scripts/compare_outputs.py \
  --pair budget=$A/budget/20261113_094430::$A/budget/20261113_173036 \
  --pair lobfit=$A/lobfit/20261113_094438::$A/lobfit/20261113_173046 \
  --pair lobell=$A/lobell/20261113_095915::$A/lobell/20261113_173101 \
  --pair top3=$A/top3/20261113_111513::$A/top3/20261113_173418 \
  --out {out}
echo "comparison finished"
