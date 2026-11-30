#!/usr/bin/env bash
# v0.14-figfix2 (30 Nov 2026): label fixes for main-text Figs. 1, 2, 4 (and 3) (hv2bench/scripts/figfix2_v14.py).
# Plotting only: no refit, no new analysis, no bootstrap, no new prediction, no new moisture copy.
# One logged run per figure (runs/<timestamp>_v14_figfix2_<fig>/); outputs in results/v0.14/figfix2/<TS>/<fig>/.
#   bash scripts/v14_figfix2.sh <TS> mf1|mf2|mf3|mf4|all
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
TS="$1"; shift
[[ "$TS" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "usage: $0 <YYYYmmdd_HHMMSS> mf1|mf2|mf3|mf4|all"; exit 2; }
OUT=results/v0.14/figfix2/$TS
declare -A WHAT=(
  [mf1]="v0.14-figfix2 Fig. 1: 'Model B' box -> 'Analysis model', '15-configuration benchmark', 'in-fold Hype-Spectral, 180 PRISMA bands'; timeline '12 Nov: analysis model, coverage under moisture'; same data/layout as touchup run 20261126_151602"
  [mf2]="v0.14-figfix2 Fig. 2: panel (d) x label 'Volumetric moisture of the measured wet spectrum (vol%)'; same data/layout as figfix run 20261125_104303"
  [mf3]="v0.14-figfix2 Fig. 3: y label 'Coverage of 90% intervals' in panels (a), (c); same data/layout as touchup run 20261126_151607"
  [mf4]="v0.14-figfix2 Fig. 4: M1 markers (full-mask and one-pixel, legend) at the same size as the other methods; dashed range bars unchanged; same data/layout as close run 20261126_111053"
)
run() {
  $PY scripts/run_hv2bench.py --name "v14_figfix2_$1" --purpose "${WHAT[$1]}" --results "$OUT/$1" \
    -- hv2bench/scripts/figfix2_v14.py --fig "$1" --out {out} || return 1
  rd=$(ls -d runs/*_v14_figfix2_"$1" | sort | tail -1)
  cp -n hv2bench/scripts/figfix2_v14.py "$rd/"
}
case "$1" in
  all) for f in mf1 mf2 mf3 mf4; do run $f || { echo "figure $f failed"; exit 1; }; done;;
  mf1|mf2|mf3|mf4) run "$1";;
  *) echo "usage: $0 <TS> mf1|mf2|mf3|mf4|all"; exit 2;;
esac
