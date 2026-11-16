#!/usr/bin/env bash
# Amendment A6 (tag prereg-v1-a6): unused within-plot information, candidates G1 (S2 soil-pixel statistics) and G2
# (S2 non-soil context), Cu and Zn, full fits only, as observed only. Logged runs.
#   bash scripts/v09_a6.sh prep       extract the A6.1 columns from the raw S2 cubes into data/features/hv2bench (inputs only)
#   bash scripts/v09_a6.sh unit       unit tests (features, model option, rule logic, B reproduced)
#   bash scripts/v09_a6.sh test       A6.4: G1 and G2 with the new columns removed, r0f0 full, 5,000 trees; then the
#                                     comparison with B's saved unit (PASS / FAIL, tolerance 1e-9 mg/kg)
#   bash scripts/v09_a6.sh smoke      permuted-label check: fits (r0f0 full, G1 and G2, 200 trees) and the analysis stage,
#                                     into results/v0.9/a6_smoke (never used for the real analysis)
#   bash scripts/v09_a6.sh fit        the real fits: 30 units, 4 claiming workers (n_jobs 6, threading); needs PASS
#   bash scripts/v09_a6.sh analysis   rule stage (A6.2, A6.3) on the real units
# Finished units are skipped on restart (rerun the same command to resume). A STOP file in the output folder stops
# every worker before its next unit.
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
OUT=results/v0.9/a6
SMOKE=results/v0.9/a6_smoke
FIT=hv2bench/scripts/run_v09_a6.py
AN=hv2bench/scripts/analysis_v09_a6.py
COMMON="--data-dir data/HYPERVIEW2 --cache-dir data/features/hv2bench --n-jobs 6 --backend threading"
WHAT="A6 (prereg-v1-a6): G1 S2 soil-pixel SD/P25/P75 (+36) and G2 S2 non-soil mean + soil fraction (+13), Cu and Zn, 15 folds, full fits only, as observed"
mkdir -p $OUT
case "$1" in
  prep)
    $PY scripts/run_hv2bench.py --name v09_a6_prep --purpose "A6.1 features: S2 within-plot columns (G1 36, G2 13) from the raw S2 cubes, train and test, inputs only; checks" \
      -- hv2bench/scripts/prep_a6.py --data-dir data/HYPERVIEW2 --cache-dir data/features/hv2bench --out {out};;
  unit)
    $PY scripts/run_hv2bench.py --name v09_a6_unit_test --purpose "A6 unit tests (features vs raw files, model option = B with columns removed, guards, pre-A6 pickle, rule logic, B's A3.0 f reproduced); no fit" \
      --results $OUT/unit_test -- hv2bench/tests/test_a6.py;;
  test)
    $PY scripts/run_hv2bench.py --name v09_a6_equiv_fit --purpose "A6.4: G1 and G2 with the new columns removed, repeat 0 fold 0 full fits (5,000 trees), to be compared with B's saved unit" \
      --results $OUT -- $FIT --stage test --out {out} $COMMON
    $PY scripts/run_hv2bench.py --name v09_a6_equiv_check --purpose "A6.4: compare G1 and G2 (new columns removed) with B's saved r0f0 full unit, as observed, tolerance 1e-9 mg/kg" \
      --results $OUT -- $FIT --stage check --out {out} $COMMON
    echo "check exit $?";;
  smoke)
    mkdir -p $SMOKE
    $PY scripts/run_hv2bench.py --name v09_a6_smoke_fit --purpose "permuted-label check (no real result): $WHAT; repeat 0 fold 0 only, 200 trees" \
      --results $SMOKE -- $FIT --stage fit --smoke --claim --hs-trees 200 --hs-rfe-trees 200 --out {out} $COMMON
    $PY scripts/run_hv2bench.py --name v09_a6_smoke_rule --purpose "permuted-label check (no real result): A6 analysis stage rule, repeat 0 fold 0" \
      --results $SMOKE -- $AN --stage rule --smoke --out {out} --units-dir $SMOKE;;
  fit)
    for i in 1 2 3 4; do
      $PY scripts/run_hv2bench.py --name v09_a6_fit_w$i --purpose "$WHAT; worker $i (claiming, n_jobs 6)" \
        --results $OUT -- $FIT --stage fit --claim --out {out} $COMMON > $OUT/fit_w$i.$(date +%Y%m%d_%H%M%S).out.txt 2>&1 &
      sleep 20
    done
    wait;;
  analysis)
    $PY scripts/run_hv2bench.py --name v09_a6_rule --purpose "A6 analysis stage rule (prereg-v1-a6): A6.2 rule, A6.3 per S2 group, RFE new columns; 15 folds, saved units only" \
      --results $OUT -- $AN --stage rule --out {out} --units-dir $OUT;;
  *) echo "usage: bash scripts/v09_a6.sh prep|unit|test|smoke|fit|analysis"; exit 2;;
esac
echo "stage $1 finished"
