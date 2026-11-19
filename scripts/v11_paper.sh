#!/usr/bin/env bash
# v0.11 writing phase: main-text tables and figures from saved outputs only (hv2bench/scripts/paper_v11.py).
# One logged run per stage (runs/<timestamp>_v11_paper_<stage>/); outputs in results/v0.11/paper/<stage>/<timestamp>/.
#   bash scripts/v11_paper.sh mt1|mt2|mt3|mt4|mf1|mf2|mf3|mf4|mf5   one stage
#   bash scripts/v11_paper.sh all                                    all nine, in that order
# mf2 loads one saved B model (r0, the chosen plot's fold) for the re-prediction check (<= 1e-12 mg/kg, else STOP).
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
OUT=results/v0.11/paper
mkdir -p $OUT
declare -A WHAT=(
  [mt1]="M-T1 benchmark, condensed: phase-0 T1 + Friedman ranks + model B row (saved outputs only)"
  [mt2]="M-T2 coverage under moisture, 6 methods x element x S2 group, from the A7 report 20261119_103419 and pass map (saved outputs only)"
  [mt3]="M-T3 registered improvement attempts and ceiling tests, one row each, verdicts checked against PREREGISTRATION.md (saved outputs only)"
  [mt4]="M-T4 A4 Shapley split, condensed: shares by band group, Cu and Zn, MARMIT m4 and Lobell 23 vol%, groups with share >= 10% in any column (saved outputs only)"
  [mf1]="M-F1 overview diagram (design figure, no data; tag names and dates from git)"
  [mf2]="M-F2 dry vs wet spectra: wet copies regenerated from saved transform/fit parameters (figure only), re-predicted with B r0 and matched to the saved predictions <= 1e-12; panel b MARMIT fit error"
  [mf3]="M-F3 hero restyled at IEEE width: data and aggregation of analysis_v10_a7.hero, colours and markers as M-F4 (saved outputs only)"
  [mf4]="M-F4 coverage vs relative width, held-out soil, 6 methods x 4 cells (saved A7 fold table)"
  [mf5]="M-F5 reference coverage by I_S2 quintile per S2 group (saved A7.7 secondary table)"
)
run() {
  $PY scripts/run_hv2bench.py --name "v11_paper_$1" --purpose "${WHAT[$1]}" --results $OUT \
    -- hv2bench/scripts/paper_v11.py --stage "$1" --out {out}
}
case "$1" in
  all) for s in mt1 mt2 mt3 mt4 mf1 mf2 mf3 mf4 mf5; do run $s || { echo "stage $s failed"; exit 1; }; done;;
  mt1|mt2|mt3|mt4|mf1|mf2|mf3|mf4|mf5) run "$1";;
  *) echo "usage: $0 mt1|mt2|mt3|mt4|mf1|mf2|mf3|mf4|mf5|all"; exit 2;;
esac
