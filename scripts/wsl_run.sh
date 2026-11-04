#!/usr/bin/env bash
# Run a project Python script inside the WSL2 environment (/root/hv2/.venv-wsl), from the project root.
# Used for the --scan fast (mamba_ssm) runs only. From Windows PowerShell:
#   wsl -d Ubuntu -u root --exec bash "/mnt/d/hyperspectral imaging for Soil Estimation/scripts/wsl_run.sh" \
#       scripts/run_hv2bench.py --name ... -- hv2bench/scripts/run_benchmark.py ...
# (--exec passes each argument unchanged, so quoted arguments with spaces or brackets survive.)
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
exec /root/hv2/.venv-wsl/bin/python "$@"
