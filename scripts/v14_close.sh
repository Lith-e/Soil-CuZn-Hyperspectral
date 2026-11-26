#!/usr/bin/env bash
# v0.14-close: final Fig. 4, captions v2, LaTeX tables, report-v2 checks (hv2bench/scripts/close_v14.py). No new analysis.
# One logged run per item (runs/<timestamp>_v14_close_<item>/); outputs in results/v0.14/close/<TS>/<item>/ (TS = one block
# timestamp, given as the first argument). The script is copied into each output folder (by the script) and each run folder.
#   bash scripts/v14_close.sh <TS> mf4|captions|tables|report     one item
#   bash scripts/v14_close.sh <TS> all                             mf4, captions, tables (report needs PAPER_REPORT_v2.md)
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
TS="$1"; shift
[[ "$TS" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "usage: $0 <YYYYmmdd_HHMMSS> mf4|captions|tables|report|all"; exit 2; }
OUT=results/v0.14/close/$TS
declare -A WHAT=(
  [mf4]="v0.14-close Fig. 4 (M-F4): no display shift (true values), M1 on top (z-order, white edge, 80% size), reader-facing names in the legend; same data and checks as run 20261125_110238"
  [captions]="v0.14-close figure captions v2 (docs/paper_report/figure_captions_v2.md): reader-facing names, Fig. 3/4 text as given, every number re-read from its source"
  [tables]="v0.14-close LaTeX tables T-I, T-II, T-V, T-VI, S-ref, S-cond (IEEE, booktabs) with md twins and checks; .tex copied to docs/paper_report/tables/"
  [report]="v0.14-close checks of docs/paper_report/PAPER_REPORT_v2.md: abstract word count, numbers in changed passages, banned terms, v1 unchanged, diff"
)
run() {
  $PY scripts/run_hv2bench.py --name "v14_close_$1" --purpose "${WHAT[$1]}" --results "$OUT/$1" \
    -- hv2bench/scripts/close_v14.py --item "$1" --out {out} || return 1
  rd=$(ls -d runs/*_v14_close_"$1" | sort | tail -1)
  cp -n hv2bench/scripts/close_v14.py "$rd/"
}
case "$1" in
  all) for f in mf4 captions tables; do run $f || { echo "item $f failed"; exit 1; }; done;;
  mf4|captions|tables|report) run "$1";;
  *) echo "usage: $0 <TS> mf4|captions|tables|report|all"; exit 2;;
esac
