#!/usr/bin/env bash
# v0.14-tableI: extended Table I (benchmark + accuracy), MAE, Cu rounding floor, manuscript-number checks, cross-sensor
# search (hv2bench/scripts/tablei_v14.py). No refit, no new prediction, no tuning, no bootstrap: saved files only.
# One logged run per item (runs/<timestamp>_v14_tableI_<item>/); outputs in results/v0.14/tableI/<TS>/<item>/.
#   bash scripts/v14_tableI.sh <TS> mae|floor|bench|acc|verify|xsensor|all
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
TS="$1"; shift
[[ "$TS" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "usage: $0 <YYYYmmdd_HHMMSS> mae|floor|bench|acc|verify|xsensor|all"; exit 2; }
OUT=results/v0.14/tableI/$TS
declare -A WHAT=(
  [mae]="v0.14-tableI MAE (mg/kg): Phase 0 per-fold MAE of the 15 Table 1 configurations (fold_metrics.csv, checked against saved predictions) and model B from saved out-of-fold predictions (fold and pooled); RMSE/R2/nMSE/RPIQ recomputed = metrics_summary.csv"
  [floor]="v0.14-tableI rounding floor of the Cu and Zn labels (train_gt.csv): step, share on the step, step/sqrt(12) and step/4 vs model B's pooled RMSE and MAE"
  [bench]="v0.14-tableI Table I panel (a) T-I_benchmark_v2 (15 configurations + original protocol + model B; nMSE, MAE, score, Friedman rank, marks) with checks; .tex/.md copied to docs/paper_report/tables/"
  [acc]="v0.14-tableI Table I panel (b) T-I_accuracy_v2 (model B: R2, RMSE, MAE, RPIQ, nMSE by S2 group, Cu rounding floor) and T-I_combined (a)+(b), with checks; .tex/.md copied to docs/paper_report/tables/"
  [verify]="v0.14-tableI read-only check of the manuscript numbers against saved sources (verify_v2_numbers.md)"
  [xsensor]="v0.14-tableI read-only search of the records for a cross-sensor test (run or not run)"
)
run() {
  $PY scripts/run_hv2bench.py --name "v14_tableI_$1" --purpose "${WHAT[$1]}" --results "$OUT/$1" \
    -- hv2bench/scripts/tablei_v14.py --item "$1" --out {out} || return 1
  rd=$(ls -d runs/*_v14_tableI_"$1" | sort | tail -1)
  cp -n hv2bench/scripts/tablei_v14.py "$rd/"
}
case "$1" in
  all) for f in mae floor bench acc verify xsensor; do run $f || { echo "item $f failed"; exit 1; }; done;;
  mae|floor|bench|acc|verify|xsensor) run "$1";;
  *) echo "usage: $0 <TS> mae|floor|bench|acc|verify|xsensor|all"; exit 2;;
esac
