#!/usr/bin/env python
"""v0.15: Amendment A9 predictions (PREREGISTRATION.md, Amendment A9; tag prereg-v1-a9). Inference only: every
prediction comes from a SAVED fitted model of B (results/v0.8/a3/models); nothing is fitted, no label is read.

Stages, run in this order by the driver:
  fits   (once) hick_v15.hick_setup: transfer fit of the 28 Hick soils, convergence of the 107 (soil, level) pairs
         (A9.1), the bands touched by the soil-14 spike. -> <out>/fits/{soil_fits.csv, pairs.csv, spike_bands.csv,
         fits.json}. Pairs whose fit has not converged are dropped from every later stage.
  pred   one file per unit (75 inner models B__r{r}f{f}__inner{k} + the 5 repeat-0 full models B__r0f{f}__full):
         1. as-observed check (A9.6): the reloaded model re-predicts its own test plots; max |difference| to the saved
            results/v0.8/a3/units/<unit>.npz {Cu,Zn}__{raw,mu,sd}_te must be <= 1e-12, else STOP.
         2. inner units: the Hick wet copies of every test plot (A9.1; transfer_bundle with the PRISMA / S2 factor of
            each converged level) -> {t}__{raw,mu,sd}_te@lob@s{soil}v{level}, as the Lobell units
            (analysis_v08_a3b.stage_lobpred); and the 214 Hick spectra resampled to the PRISMA and S2A inputs
            (A9.5; analysis_v08_a3b.lab_bundle) -> {t}__{raw,mu,sd}_lab.
            full units (repeat 0): the 214 Hick spectra only (A9.5 drift, as A3.5 b used the repeat-0 fold models).
         -> <out>/hick_units/<unit>.npz (+ <unit>__check.json). Each file carries the hick_setup signature and its
            level list; per-copy and per-load seconds are stored for the timing projection.
Nothing here computes coverage, drift or width (analysis_v15_a9.py does, in a later block).

    python run_v15_a9.py --out results/v0.15/a9 --log-dir <run folder> --workers 4                  full run
    python run_v15_a9.py --out results/v0.15/a9_smoke --units r0f0k0,r0f0k1,r0f0k2,r0f0k3,r0f0k4,r0f0full \
        --soils 1,2 --workers 4                                                                       smoke + timing
Resume: a finished file is skipped; files are written atomically; workers claim units with lock files; a file
<out>/STOP stops every worker before its next unit.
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
import analysis_v08_a3b as AB  # noqa: E402
import hick_v15 as H  # noqa: E402
from hv2bench import __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from run_conformal import claim, git_info, load_unit, release, save_atomic  # noqa: E402

ROOT = A.ROOT
A3 = ROOT / "results/v0.8/a3"
EL, KEYS = A.EL, ("raw", "mu", "sd")
TOL = 1e-12                                       # A9.6
INNER = [(r, f, f"inner{k}") for r in range(3) for f in range(5) for k in range(A.INNER_K)]
FULL = [(0, f, "full") for f in range(5)]
ALL_UNITS = INNER + FULL


def uname(r, f, part):
    return f"B__r{r}f{f}__{part}"


def parse_units(s):
    if not s:
        return ALL_UNITS
    out = []
    for tok in s.split(","):
        r, rest = tok.strip()[1:].split("f", 1)
        f, part = (rest.split("k")[0], f"inner{rest.split('k')[1]}") if "k" in rest else (rest[:-4], "full")
        out.append((int(r), int(f), part))
    return out


def setup(soils=None):
    b = load_bundle(ROOT / "data/HYPERVIEW2", "train", cache_dir=ROOT / "data/features/hv2bench")
    folds = repeated_folds(make_groups(b.y, b.patch["prisma"]), 5, 3, 0)
    Lb = H.hick_setup(b)
    S, P = H.convergence(Lb)
    levels = [k for k in Lb["factors"] if bool(P.set_index("level").converged[k])]
    if soils:
        levels = [k for k in levels if AB.lv(k)[0] in soils]
    lab = AB.lab_bundle(b, Lb["Rp"], Lb["Rs"]["S2A"])
    return dict(b=b, folds=folds, Lb=Lb, S=S, P=P, levels=levels, lab=lab)


def outputs(model, nb, rows, backend):
    from joblib import parallel_config
    with parallel_config(backend=backend):
        return C.base_outputs(model, nb, rows)


# ============================================================================ stage fits (driver, once)
def stage_fits(out, b=None):
    d = Path(out) / "fits"
    if (d / "fits.json").exists():
        return json.loads((d / "fits.json").read_text(encoding="utf-8"))
    d.mkdir(parents=True, exist_ok=True)
    b = b or load_bundle(ROOT / "data/HYPERVIEW2", "train", cache_dir=ROOT / "data/features/hv2bench")
    t0 = time.time()
    Lb = H.hick_setup(b)
    S, P = H.convergence(Lb)
    T, jump = H.spike_bands(Lb, b)
    S.to_csv(d / "soil_fits.csv", index=False)
    P.to_csv(d / "pairs.csv", index=False)
    T.to_csv(d / "spike_bands.csv", index=False)
    info = dict(signature=Lb["signature"], n_soils=int(len(S)), n_pairs=int(len(P)), n_converged=int(P.converged.sum()),
                dropped=P.level[~P.converged].tolist(), soils_not_converged=S.soil[~S.converged].astype(int).tolist(),
                pairs_factor_le0=P.level[P.n_factor_le0_file > 0].tolist(), spike_jump=jump,
                spike_bands=T.to_dict("records"), s2_response_outside_file_grid=Lb["outside"],
                seconds=round(time.time() - t0, 1), clone_commit=H.HICK_COMMIT, version=__version__, git=git_info(ROOT))
    tmp = d / "fits.json.tmp"
    tmp.write_text(json.dumps(info, indent=1, default=str), encoding="utf-8")
    os.replace(tmp, d / "fits.json")
    return info


# ============================================================================ stage pred (one unit)
def run_unit(ctx, model, u, args):
    r, f, part = u
    b = ctx["b"]
    te = np.where(ctx["folds"][r] == f)[0]
    U = load_unit(A3 / "units" / f"{uname(*u)}.npz")
    assert np.array_equal(U["te"], te)
    t1 = time.time()
    o = outputs(model, b, te, args.backend)
    t_obs = time.time() - t1
    d = {f"{t}__{k}": float(np.abs(o[t][k] - U[f"{t}__{k}_te"]).max()) for t in EL for k in KEYS if f"{t}__{k}_te" in U}
    check = dict(unit=uname(*u), n_te=int(len(te)), compared=sorted(d), max_abs_diff=d, worst=max(d.values()),
                 passed=bool(max(d.values()) <= TOL), tol=TOL, seconds_obs=t_obs)
    if not check["passed"]:
        return None, check
    arr = dict(te=te, signature=ctx["Lb"]["signature"], levels=json.dumps(ctx["levels"] if part != "full" else []),
               dataset="Hick2026", clone_commit=H.HICK_COMMIT)
    t_copy = []
    if part != "full":
        for lvl in ctx["levels"]:
            t2 = time.time()
            nb = AB.transfer_bundle(b, *ctx["Lb"]["factors"][lvl])
            for t, dd in outputs(model, nb, te, args.backend).items():
                for k in KEYS:
                    arr[f"{t}__{k}_te@lob@{lvl}"] = dd[k]
            t_copy.append(time.time() - t2)
            del nb
    t3 = time.time()
    rows = np.arange(len(ctx["Lb"]["meta"]))
    for t, dd in outputs(model, ctx["lab"], rows, args.backend).items():
        for k in KEYS:
            arr[f"{t}__{k}_lab"] = dd[k]
    t_lab = time.time() - t3
    arr.update(seconds_copy=np.array(t_copy), seconds_lab=t_lab, seconds_obs=t_obs)
    check.update(n_levels=len(t_copy), seconds_copy_mean=float(np.mean(t_copy)) if t_copy else None, seconds_lab=t_lab)
    return arr, check


def stop(out, msg):
    (Path(out) / "STOP").write_text(msg, encoding="utf-8")
    raise SystemExit(f"STOP: {msg}")


def work(args):
    import joblib
    out = Path(args.out)
    hu = out / "hick_units"
    hu.mkdir(parents=True, exist_ok=True)
    git = git_info(ROOT)
    soils = [int(s) for s in args.soils.split(",")] if args.soils else None
    ctx = setup(soils)
    fits = json.loads((out / "fits" / "fits.json").read_text(encoding="utf-8"))
    if fits["signature"] != ctx["Lb"]["signature"]:
        stop(out, "hick_setup signature differs from fits/fits.json")
    t0 = time.time()
    for u in parse_units(args.units):
        if (out / "STOP").exists():
            raise SystemExit(f"STOP file found: {(out / 'STOP').read_text(encoding='utf-8')}")
        p = hu / f"{uname(*u)}.npz"
        if p.exists() or (args.claim and not claim(p)):
            continue
        try:
            if p.exists():
                continue
            t1 = time.time()
            model = joblib.load(A3 / "models" / f"{uname(*u)}.joblib")
            t_load = time.time() - t1
            arr, check = run_unit(ctx, model, u, args)
            check.update(load_s=t_load, seconds=time.time() - t1, git=git, version=__version__)
            (hu / f"{uname(*u)}__check.json").write_text(json.dumps(check, indent=1), encoding="utf-8")
            if arr is None:
                stop(out, f"as-observed check failed for {uname(*u)}: max |difference| {check['worst']:.3e} > {TOL:g}")
            save_atomic(p, version=__version__, git=json.dumps(git), load_s=t_load, **arr)
            del model
            gc.collect()
            print(f"pred {uname(*u)} done: load {t_load:.1f}s, check {check['worst']:.1e}, {check['n_levels']} copies "
                  f"({check['seconds_copy_mean'] or 0:.2f}s each), lab {check['seconds_lab']:.1f}s, total "
                  f"{time.time() - t1:.0f}s (worker elapsed {(time.time() - t0) / 3600:.2f} h)", flush=True)
        finally:
            if args.claim:
                release(p)


# ============================================================================ driver
def drive(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    log = Path(args.log_dir) if args.log_dir else out / "logs"
    log.mkdir(parents=True, exist_ok=True)
    units = parse_units(args.units)
    meta = dict(version=__version__, git=git_info(ROOT), args=vars(args), units=[uname(*u) for u in units],
                started=time.strftime("%Y-%m-%dT%H:%M:%S"), tol=TOL, prereg_tag="prereg-v1-a9", clone_commit=H.HICK_COMMIT)
    (out / f"meta_a9_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    t0 = time.time()
    fits = stage_fits(out)
    print(f"[fits] {fits['n_converged']} of {fits['n_pairs']} pairs converged; dropped {fits['dropped'] or 'none'}; "
          f"spike bands {len(fits['spike_bands'])}", flush=True)
    hu = out / "hick_units"
    todo = [u for u in units if not (hu / f"{uname(*u)}.npz").exists()]
    print(f"[pred] {len(units) - len(todo)} of {len(units)} files already done", flush=True)
    if todo:
        base = [sys.executable, "-u", __file__, "--worker", "--out", str(out), "--backend", args.backend] + \
               (["--units", args.units] if args.units else []) + (["--soils", args.soils] if args.soils else [])
        if args.workers == 1:
            work(argparse.Namespace(**{**vars(args), "claim": False}))
        else:
            procs = []
            for w in range(args.workers):
                fh = open(log / f"pred_worker{w + 1}.txt", "a", encoding="utf-8")
                procs.append((subprocess.Popen(base + ["--claim"], stdout=fh, stderr=subprocess.STDOUT,
                                               env={**os.environ, "PYTHONIOENCODING": "utf-8"}), fh))
                time.sleep(2)
            while any(p.poll() is None for p, _ in procs):
                time.sleep(args.poll)
                n = sum((hu / f"{uname(*u)}.npz").exists() for u in units)
                line = f"{time.strftime('%Y-%m-%dT%H:%M:%S')} [pred] files done {n}/{len(units)}, elapsed {(time.time() - t0) / 3600:.2f} h"
                print(line, flush=True)
                with open(log / "progress.txt", "a", encoding="utf-8") as fp:
                    fp.write(line + "\n")
            for p, fh in procs:
                fh.close()
            codes = [p.returncode for p, _ in procs]
            if any(codes):
                raise SystemExit(f"[pred] worker exit codes {codes}; see {log}")
    done = [u for u in units if (hu / f"{uname(*u)}.npz").exists()]
    if len(done) != len(units):
        raise SystemExit(f"[pred] only {len(done)} of {len(units)} files written")
    worst = max(json.loads((hu / f"{uname(*u)}__check.json").read_text(encoding="utf-8"))["worst"] for u in units)
    msg = (f"A9 predictions: {len(done)}/{len(units)} unit files; as-observed check worst {worst:.3e} (tol {TOL:g}); "
           f"fits {fits['n_converged']}/{fits['n_pairs']} pairs converged; {(time.time() - t0) / 3600:.2f} h")
    print(msg, flush=True)
    (log / "run_summary.txt").write_text(msg, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results/v0.15/a9"))
    ap.add_argument("--log-dir", default=None)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--units", default=None, help="e.g. r0f0k0,r0f0full (default: 75 inner + 5 full)")
    ap.add_argument("--soils", default=None, help="smoke: restrict the wet copies to these Hick soils, e.g. 1,2")
    ap.add_argument("--backend", default="threading")
    ap.add_argument("--poll", type=float, default=30.0)
    ap.add_argument("--worker", action="store_true")
    ap.add_argument("--claim", action="store_true")
    args = ap.parse_args()
    if args.worker:
        work(args)
    else:
        drive(args)


if __name__ == "__main__":
    main()
