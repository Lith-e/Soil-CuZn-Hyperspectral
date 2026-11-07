#!/usr/bin/env bash
# v0.5 Task 6 (user-approved 2026-11-07): 3 claiming workers (n_jobs 6, threading), then assembly.
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
COMMON="--data-dir data/HYPERVIEW2 --cache-dir data/features/hv2bench --validation results/v0.5/validation --out {out} --n-jobs 6 --backend threading"
for i in 1 2 3; do
  $PY scripts/run_hv2bench.py --name v05_bottleneck_w$i --purpose "v0.5 Task 6: bottleneck fits, worker $i (claiming, n_jobs 6)" \
    --results results/v0.5/bottleneck -- hv2bench/scripts/run_bottleneck.py --stage fit --claim $COMMON \
    > results/v0.5/bottleneck/fit_w$i.out.txt 2>&1 &
  sleep 20
done
wait
$PY scripts/run_hv2bench.py --name v05_bottleneck_assemble --purpose "v0.5 Task 6: assemble bottleneck accuracy, shares, permutation check" \
  --results results/v0.5/bottleneck -- hv2bench/scripts/run_bottleneck.py --stage assemble $COMMON \
  > results/v0.5/bottleneck/assemble.out.txt 2>&1
echo "assemble exit $?"
