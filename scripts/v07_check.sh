#!/usr/bin/env bash
# v0.7: run one saved-output analysis into a NEW timestamped results folder under the run logger (no refits).
# usage: bash scripts/v07_check.sh CONF conformal_groups "purpose text"
cd "$(dirname "$0")/.."
ts=$(date +%Y%m%d_%H%M%S)
PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe scripts/run_hv2bench.py --name "v07_$1" --purpose "$3" \
  --results "results/v0.7/$2/$ts" -- hv2bench/scripts/analysis_v07.py --check "$1" --out "{out}"
