#!/usr/bin/env bash
# WSL2 (Ubuntu) environment for hv2bench v0.2 A3/B5: the fast Mamba scan needs mamba_ssm (Linux only).
# This is the ONE documented exception to CLAUDE.md rule 10 (approved by the user, 2026-10-29).
# Versions match the Windows .venv (requirements.txt); WSL-only packages go in requirements-wsl.txt.
#   wsl -d Ubuntu -u root -- bash "/mnt/d/hyperspectral imaging for Soil Estimation/scripts/wsl_setup.sh" [base|mamba]
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
VENV=/root/hv2/.venv-wsl
PY=$VENV/bin/python
step=${1:-base}

if [ "$step" = base ]; then
  command -v uv >/dev/null || (curl -LsSf https://astral.sh/uv/install.sh | sh)
  uv --version
  uv python install 3.12
  [ -d "$VENV" ] || uv venv --python 3.12 "$VENV"
  uv pip install --python "$PY" torch==2.14.1 --index-url https://download.pytorch.org/whl/cu130
  uv pip install --python "$PY" numpy==2.5.4 scipy==1.18.1 pandas==3.0.6 scikit-learn==1.9.1 tabulate==0.10.0 \
      packaging ninja wheel setuptools
  "$PY" -c "import torch; print('torch', torch.__version__, 'cuda', torch.version.cuda, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
fi

if [ "$step" = cuda ]; then
  # nvcc for building mamba-ssm / causal-conv1d (no prebuilt wheel for torch 2.14 + cu130). NVIDIA's WSL repo:
  # it ships the toolkit only, never a Linux GPU driver (WSL uses the Windows driver).
  apt-get update
  apt-get install -y wget gnupg build-essential
  cd /tmp && wget -q https://developer.download.nvidia.com/compute/cuda/repos/wsl-ubuntu/x86_64/cuda-keyring_1.1-1_all.deb
  dpkg -i /tmp/cuda-keyring_1.1-1_all.deb
  apt-get update
  apt-get install -y cuda-toolkit-13-0
  # CUDA 13.0 headers clash with Ubuntu 26.04's glibc 2.43 (rsqrtf exception specification), so the extensions are
  # compiled with nvcc 13.3 (same CUDA major as torch cu130; Windows driver 610.88 supports CUDA 13.3).
  apt-get install -y cuda-nvcc-13-3 cuda-cudart-dev-13-3
  /usr/local/cuda-13.3/bin/nvcc --version
  gcc --version | head -1
fi

if [ "$step" = mamba ]; then
  # --no-build-isolation so the build sees the installed torch; compile for this GPU only (RTX 4060 = sm_89)
  export CUDA_HOME=/usr/local/cuda-13.3 PATH=/usr/local/cuda-13.3/bin:$PATH
  export TORCH_CUDA_ARCH_LIST="8.9" MAX_JOBS=${MAX_JOBS:-6}
  export CAUSAL_CONV1D_FORCE_BUILD=TRUE MAMBA_FORCE_BUILD=TRUE
  # Both setup.py files hard-code -std=c++17, but torch 2.14 headers need C++20 ("C++20 or later compatible
  # compiler is required to use ATen"). Fetch the PyPI sdists and change ONLY that flag; kernel code unchanged.
  mkdir -p /root/hv2/src
  "$PY" - <<'EOF'
import json, tarfile, urllib.request
from pathlib import Path
for name, ver in [("causal-conv1d", "1.7.0"), ("mamba-ssm", "2.3.2.post1")]:
    norm = name.replace("-", "_")
    if list(Path("/root/hv2/src").glob(f"{norm}-{ver}.tar.gz")):  # cached: never re-download
        continue
    meta = json.load(urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{ver}/json"))
    url = [u["url"] for u in meta["urls"] if u["packagetype"] == "sdist"][0]
    tgz = Path("/root/hv2/src") / Path(url).name
    urllib.request.urlretrieve(url, tgz)
    with tarfile.open(tgz) as t:
        t.extractall("/root/hv2/src", filter="data")
    print("fetched", url)
EOF
  for d in /root/hv2/src/causal_conv1d-1.7.0 /root/hv2/src/mamba_ssm-2.3.2.post1; do
    sed -i 's/-std=c++17/-std=c++20/g' "$d/setup.py"
    grep -n 'std=c++' "$d/setup.py"
  done
  # mamba-ssm hard-codes 9 GPU architectures (sm_75..sm_121) and ignores TORCH_CUDA_ARCH_LIST; build only sm_89
  # (RTX 4060) to cut compile time. Build-time change only.
  "$PY" - <<'EOF'
from pathlib import Path
p = Path("/root/hv2/src/mamba_ssm-2.3.2.post1/setup.py")
s = p.read_text()
anchor = '            cc_flag.append("arch=compute_121,code=sm_121")\n'
line = '        cc_flag = ["-gencode", "arch=compute_89,code=sm_89"]  # hv2bench: build for RTX 4060 (sm_89) only\n'
if line not in s:
    assert s.count(anchor) == 1, "mamba-ssm setup.py layout changed"
    p.write_text(s.replace(anchor, anchor + line))
EOF
  uv pip install --python "$PY" --no-build-isolation /root/hv2/src/causal_conv1d-1.7.0
  uv pip install --python "$PY" --no-build-isolation /root/hv2/src/mamba_ssm-2.3.2.post1
  "$PY" -c "import mamba_ssm, causal_conv1d; from mamba_ssm.ops.selective_scan_interface import selective_scan_fn; print('mamba_ssm', mamba_ssm.__version__, 'causal_conv1d', causal_conv1d.__version__)"
fi
uv pip freeze --python "$PY" > "/mnt/d/hyperspectral imaging for Soil Estimation/requirements-wsl.txt"
