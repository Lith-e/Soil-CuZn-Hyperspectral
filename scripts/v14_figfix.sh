#!/usr/bin/env bash
# v0.14-figfix: the six main-text figures re-drawn from saved files (hv2bench/scripts/figfix_v14.py). Plotting only.
# One logged run per figure (runs/<timestamp>_v14_figfix_<fig>/); outputs in results/v0.14/figfix/<TS>/<fig>/ (TS = one
# block timestamp, given as the first argument). The plotting script is copied into each output folder (by the script)
# and into each run folder (here, after the run).
#   bash scripts/v14_figfix.sh <TS> mf1|mf2|mf3|mf4|mf5|mf6     one figure
#   bash scripts/v14_figfix.sh <TS> all                          all six
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
TS="$1"; shift
[[ "$TS" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "usage: $0 <YYYYmmdd_HHMMSS> mf1..mf6|all"; exit 2; }
OUT=results/v0.14/figfix/$TS
declare -A WHAT=(
  [mf1]="v0.14-figfix M-F1 overview (design figure): new interval and output boxes, plain-topic pre-registration strip with a separate post-hoc segment, no tag names; writes prereg_tags.md"
  [mf2]="v0.14-figfix M-F2 spectra: panels (a)-(d) relabelled, 'as observed', panel (c) = 4 transfer levels of soil 3 (fixed rule); copies read from the saved npz of run 20261119_231305 (not regenerated); plot 1141"
  [mf3]="v0.14-figfix M-F3 hero: as-observed point per method, held-out fold min-max bars, 0.90 target in every panel; saved A7 outputs only"
  [mf4]="v0.14-figfix M-F4 trade-off: saved effect sizes + M1 (fold mean, fold min-max) after the reference consistency check (<= 1e-9)"
  [mf5]="v0.14-figfix M-F5 I_S2 quintiles: new x label, one 0.90 line per panel (no grid), black/grey S2 groups"
  [mf6]="v0.14-figfix M-F6 sampling budget: x label not clipped, legend below the panels, non-method colour for sigma-hat"
)
run() {
  $PY scripts/run_hv2bench.py --name "v14_figfix_$1" --purpose "${WHAT[$1]}" --results "$OUT/$1" \
    -- hv2bench/scripts/figfix_v14.py --fig "$1" --out {out} || return 1
  rd=$(ls -d runs/*_v14_figfix_"$1" | sort | tail -1)
  cp -n hv2bench/scripts/figfix_v14.py "$rd/"
}
case "$1" in
  all) for f in mf1 mf2 mf3 mf4 mf5 mf6; do run $f || { echo "figure $f failed"; exit 1; }; done;;
  mf1|mf2|mf3|mf4|mf5|mf6) run "$1";;
  *) echo "usage: $0 <TS> mf1..mf6|all"; exit 2;;
esac
