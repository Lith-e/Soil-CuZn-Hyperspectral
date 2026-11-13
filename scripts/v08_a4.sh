#!/usr/bin/env bash
# A4, exploratory (tag prereg-v1-a4): Shapley attribution of the whole-spectrum moisture effect of B over six band groups. No fit.
#   bash scripts/v08_a4.sh test      unit test of the Shapley formula on synthetic games (logged run)
#   bash scripts/v08_a4.sh pred      predictions of the 15 saved full B models for every coalition (4 claiming workers;
#                                    resumable: finished folds are skipped; no label)
#   bash scripts/v08_a4.sh smoke     the analysis with PERMUTED labels, repeat 0 (code check)
#   bash scripts/v08_a4.sh shapley   Shapley values, shares and checks, 15 folds
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
OUT=results/v0.8/a4
SMOKE=results/v0.8/a4_smoke_analysis
SCRIPT=hv2bench/scripts/analysis_v08_a4.py
WHAT="A4 (exploratory): exact Shapley attribution of the whole-spectrum change in nMSE of B over six band groups (VIS, NIR, SWIR-1, SWIR-2, S2-VNIR, S2-SWIR); MARMIT m4 and Lobell-transfer 23 vol%; Cu and Zn; all plots and per S2 group"
mkdir -p $OUT
case "$1" in
  test)
    $PY scripts/run_hv2bench.py --name v08_a4_unit_test --purpose "A4: unit test of the exact Shapley formula on synthetic games (no data, no model, no label)" \
      --results $OUT/unit_test -- hv2bench/tests/test_a4_shapley.py;;
  pred)
    for i in 1 2 3 4; do
      $PY scripts/run_hv2bench.py --name v08_a4_pred_w$i --purpose "A4: predictions of the saved full B models for all coalitions of six band groups, MARMIT m4 and Lobell-transfer 23 vol% (no fit, no label); worker $i (claiming)" \
        --results $OUT -- $SCRIPT --stage pred --claim --out {out} > $OUT/pred_w$i.$(date +%Y%m%d_%H%M%S).out.txt 2>&1 &
      sleep 15
    done
    wait;;
  smoke)
    mkdir -p $SMOKE
    $PY scripts/run_hv2bench.py --name v08_a4_smoke_shapley --purpose "code check with PERMUTED labels, repeat 0 (no real result): $WHAT" \
      --results $SMOKE -- $SCRIPT --stage shapley --smoke --out {out} > $SMOKE/shapley.$(date +%Y%m%d_%H%M%S).out.txt 2>&1
    echo "smoke shapley exit $?";;
  shapley)
    $PY scripts/run_hv2bench.py --name v08_a4_shapley --purpose "$WHAT; 15 folds" --results $OUT -- $SCRIPT --stage shapley --out {out};;
  *) echo "usage: bash scripts/v08_a4.sh test|pred|smoke|shapley"; exit 2;;
esac
echo "stage $1 finished"
