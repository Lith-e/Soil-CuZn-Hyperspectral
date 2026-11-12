#!/usr/bin/env bash
# Amendment A3 analyses from the saved B units and models (tag prereg-v1-a3). No fit.
#   bash scripts/v08_a3_analysis.sh calpred   predictions of the saved inner models on the A3.3 MARMIT calibration
#                                             copies (4 claiming workers; resumable: finished units are skipped)
#   bash scripts/v08_a3_analysis.sh tables|coverage|index|calib          one analysis stage, new folder each time
#   bash scripts/v08_a3_analysis.sh smoke     tables, coverage, calib with PERMUTED labels, repeat 0 (code check)
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
OUT=results/v0.8/a3
SMOKE=results/v0.8/a3_smoke_analysis
SCRIPT=hv2bench/scripts/analysis_v08_a3.py
declare -A WHAT=(
  [tables]="A3.0 (f) accuracy table (v0.4.1, A, B) and A3.8a moisture table under B, from saved units"
  [coverage]="A3.1 coverage under simulated moisture (four CV+ methods, calibrated on as-observed plots), main model B"
  [index]="A3.2 moisture index, simulated part: I_P (NINSOL), I_P2, I_S2 against known moisture (V1, V2); inputs only"
  [calib]="A3.3 moisture-aware calibration (MARMIT copies only, evaluated on Kubelka-Munk) and A3.4 flag, main model B"
)
stage=$1
case "$stage" in
  calpred)
    mkdir -p $OUT
    for i in 1 2 3 4; do
      $PY scripts/run_hv2bench.py --name v08_a3_calpred_w$i --purpose "A3.3: predictions of the saved inner B models on the MARMIT calibration copies (no fit, no label); worker $i (claiming)" \
        --results $OUT -- $SCRIPT --stage calpred --claim --out {out} \
        > $OUT/calpred_w$i.$(date +%Y%m%d_%H%M%S).out.txt 2>&1 &
      sleep 15
    done
    wait;;
  tables|coverage|index|calib)
    $PY scripts/run_hv2bench.py --name v08_a3_$stage --purpose "${WHAT[$stage]}" --results $OUT -- $SCRIPT --stage $stage --out {out};;
  smoke)
    mkdir -p $SMOKE
    for s in tables coverage calib; do
      $PY scripts/run_hv2bench.py --name v08_a3_smoke_$s --purpose "code check with PERMUTED labels, repeat 0 (no real result): ${WHAT[$s]}" \
        --results $SMOKE -- $SCRIPT --stage $s --smoke --out {out} > $SMOKE/$s.$(date +%Y%m%d_%H%M%S).out.txt 2>&1
      echo "smoke $s exit $?"
    done;;
  *) echo "usage: bash scripts/v08_a3_analysis.sh calpred|tables|coverage|index|calib|smoke"; exit 2;;
esac
echo "stage $stage finished"
