#!/usr/bin/env bash
# v0.15-a9prep (7 Dec 2026): inventory of the Hick et al. (2026) laboratory moisture spectra (hv2bench/scripts/hick_inventory_v15.py).
# Inputs only: no model run, no prediction, no refit, no moisture copy, no coverage number. The cloned repository
# (data/Hick_2026/raw) is read as CSV only. One logged run per part; outputs in results/v0.15/a9prep/<TS>/<part>/.
#   bash scripts/v15_a9prep.sh <TS> hashes|inventory|all
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
TS="$1"; shift
[[ "$TS" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "usage: $0 <YYYYmmdd_HHMMSS> hashes|inventory|all"; exit 2; }
OUT=results/v0.15/a9prep/$TS
declare -A WHAT=(
  [hashes]="v0.15-a9prep step 1: Hick 2026 clone (github DeniseHck/soil-moisture-reflectance-spectroscopy) into data/Hick_2026/raw: commit, date, SHA-256 of Data/* and LICENSE; no model output"
  [inventory]="v0.15-a9prep steps 2-4: Hick 2026 inventory (spectra layout, wavelength coverage of PRISMA/S2, moisture per sample, noise, soil properties, code-reuse check); CSV read only, no model output"
)
run() {
  $PY scripts/run_hv2bench.py --name "v15_a9prep_$1" --purpose "${WHAT[$1]}" --results "$OUT/$1" \
    -- hv2bench/scripts/hick_inventory_v15.py --part "$1" --out {out} || return 1
  rd=$(ls -d runs/*_v15_a9prep_"$1" | sort | tail -1)
  cp -n hv2bench/scripts/hick_inventory_v15.py "$rd/"
}
case "$1" in
  all) for p in hashes inventory; do run $p || { echo "part $p failed"; exit 1; }; done;;
  hashes|inventory) run "$1";;
  *) echo "usage: $0 <TS> hashes|inventory|all"; exit 2;;
esac
