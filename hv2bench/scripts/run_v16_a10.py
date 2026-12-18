#!/usr/bin/env python
"""v0.16: Amendment A10.2 (R2) predictions (PREREGISTRATION.md, Amendment A10; tag prereg-v1-a10). Inference only: every
prediction comes from a SAVED inner model of B (results/v0.8/a3/models/B__r{r}f{f}__inner{k}.joblib, 75 files); nothing
is fitted, no label is read.

R2 = Kubelka-Munk in the SWIR only: levels k1-k4 with the unchanged w values (simulate.KM_LEVELS), applied to the inputs
whose centre wavelength is >= 1273 nm (PRISMA bands 92-229, S2 B11 and B12); every other input stays as observed.
The copies are made by swir_km_bundle (below); with the threshold at 0 nm it returns the full-spectrum K-M copy of
analysis_v08_a3.cond_bundle exactly (unit test (d)).

Per inner model (one output file each, 75 in all):
  check  the model re-predicts its as-observed test plots; max |difference| to the saved {Cu,Zn}__{raw,mu,sd}_te of
         results/v0.8/a3/units/<unit>.npz must be <= 1e-12, else STOP (nothing is saved for that unit).
  R2     predictions of the SWIR-only K-M copies k1-k4 of the outer test plots te.
  -> <out>/kmswir_units/<unit>__kmswir.npz: te, levels, threshold_nm, {Cu,Zn}__{raw,mu,sd}_te@kmswir@k{1..4},
     check_max_abs_diff, t_load, t_pred.

Resume: a finished file is skipped; files are written atomically (run_conformal.save_atomic). Workers claim units with
lock files (run_conformal.claim). A file <out>/STOP stops every worker before its next unit.

    python run_v16_a10.py --out results/v0.16/a10 --workers 4                         driver, all 75 units
    python run_v16_a10.py --out results/v0.16/a10 --units r0f0k0 --workers 1          one unit (timing)
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
from hv2bench import __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench import simulate as S  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from run_conformal import claim, git_info, load_unit, release, save_atomic  # noqa: E402

ROOT = A.ROOT
A3 = ROOT / "results/v0.8/a3"
EL, KEYS = A.EL, ("raw", "mu", "sd")
TOL = 1e-12
SWIR_NM = 1273.0                  # A10.2: start of region SWIR-1 of A4 (zone Z5, 1273-1323 nm)
KM_W = dict(S.KM_LEVELS)          # unchanged w values (cm)
LEVELS = list(KM_W)               # k1-k4
SUB = "kmswir_units"
ALL_UNITS = [(r, f, k) for r in range(3) for f in range(5) for k in range(A.INNER_K)]


# ============================================================================ pure functions (unit-tested)
def swir_km(X, wl, w, threshold_nm=SWIR_NM):
    """K-M wetting (simulate.km_wet, input clipped at 0 as run_v06_a2._both) of the columns with centre wavelength
    >= threshold_nm; the other columns are returned as observed (not clipped)."""
    X = np.asarray(X, float)
    out = X.copy()
    m = np.asarray(wl, float) >= threshold_nm
    if m.any():
        out[:, m] = S.km_wet(np.clip(X[:, m], 0, None), np.asarray(wl, float)[m], w)
    return out


def swir_km_bundle(b, level, threshold_nm=SWIR_NM):
    """The SWIR-only K-M copy of every plot of bundle b (both stores, both sensors, as analysis_v08_a3.cond_bundle)."""
    w = KM_W[level]
    nb = b.copy_with()
    for store in (nb.masked, nb.patch):
        for s in ("prisma", "s2"):
            if s in store:
                store[s] = swir_km(store[s], nb.wl[s], w, threshold_nm)
    return nb


def uname(r, f, k):
    return f"B__r{r}f{f}__inner{k}"


def opath(out, u):
    return Path(out) / SUB / f"{uname(*u)}__kmswir.npz"


def parse_units(s):
    if not s:
        return ALL_UNITS
    out = []
    for tok in s.split(","):
        r, rest = tok[1:].split("f")
        f, k = rest.split("k")
        out.append((int(r), int(f), int(k)))
    return out


def outputs(model, nb, rows, backend):
    from joblib import parallel_config
    with parallel_config(backend=backend):
        return C.base_outputs(model, nb, rows)


# ============================================================================ one inner model
def run_unit(b, folds, model, u, backend):
    r, f, k = u
    U = load_unit(A3 / "units" / f"{uname(*u)}.npz")
    te = U["te"]
    assert np.array_equal(te, np.where(folds[r] == f)[0]), uname(*u)
    t1 = time.time()
    o = outputs(model, b, te, backend)
    d = max(float(np.abs(o[t][q] - U[f"{t}__{q}_te"]).max()) for t in EL for q in KEYS)
    t_check = time.time() - t1
    if not d <= TOL:
        return None, dict(check_max_abs_diff=d)
    arr = dict(te=te, levels=json.dumps(LEVELS), threshold_nm=SWIR_NM, check_max_abs_diff=d)
    t2 = time.time()
    for lvl in LEVELS:
        o = outputs(model, swir_km_bundle(b, lvl), te, backend)
        for t in EL:
            for q in KEYS:
                arr[f"{t}__{q}_te@kmswir@{lvl}"] = o[t][q]
        gc.collect()
    arr["t_pred"] = time.time() - t2
    arr["t_check"] = t_check
    return arr, dict(check_max_abs_diff=d)


def stop(out, msg):
    (Path(out) / "STOP").write_text(msg, encoding="utf-8")
    raise SystemExit(f"STOP: {msg}")


def work(args):
    import joblib
    out = Path(args.out)
    git = git_info(ROOT)
    b = load_bundle(ROOT / "data/HYPERVIEW2", "train", cache_dir=ROOT / "data/features/hv2bench")
    folds = repeated_folds(make_groups(b.y, b.patch["prisma"]), 5, 3, 0)
    t0 = time.time()
    for u in parse_units(args.units):
        if (out / "STOP").exists():
            raise SystemExit(f"STOP file found: {(out / 'STOP').read_text(encoding='utf-8')}")
        p = opath(out, u)
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists() or (args.claim and not claim(p)):
            continue
        try:
            if p.exists():
                continue
            t1 = time.time()
            model = joblib.load(A3 / "models" / f"{uname(*u)}.joblib")
            t_load = time.time() - t1
            arr, info = run_unit(b, folds, model, u, args.backend)
            if arr is None:
                stop(out, f"{uname(*u)}: as-observed predictions differ from the saved unit by "
                          f"{info['check_max_abs_diff']:.3e} > {TOL:g}")
            save_atomic(p, version=__version__, git=json.dumps(git), t_load=t_load, **arr)
            del model
            gc.collect()
            print(f"{uname(*u)} done: load {t_load:.0f}s, check {arr['t_check']:.0f}s, R2 {arr['t_pred']:.0f}s, "
                  f"as-observed max diff {info['check_max_abs_diff']:.1e} (worker elapsed {(time.time() - t0) / 3600:.2f} h)",
                  flush=True)
        finally:
            if args.claim:
                release(p)


def drive(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    log = Path(args.log_dir) if args.log_dir else out / "logs"
    log.mkdir(parents=True, exist_ok=True)
    units = parse_units(args.units)
    meta = dict(version=__version__, git=git_info(ROOT), args=vars(args), units=[uname(*u) for u in units],
                started=time.strftime("%Y-%m-%dT%H:%M:%S"), tol=TOL, threshold_nm=SWIR_NM, km_levels=S.KM_LEVELS)
    (out / f"meta_r2_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    if (out / "STOP").exists():
        raise SystemExit(f"STOP file present: {(out / 'STOP').read_text(encoding='utf-8')}")
    t0 = time.time()
    todo = [u for u in units if not opath(out, u).exists()]
    print(f"[R2] {len(units) - len(todo)} of {len(units)} files already done", flush=True)
    if todo:
        if args.workers == 1:
            work(argparse.Namespace(**{**vars(args), "claim": False}))
        else:
            base = [sys.executable, "-u", __file__, "--worker", "--out", str(out), "--backend", args.backend] + \
                   (["--units", args.units] if args.units else [])
            procs = []
            for w in range(args.workers):
                fh = open(log / f"r2_worker{w + 1}.txt", "a", encoding="utf-8")
                procs.append((subprocess.Popen(base + ["--claim"], stdout=fh, stderr=subprocess.STDOUT,
                                               env={**os.environ, "PYTHONIOENCODING": "utf-8"}), fh))
                time.sleep(2)
            while any(p.poll() is None for p, _ in procs):
                time.sleep(args.poll)
                n_done = sum(opath(out, u).exists() for u in units)
                line = f"{time.strftime('%Y-%m-%dT%H:%M:%S')} [R2] files done {n_done}/{len(units)}, elapsed {(time.time() - t0) / 3600:.2f} h"
                print(line, flush=True)
                with open(log / "progress.txt", "a", encoding="utf-8") as fp:
                    fp.write(line + "\n")
            for p, fh in procs:
                fh.close()
            codes = [p.returncode for p, _ in procs]
            if any(codes):
                raise SystemExit(f"[R2] worker exit codes {codes}; see {log}")
    done = [u for u in units if opath(out, u).exists()]
    if len(done) != len(units):
        raise SystemExit(f"[R2] only {len(done)} of {len(units)} files written")
    worst = max(float(np.load(opath(out, u))["check_max_abs_diff"]) for u in units)
    msg = (f"A10 R2 predictions: {len(done)}/{len(units)} files; as-observed check worst {worst:.3e} (tolerance {TOL:g}); "
           f"{(time.time() - t0) / 3600:.2f} h")
    print(msg, flush=True)
    (log / "run_summary.txt").write_text(msg, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(ROOT / "results/v0.16/a10"))
    ap.add_argument("--log-dir", default=None)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--units", default=None, help="e.g. r0f0k0,r0f0k1 (default: all 75)")
    ap.add_argument("--backend", default="threading")
    ap.add_argument("--poll", type=float, default=60.0)
    ap.add_argument("--worker", action="store_true")
    ap.add_argument("--claim", action="store_true")
    args = ap.parse_args()
    if args.worker:
        work(args)
    else:
        drive(args)


if __name__ == "__main__":
    main()
