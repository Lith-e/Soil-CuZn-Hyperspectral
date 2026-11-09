#!/usr/bin/env bash
# v0.6 preparation: run one check into a NEW timestamped results folder under the run logger.
# usage: bash scripts/v06_prep.sh A1 "purpose text"     (checks: A1 A2 A3 TESTS TIMING PILOT KM; then: summary)
cd "$(dirname "$0")/.."
declare -A F=([A1]=A1_group_mean_baseline [A2]=A2_between_within [A3]=A3_cuzn_error_bars [TESTS]=C_tests [TIMING]=C_timing [PILOT]=C_pilot_estimate [KM]=C_km_levels)
PY=.venv/Scripts/python.exe
export PYTHONIOENCODING=utf-8
if [ "$1" = summary ]; then
  $PY scripts/run_hv2bench.py --name v06_prep_summary --purpose "$2" -- hv2bench/scripts/prep_v06.py --check summary
  exit $?
fi
ts=$(date +%Y%m%d_%H%M%S)
$PY scripts/run_hv2bench.py --name "v06_prep_$1" --purpose "$2" --results "results/v0.6/prep/${F[$1]}/$ts" \
  -- hv2bench/scripts/prep_v06.py --check "$1" --out "{out}"
