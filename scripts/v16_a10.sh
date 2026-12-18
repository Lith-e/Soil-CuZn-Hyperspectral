#!/usr/bin/env bash
# v0.16-a10reg (18 Dec 2026): Amendment A10 (tag prereg-v1-a10) unit tests, permuted-label smoke, R2 timing, fold export.
# No A10 coverage, width, score or detection number in this block.
#   bash scripts/v16_a10.sh <TS> test     unit tests (a)-(g)                                -> results/v0.16/a10reg/<TS>/unit_test
#   bash scripts/v16_a10.sh <TS> timing   R2 predictions of ONE inner model (r0f0k0), timed  -> results/v0.16/a10 (resumable store)
#   bash scripts/v16_a10.sh <TS> asmoke   analysis_v16_a10 R1-R7, labels permuted, repeat 0 -> results/v0.16/a10/smoke/<TS>
#   bash scripts/v16_a10.sh <TS> folds    fold_indices.csv (+ copy to docs/)                -> results/v0.16/a10reg/<TS>/folds
# NOT run in this block: the full R2 prediction run (run_v16_a10.py, 75 units) and the real analysis.
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
TS="$1"; shift
[[ "$TS" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "usage: $0 <YYYYmmdd_HHMMSS> test|timing|asmoke|folds"; exit 2; }
OUT=results/v0.16/a10reg/$TS
keep() { rd=$(ls -d runs/*_"$1" | sort | tail -1); for f in "${@:2}"; do cp -n "$f" "$rd/"; done; }
case "$1" in
  test)
    $PY scripts/run_hv2bench.py --name v16_a10_unit_test --purpose "A10 unit tests (a)-(g): (a) A7 intervals + cell summary reproduced, (b) label-only interval, (c) R3 calibration set + reduction to reference, (d) R2 SWIR-only K-M copies, (e) detector, (f) R7 band rule, (g) R5 budget curve; no A10 output" \
      --results $OUT/unit_test -- hv2bench/tests/test_a10.py --out {out} && keep v16_a10_unit_test hv2bench/tests/test_a10.py;;
  timing)
    $PY scripts/run_hv2bench.py --name v16_a10_r2_timing --purpose "A10 R2 timing: SWIR-only K-M k1-k4 predictions of ONE saved inner model (B__r0f0__inner0, 375 test plots) with the as-observed reload check; prediction file kept in the resumable store; no coverage" \
      --results results/v0.16/a10 -- hv2bench/scripts/run_v16_a10.py --out {out} --units r0f0k0 --workers 1 && \
      keep v16_a10_r2_timing hv2bench/scripts/run_v16_a10.py;;
  asmoke)
    $PY scripts/run_hv2bench.py --name v16_a10_analysis_smoke --purpose "A10 analysis permuted-label smoke (labels permuted, default_rng(12345), repeat 0; R2 stand-in = saved full-spectrum K-M): code check only, numbers mean nothing" \
      --results results/v0.16/a10/smoke/$TS -- hv2bench/scripts/analysis_v16_a10.py --out {out} --smoke && \
      keep v16_a10_analysis_smoke hv2bench/scripts/analysis_v16_a10.py;;
  folds)
    $PY scripts/run_hv2bench.py --name v16_fold_export --purpose "fold_indices.csv (sample_index, repeat, fold) from cv.repeated_folds, checked against the saved B units (15 folds, full + 5 inner); copied to docs/fold_indices.csv" \
      --results $OUT/folds -- hv2bench/scripts/export_folds_v16.py --out {out} --docs docs/fold_indices.csv && \
      keep v16_fold_export hv2bench/scripts/export_folds_v16.py;;
  r2)   # v0.16-a10run
    $PY scripts/run_hv2bench.py --name v16_a10_r2 --purpose "A10 R2: SWIR-only K-M (>= 1273 nm) k1-k4 predictions of the 75 saved inner models, 4 workers, as-observed reload check <= 1e-12; resumes (r0f0k0 from the timing run kept)" \
      --results results/v0.16/a10 -- hv2bench/scripts/run_v16_a10.py --out {out} --workers 4 && \
      keep v16_a10_r2 hv2bench/scripts/run_v16_a10.py;;
  analysis)   # v0.16-a10run: parts in the order R1, R3, R4, R2, R5, R6, R7
    $PY scripts/run_hv2bench.py --name v16_a10_analysis --purpose "A10 analysis R1, R3, R4, R2, R5, R6, R7 (tag prereg-v1-a10), real labels, 3 repeats; every table .csv + .md" \
      --results results/v0.16/a10/$TS -- hv2bench/scripts/analysis_v16_a10.py --out {out} --parts r1,r3,r4,r2,r5,r6,r7 && \
      keep v16_a10_analysis hv2bench/scripts/analysis_v16_a10.py;;
  *) echo "usage: $0 <TS> test|timing|asmoke|folds|r2|analysis"; exit 2;;
esac
