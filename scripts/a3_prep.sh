#!/usr/bin/env bash
# A3 preparation: run one label-free check into a NEW timestamped results folder under the run logger (no fits).
# usage: bash scripts/a3_prep.sh NSMI nsmi_bands "purpose text"
cd "$(dirname "$0")/.."
ts=$(date +%Y%m%d_%H%M%S)
PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe scripts/run_hv2bench.py --name "a3prep_$1" --purpose "$3" \
  --results "results/v0.8/prep/$2/$ts" -- hv2bench/scripts/prep_a3.py --check "$1" --out "{out}"
