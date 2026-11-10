#!/usr/bin/env bash
# Amendment A2 runs (tag prereg-v1-a2): 4 claiming workers (n_jobs 6, threading), then the analysis.
# Units are claimed in order: A2.3 zero-band ablation (grouped 5x3) -> A2.5 pilot (3 variants + 3 baseline refits,
# repeat 0) -> A2.8 learning curve (fractions 0.2-0.8; 1.0 reuses the A2.3 repeat-0 units). Finished units are
# skipped on restart (rerun this script to resume). The full run (A2.6) is NOT part of this script.
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
OUT=results/v0.6/a2
mkdir -p $OUT
COMMON="--data-dir data/HYPERVIEW2 --cache-dir data/features/hv2bench --out {out} --n-jobs 6 --backend threading"
for i in 1 2 3 4; do
  $PY scripts/run_hv2bench.py --name v06_a2_fit_w$i --purpose "A2 runs (prereg-v1-a2): A2.3 ablation, A2.5 pilot, A2.8 curve; worker $i (claiming, n_jobs 6)" \
    --results $OUT -- hv2bench/scripts/run_v06_a2.py --stage fit --claim $COMMON \
    > $OUT/fit_w$i.out.txt 2>&1 &
  sleep 20
done
wait
$PY scripts/run_hv2bench.py --name v06_a2_analyse --purpose "A2 runs: A2.3 decision, A2.5 pilot verdict, A2.8 learning curve" \
  --results $OUT -- hv2bench/scripts/run_v06_a2.py --stage analyse $COMMON \
  > $OUT/analyse.out.txt 2>&1
echo "analyse exit $?"
