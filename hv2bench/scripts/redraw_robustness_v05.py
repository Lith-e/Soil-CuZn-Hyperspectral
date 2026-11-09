#!/usr/bin/env python
"""Redraw the v0.5 Task 7 robustness figure from an existing robustness.csv (no data loaded, nothing refitted).

    python scripts/redraw_robustness_v05.py --from-dir results/v0.5/robustness --out results/v0.5/robustness_fig_v2

Same panels, colours and model order as the analyse stage of run_robustness_v05.py (shared code: hv2bench.fig_v05);
window-removal ticks show the full pre-registered window name and range. Imports numpy, pandas and matplotlib only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import __version__  # noqa: E402
from hv2bench.fig_v05 import figure  # noqa: E402

WINNERS = ["winner_raw", "winner_proxies", "winner_sgd1", "winner_clr"]  # run_robustness_v05.py WINNERS, same order


def git_info(root: Path) -> dict:
    exe = shutil.which("git") or r"C:\Program Files\Git\cmd\git.exe"
    try:
        h = subprocess.run([exe, "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run([exe, "-C", str(root), "status", "--porcelain", "--untracked-files=no"],
                               capture_output=True, text=True).stdout.strip()
        return {"git_hash": h or None, "git_dirty": bool(dirty)}
    except OSError:
        return {"git_hash": None, "git_dirty": None}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from-dir", required=True, help="Task 7 analyse output folder (robustness.csv, config_analyse_*.json)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    t0 = time.time()
    src, out = Path(args.from_dir), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cfgs = sorted(src.glob("config_analyse_*.json"))
    kappas = json.loads(cfgs[-1].read_text())["kappas"]  # kappa(s) the analyse stage used
    table = src / "robustness.csv"
    agg = pd.read_csv(table, dtype={"level": str})
    models = [f"bottleneck_k{k:g}" for k in kappas] + WINNERS
    missing = sorted(set(models) - set(agg.model))
    assert not missing, f"models not in {table}: {missing}"
    figure(agg, models, out / "fig_robustness_v05.png")
    meta = {"args": vars(args), "version": __version__, **git_info(Path(__file__).resolve().parents[2]),
            "source_table": str(table), "source_sha256": hashlib.sha256(table.read_bytes()).hexdigest(),
            "source_config": str(cfgs[-1]), "kappas": kappas, "models": models, "seconds": round(time.time() - t0, 1)}
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    (out / "run_summary.txt").write_text(f"Task 7 figure redrawn from {table} with full window labels", encoding="utf-8")
    print(f"wrote {out / 'fig_robustness_v05.png'} ({time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
