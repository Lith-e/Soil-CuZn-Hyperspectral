"""v0.2 A3: compare the fast mamba_ssm selective scan with the reference PyTorch loop.

Random float32 inputs in several shapes, on CUDA. Checks outputs and gradients (u, dt, A, Bm, Cm, D).
PASS requires max |fast - ref| < 1e-3 for every tensor and shape. Writes a JSON report.

    python hv2bench/tests/test_scan_equivalence.py --out <file.json>   (Linux + CUDA + mamba_ssm)
"""
import argparse
import json
import platform
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench.models_deep import selective_scan, selective_scan_fast  # noqa: E402

SHAPES = [  # (batch, length, d_inner, d_state): includes the real model sizes (d_inner 96, L ~ 200 or ~50)
    (2, 8, 4, 16), (4, 50, 96, 16), (8, 200, 96, 16), (64, 200, 96, 16), (64, 51, 96, 16), (3, 97, 32, 8),
]
TOL = 1e-3


def inputs(b, l, d, n, seed):
    g = torch.Generator(device="cuda").manual_seed(seed)
    r = lambda *s: torch.randn(*s, generator=g, device="cuda")  # noqa: E731
    u = r(b, l, d)
    dt = torch.nn.functional.softplus(r(b, l, d) - 2.0)  # positive step sizes, like MambaBlock
    A = -torch.exp(r(d, n) * 0.5)                         # negative real A, like -exp(A_log)
    return [t.requires_grad_(True) for t in (u, dt, A, r(b, l, n), r(b, l, n), r(d))]


def run(fn, ts, w):
    ts = [t.detach().clone().requires_grad_(True) for t in ts]
    y = fn(*ts)
    (y * w).sum().backward()
    return y.detach(), [t.grad.detach() for t in ts]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import mamba_ssm
    names = ["u", "dt", "A", "Bm", "Cm", "D"]
    res, ok = [], True
    for i, (b, l, d, n) in enumerate(SHAPES):
        ts = inputs(b, l, d, n, seed=i)
        w = torch.randn(b, l, d, device="cuda", generator=torch.Generator(device="cuda").manual_seed(100 + i))
        y_ref, g_ref = run(selective_scan, ts, w)
        y_fast, g_fast = run(selective_scan_fast, ts, w)
        diffs = {"y": float((y_fast - y_ref).abs().max())}
        diffs |= {f"grad_{k}": float((gf - gr).abs().max()) for k, gf, gr in zip(names, g_fast, g_ref)}
        scale = {"y": float(y_ref.abs().max())} | {f"grad_{k}": float(gr.abs().max()) for k, gr in zip(names, g_ref)}
        passed = all(v < TOL for v in diffs.values())
        ok &= passed
        res.append({"shape_b_l_d_n": [b, l, d, n], "max_abs_diff": diffs, "max_abs_ref": scale, "pass": passed})
        print(f"{(b, l, d, n)}: {'PASS' if passed else 'FAIL'}  " + "  ".join(f"{k}={v:.2e}" for k, v in diffs.items()), flush=True)
    rep = {"tolerance": TOL, "dtype": "float32", "pass": ok, "results": res, "torch": torch.__version__,
           "cuda": torch.version.cuda, "mamba_ssm": getattr(mamba_ssm, "__version__", "?"),
           "gpu": torch.cuda.get_device_name(0), "platform": platform.platform()}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(rep, indent=2))
    print("test_scan_equivalence:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
