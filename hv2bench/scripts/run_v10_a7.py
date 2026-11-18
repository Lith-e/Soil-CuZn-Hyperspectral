#!/usr/bin/env python
"""v0.10: amendment A7 pre-step (PREREGISTRATION.md, Amendment A7, A7.1; tag prereg-v1-a7). Inference only: every
prediction comes from a SAVED fitted model of B (results/v0.8/a3/models); nothing is fitted, no label is read.

Stages, run in this order by the driver (one output file per inner model B__r{r}f{f}__inner{k}, 75 per stage):
  P0  reload check: the saved inner model re-predicts its as-observed calibration plots; max |difference| to the saved
      {Cu,Zn}__raw_cal (mg/kg), __mu_cal and __sd_cal (log) must be <= 1e-12, else STOP (nothing further runs).
      -> <out>/p0_checks/<unit>__p0.json
  P1  the 16 Lobell-transfer copies (4 soils x 4 levels, analysis_v08_a3b.lob_setup) of the calibration plots.
      -> <out>/lob_cal_units/<unit>__lobcal.npz: cal, {Cu,Zn}__{raw,mu,sd}_cal@lob@s{s}v{v}
  P2  copies of every test input AS PRESENTED. Inputs (21): the as-observed test plot ("obs"), its 16 Lobell-transfer
      copies, its 4 Kubelka-Munk copies k1-k4 (analysis_v08_a3.cond_bundle). Copies (19) applied on top of each input:
      3 MARMIT copies mc0-mc2 (epo.wet_copies on the outer test rows, C = 3, default_rng(150000 + 100 r + f), the same
      draws for all 21 inputs; ranges as A3.3, epo.py:44-50) and the 16 Lobell transfer factors.
      -> <out>/test_copy_units/<unit>__compound.npz: te, inputs, copies (JSON lists), L, eps (3, n_te),
         {Cu,Zn}__{raw,mu,sd} with shape (21, 19, n_te).
      Check: the copies "Lobell level on the as-observed input" must reproduce the saved
      results/v0.8/a3/lob_units/<unit>.npz {t}__{raw,mu,sd}_te@lob@<level> to <= 1e-12, else STOP.

Resume: a finished file is skipped; files are written atomically (run_conformal.save_atomic, or temp + os.replace).
Workers claim units with lock files (run_conformal.claim). A file <out>/STOP stops every worker before its next unit.

    python run_v10_a7.py --out results/v0.10/a7 --log-dir <run folder> --workers 4          driver: P0, P1, P2
    python run_v10_a7.py --out results/v0.10/a7_smoke --units r0f0k0 --limit-te 50 --workers 1   smoke (one unit)
Readings: s_wet and A7a/A7b are not computed here (analysis_v10_a7.py). sd = per-tree SD in log (conformal.base_outputs).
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
from hv2bench import __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench import simulate as S  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from hv2bench.epo import wet_copies  # noqa: E402
from run_conformal import claim, git_info, load_unit, release, save_atomic  # noqa: E402

ROOT = A.ROOT
A3 = ROOT / "results/v0.8/a3"
EL, KEYS = A.EL, ("raw", "mu", "sd")
TOL = 1e-12                       # A7.1 P0 and P2 checks
TEST_SEED, N_MC = 150_000, 3      # A7.1 P2
STAGES = ("p0", "p1", "p2")
SUB = {"p0": ("p0_checks", "__p0.json"), "p1": ("lob_cal_units", "__lobcal.npz"), "p2": ("test_copy_units", "__compound.npz")}
ALL_UNITS = [(r, f, k) for r in range(3) for f in range(5) for k in range(A.INNER_K)]


def uname(r, f, k):
    return f"B__r{r}f{f}__inner{k}"


def opath(out, stage, u):
    d, sfx = SUB[stage]
    return Path(out) / d / (uname(*u) + sfx)


def parse_units(s):
    if not s:
        return ALL_UNITS
    out = []
    for tok in s.split(","):
        r, rest = tok.strip()[1:].split("f")
        f, k = rest.split("k")
        out.append((int(r), int(f), int(k)))
    return out


# ============================================================================ setup and helpers
def setup():
    b = load_bundle(ROOT / "data/HYPERVIEW2", "train", cache_dir=ROOT / "data/features/hv2bench")
    folds = repeated_folds(make_groups(b.y, b.patch["prisma"]), 5, 3, 0)
    Lb = AB.lob_setup(b)
    levels = list(Lb["factors"])
    return dict(b=b, folds=folds, Lb=Lb, levels=levels, inputs=["obs"] + levels + list(A.K_ALL),
                copies=[f"mc{c}" for c in range(N_MC)] + levels, cache={})


def test_draws(ctx, r, f, te):
    """MARMIT draws of the outer test plots (A7.1 P2): epo.wet_copies on the test rows in index order, C = 3,
    default_rng(150000 + 100 r + f); copy-major, so L[c] is the draw of copy c for every test plot."""
    b = ctx["b"]
    w = wet_copies(b.patch["prisma"][te], b.masked["s2"][te], b.wl["prisma"], b.wl["s2"], N_MC,
                   np.random.default_rng(TEST_SEED + 100 * r + f))
    n = len(te)
    return w["L"].reshape(N_MC, n), w["eps"].reshape(N_MC, n), w


def input_bundle(ctx, name):
    """The test input as presented: as observed, a Lobell-transfer copy, or a Kubelka-Munk copy (whole bundle)."""
    if name not in ctx["cache"]:
        b = ctx["b"]
        if name == "obs":
            nb = b
        elif name in ctx["Lb"]["factors"]:
            nb = AB.transfer_bundle(b, *ctx["Lb"]["factors"][name])
        else:
            nb = A.cond_bundle(b, "km", name)
        ctx["cache"][name] = nb
    return ctx["cache"][name]


def copy_bundle(ctx, nb_in, copy, rows, L, E):
    """A copy applied on top of the input nb_in, on the given rows: MARMIT copy mc<c> with the plot's own draw
    (rows' L[c], eps[c]), or a Lobell transfer factor (all rows; only `rows` are predicted)."""
    if copy.startswith("mc"):
        c = int(copy[2:])
        wl = nb_in.wl
        nb = nb_in.copy_with()
        nb.patch["prisma"][rows] = S.marmit(np.clip(nb_in.patch["prisma"][rows], 0, None), wl["prisma"],
                                            L[c][:, None], E[c][:, None])
        nb.masked["s2"][rows] = S.marmit(np.clip(nb_in.masked["s2"][rows], 0, None), wl["s2"], L[c][:, None], E[c][:, None])
        return nb
    return AB.transfer_bundle(nb_in, *ctx["Lb"]["factors"][copy])


def outputs(model, nb, rows, backend):
    from joblib import parallel_config
    with parallel_config(backend=backend):
        return C.base_outputs(model, nb, rows)


def max_diff(o, U, side, sfx=""):
    return {f"{t}__{k}": float(np.abs(o[t][k] - U[f"{t}__{k}_{side}{sfx}"]).max()) for t in EL for k in KEYS}


# ============================================================================ the three stages for one inner model
def run_p0(ctx, model, u, args):
    U = load_unit(A3 / "units" / f"{uname(*u)}.npz")
    o = outputs(model, ctx["b"], U["cal"], args.backend)
    d = max_diff(o, U, "cal")
    return dict(unit=uname(*u), n_cal=int(len(U["cal"])), max_abs_diff=d, worst=max(d.values()),
                passed=bool(max(d.values()) <= TOL), tol=TOL)


def run_p1(ctx, model, u, args):
    U = load_unit(A3 / "units" / f"{uname(*u)}.npz")
    cal = U["cal"]
    arr = dict(cal=cal, levels=json.dumps(ctx["levels"]), signature=ctx["Lb"]["signature"])
    for lvl in ctx["levels"]:
        nb = input_bundle(ctx, lvl)
        for t, d in outputs(model, nb, cal, args.backend).items():
            for k in KEYS:
                arr[f"{t}__{k}_cal@lob@{lvl}"] = d[k]
    return arr, {}


def run_p2(ctx, model, u, args):
    r, f, k = u
    te_all = np.where(ctx["folds"][r] == f)[0]
    U = load_unit(A3 / "units" / f"{uname(*u)}.npz")
    assert np.array_equal(U["te"], te_all)
    L, E, _ = test_draws(ctx, r, f, te_all)
    n = len(te_all) if args.limit_te is None else min(args.limit_te, len(te_all))
    te, L, E = te_all[:n], L[:, :n], E[:, :n]
    ni, nc = len(ctx["inputs"]), len(ctx["copies"])
    out = {f"{t}__{k}": np.full((ni, nc, n), np.nan) for t in EL for k in KEYS}
    for i, name in enumerate(ctx["inputs"]):
        nb_in = input_bundle(ctx, name)
        for j, cp in enumerate(ctx["copies"]):
            o = outputs(model, copy_bundle(ctx, nb_in, cp, te, L, E), te, args.backend)
            for t in EL:
                for key in KEYS:
                    out[f"{t}__{key}"][i, j] = o[t][key]
        gc.collect()
    # check: Lobell copies of the as-observed input = the saved lob_units (A3) to <= 1e-12
    LU = load_unit(A3 / "lob_units" / f"{uname(*u)}.npz")
    assert np.array_equal(LU["te"], te_all) and str(LU["signature"]) == ctx["Lb"]["signature"]
    d = {}
    for lvl in ctx["levels"]:
        j = ctx["copies"].index(lvl)
        for t in EL:
            for key in KEYS:
                d[f"{t}__{key}@{lvl}"] = float(np.abs(out[f"{t}__{key}"][0, j] - LU[f"{t}__{key}_te@lob@{lvl}"][:n]).max())
    worst = max(d.values())
    arr = dict(te=te, inputs=json.dumps(ctx["inputs"]), copies=json.dumps(ctx["copies"]), L=L, eps=E,
               signature=ctx["Lb"]["signature"], test_seed=TEST_SEED + 100 * r + f, lob_check_max_abs_diff=worst,
               **out)
    return arr, dict(lob_check_max_abs_diff=worst, lob_check_passed=bool(worst <= TOL))


# ============================================================================ worker
def stop(out, msg):
    (Path(out) / "STOP").write_text(msg, encoding="utf-8")
    raise SystemExit(f"STOP: {msg}")


def work(args, stage):
    import joblib
    out = Path(args.out)
    git = git_info(ROOT)
    ctx = setup()
    t0 = time.time()
    for u in parse_units(args.units):
        if (out / "STOP").exists():
            raise SystemExit(f"STOP file found: {(out / 'STOP').read_text(encoding='utf-8')}")
        p = opath(out, stage, u)
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists() or (args.claim and not claim(p)):
            continue
        try:
            if p.exists():
                continue
            if stage != "p0":
                p0 = opath(out, "p0", u)
                if not p0.exists() or not json.loads(p0.read_text(encoding="utf-8"))["passed"]:
                    stop(out, f"{uname(*u)}: no passed P0 check before {stage}")
            t1 = time.time()
            model = joblib.load(A3 / "models" / f"{uname(*u)}.joblib")
            t_load = time.time() - t1
            if stage == "p0":
                res = run_p0(ctx, model, u, args) | dict(git=git, version=__version__, load_s=t_load,
                                                          seconds=time.time() - t1)
                tmp = p.parent / ".tmp" / p.name
                tmp.parent.mkdir(exist_ok=True)
                tmp.write_text(json.dumps(res, indent=1), encoding="utf-8")
                os.replace(tmp, p)
                if not res["passed"]:
                    stop(out, f"P0 failed for {uname(*u)}: max |difference| {res['worst']:.3e} > {TOL:g}")
                msg = f"P0 max diff {res['worst']:.1e}"
            else:
                arr, info = (run_p1 if stage == "p1" else run_p2)(ctx, model, u, args)
                if stage == "p2" and not info["lob_check_passed"]:
                    stop(out, f"P2 check failed for {uname(*u)}: Lobell copies differ from lob_units by "
                              f"{info['lob_check_max_abs_diff']:.3e} > {TOL:g}")
                save_atomic(p, version=__version__, git=json.dumps(git), **arr)
                msg = "" if stage == "p1" else f"lob check {info['lob_check_max_abs_diff']:.1e}"
            del model
            gc.collect()
            print(f"{stage} {uname(*u)} done: load {t_load:.0f}s, {time.time() - t1:.0f}s {msg} "
                  f"(worker elapsed {(time.time() - t0) / 3600:.2f} h)", flush=True)
        finally:
            if args.claim:
                release(p)


# ============================================================================ driver
def progress(out, units):
    return {s: sum(opath(out, s, u).exists() for u in units) for s in STAGES}


def drive(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    log = Path(args.log_dir) if args.log_dir else out / "logs"
    log.mkdir(parents=True, exist_ok=True)
    units = parse_units(args.units)
    meta = dict(version=__version__, git=git_info(ROOT), args=vars(args), units=[uname(*u) for u in units],
                started=time.strftime("%Y-%m-%dT%H:%M:%S"), tol=TOL, test_seed=f"{TEST_SEED} + 100 r + f")
    (out / f"meta_prestep_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    t0 = time.time()
    for stage in STAGES:
        if (out / "STOP").exists():
            raise SystemExit(f"STOP file present: {(out / 'STOP').read_text(encoding='utf-8')}")
        todo = [u for u in units if not opath(out, stage, u).exists()]
        print(f"[{stage}] {len(units) - len(todo)} of {len(units)} files already done", flush=True)
        if todo:
            base = [sys.executable, "-u", __file__, "--worker", "--stage", stage, "--out", str(out),
                    "--backend", args.backend] + (["--units", args.units] if args.units else []) + \
                   (["--limit-te", str(args.limit_te)] if args.limit_te is not None else [])
            if args.workers == 1:
                work(argparse.Namespace(**{**vars(args), "stage": stage, "claim": False}), stage)
            else:
                procs = []
                for w in range(args.workers):
                    fh = open(log / f"{stage}_worker{w + 1}.txt", "a", encoding="utf-8")
                    procs.append((subprocess.Popen(base + ["--claim"], stdout=fh, stderr=subprocess.STDOUT,
                                                   env={**os.environ, "PYTHONIOENCODING": "utf-8"}), fh))
                    time.sleep(2)
                while any(p.poll() is None for p, _ in procs):
                    time.sleep(args.poll)
                    pr = progress(out, units)
                    line = (f"{time.strftime('%Y-%m-%dT%H:%M:%S')} [{stage}] files done {pr[stage]}/{len(units)} "
                            f"(P0 {pr['p0']}, P1 {pr['p1']}, P2 {pr['p2']}), elapsed {(time.time() - t0) / 3600:.2f} h")
                    print(line, flush=True)
                    with open(log / "progress.txt", "a", encoding="utf-8") as fp:
                        fp.write(line + "\n")
                for p, fh in procs:
                    fh.close()
                codes = [p.returncode for p, _ in procs]
                if any(codes):
                    raise SystemExit(f"[{stage}] worker exit codes {codes}; see {log}")
        done = [u for u in units if opath(out, stage, u).exists()]
        if len(done) != len(units):
            raise SystemExit(f"[{stage}] only {len(done)} of {len(units)} files written")
        if stage == "p0":
            bad = [uname(*u) for u in units if not json.loads(opath(out, "p0", u).read_text(encoding="utf-8"))["passed"]]
            if bad:
                stop(out, f"P0 failed for {bad}")
            worst = max(json.loads(opath(out, "p0", u).read_text(encoding="utf-8"))["worst"] for u in units)
            print(f"[p0] all {len(units)} passed; worst max |difference| {worst:.3e} (tolerance {TOL:g})", flush=True)
        if stage == "p2":
            worst = max(float(np.load(opath(out, "p2", u))["lob_check_max_abs_diff"]) for u in units)
            print(f"[p2] Lobell check on the as-observed inputs: worst {worst:.3e} (tolerance {TOL:g})", flush=True)
    pr = progress(out, units)
    msg = (f"A7 pre-step: P0 {pr['p0']}/{len(units)}, P1 {pr['p1']}/{len(units)}, P2 {pr['p2']}/{len(units)} files; "
           f"{(time.time() - t0) / 3600:.2f} h")
    print(msg, flush=True)
    (log / "run_summary.txt").write_text(msg, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results/v0.10/a7"))
    ap.add_argument("--log-dir", default=None)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--units", default=None, help="e.g. r0f0k0,r0f0k1 (default: all 75)")
    ap.add_argument("--limit-te", type=int, default=None, help="P2 on the first n test plots only (smoke)")
    ap.add_argument("--backend", default="threading")
    ap.add_argument("--poll", type=float, default=60.0)
    ap.add_argument("--worker", action="store_true")
    ap.add_argument("--stage", choices=STAGES)
    ap.add_argument("--claim", action="store_true")
    args = ap.parse_args()
    if args.worker:
        work(args, args.stage)
    else:
        drive(args)


if __name__ == "__main__":
    main()
