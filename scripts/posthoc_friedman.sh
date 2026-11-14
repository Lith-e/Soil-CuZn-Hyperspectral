#!/usr/bin/env bash
# POST-HOC, NOT REGISTERED: Friedman test on the final 15-model Phase-0 benchmark (T1), from the saved fold-level
# nMSE only. No fit, no prediction, no label file.
#   bash scripts/posthoc_friedman.sh
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
$PY scripts/run_hv2bench.py --name posthoc_friedman_phase0 \
  --purpose "POST-HOC, NOT REGISTERED: Friedman test on the final 15-model benchmark (T1 of 20261031_150634_phase0_final), saved fold-level nMSE only (score, Cu, Zn; 15 folds); no fit, no prediction, no label file" \
  -- hv2bench/scripts/posthoc_friedman.py --final runs/20261031_150634_phase0_final --out {out}
echo "friedman finished"
