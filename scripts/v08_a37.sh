#!/usr/bin/env bash
# Amendment A3, item A3.7 (tag prereg-v1-a3): reliance analysis of the main model B. No fit.
#   bash scripts/v08_a37.sh pred       predictions of the 15 saved full B models under every zone permutation and
#                                      zone-wise wet copy (4 claiming workers; resumable: finished folds are skipped)
#   bash scripts/v08_a37.sh smoke      the analysis with PERMUTED labels, repeat 0 (code check)
#   bash scripts/v08_a37.sh reliance   A3.7 (a) permutation importance per zone, (b) zone-wise wet perturbation
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
OUT=results/v0.8/a3
SMOKE=results/v0.8/a3_smoke_analysis
SCRIPT=hv2bench/scripts/analysis_v08_a37.py
WHAT="A3.7 reliance analysis, main model B, Cu and Zn: permutation importance per spectral zone (10 permutations per zone and fold, within S2 group) and MARMIT wet perturbation of one zone at a time"
case "$1" in
  pred)
    for i in 1 2 3 4; do
      $PY scripts/run_hv2bench.py --name v08_a37_pred_w$i --purpose "A3.7: predictions of the saved full B models under zone permutations and zone-wise wet copies (no fit, no label); worker $i (claiming)" \
        --results $OUT -- $SCRIPT --stage pred --claim --out {out} \
        > $OUT/a37_pred_w$i.$(date +%Y%m%d_%H%M%S).out.txt 2>&1 &
      sleep 15
    done
    wait;;
  smoke)
    mkdir -p $SMOKE
    $PY scripts/run_hv2bench.py --name v08_a37_smoke_reliance --purpose "code check with PERMUTED labels, repeat 0 (no real result): $WHAT" \
      --results $SMOKE -- $SCRIPT --stage reliance --smoke --out {out} > $SMOKE/reliance.$(date +%Y%m%d_%H%M%S).out.txt 2>&1
    echo "smoke reliance exit $?";;
  reliance)
    $PY scripts/run_hv2bench.py --name v08_a37_reliance --purpose "$WHAT; 15 folds" --results $OUT -- $SCRIPT --stage reliance --out {out};;
  top3)
    mkdir -p $SMOKE
    $PY scripts/run_hv2bench.py --name v08_a37_smoke_top3 --purpose "code check on the PERMUTED-label reliance output (no real result): top-3 counts per zone" --results $SMOKE -- $SCRIPT --stage top3 --smoke --out {out} > $SMOKE/top3.$(date +%Y%m%d_%H%M%S).out.txt 2>&1
    echo "smoke top3 exit $?"
    $PY scripts/run_hv2bench.py --name v08_a37_top3 --purpose "A3.7 follow-up (descriptive, saved outputs only): folds in which a zone is among the top 3 under permutation importance, all plots and per S2 group, Cu and Zn" --results $OUT -- $SCRIPT --stage top3 --out {out};;
  *) echo "usage: bash scripts/v08_a37.sh pred|smoke|reliance|top3"; exit 2;;
esac
echo "stage $1 finished"
