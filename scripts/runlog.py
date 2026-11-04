"""Experiment logging (CLAUDE.md rule 6).

Usage:
    from runlog import Run
    with Run("audit", config={...}) as run:
        ...                       # print() output is copied to run.dir/log.txt
        run.save_json("metrics.json", {...})

Every run gets runs/<timestamp>_<name>/ with config.json, env.json, log.txt, status.json,
and one line appended to runs/RUNS.md.
"""
from __future__ import annotations

import json
import platform
import subprocess
import sys
import time
from datetime import datetime
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
KEY_PACKAGES = ["numpy", "pandas", "scipy", "scikit-learn", "matplotlib", "torch", "eotdl", "playwright"]


class _Tee:
    """Write to the console and the log file at the same time."""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for st in self.streams:
            st.write(s)
            st.flush()

    def flush(self):
        for st in self.streams:
            st.flush()


def _env_info() -> dict:
    pkgs = {}
    for p in KEY_PACKAGES:
        try:
            pkgs[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            pass
    try:
        gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=10).stdout.strip() or None
    except (OSError, subprocess.TimeoutExpired):
        gpu = None
    return {"python": sys.version, "platform": platform.platform(), "processor": platform.processor(),
            "gpu": gpu, "packages": pkgs}


class Run:
    def __init__(self, name: str, config: dict | None = None, purpose: str = ""):
        self.name, self.config, self.purpose = name, config or {}, purpose
        self.dir = RUNS / f"{datetime.now():%Y%m%d_%H%M%S}_{name}"
        self.summary = ""  # set this to a one-line main result for RUNS.md

    def save_json(self, filename: str, obj) -> Path:
        path = self.dir / filename
        path.write_text(json.dumps(obj, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
        return path

    def __enter__(self):
        self.dir.mkdir(parents=True, exist_ok=False)
        self.t0 = time.time()
        self.started = datetime.now().isoformat(timespec="seconds")
        self.save_json("config.json", {"command": sys.argv, "purpose": self.purpose, **self.config})
        self.save_json("env.json", _env_info())
        self._log = open(self.dir / "log.txt", "w", encoding="utf-8")
        self._stdout, self._stderr = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = _Tee(self._stdout, self._log), _Tee(self._stderr, self._log)
        print(f"[run] {self.dir}")
        return self

    def __exit__(self, exc_type, exc, tb):
        status = "ok" if exc_type is None else ("interrupted" if exc_type is KeyboardInterrupt else "failed")
        if exc_type is not None:
            import traceback
            traceback.print_exception(exc_type, exc, tb)
        sys.stdout, sys.stderr = self._stdout, self._stderr
        self._log.close()
        self.save_json("status.json", {"status": status, "started": self.started,
                                       "ended": datetime.now().isoformat(timespec="seconds"),
                                       "seconds": round(time.time() - self.t0, 1),
                                       "error": repr(exc) if exc else None})
        index = RUNS / "RUNS.md"
        if not index.exists():
            index.write_text("# Experiment runs\n\n| Started | Name | Status | Purpose | Main result | Folder |\n"
                             "|---|---|---|---|---|---|\n", encoding="utf-8")
        with open(index, "a", encoding="utf-8") as f:
            rel = self.dir.name  # RUNS.md lives inside runs/, so link relative to it
            esc = lambda s: str(s).replace("|", "\\|")  # noqa: E731  keep the Markdown table intact
            f.write(f"| {self.started} | {self.name} | {status} | {esc(self.purpose)} | {esc(self.summary)} | "
                    f"[{rel}]({rel}/) |\n")
        return False  # never swallow exceptions
