#!/usr/bin/env bash
# v0.5.3 Part A: run one check into a NEW timestamped results folder under the run logger.
# usage: bash scripts/v053_check.sh A1 A1_group_mean_baseline "purpose text"
cd "$(dirname "$0")/.."
ts=$(date +%Y%m%d_%H%M%S)
PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe scripts/run_hv2bench.py --name "v053_$1" --purpose "$3" \
  --results "results/v0.5.3/$2/$ts" -- hv2bench/scripts/checks_v053.py --check "$1" --out "{out}"
