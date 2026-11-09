#!/usr/bin/env bash
# v0.5.2: run one check into a NEW timestamped results folder under the run logger.
# usage: bash scripts/v052_check.sh C1 C1_metadata "purpose text"
cd "$(dirname "$0")/.."
ts=$(date +%Y%m%d_%H%M%S)
PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe scripts/run_hv2bench.py --name "v052_$1" --purpose "$3" \
  --results "results/v0.5.2/checks/$2/$ts" -- hv2bench/scripts/checks_v052.py --check "$1" --out "{out}"
