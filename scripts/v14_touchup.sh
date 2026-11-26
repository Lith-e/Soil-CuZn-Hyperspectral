#!/usr/bin/env bash
# v0.14-touchup: T-VI without the Zn one-pixel row, PAPER_REPORT_v3 (abstract without group labels), Fig. 1 / Fig. 3 with the
# reader-facing method names (hv2bench/scripts/touchup_v14.py). No refit, no new analysis, no new prediction.
# One logged run per item (runs/<timestamp>_v14_touchup_<item>/); outputs in results/v0.14/touchup/<TS>/<item>/.
#   bash scripts/v14_touchup.sh <TS> tvi|abstract|mf1|mf3|all
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
TS="$1"; shift
[[ "$TS" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "usage: $0 <YYYYmmdd_HHMMSS> tvi|abstract|mf1|mf3|all"; exit 2; }
OUT=results/v0.14/touchup/$TS
declare -A WHAT=(
  [tvi]="v0.14-touchup T-VI_v2: v0.14-close T-VI without the Zn one-pixel row, footnote added; kept rows checked against condcov_summary.csv; .tex copied to docs/paper_report/tables/"
  [abstract]="v0.14-touchup docs/paper_report/PAPER_REPORT_v3.md: copy of v2 with the abstract changed only (no group labels); word count, numbers v2 = v3, re-read from sources"
  [mf1]="v0.14-touchup Fig. 1 (M-F1) with reader-facing method names; same data, layout, colours as run 20261125_104259; checks re-run"
  [mf3]="v0.14-touchup Fig. 3 (M-F3) with reader-facing method names in the legend; same data, layout, colours, markers as run 20261125_110234; checks re-run"
)
run() {
  $PY scripts/run_hv2bench.py --name "v14_touchup_$1" --purpose "${WHAT[$1]}" --results "$OUT/$1" \
    -- hv2bench/scripts/touchup_v14.py --item "$1" --out {out} || return 1
  rd=$(ls -d runs/*_v14_touchup_"$1" | sort | tail -1)
  cp -n hv2bench/scripts/touchup_v14.py "$rd/"
}
case "$1" in
  all) for f in tvi abstract mf1 mf3; do run $f || { echo "item $f failed"; exit 1; }; done;;
  tvi|abstract|mf1|mf3) run "$1";;
  *) echo "usage: $0 <TS> tvi|abstract|mf1|mf3|all"; exit 2;;
esac
