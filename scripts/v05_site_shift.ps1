# v0.5 Task 4 fits (user-approved 2026-11-07: 3 workers). Run detached:
#   Start-Process -WindowStyle Hidden powershell.exe -ArgumentList '-NoProfile','-File','scripts\v05_site_shift.ps1'
# Same settings as v0.4 (FIXES.md R2, R3): --n-jobs 6, threading backend, lock-file claiming.
# Assembly is NOT started here: stop rule (d) was met by the classifier stage; it waits for the user.
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$py = ".venv\Scripts\python.exe"
$log = "results\v0.5\site_shift\orchestrate_log.txt"
$env:PYTHONIOENCODING = "utf-8"
function Note($m) { "$(Get-Date -Format s)  $m" | Out-File -Append -Encoding utf8 $log }
Note "orchestrator started (pid $PID)"
foreach ($i in 1..3) {
    Start-Process -WindowStyle Hidden -FilePath $py -RedirectStandardOutput "results\v0.5\site_shift\fit_w$i.out.txt" `
        -RedirectStandardError "results\v0.5\site_shift\fit_w$i.err.txt" -ArgumentList @("scripts\run_hv2bench.py",
        "--name", "v05_site_shift_fit_w$i", "--purpose", "`"v0.5 Task 4: winner fits on S2 full-mask plots; worker $i (claiming, n_jobs 6)`"",
        "--results", "results/v0.5/site_shift", "--", "hv2bench/scripts/run_site_shift.py", "--stage", "fit", "--claim",
        "--data-dir", "data/HYPERVIEW2", "--cache-dir", "data/features/hv2bench", "--out", "{out}", "--n-jobs", "6",
        "--backend", "threading")
    Note "started worker $i"
    Start-Sleep 20
}
