#!/usr/bin/env python
"""v0.8: amendment A3 fits (PREREGISTRATION.md, tag prereg-v1-a3): exact-match tests, the B refit, the A2 moisture table.

    python run_v08_a3.py --stage test  --claim --out results/v0.8/a3 ...   exact-match test fits (A3.0 g)
    python run_v08_a3.py --stage check         --out results/v0.8/a3 ...   compare them with the saved units -> PASS / FAIL
    python run_v08_a3.py --stage fit   --claim --out results/v0.8/a3 ...   the long run (refuses to start without PASS)

Everything fits the Cu and Zn models only (HypeSpectralInFold(elements=("Cu", "Zn")); --elements all = fallback).

Test units (repeat 0, fold 0), compared with the saved A2 units (results/v0.6/a2/units), max |difference| <= 1e-9 mg/kg
on the Cu and Zn predictions under every condition both hold (as observed, MARMIT m1-m7, Kubelka-Munk k1-k4):
  T_nozero     in-fold winner, drop_bands = ZERO_BANDS (the A2.3 model)        vs nozero__r0f0
  T_aug_only   augmentation only, A2.4 definition (zero bands removed)         vs aug_only__r0f0
  winner_clr, winner_sgd1  r0f0 (real A3.8a units; the band rule changes none of their inputs) vs the saved pilot units
The remaining repeat-0 winner_clr / winner_sgd1 units are compared as they finish in the fit stage (stop rule).

Fit units, claimed in this order (A3.9):
  1  B full, r0-r2     main model B = HypeSpectralInFold(drop_bands=PRISMA_DROP_AUDIT): 15 full fits
  2  A3.8a models      aug_only (drop_bands = PRISMA_DROP_AUDIT, filter_all, K_aug = 3, wet_seed = 60000 + 100 r + f),
                       winner_clr, winner_sgd1 (A2.4 definitions), r0-r2
  3  B inner, r0-r2    75 inner CV+ fits (K = 5; inner folds seeded 10000 + 100 r + f, run_conformal.unit_indices)
Saved per unit (units/<name>.npz; one file per fit, finished units are skipped on restart):
  B units    per element and condition: prediction (mg/kg), target-space prediction, per-tree SD for the outer test
             fold (full units also the tree quantiles); inner units also the calibration fold as observed.
             Keys as in the v0.4 conformal units for the as-observed condition (<el>__raw_te, __mu_te, __sd_te,
             __q_te, __mu_cal, __sd_cal); other conditions carry the suffix @moisture@m1 ... @km@k4.
  A3.8a      P@clean@-, P@moisture@m1..m7, P@km@k1..k4 (as in run_v06_a2.py; unfitted elements are NaN).
Fitted models (models/<name>.joblib, compress 3): every B unit and the repeat-0 A3.8a units. Each saved model is
reloaded and must reproduce the stored as-observed predictions (max |difference| <= 1e-9 mg/kg), else STOP.
A STOP file in the output folder makes every worker stop before its next unit.
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench import simulate as S  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import PRISMA_DROP_AUDIT, load_bundle  # noqa: E402
from hv2bench.epo import ZERO_BANDS, HypeSpectralInFoldEPO  # noqa: E402
from hv2bench.features_invariant import Transformed  # noqa: E402
from hv2bench.models_classical import HypeSpectralInFold  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import TREE_Q, claim, git_info, load_unit, release, save_atomic, unit_indices  # noqa: E402
from run_v06_a2 import _both  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SAVED = ROOT / "results/v0.6/a2/units"
A38 = ["aug_only", "winner_clr", "winner_sgd1"]
TOL = 1e-9          # mg/kg (A3.0 g, h)
INNER_K = 5
DISK_LIMIT_GB = 400  # A3.9
# every saved fitted model, in units of one full-fit model: 15 B full + 75 B inner (4/5 of the rows) + 5 aug_only
# (4x the rows) + 10 CLR / SG (ESTB table)
DISK_UNITS = 15 + 75 * 0.8 + 5 * 4 + 10


def conditions():
    out = [("clean", "-", lambda b: b)]
    for name, L, eps in S.MOISTURE_LEVELS[1:]:
        out.append(("moisture", name, lambda b, L=L, e=eps: _both(b, lambda X, wl: S.marmit(X, wl, L, e))))
    for name, w in S.KM_LEVELS:
        out.append(("km", name, lambda b, w=w: _both(b, lambda X, wl: S.km_wet(X, wl, w))))
    return out


def test_units():
    return [("T_nozero", 0, 0, None), ("T_aug_only", 0, 0, None), ("winner_clr", 0, 0, None), ("winner_sgd1", 0, 0, None)]


def fit_units():
    U = [("B", r, f, "full") for r in range(3) for f in range(5)]
    U += [(m, r, f, None) for r in range(3) for m in A38 for f in range(5)]
    U += [("B", r, f, f"inner{k}") for r in range(3) for f in range(5) for k in range(INNER_K)]
    return U


def uname(m, r, f, part):
    return f"{m}__r{r}f{f}" + (f"__{part}" if part else "")


def upath(out, *u):
    return out / "units" / (uname(*u) + ".npz")


def mpath(out, *u):
    return out / "models" / (uname(*u) + ".joblib")


def saves_model(m, r):
    return m == "B" or (m in A38 and r == 0)


def make_model(m, args, r, f):
    kw = dict(n_estimators=args.hs_trees, rfe_trees=args.hs_rfe_trees, n_jobs=args.n_jobs, elements=args.el)
    seed = 60_000 + 100 * r + f
    if m == "B":
        return HypeSpectralInFold(drop_bands=PRISMA_DROP_AUDIT, **kw)
    if m == "T_nozero":
        return HypeSpectralInFold(drop_bands=ZERO_BANDS, **kw)
    if m == "T_aug_only":
        return HypeSpectralInFoldEPO(use_epo=False, K_aug=3, wet_seed=seed, **kw)   # A2.4: zero bands, filter_all
    if m == "aug_only":
        return HypeSpectralInFoldEPO(use_epo=False, K_aug=3, wet_seed=seed, drop_bands=PRISMA_DROP_AUDIT,
                                     filter_all=True, **kw)
    if m in ("winner_clr", "winner_sgd1"):
        return Transformed(HypeSpectralInFold(**kw), m.split("_")[1])
    raise KeyError(m)


def cu_zn(P):
    return P[:, [TARGETS.index("Cu"), TARGETS.index("Zn")]]


def run_unit(args, out, b, groups, folds, m, r, f, part):
    from joblib import parallel_config
    te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
    fit, cal = unit_indices(part, tr, groups, r, f, INNER_K, 0.2) if part else (tr, np.array([], int))
    t0 = time.time()
    with parallel_config(backend=args.backend):
        model = make_model(m, args, r, f).fit(b, fit, b.y[fit], groups[fit])
        t_fit = time.time() - t0
        arr = dict(te=te, fit_rows=fit, cal=cal, t_fit=t_fit, info=json.dumps(getattr(model, "info", {}), default=str),
                   elements=json.dumps(args.el), backend=args.backend, n_jobs=args.n_jobs)
        if m == "B":
            for fam, lvl, fn in conditions():
                o = C.base_outputs(model, fn(b), te, tree_q=TREE_Q if part == "full" else None)
                sfx = "" if fam == "clean" else f"@{fam}@{lvl}"
                for t, d in o.items():
                    arr[f"{t}__raw_te{sfx}"], arr[f"{t}__mu_te{sfx}"], arr[f"{t}__sd_te{sfx}"] = d["raw"], d["mu"], d["sd"]
                    if "q" in d:
                        arr[f"{t}__q_te{sfx}"] = d["q"]
            if len(cal):
                for t, d in C.base_outputs(model, b, cal).items():
                    arr[f"{t}__raw_cal"], arr[f"{t}__mu_cal"], arr[f"{t}__sd_cal"] = d["raw"], d["mu"], d["sd"]
            ref = np.stack([arr[f"{t}__raw_te"] for t in ("Cu", "Zn")], 1)
        else:
            for fam, lvl, fn in conditions():
                arr[f"P@{fam}@{lvl}"] = model.predict(fn(b), te)
            ref = cu_zn(arr["P@clean@-"])
        arr["t_pred"] = time.time() - t0 - t_fit
        arr["model_bytes"], arr["t_save"], arr["reload_max_abs_diff"] = 0, 0.0, np.nan
        if saves_model(m, r) and not args.no_models:
            t1 = time.time()
            mp = mpath(out, m, r, f, part)
            tmp = mp.parent / ".tmp" / mp.name
            tmp.parent.mkdir(parents=True, exist_ok=True)
            joblib.dump(model, tmp, compress=3)
            os.replace(tmp, mp)
            del model
            gc.collect()
            back = joblib.load(mp)
            d = float(np.abs(cu_zn(back.predict(b, te)) - ref).max())
            del back
            gc.collect()
            arr["model_bytes"], arr["t_save"], arr["reload_max_abs_diff"] = mp.stat().st_size, time.time() - t1, d
            if not d <= TOL:
                stop(out, f"{uname(m, r, f, part)}: reloaded model differs from the stored predictions by {d:.3e} mg/kg")
    return arr


def stop(out, msg):
    (out / "STOP").write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n", encoding="utf-8")
    raise SystemExit(f"STOP: {msg}")


# ============================================================================ exact-match comparison
def compare(new, old):
    """Max |difference| of the Cu and Zn predictions over every condition both units hold; (max, n conditions)."""
    if not np.array_equal(new["te"], old["te"]):
        return np.inf, 0
    keys = [k for k in new if k.startswith("P@") and k in old]
    return max(float(np.abs(cu_zn(new[k]) - cu_zn(old[k])).max()) for k in keys), len(keys)


SAVED_OF = {"T_nozero": "nozero", "T_aug_only": "aug_only", "winner_clr": "winner_clr", "winner_sgd1": "winner_sgd1"}


def check(args, out):
    rows, ok = [], True
    for u in test_units():
        m, r, f, _ = u
        if not upath(out, *u).exists():
            raise SystemExit(f"test unit {uname(*u)} is missing")
        new, old = load_unit(upath(out, *u)), load_unit(SAVED / f"{SAVED_OF[m]}__r{r}f{f}.npz")
        d, n = compare(new, old)
        t_new, t_old = float(new["t_fit"]), float(old["t_fit"])
        passed = bool(d <= TOL and n == len(conditions()))
        ok &= passed
        rows.append({"test unit": uname(*u), "saved unit": f"{SAVED_OF[m]}__r{r}f{f}", "conditions compared": n,
                     "max |difference| mg/kg": d, "pass (<= 1e-9)": passed, "fit s, Cu and Zn only": t_new,
                     "fit s, saved six-element unit": t_old, "ratio": t_new / t_old,
                     "model file GB": float(new["model_bytes"]) / 1e9})
    T = pd.DataFrame(rows)
    an = out / "tests" / time.strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)
    T.to_csv(an / "exact_match.csv", index=False)
    sizes = T[T["model file GB"] > 0]["model file GB"]
    one = float(sizes.mean()) if len(sizes) else float("nan")
    proj = one * DISK_UNITS
    disk_ok = bool(not (proj > DISK_LIMIT_GB))
    ratio = float(T.ratio.mean())
    L = ["# A3.0 (g) exact-match tests: Cu-and-Zn-only refits vs the saved six-element units", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a3. Repeat 0, fold 0; elements "
         f"{args.el}; n_jobs {args.n_jobs}, backend {args.backend}. Tolerance {TOL:g} mg/kg on the Cu and Zn "
         "predictions under every condition (as observed, MARMIT m1–m7, Kubelka–Munk k1–k4).", "",
         T.to_markdown(index=False, floatfmt=".3g"), "",
         f"**Result: {'PASS' if ok else 'FAIL'}** ({int(T['pass (<= 1e-9)'].sum())} of {len(T)} tests).", "",
         f"Measured fit time, Cu and Zn only / saved six-element fit: mean ratio {ratio:.2f} (the estimate assumed "
         f"0.33). Model file of one full fit (winner + CLR, winner + SG derivative): {one:.2f} GB; projected total for "
         f"all saved models ({DISK_UNITS:g} full-fit equivalents): {proj:.0f} GB (limit {DISK_LIMIT_GB} GB) → "
         f"**{'ok' if disk_ok else 'OVER THE LIMIT'}**.", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    res = {"pass": bool(ok), "disk_ok": disk_ok, "ratio": ratio, "model_gb": one, "projected_gb": proj,
           "rows": T.to_dict("records"), "table": str(an / "table.md")}
    (out / "tests" / ("PASS.json" if ok and disk_ok else "FAIL.json")).write_text(json.dumps(res, indent=2, default=str))
    (out / "run_summary.txt").write_text(
        f"exact-match tests {'PASS' if ok else 'FAIL'} ({int(T['pass (<= 1e-9)'].sum())}/{len(T)}; max |diff| "
        f"{T['max |difference| mg/kg'].max():.2e} mg/kg); Cu/Zn-only fit time ratio {ratio:.2f}; one model {one:.2f} GB, "
        f"projected {proj:.0f} GB", encoding="utf-8")
    print("\n".join(L))
    if not (ok and disk_ok):
        raise SystemExit(1)


def check_r0_refit(out, m, r, f, arr):
    """Stop rule (A3.8a): every repeat-0 winner_clr / winner_sgd1 unit must reproduce the saved pilot unit."""
    if m in ("winner_clr", "winner_sgd1") and r == 0:
        d, n = compare(arr, load_unit(SAVED / f"{m}__r{r}f{f}.npz"))
        print(f"  exact-match check {m} r{r}f{f}: max |difference| {d:.2e} mg/kg over {n} conditions", flush=True)
        if not d <= TOL:
            stop(out, f"{m} r{r}f{f} does not reproduce the saved pilot unit (max |difference| {d:.3e} mg/kg)")


# ============================================================================ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["test", "check", "fit"], required=True)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--cache-dir", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--claim", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=6)
    ap.add_argument("--backend", default="threading")
    ap.add_argument("--hs-trees", type=int, default=5000)
    ap.add_argument("--hs-rfe-trees", type=int, default=1000)
    ap.add_argument("--elements", nargs="+", default=["Cu", "Zn"], help="'all' = six elements (the A3.0 g fallback)")
    ap.add_argument("--no-models", action="store_true", help="smoke tests only: do not save fitted models")
    ap.add_argument("--smoke", action="store_true", help="synthetic-data smoke test: no PASS guard, no comparison "
                                                         "with saved units, repeat 0 fold 0 and inner fold 0 only")
    args = ap.parse_args()
    args.el = None if args.elements == ["all"] else tuple(args.elements)
    out = Path(args.out)
    (out / "units").mkdir(parents=True, exist_ok=True)
    (out / "models").mkdir(exist_ok=True)
    (out / "tests").mkdir(exist_ok=True)
    git = git_info(ROOT)
    t0 = time.time()
    if args.stage == "check":
        return check(args, out)
    units = test_units() if args.stage == "test" else [u for u in fit_units() if u not in test_units()]
    if args.smoke:
        units = [u for u in units if u[1] == 0 and u[2] == 0 and u[3] in (None, "full", "inner0")]
    elif args.stage == "fit" and not (out / "tests" / "PASS.json").exists():
        raise SystemExit("no tests/PASS.json: run --stage test and --stage check first (A3.0 g)")
    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    groups = make_groups(b.y, b.patch["prisma"])
    folds = repeated_folds(groups, 5, 3, 0)
    (out / f"config_{args.stage}_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(
        json.dumps({k: v for k, v in vars(args).items()} | {
            "version": __version__, **git, "prereg_tag": "prereg-v1-a3", "band_list_B": list(PRISMA_DROP_AUDIT),
            "zero_bands": list(ZERO_BANDS), "wet_seed": "60000 + 100 r + f", "inner_seed": "10000 + 100 r + f",
            "inner_k": INNER_K, "tolerance_mgkg": TOL, "tree_quantiles": TREE_Q, "km_levels": S.KM_LEVELS,
            "moisture_levels": S.MOISTURE_LEVELS, "units": [uname(*u) for u in units]}, indent=2, default=str))
    for u in units:
        if (out / "STOP").exists():
            raise SystemExit("STOP file present: " + (out / "STOP").read_text(encoding="utf-8").strip())
        p = upath(out, *u)
        if p.exists() or (args.claim and not claim(p)):
            continue
        try:
            if p.exists():
                continue
            arr = run_unit(args, out, b, groups, folds, *u)
            if not args.smoke and args.stage == "fit":
                check_r0_refit(out, u[0], u[1], u[2], arr)
            save_atomic(p, version=__version__, git=json.dumps(git), **arr)
            print(f"{uname(*u)} fit {arr['t_fit']:.0f}s pred {arr['t_pred']:.0f}s save {arr['t_save']:.0f}s "
                  f"model {arr['model_bytes'] / 1e9:.2f} GB (elapsed {(time.time() - t0) / 3600:.2f} h)", flush=True)
        finally:
            if args.claim:
                release(p)
    n = len(list((out / "units").glob("*.npz")))
    (out / "run_summary.txt").write_text(f"{args.stage}: {n} units on disk", encoding="utf-8")
    print(f"collected {n} units", flush=True)
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
