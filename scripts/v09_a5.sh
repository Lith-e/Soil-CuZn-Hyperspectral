#!/usr/bin/env bash
# Amendment A5 (tag prereg-v1-a5): moisture-robust candidates F1 "no SWIR-1" and F2 "block PCA", Cu and Zn. Logged runs.
#   bash scripts/v09_a5.sh unit       unit tests of A5.6 (148 bands; 3 + 17 components) and of the analysis helpers
#   bash scripts/v09_a5.sh test       A5.6 equivalence: F1 with an EMPTY SWIR-1 set, r0f0 full, 5,000 trees; then the
#                                     comparison with B's saved unit (PASS / FAIL)
#   bash scripts/v09_a5.sh smoke      permuted-label check: fits (r0f0, full + 5 inner, F1 and F2, 200 trees) and both
#                                     analysis stages, into results/v0.9/a5_smoke (never used for the real analysis)
#   bash scripts/v09_a5.sh fit        the real fits: 180 units, 4 claiming workers (n_jobs 6, threading); needs PASS
#   bash scripts/v09_a5.sh analysis   rule (A5.2, A5.3) and secondary (A5.4) stages on the real units
# Finished units are skipped on restart (rerun the same command to resume). A STOP file in the output folder stops
# every worker before its next unit.
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
OUT=results/v0.9/a5
SMOKE=results/v0.9/a5_smoke
FIT=hv2bench/scripts/run_v09_a5.py
AN=hv2bench/scripts/analysis_v09_a5.py
COMMON="--data-dir data/HYPERVIEW2 --cache-dir data/features/hv2bench --n-jobs 6 --backend threading"
WHAT="A5 (prereg-v1-a5): F1 no SWIR-1 (148 bands) and F2 block PCA (3 + 17), Cu and Zn, 15 folds, full + 5 inner CV+ per fold"
mkdir -p $OUT
case "$1" in
  unit)
    $PY scripts/run_hv2bench.py --name v09_a5_unit_test --purpose "A5.6 unit tests (F1 148 bands, F2 3 + 17 components, guards, pre-v0.9 pickle, NB/Holm helpers, analysis code reproduces B's published A3 numbers); no fit" \
      --results $OUT/unit_test -- hv2bench/tests/test_a5.py;;
  test)
    $PY scripts/run_hv2bench.py --name v09_a5_equiv_fit --purpose "A5.6: F1 with an empty SWIR-1 set, repeat 0 fold 0 full fit (5,000 trees), to be compared with B's saved unit" \
      --results $OUT -- $FIT --stage test --out {out} $COMMON
    $PY scripts/run_hv2bench.py --name v09_a5_equiv_check --purpose "A5.6: compare F1 (empty SWIR-1 set) with B's saved r0f0 full unit, 12 conditions + 16 Lobell copies, tolerance 1e-9 mg/kg" \
      --results $OUT -- $FIT --stage check --out {out} $COMMON
    echo "check exit $?";;
  smoke)
    mkdir -p $SMOKE
    $PY scripts/run_hv2bench.py --name v09_a5_smoke_fit --purpose "permuted-label check (no real result): $WHAT; repeat 0 fold 0 only, 200 trees" \
      --results $SMOKE -- $FIT --stage fit --smoke --claim --hs-trees 200 --hs-rfe-trees 200 --out {out} $COMMON
    for st in rule secondary; do
      $PY scripts/run_hv2bench.py --name v09_a5_smoke_$st --purpose "permuted-label check (no real result): A5 analysis stage $st, repeat 0 fold 0" \
        --results $SMOKE -- $AN --stage $st --smoke --out {out} --units-dir $SMOKE
    done;;
  fit)
    for i in 1 2 3 4; do
      $PY scripts/run_hv2bench.py --name v09_a5_fit_w$i --purpose "$WHAT; worker $i (claiming, n_jobs 6)" \
        --results $OUT -- $FIT --stage fit --claim --out {out} $COMMON > $OUT/fit_w$i.$(date +%Y%m%d_%H%M%S).out.txt 2>&1 &
      sleep 20
    done
    wait;;
  analysis)
    for st in rule secondary; do
      $PY scripts/run_hv2bench.py --name v09_a5_$st --purpose "A5 analysis stage $st (prereg-v1-a5), 15 folds, saved units only" \
        --results $OUT -- $AN --stage $st --out {out} --units-dir $OUT
    done;;
  *) echo "usage: bash scripts/v09_a5.sh unit|test|smoke|fit|analysis"; exit 2;;
esac
echo "stage $1 finished"
