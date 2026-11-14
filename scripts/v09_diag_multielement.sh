#!/usr/bin/env bash
# UNREGISTERED, EXPLORATORY DIAGNOSTIC (not in PREREGISTRATION.md): could B, Fe, S, Mn help predict Cu and Zn?
# Label correlations; oracle ExtraTrees on the true labels of the other four elements (15 outer folds); residuals
# of the main model B against the saved six-element predictions. No refit of B, no threshold or method change.
#   bash scripts/v09_diag_multielement.sh smoke   code check with PERMUTED labels, repeat 0 (no real result)
#   bash scripts/v09_diag_multielement.sh run     the diagnostic
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
OUT=results/v0.9/diag_multielement
SMOKE=results/v0.9/diag_multielement_smoke
SCRIPT=hv2bench/scripts/diag_multielement.py
WHAT="UNREGISTERED, EXPLORATORY DIAGNOSTIC: could B, Fe, S, Mn help predict Cu and Zn? (1) label correlations, all plots and by S2 group; (2) oracle ExtraTrees (500 trees, random_state 1) on the TRUE labels of B, Fe, S, Mn, 15 outer folds; (3) residuals of B (saved units) against the predicted B, Fe, S, Mn of the saved six-element units; no refit of B"
case "$1" in
  smoke)
    mkdir -p $SMOKE
    $PY scripts/run_hv2bench.py --name v09_diag_multielement_smoke --purpose "code check with PERMUTED labels, repeat 0 (no real result): $WHAT" \
      --results $SMOKE -- $SCRIPT --smoke --out {out};;
  run)
    mkdir -p $OUT
    $PY scripts/run_hv2bench.py --name v09_diag_multielement --purpose "$WHAT" --results $OUT -- $SCRIPT --out {out};;
  *) echo "usage: bash scripts/v09_diag_multielement.sh smoke|run"; exit 2;;
esac
echo "diag_multielement $1 finished (exit $?)"
