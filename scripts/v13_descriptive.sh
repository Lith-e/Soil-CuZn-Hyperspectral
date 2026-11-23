#!/usr/bin/env bash
# v0.13: post-hoc descriptive warning-flag analysis and under-covered bins (hv2bench/scripts/flags_v13.py).
# No refit, no new prediction, one rule, no tuning. One logged run per stage; outputs in results/v0.13/<stage>/<timestamp>/.
#   bash scripts/v13_descriptive.sh flags_smoke|flags|bins
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
case "$1" in
  flags_smoke)
    mkdir -p results/v0.13/flags_smoke
    $PY scripts/run_hv2bench.py --name v13_flags_smoke --purpose "v0.13 step 2: permuted-label code check of the warning-flag analysis; no real result" \
      --results results/v0.13/flags_smoke -- hv2bench/scripts/flags_v13.py --stage flags --smoke --out {out};;
  flags)
    mkdir -p results/v0.13/flags
    $PY scripts/run_hv2bench.py --name v13_flags --purpose "v0.13 step 2, post-hoc descriptive: one warning-flag rule (I_S2 or sigma-hat above the real-plot P99), flag rates per moisture level and coverage inside/outside the real range and flagged/unflagged; no refit, no tuning" \
      --results results/v0.13/flags -- hv2bench/scripts/flags_v13.py --stage flags --out {out};;
  bins)
    mkdir -p results/v0.13/bins
    $PY scripts/run_hv2bench.py --name v13_bins --purpose "v0.13 step 3, post-hoc descriptive: under-covered conditional-coverage bins read from run 20261121_140944_v12_condcov; nothing recomputed" \
      --results results/v0.13/bins -- hv2bench/scripts/flags_v13.py --stage bins --out {out};;
  refcheck_smoke)
    mkdir -p results/v0.13/refcheck_smoke
    $PY scripts/run_hv2bench.py --name v13_refcheck_smoke --purpose "v0.13 read-only reference check by moisture level: permuted-label code check; no real result" \
      --results results/v0.13/refcheck_smoke -- hv2bench/scripts/refcheck_v13.py --smoke --out {out};;
  refcheck)
    mkdir -p results/v0.13/refcheck
    $PY scripts/run_hv2bench.py --name v13_refcheck --purpose "v0.13 read-only, post-hoc descriptive: reference method at 90% per S2 group x element x copy type x moisture level, with the 5 Table A bins; no refit, no new prediction" \
      --results results/v0.13/refcheck -- hv2bench/scripts/refcheck_v13.py --out {out};;
  *) echo "usage: $0 flags_smoke|flags|bins|refcheck_smoke|refcheck"; exit 2;;
esac
