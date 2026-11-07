#!/usr/bin/env bash
# v0.5 Task 7: 4 claiming workers (n_jobs 6, threading), then analysis.
# kappa 0.5: no kappa non-inferior for both Cu and Zn in Task 6, so the lowest mean (Cu+Zn)/2 nMSE (variant a);
# kappa 0.5 and 1 tie (lambda = 1 in every fold), the smaller is used.
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
COMMON="--data-dir data/HYPERVIEW2 --cache-dir data/features/hv2bench --validation results/v0.5/validation --bottleneck results/v0.5/bottleneck --kappas 0.5 --out {out} --n-jobs 6 --backend threading"
for i in 1 2 3 4; do
  $PY scripts/run_hv2bench.py --name v05_robustness_w$i --purpose "v0.5 Task 7: robustness fits, worker $i (claiming, n_jobs 6)" \
    --results results/v0.5/robustness -- hv2bench/scripts/run_robustness_v05.py --stage fit --claim $COMMON \
    > results/v0.5/robustness/fit_w$i.out.txt 2>&1 &
  sleep 20
done
wait
$PY scripts/run_hv2bench.py --name v05_robustness_analyse --purpose "v0.5 Task 7: robustness deltas and hypotheses table" \
  --results results/v0.5/robustness -- hv2bench/scripts/run_robustness_v05.py --stage analyse $COMMON \
  > results/v0.5/robustness/analyse.out.txt 2>&1
echo "analyse exit $?"
