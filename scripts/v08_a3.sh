#!/usr/bin/env bash
# Amendment A3 fits (tag prereg-v1-a3), Cu and Zn only, 4 claiming workers (n_jobs 6, threading).
#   bash scripts/v08_a3.sh test   exact-match test fits (A3.0 g), then the comparison with the saved units (PASS / FAIL)
#   bash scripts/v08_a3.sh fit    B refit (15 full + 75 inner) + A2 moisture table (A3.8a); needs tests/PASS.json
# Finished units are skipped on restart (rerun the same command to resume). A STOP file in results/v0.8/a3 stops
# every worker before its next unit.
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
OUT=results/v0.8/a3
mkdir -p $OUT
COMMON="--data-dir data/HYPERVIEW2 --cache-dir data/features/hv2bench --out {out} --n-jobs 6 --backend threading"
stage=$1
case "$stage" in
  test) what="A3.0 (g) exact-match test fits (Cu and Zn only vs saved six-element units)";;
  fit)  what="A3 fits (prereg-v1-a3): B refit (15 full + 75 inner CV+), A2 moisture table (aug_only, +CLR, +SG; 3 repeats), Cu and Zn only";;
  *) echo "usage: bash scripts/v08_a3.sh test|fit"; exit 2;;
esac
for i in 1 2 3 4; do
  $PY scripts/run_hv2bench.py --name v08_a3_${stage}_w$i --purpose "$what; worker $i (claiming, n_jobs 6)" \
    --results $OUT -- hv2bench/scripts/run_v08_a3.py --stage $stage --claim $COMMON \
    > $OUT/${stage}_w$i.$(date +%Y%m%d_%H%M%S).out.txt 2>&1 &
  sleep 20
done
wait
if [ "$stage" = "test" ]; then
  $PY scripts/run_hv2bench.py --name v08_a3_check --purpose "A3.0 (g): exact-match comparison of the test fits with the saved A2 units; measured Cu/Zn-only fit time and model size" \
    --results $OUT -- hv2bench/scripts/run_v08_a3.py --stage check $COMMON
  echo "check exit $?"
fi
echo "stage $stage finished"
