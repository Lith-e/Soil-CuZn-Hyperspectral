#!/usr/bin/env bash
# v0.6 inventories and A2.8 / A2.9 time estimates: one check into a NEW timestamped results folder under the run logger.
# usage: bash scripts/v06_inventory.sh OSSL "purpose text"     (checks: OSSL DS801 PLOT EST; then: summary)
cd "$(dirname "$0")/.."
declare -A F=([OSSL]=D_inventory_ossl [DS801]=D_inventory_ds801 [PLOT]=D_distributions [EST]=C_estimate_a28_a29)
PY=.venv/Scripts/python.exe
export PYTHONIOENCODING=utf-8
if [ "$1" = summary ]; then
  $PY scripts/run_hv2bench.py --name v06_inventory_summary --purpose "$2" -- hv2bench/scripts/inventory_v06.py --check summary
  exit $?
fi
ts=$(date +%Y%m%d_%H%M%S)
$PY scripts/run_hv2bench.py --name "v06_inventory_$1" --purpose "$2" --results "results/v0.6/prep/${F[$1]}/$ts" \
  -- hv2bench/scripts/inventory_v06.py --check "$1" --out "{out}" "${@:3}"
