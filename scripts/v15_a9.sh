#!/usr/bin/env bash
# v0.15-a9reg (7 Dec 2026): Amendment A9 (tag prereg-v1-a9) unit tests, smoke + timing. No A9 coverage, drift or width.
#   bash scripts/v15_a9.sh <TS> test     unit tests (a)-(d) + extra (e)            -> results/v0.15/a9reg/<TS>/unit_test
#   bash scripts/v15_a9.sh <TS> smoke    predictions: outer fold r0f0 (5 inner + full), Hick soils 1 and 2, all
#                                        their levels; fits of all 107 pairs; 4 workers -> results/v0.15/a9_smoke/<TS>
#   bash scripts/v15_a9.sh <TS> timing   shapes, convergence, spike bands, projection   -> results/v0.15/a9reg/<TS>/timing
# The full prediction run (run_v15_a9.py --out results/v0.15/a9) and analysis_v15_a9.py are NOT run in this block.
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
TS="$1"; shift
[[ "$TS" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "usage: $0 <YYYYmmdd_HHMMSS> test|smoke|timing"; exit 2; }
OUT=results/v0.15/a9reg/$TS
SMOKE=results/v0.15/a9_smoke/$TS
UNITS=r0f0k0,r0f0k1,r0f0k2,r0f0k3,r0f0k4,r0f0full
keep() { rd=$(ls -d runs/*_"$1" | sort | tail -1); for f in "${@:2}"; do cp -n "$f" "$rd/"; done; }
case "$1" in
  test)
    $PY scripts/run_hv2bench.py --name v15_a9_unit_test --purpose "A9 unit tests: (a) Lobell regression (factors, 16 copies, copy predictions <= 1e-12), (b) soil_of parser, (c) theta = 0 factor leaves inputs unchanged, (d) as-observed predictions <= 1e-12, (e) Hick loader + analysis pure functions (extra); no fit, no A9 output" \
      --results $OUT/unit_test -- hv2bench/tests/test_a9.py --out {out} && keep v15_a9_unit_test hv2bench/tests/test_a9.py;;
  smoke)
    $PY scripts/run_hv2bench.py --name v15_a9_smoke --purpose "A9 smoke: run_v15_a9 on outer fold r0f0 (5 inner + full model), Hick soils 1 and 2 (all their levels), fits of all 107 pairs, 4 workers; predictions saved, none summarised; no coverage, drift or width" \
      --results $SMOKE -- hv2bench/scripts/run_v15_a9.py --out {out} --units $UNITS --soils 1,2 --workers 4 && \
      keep v15_a9_smoke hv2bench/scripts/run_v15_a9.py hv2bench/scripts/hick_v15.py;;
  timing)
    $PY scripts/run_hv2bench.py --name v15_a9_timing --purpose "A9 smoke report: array shapes, fit convergence (107 pairs), soil-14 spike bands, seconds per prediction, projected wall time of the full A9 run with 4 workers; no prediction value, no coverage, drift or width" \
      --results $OUT/timing -- hv2bench/scripts/a9_timing_v15.py --smoke $SMOKE --out {out} --workers 4 && \
      keep v15_a9_timing hv2bench/scripts/a9_timing_v15.py;;
  full)   # v0.15-a9run: the full A9 prediction run (75 inner + 5 full units, 107 pairs, 214 lab spectra, 4 workers)
    $PY scripts/run_hv2bench.py --name v15_a9_pred --purpose "A9 full prediction run (run_v15_a9.py): 75 inner units x 107 Hick wet copies of their test plots + 214 lab spectra, 5 repeat-0 full units x 214 lab spectra, as-observed check <= 1e-12 per unit, 4 workers; no coverage, drift or width" \
      --results results/v0.15/a9 -- hv2bench/scripts/run_v15_a9.py --out {out} --workers 4 && \
      keep v15_a9_pred hv2bench/scripts/run_v15_a9.py hv2bench/scripts/hick_v15.py;;
  predcheck)   # checks of the full prediction run (files, as-observed worst, finiteness, logs, wall time)
    $PY scripts/run_hv2bench.py --name v15_a9_predcheck --purpose "A9 prediction-run checks: 80 unit files, no STOP/locks/errors, as-observed worst <= 1e-12, keys/shapes, no non-finite value, wall time; no prediction value summarised" \
      --results results/v0.15/a9run/$TS/predcheck -- hv2bench/scripts/a9_predcheck_v15.py --pred results/v0.15/a9 --out {out} && \
      keep v15_a9_predcheck hv2bench/scripts/a9_predcheck_v15.py;;
  asmoke)      # permuted-label code check of analysis_v15_a9.py (repeat 0) + the report code on its output
    $PY scripts/run_hv2bench.py --name v15_a9_analysis_smoke --purpose "A9 analysis permuted-label smoke (labels permuted, default_rng(12345), repeat 0): code check only, numbers mean nothing" \
      --results results/v0.15/a9/smoke/$TS -- hv2bench/scripts/analysis_v15_a9.py --out {out} --smoke && \
      keep v15_a9_analysis_smoke hv2bench/scripts/analysis_v15_a9.py && \
    $PY scripts/run_hv2bench.py --name v15_a9_report_smoke --purpose "A9 report code on the permuted-label smoke output (re-checks + figure code); numbers mean nothing" \
      --results results/v0.15/a9/smoke/${TS}_report -- hv2bench/scripts/a9_report_v15.py --an results/v0.15/a9/smoke/$TS --pred results/v0.15/a9 --out {out} && \
      keep v15_a9_report_smoke hv2bench/scripts/a9_report_v15.py;;
  analysis)    # the real A9 analysis (A9.2-A9.5 as registered)
    $PY scripts/run_hv2bench.py --name v15_a9_analysis --purpose "A9 real analysis (analysis_v15_a9.py, A9.2-A9.5 as registered): A9.3 cells + summary word, plain CV+, per-soil table, A9.4 exploratory, A9.5 real wet spectra" \
      --results results/v0.15/a9/$TS -- hv2bench/scripts/analysis_v15_a9.py --out {out} && \
      keep v15_a9_analysis hv2bench/scripts/analysis_v15_a9.py;;
  report)      # independent re-checks (<= 1e-12) + the supplementary figure, on the real analysis folder <TS>
    $PY scripts/run_hv2bench.py --name v15_a9_report --purpose "A9 independent re-checks of every number (<= 1e-12) and supplementary figure fig_a9_coverage (IEEE 7.16 in, PDF + 600-dpi PNG, plotted_values.csv)" \
      --results results/v0.15/a9/${TS}_report -- hv2bench/scripts/a9_report_v15.py --an results/v0.15/a9/$TS --pred results/v0.15/a9 --out {out} && \
      keep v15_a9_report hv2bench/scripts/a9_report_v15.py;;
  *) echo "usage: $0 <TS> test|smoke|timing|full|predcheck|asmoke|analysis|report"; exit 2;;
esac
