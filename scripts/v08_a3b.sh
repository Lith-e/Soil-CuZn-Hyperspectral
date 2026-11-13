#!/usr/bin/env bash
# Amendment A3 (tag prereg-v1-a3): A3.0 (h) budget curve of B and the A3.5 Lobell & Asner tests. No fit.
#   bash scripts/v08_a3b.sh budget    sampling-budget curve of B (v0.5 Task 5 method), from the saved units
#   bash scripts/v08_a3b.sh lobfit    A3.5 (a) fit error, A3.2 V3 indices, Lobell-transfer fit (inputs only)
#   bash scripts/v08_a3b.sh lobpred   predictions of the saved models on the laboratory spectra and the transfer
#                                     copies (4 claiming workers; resumable: finished units are skipped)
#   bash scripts/v08_a3b.sh lobell    A3.5 (b) drift, (c) interval width, E_Lob coverage
#   bash scripts/v08_a3b.sh smoke     budget and lobell with PERMUTED labels, repeat 0 (code check)
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
PY=.venv/Scripts/python.exe
OUT=results/v0.8/a3
SMOKE=results/v0.8/a3_smoke_analysis
SCRIPT=hv2bench/scripts/analysis_v08_a3b.py
declare -A WHAT=(
  [budget]="A3.0 (h) sampling-budget curve of the main model B, Cu and Zn, against random selection (v0.5 Task 5 method; saved units)"
  [lobfit]="A3.5 (a) MARMIT and Kubelka-Munk fit error against measured moisture; A3.2 V3 indices; Lobell-transfer fit (Lobell & Asner spectra; inputs only)"
  [lobdesc]="A3.5 follow-up (descriptive, saved predictions): mean absolute per-plot change on the transfer copies for the four models; 90% coverage and width by S2 group"
  [elob]="A3.3 and A3.4 on E_Lob (cell layout of tag prereg-v1-a3-elob: 3 I_P bins x 4 transfer levels, four soils pooled), main model B, saved predictions"
  [bands]="highest PRISMA band of B and band responses at the end of the Lobell & Asner file (direct route; inputs only)"
  [lobboot]="A3.5 follow-up (descriptive): 95% bootstrap intervals (plots resampled, soil copies kept together) for the per-S2-group 90% coverage on the transfer copies; reference method and plain CV+; not applied to the A3.3 rule"
  [diag]="POST-HOC descriptive diagnostic, NOT REGISTERED: reference method per S2 group at MARMIT m4 and Lobell-transfer 23 vol%: ratio wet / as observed of the absolute residual and of the scale, 90th percentile of residual / scale against the calibrated quantile; Cu and Zn; saved predictions only"
  [lobell]="A3.5 (b) prediction drift (B, augmentation only, + CLR, + SG derivative) and (c) interval width against moisture, direct and transfer routes; E_Lob coverage"
)
stage=$1
case "$stage" in
  lobpred)
    for i in 1 2 3 4; do
      $PY scripts/run_hv2bench.py --name v08_a3_lobpred_w$i --purpose "A3.5: predictions of the saved models on the Lobell & Asner laboratory spectra and the Lobell-transfer copies (no fit, no label); worker $i (claiming)" \
        --results $OUT -- $SCRIPT --stage lobpred --claim --out {out} \
        > $OUT/lobpred_w$i.$(date +%Y%m%d_%H%M%S).out.txt 2>&1 &
      sleep 15
    done
    wait;;
  budget|lobfit|lobell|lobdesc|elob|bands|lobboot|diag)
    $PY scripts/run_hv2bench.py --name v08_a3_$stage --purpose "${WHAT[$stage]}" --results $OUT -- $SCRIPT --stage $stage --out {out};;
  smoke)
    mkdir -p $SMOKE
    for s in ${2:-budget lobell}; do
      $PY scripts/run_hv2bench.py --name v08_a3_smoke_$s --purpose "code check with PERMUTED labels, repeat 0 (no real result): ${WHAT[$s]}" \
        --results $SMOKE -- $SCRIPT --stage $s --smoke --out {out} > $SMOKE/$s.$(date +%Y%m%d_%H%M%S).out.txt 2>&1
      echo "smoke $s exit $?"
    done;;
  *) echo "usage: bash scripts/v08_a3b.sh budget|lobfit|lobpred|lobell|smoke"; exit 2;;
esac
echo "stage $stage finished"
