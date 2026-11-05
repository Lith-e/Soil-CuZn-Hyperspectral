"""Run one hv2bench script under the project's run logging (CLAUDE.md rules 6, 7, 12).

Creates runs/<timestamp>_<name>/ (config.json, env.json, log.txt, status.json, metrics.json) and
passes runs/<timestamp>_<name>/results as the hv2bench output folder wherever "{out}" appears.

    python scripts/run_hv2bench.py --name hv2_classical --purpose "..." -- \
        hv2bench/hv2bench/scripts/run_benchmark.py --data-dir data/HYPERVIEW2 --out {out} ...

Resume an interrupted run (hv2bench skips finished folds kept in <results>/parts/):
    python scripts/run_hv2bench.py --name hv2_classical --resume runs/<old>/results -- ...same args...
A resumed attempt gets its own new run folder; the results stay in the old one.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import ROOT, Run  # noqa: E402


def leaderboard(results: Path) -> list[dict]:
    """Mean ± SD over folds of the six-element score, Cu and Zn nMSE, per model/inputs."""
    fm = results / "fold_metrics.csv"
    if not fm.exists() or fm.stat().st_size == 0:
        return []
    d = pd.read_csv(fm)
    if not {"model", "inputs", "target", "subset", "nmse"} <= set(d.columns):
        return []  # v0.4 conformal fold_metrics.csv has another layout; its script writes run_summary.txt
    d = d[(d.subset == "all") & d.target.isin(["score", "Cu", "Zn"])]
    g = d.groupby(["model", "inputs", "target"]).nmse.agg(["mean", "std", "count"]).unstack("target")
    rows = []
    for (m, i), r in g.iterrows():
        rows.append({"model": m, "inputs": i, "n_folds": int(r[("count", "score")]),
                     **{f"{t}_nmse_mean": round(float(r[("mean", t)]), 4) for t in ("score", "Cu", "Zn")},
                     **{f"{t}_nmse_sd": round(float(r[("std", t)]), 4) for t in ("score", "Cu", "Zn")}})
    return sorted(rows, key=lambda r: r["score_nmse_mean"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True)
    ap.add_argument("--purpose", default="")
    ap.add_argument("--resume", default=None, help="existing results folder to continue")
    ap.add_argument("--results", default=None,
                    help="v0.4: results folder outside the run folder (e.g. results/v0.4/conformal); "
                         "resumable scripts skip work already saved there")
    ap.add_argument("cmd", nargs=argparse.REMAINDER, help="-- <script.py> <args>; '{out}' is replaced")
    a = ap.parse_args()
    cmd = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
    if not cmd:
        ap.error("no command given")

    with Run(a.name, config={"wrapper_args": vars(a)}, purpose=a.purpose) as run:
        results = Path(a.results or a.resume).resolve() if (a.results or a.resume) else run.dir / "results"
        results.mkdir(parents=True, exist_ok=True)
        full = [sys.executable, "-u"] + [c.replace("{out}", str(results)) for c in cmd]
        run.config["resolved_command"] = full
        run.save_json("config.json", {"command": sys.argv, "purpose": a.purpose, "resolved_command": full,
                                      "results_dir": str(results), "cwd": str(ROOT), "wrapper_args": vars(a)})
        print("[cmd]", " ".join(f'"{c}"' if " " in c else c for c in full), flush=True)
        env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
        proc = subprocess.Popen(full, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                env=env, text=True, encoding="utf-8", errors="replace", bufsize=1)
        collected = False  # run_benchmark.py prints "collected N units" after writing all outputs
        try:
            for line in proc.stdout:
                print(line, end="", flush=True)
                collected = collected or line.startswith("collected ")
            rc = proc.wait()
        except KeyboardInterrupt:
            proc.terminate()
            proc.wait()
            raise
        lb = leaderboard(results)
        metrics = {"returncode": rc, "results_dir": str(results), "leaderboard": lb}
        rep = results / "hypespectral_reproduction.json"
        if rep.exists():
            metrics["reproduction"] = json.loads(rep.read_text())
            o = metrics["reproduction"]["ours"]
            run.summary = f"score {o['score']:.4f} (reported 0.3959); Cu {o['Cu']:.4f}, Zn {o['Zn']:.4f}"
        elif (results / "run_summary.txt").exists():  # v0.4 scripts write their own one-line summary
            run.summary = (results / "run_summary.txt").read_text(encoding="utf-8").strip()
        elif lb:
            b = lb[0]
            run.summary = (f"{len(lb)} configs; best {b['model']}/{b['inputs']} score "
                           f"{b['score_nmse_mean']:.3f}±{b['score_nmse_sd']:.3f}, Cu {b['Cu_nmse_mean']:.3f}, "
                           f"Zn {b['Zn_nmse_mean']:.3f} (n={b['n_folds']} folds)")
        # Known issue (hv2bench/FIXES.md): with the rnn model on CUDA, Python crashes at interpreter
        # shutdown with 0xC0000409 AFTER all results are written. Record it as a warning, not a failure.
        exit_crash = rc == 3221226505 and collected
        metrics["exit_crash_after_results_saved"] = exit_crash
        run.save_json("metrics.json", metrics)
        if exit_crash:
            run.summary += " | WARNING: process crashed at exit (0xC0000409) after all results were saved"
            print("[warn] exit crash 0xC0000409 after 'collected' line; all outputs were written", flush=True)
        elif rc != 0:
            run.summary = f"exit code {rc}"
            raise RuntimeError(f"command exited with code {rc}")


if __name__ == "__main__":
    main()
