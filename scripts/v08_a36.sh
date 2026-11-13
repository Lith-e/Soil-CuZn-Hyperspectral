#!/usr/bin/env bash
# A3.6 / A2.9 LUCAS lab ceiling: file record, inventory and join check. No model is fitted by this launcher.
#   bash scripts/v08_a36.sh hash        name, size, SHA-256 of every file in data/LUCAS/ (bytes only), git-ignore check
#   bash scripts/v08_a36.sh inventory   files, sheets, rows, columns; point identifier or coordinates?
#   bash scripts/v08_a36.sh join        join to the OSSL LUCAS VisNIR spectra by <year>.<point id>; the >= 1,000 rule
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
OUT=results/v0.8/a36
SCRIPT=hv2bench/scripts/a36_join.py
mkdir -p $OUT
declare -A WHAT=(
  [hash]="A3.6 LUCAS: name, size and SHA-256 of every file in data/LUCAS/ BEFORE parsing (bytes only); git-ignore check; no model"
  [inventory]="A3.6 LUCAS: inventory of the files and sheets in data/LUCAS/ (rows, columns, point identifier or coordinates?); no model"
  [join]="A3.6 LUCAS: join check of the heavy-metals file to the LUCAS VisNIR spectra of OSSL v1.2 by <year>.<point id>; join rate; the >= 1,000 rule; no model"
)
case "$1" in
  hash|inventory|join)
    $PY scripts/run_hv2bench.py --name v08_a36_$1 --purpose "${WHAT[$1]}" --results $OUT -- $SCRIPT --stage $1 --out {out};;
  *) echo "usage: bash scripts/v08_a36.sh hash|inventory|join"; exit 2;;
esac
echo "stage $1 finished"
