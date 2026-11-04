# v0.4 week-1 schedule (user-approved 2026-11-04). Run detached:
#   Start-Process -WindowStyle Hidden powershell.exe -ArgumentList '-NoProfile','-File','scripts\v04_orchestrate.ps1'
#
# Every job uses --n-jobs 6: a process with n_jobs=-1 starts 24 loky workers, and five such processes
# exhausted memory (FIXES.md K4). n_jobs does not change any result (all estimators have fixed seeds).
# Work is shared through lock files (--claim), so jobs can be stopped and restarted at any time.
#   1. now:                         Task 1 winner workers w1-w3
#   2. when the Task 1 debug run (et_tuned) ends:   Task 3 workers w1-w2
#   3. when all Task 1 workers end: Task 3 workers w3-w4, then assemble Task 1 (fits any missing unit)
#   4. when all Task 3 workers end: Task 3 analysis (tables, statistics, figure)
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$py = ".venv\Scripts\python.exe"
$log = "results\v0.4\orchestrate_log.txt"
function Note($m) { "$(Get-Date -Format s)  $m" | Out-File -Append -Encoding utf8 $log }
function Running($pattern) { [bool](Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like $pattern }) }
# --backend threading: with several jobs at once the loky process pool broke repeatedly inside the
# winner's GridSearchCV (BrokenProcessPool / WinError 6, also with n_jobs 6 and 12 GB free; FIXES.md K4).
# Threads give the same numbers (fixed seeds); checked by the equivalence re-fit below.
$common = @("--data-dir", "data/HYPERVIEW2", "--cache-dir", "data/features/hv2bench", "--out", "{out}", "--n-jobs", "6",
            "--backend", "threading")

function Start-Conformal($i) {
    Start-Process -WindowStyle Hidden -FilePath $py -RedirectStandardOutput "results\v0.4\conformal_w$i.out.txt" `
        -RedirectStandardError "results\v0.4\conformal_w$i.err.txt" -ArgumentList (@("scripts\run_hv2bench.py",
        "--name", "v04_conformal_winner_w$i", "--purpose", "`"v0.4 Task 1d: conformal, in-fold winner, grouped 5x3; worker $i (claiming, n_jobs 6)`"",
        "--results", "results/v0.4/conformal", "--", "hv2bench/scripts/run_conformal.py", "--base", "winner",
        "--claim", "--no-assemble", "--check-folds", "runs/20261029_120422_hv2v2_B2_hs_infold/results/folds.csv") + $common)
    Note "started Task 1 worker $i"
}
function Start-Invariant($i) {
    Start-Process -WindowStyle Hidden -FilePath $py -RedirectStandardOutput "results\v0.4\invariant_w$i.out.txt" `
        -RedirectStandardError "results\v0.4\invariant_w$i.err.txt" -ArgumentList (@("scripts\run_hv2bench.py",
        "--name", "v04_invariant_w$i", "--purpose", "`"v0.4 Task 3: transforms + proxies-as-features; worker $i (claiming, n_jobs 6)`"",
        "--results", "results/v0.4/invariant", "--", "hv2bench/scripts/run_invariant.py", "--claim", "--no-analyse") + $common)
    Note "started Task 3 worker $i"
}

Note "orchestrator started (pid $PID)"
# equivalence check: refit the saved loky unit r0f0/full with threads into a separate folder
Start-Process -WindowStyle Hidden -FilePath $py -RedirectStandardOutput "results\v0.4\equiv_threading.out.txt" `
    -RedirectStandardError "results\v0.4\equiv_threading.err.txt" -ArgumentList (@("scripts\run_hv2bench.py",
    "--name", "v04_equiv_threading", "--purpose", "`"v0.4: winner r0f0 full unit refitted with --backend threading; must equal the loky unit`"",
    "--results", "results/v0.4/equiv_threading", "--", "hv2bench/scripts/run_conformal.py", "--base", "winner",
    "--repeat-list", "0", "--fold-list", "0", "--units", "full", "--no-assemble") + $common)
Note "started threading equivalence fit"
Start-Sleep 60
foreach ($i in 1..3) { Start-Conformal $i; Start-Sleep 60 }

while (Running "*--base et_tuned*") { Start-Sleep 120 }
Note "Task 1 debug run ended"
foreach ($i in 1..2) { Start-Invariant $i; Start-Sleep 60 }

Start-Sleep 300
while (Running "*--base winner*--claim*") { Start-Sleep 120 }
Note "Task 1 workers ended"
foreach ($i in 3..4) { Start-Invariant $i; Start-Sleep 60 }
& $py scripts\run_hv2bench.py --name v04_conformal_winner_assemble --purpose "v0.4 Task 1d: assemble intervals, metrics and tables (in-fold winner)" `
    --results results/v0.4/conformal -- hv2bench/scripts/run_conformal.py --base winner --data-dir data/HYPERVIEW2 `
    --cache-dir data/features/hv2bench --out "{out}" --n-jobs 6 `
    --check-folds runs/20261029_120422_hv2v2_B2_hs_infold/results/folds.csv `
    --ref-preds runs/20261029_120422_hv2v2_B2_hs_infold/results/predictions.csv hypespectral_infold *> results\v0.4\conformal_assemble_log.txt
Note "Task 1 assembled (exit $LASTEXITCODE)"

Start-Sleep 300
while (Running "*run_invariant.py*--claim*") { Start-Sleep 120 }
Note "Task 3 workers ended"
& $py scripts\run_hv2bench.py --name v04_invariant_analyse --purpose "v0.4 Task 3: accuracy statistics, robustness tables and figure" `
    --results results/v0.4/invariant -- hv2bench/scripts/run_invariant.py --data-dir data/HYPERVIEW2 `
    --cache-dir data/features/hv2bench --out "{out}" --n-jobs 6 *> results\v0.4\invariant_analyse_log.txt
Note "Task 3 analysed (exit $LASTEXITCODE); orchestrator done"
