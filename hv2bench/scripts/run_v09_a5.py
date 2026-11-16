#!/usr/bin/env python
"""v0.9: Amendment A5 fits (PREREGISTRATION.md, "Amendment A5", tag prereg-v1-a5): candidates F1 and F2 for Cu and Zn.

    python run_v09_a5.py --stage test  --out results/v0.9/a5 ...           A5.6 equivalence fit: F1 with an EMPTY SWIR-1
                                                                           set, repeat 0 fold 0 full (5,000 trees)
    python run_v09_a5.py --stage check --out results/v0.9/a5 ...           compare it with B's saved unit -> PASS / FAIL
    python run_v09_a5.py --stage fit   --out results/v0.9/a5 --claim ...   the real fits (refuse to start without PASS)
    python run_v09_a5.py --stage fit   --out results/v0.9/a5_smoke --smoke --hs-trees 200 --hs-rfe-trees 200 --claim
                                                                           permuted-label check (A5.6): repeat 0 fold 0
                                                                           only; never used for the real analysis

Candidates (A5.1; nothing else is fitted under A5; B is not refitted, its saved units are reused by the analysis):
  F1 "no SWIR-1"  HypeSpectralInFold(drop_bands = PRISMA_DROP_AUDIT + SWIR-1): the 32 SWIR-1 bands are removed from
                  every PRISMA input (PCA and raw-band candidates); 148 bands in the Cu and Zn input.
  F2 "block PCA"  HypeSpectralInFold(drop_bands = PRISMA_DROP_AUDIT, block_bands = SWIR-1, block_components = (3, 17)):
                  B's 180 bands; two PRISMA PCAs fitted in-fold (SWIR-1 only: 3 components; the other 148 bands: 17);
                  raw-band candidates as in B.
  Everything else as B: S2 PCA 12, 7 raw bands + band 191, RFE, k grid, tree grid, 5,000 trees, random_state = 1,
  elements Cu and Zn only, folds repeated_folds(groups, 5, 3, 0), inner CV+ folds as B (run_conformal.unit_indices,
  K = 5, seed 10000 + 100 r + f).
  SWIR-1 = the PRISMA columns of A4 group "SWIR-1" (zones Z5-Z8 of A3.7 on B's 180 input bands; analysis_v08_a4.group_cols).

Units, claimed in this order: F1 full r0-r2, F2 full r0-r2, then F1 inner, F2 inner (15 + 15 + 75 + 75 = 180 fits).
Saved per unit (units/<cand>__r<r>f<f>__<full|innerK>.npz; finished units are skipped on restart), with the keys of
B's units (run_v08_a3.run_unit) so that analysis_v08_a3 helpers read them unchanged:
  <el>__raw_te / __mu_te / __sd_te (full units also __q_te) for the 12 conditions (as observed; suffix @moisture@m1 ..
  m7, @km@k1 .. k4), and for the 16 Lobell-transfer copies (suffix @lob@s<soil>v<vol%>, made exactly as
  analysis_v08_a3b.stage_lobpred makes them for B: lob_setup + transfer_bundle; its input signature is stored);
  inner units also <el>__raw_cal / __mu_cal / __sd_cal (calibration fold, as observed).
Fitted models (models/<name>.joblib, compress 3): every full unit (needed for a possible A5.4 Shapley run); inner units
unless --no-inner-models. Each saved model is reloaded and must reproduce the stored as-observed Cu and Zn predictions
(max |difference| <= 1e-9 mg/kg), else STOP. A STOP file in the output folder stops every worker before its next unit.

--smoke: labels permuted with default_rng(12345) (the permutation analysis_v08_a3.setup uses), repeat 0 fold 0 only
(full + inner0-4 of F1 and F2), no PASS guard. Smoke units must never be read by the real analysis.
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
from hv2bench import __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench import simulate as S  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import PRISMA_DROP_AUDIT, load_bundle  # noqa: E402
from hv2bench.models_classical import HypeSpectralInFold  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3b as Q  # noqa: E402
import analysis_v08_a4 as A4  # noqa: E402
from run_conformal import TREE_Q, claim, git_info, load_unit, release, save_atomic, unit_indices  # noqa: E402
from run_v08_a3 import conditions, cu_zn  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
B_UNITS = ROOT / "results/v0.8/a3/units"
B_LOB = ROOT / "results/v0.8/a3/lob_units"
CANDS = ("F1", "F2")
TOL = 1e-9                  # mg/kg (A5.6)
INNER_K = 5
F2_COMPONENTS = (3, 17)     # A5.1
N_SWIR1, N_B = 32, 180      # A5 status paragraph; A3.7
PERM_SEED = 12345           # analysis_v08_a3.setup


def swir1_bands(b):
    """The 32 SWIR-1 PRISMA band indices (full 230-band numbering) of B's input: A4 group 'SWIR-1'."""
    G = A4.group_cols(b.wl["prisma"], b.wl["s2"])
    name, pc, sc = G[2]
    assert name == "SWIR-1" and len(pc) == N_SWIR1 and len(sc) == 0
    return [int(v) for v in pc]


def make_model(cand, args, swir1):
    kw = dict(n_estimators=args.hs_trees, rfe_trees=args.hs_rfe_trees, n_jobs=args.n_jobs, elements=("Cu", "Zn"))
    if cand == "F1":
        return HypeSpectralInFold(drop_bands=sorted(set(PRISMA_DROP_AUDIT) | set(swir1)), **kw)
    if cand == "F1empty":                            # A5.6 test: F1 with an empty SWIR-1 set must reproduce B
        return HypeSpectralInFold(drop_bands=sorted(set(PRISMA_DROP_AUDIT) | set()), **kw)
    if cand == "F2":
        return HypeSpectralInFold(drop_bands=PRISMA_DROP_AUDIT, block_bands=swir1, block_components=F2_COMPONENTS, **kw)
    raise KeyError(cand)


def fit_units():
    U = [(c, r, f, "full") for c in CANDS for r in range(3) for f in range(5)]
    U += [(c, r, f, f"inner{k}") for c in CANDS for r in range(3) for f in range(5) for k in range(INNER_K)]
    return U


TEST_UNIT = ("F1empty", 0, 0, "full")


def uname(c, r, f, part):
    return f"{c}__r{r}f{f}__{part}"


def run_unit(args, out, b, Y, groups, folds, Lb, swir1, c, r, f, part, unit_dir):
    from joblib import parallel_config
    te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
    fit, cal = unit_indices(part, tr, groups, r, f, INNER_K, 0.2)
    t0 = time.time()
    with parallel_config(backend=args.backend):
        model = make_model(c, args, swir1).fit(b, fit, Y[fit], groups[fit])
        t_fit = time.time() - t0
        n_bands = int(model.keep.sum())
        arr = dict(te=te, fit_rows=fit, cal=cal, t_fit=t_fit, info=json.dumps(getattr(model, "info", {}), default=str),
                   elements=json.dumps(["Cu", "Zn"]), backend=args.backend, n_jobs=args.n_jobs, n_prisma_bands=n_bands,
                   swir1=np.array(swir1), signature=Lb["signature"], levels=json.dumps(list(Lb["factors"])),
                   smoke=bool(args.smoke), hs_trees=args.hs_trees, hs_rfe_trees=args.hs_rfe_trees)
        for fam, lvl, fn in conditions():
            o = C.base_outputs(model, fn(b), te, tree_q=TREE_Q if part == "full" else None)
            sfx = "" if fam == "clean" else f"@{fam}@{lvl}"
            for t, d in o.items():
                arr[f"{t}__raw_te{sfx}"], arr[f"{t}__mu_te{sfx}"], arr[f"{t}__sd_te{sfx}"] = d["raw"], d["mu"], d["sd"]
                if "q" in d:
                    arr[f"{t}__q_te{sfx}"] = d["q"]
        for lvl, (Fp, Fs) in Lb["factors"].items():              # as analysis_v08_a3b.stage_lobpred for B
            for t, d in C.base_outputs(model, Q.transfer_bundle(b, Fp, Fs), te).items():
                for key in ("raw", "mu", "sd"):
                    arr[f"{t}__{key}_te@lob@{lvl}"] = d[key]
        if len(cal):
            for t, d in C.base_outputs(model, b, cal).items():
                arr[f"{t}__raw_cal"], arr[f"{t}__mu_cal"], arr[f"{t}__sd_cal"] = d["raw"], d["mu"], d["sd"]
        ref = np.stack([arr[f"{t}__raw_te"] for t in ("Cu", "Zn")], 1)
        arr["t_pred"] = time.time() - t0 - t_fit
        arr["model_bytes"], arr["t_save"], arr["reload_max_abs_diff"] = 0, 0.0, np.nan
        if part == "full" or not args.no_inner_models:
            t1 = time.time()
            mp = unit_dir.parent / "models" / (uname(c, r, f, part) + ".joblib")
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
                stop(out, f"{uname(c, r, f, part)}: reloaded model differs from the stored predictions by {d:.3e} mg/kg")
    return arr


def stop(out, msg):
    (out / "STOP").write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n", encoding="utf-8")
    raise SystemExit(f"STOP: {msg}")


# ============================================================================ A5.6 equivalence check
def check(args, out):
    p = out / "test_units" / (uname(*TEST_UNIT) + ".npz")
    if not p.exists():
        raise SystemExit(f"test unit {p} is missing: run --stage test first")
    new = load_unit(p)
    old = load_unit(B_UNITS / "B__r0f0__full.npz") | load_unit(B_LOB / "B__r0f0__full.npz")
    assert np.array_equal(new["te"], old["te"])
    rows = []
    for k in sorted(k for k in new if "__" in k and k.split("__")[0] in ("Cu", "Zn") and "_cal" not in k):
        if k not in old:
            raise SystemExit(f"B's saved unit has no key {k}")
        a, o = new[k].astype(float), old[k].astype(float)
        rows.append(dict(key=k, max_abs_diff=float(np.abs(a - o).max()), n=int(a.size)))
    T = pd.DataFrame(rows)
    raw = T[T.key.str.contains("__raw_te")]
    n_cond = raw.key.str.split("__raw_te").str[1].nunique()
    ok = bool(len(raw) == 2 * 28 and n_cond == 28 and raw.max_abs_diff.max() <= TOL)
    an = out / "tests" / time.strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)
    T.to_csv(an / "equivalence.csv", index=False)
    b_t = float(load_unit(B_UNITS / "B__r0f0__full.npz")["t_fit"])
    res = {"pass": ok, "conditions": int(n_cond), "max_abs_diff_raw_mgkg": float(raw.max_abs_diff.max()),
           "max_abs_diff_any_key": float(T.max_abs_diff.max()), "n_keys": int(len(T)),
           "n_prisma_bands": int(new["n_prisma_bands"]), "t_fit_s": float(new["t_fit"]), "t_pred_s": float(new["t_pred"]),
           "t_save_s": float(new["t_save"]), "model_gb": float(new["model_bytes"]) / 1e9, "b_t_fit_s_same_unit": b_t,
           "table": str(an / "equivalence.csv")}
    L = ["# A5.6 equivalence test: F1 with an empty SWIR-1 set vs B's saved unit (repeat 0, fold 0, full fit)", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a5. Compared: every Cu and Zn key "
         f"(raw mg/kg, target-space mean, per-tree SD, tree quantiles) under the 12 conditions of B's unit "
         f"({B_UNITS.relative_to(ROOT)}) and the 16 Lobell-transfer copies ({B_LOB.relative_to(ROOT)}). Tolerance {TOL:g} "
         "mg/kg on the raw predictions.", "",
         f"**Result: {'PASS' if ok else 'FAIL'}**: {n_cond} conditions, max |difference| of the raw predictions "
         f"{res['max_abs_diff_raw_mgkg']:.3e} mg/kg (any key {res['max_abs_diff_any_key']:.3e}); "
         f"{res['n_prisma_bands']} PRISMA bands in the Cu and Zn input.", "",
         f"Timing of this unit (one worker, n_jobs {args.n_jobs}): fit {res['t_fit_s']:.0f} s, predictions "
         f"{res['t_pred_s']:.0f} s, save + reload {res['t_save_s']:.0f} s, model {res['model_gb']:.2f} GB. B's same unit "
         f"(4 workers in parallel): fit {b_t:.0f} s.", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    (out / "tests" / ("PASS.json" if ok else "FAIL.json")).write_text(json.dumps(res, indent=2))
    (out / "run_summary.txt").write_text(
        f"A5.6 equivalence {'PASS' if ok else 'FAIL'}: F1 with empty SWIR-1 set vs B r0f0 full, {n_cond} conditions, "
        f"max |diff| {res['max_abs_diff_raw_mgkg']:.2e} mg/kg; fit {res['t_fit_s']:.0f} s, model {res['model_gb']:.2f} GB",
        encoding="utf-8")
    print("\n".join(L))
    if not ok:
        raise SystemExit(1)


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
    ap.add_argument("--no-inner-models", action="store_true", help="do not save the fitted inner CV+ models")
    ap.add_argument("--smoke", action="store_true", help="PERMUTED labels, repeat 0 fold 0 only, no PASS guard")
    args = ap.parse_args()
    out = Path(args.out)
    if args.smoke and args.stage != "fit":
        raise SystemExit("--smoke is for --stage fit")
    if not args.smoke and args.stage == "fit" and (args.hs_trees != 5000 or args.hs_rfe_trees != 1000):
        raise SystemExit("the real fits use 5,000 trees and 1,000 RFE trees (A5.1)")
    if args.smoke and "smoke" not in out.name:
        raise SystemExit("smoke output folder must have 'smoke' in its name")
    for d in ("units", "models", "tests", "test_units"):
        (out / d).mkdir(parents=True, exist_ok=True)
    git = git_info(ROOT)
    t0 = time.time()
    if args.stage == "check":
        return check(args, out)
    if args.stage == "test":
        units, unit_dir = [TEST_UNIT], out / "test_units"
    else:
        units, unit_dir = fit_units(), out / "units"
        if args.smoke:
            units = [u for u in units if u[1] == 0 and u[2] == 0]
        elif not (out / "tests" / "PASS.json").exists():
            raise SystemExit("no tests/PASS.json: run --stage test and --stage check first (A5.6)")
    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    groups = make_groups(b.y, b.patch["prisma"])
    folds = repeated_folds(groups, 5, 3, 0)
    Y = b.y.copy()
    if args.smoke:
        Y = Y[np.random.default_rng(PERM_SEED).permutation(len(Y))]   # labels permuted: no real result is produced
    swir1 = swir1_bands(b)
    Lb = Q.lob_setup(b)
    assert len(Lb["factors"]) == 16, list(Lb["factors"])
    (out / f"config_{args.stage}_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(
        json.dumps(vars(args) | {
            "version": __version__, **git, "prereg_tag": "prereg-v1-a5", "band_list_B_drop": list(PRISMA_DROP_AUDIT),
            "swir1_bands": swir1, "swir1_nm": [float(b.wl["prisma"][i]) for i in swir1], "f2_components": F2_COMPONENTS,
            "inner_seed": "10000 + 100 r + f", "inner_k": INNER_K, "tolerance_mgkg": TOL, "tree_quantiles": TREE_Q,
            "km_levels": S.KM_LEVELS, "moisture_levels": S.MOISTURE_LEVELS, "lob_levels": list(Lb["factors"]),
            "lob_signature": Lb["signature"], "label_permutation_seed": PERM_SEED if args.smoke else None,
            "units": [uname(*u) for u in units]}, indent=2, default=str))
    for u in units:
        if (out / "STOP").exists():
            raise SystemExit("STOP file present: " + (out / "STOP").read_text(encoding="utf-8").strip())
        p = unit_dir / (uname(*u) + ".npz")
        if p.exists() or (args.claim and not claim(p)):
            continue
        try:
            if p.exists():
                continue
            arr = run_unit(args, out, b, Y, groups, folds, Lb, swir1, *u, unit_dir=unit_dir)
            save_atomic(p, version=__version__, git=json.dumps(git), **arr)
            print(f"{uname(*u)} bands {arr['n_prisma_bands']} fit {arr['t_fit']:.0f}s pred {arr['t_pred']:.0f}s "
                  f"save {arr['t_save']:.0f}s model {arr['model_bytes'] / 1e9:.2f} GB "
                  f"(elapsed {(time.time() - t0) / 3600:.2f} h)", flush=True)
        finally:
            if args.claim:
                release(p)
    n = len(list(unit_dir.glob("*.npz")))
    (out / "run_summary.txt").write_text(f"{args.stage}{' (SMOKE, permuted labels)' if args.smoke else ''}: "
                                         f"{n} units on disk", encoding="utf-8")
    print(f"collected {n} units", flush=True)
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
