#!/usr/bin/env python
"""v0.9: Amendment A6 fits (PREREGISTRATION.md, "Amendment A6", tag prereg-v1-a6): candidates G1 and G2 for Cu and Zn.

    python run_v09_a6.py --stage test  --out results/v0.9/a6 ...           A6.4 equivalence fits: G1 and G2 with the new
                                                                           columns removed, repeat 0 fold 0 full (5,000 trees)
    python run_v09_a6.py --stage check --out results/v0.9/a6 ...           compare both with B's saved unit -> PASS / FAIL
    python run_v09_a6.py --stage fit   --out results/v0.9/a6 --claim ...   the real fits (refuse to start without PASS)
    python run_v09_a6.py --stage fit   --out results/v0.9/a6_smoke --smoke --hs-trees 200 --hs-rfe-trees 200 --claim
                                                                           permuted-label check (A6.4): repeat 0 fold 0
                                                                           only; never used for the real analysis

Candidates (A6.1; nothing else is fitted under A6; B is not refitted, its saved units are reused by the analysis):
  G1  B + S2 soil-pixel statistics: HypeSpectralInFold(drop_bands = PRISMA_DROP_AUDIT, s2_extra = "G1"): 36 columns
      (per band SD, 25th and 75th percentile of the soil pixels; hv2bench.data.s2_within_plot).
  G2  B + S2 non-soil context: HypeSpectralInFold(drop_bands = PRISMA_DROP_AUDIT, s2_extra = "G2"): 13 columns
      (per band mean of the masked pixels, B's soil mean if none; soil-pixel fraction).
  The new columns enter B's design matrix before RFE (appended after [PRISMA PCA 20, S2 PCA 12, raw bands]); everything
  else as B: 180 PRISMA bands, 7 raw bands + band 191, RFE, k grid, tree grid, 5,000 trees, random_state = 1, elements
  Cu and Zn only, folds repeated_folds(groups, 5, 3, 0). Full fits only (no CV+ inner fits), as-observed data only.
  Columns: data/features/hv2bench/train_s2_within.npz (hv2bench/scripts/prep_a6.py); its signature is stored per unit.

Units, claimed in this order: G1 r0-r2, G2 r0-r2 (15 + 15 = 30 fits).
Saved per unit (units/<cand>__r<r>f<f>__full.npz; finished units are skipped on restart), with the keys of B's units:
  <el>__raw_te / __mu_te / __sd_te / __q_te (as observed only), plus for each element <el>__sel (RFE-selected design
  columns), <el>__n_base (B's design width for this element; columns >= n_base are new), <el>__n_new_kept.
Fitted models (models/<name>.joblib, compress 3). Each saved model is reloaded and must reproduce the stored Cu and Zn
predictions (max |difference| <= 1e-9 mg/kg), else STOP. A STOP file in the output folder stops every worker before
its next unit.

--smoke: labels permuted with default_rng(12345) (the permutation analysis_v08_a3.setup uses), repeat 0 fold 0 only
(G1 and G2 full), no PASS guard. Smoke units must never be read by the real analysis.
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
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import PRISMA_DROP_AUDIT, load_bundle, load_s2_within  # noqa: E402
from hv2bench.models_classical import HS_ORDER, HypeSpectralInFold  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import TREE_Q, claim, git_info, load_unit, release, save_atomic  # noqa: E402
from run_v08_a3 import cu_zn  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
B_UNITS = ROOT / "results/v0.8/a3/units"
CANDS = ("G1", "G2")
N_NEW = {"G1": 36, "G2": 13}  # A6.1
TOL = 1e-9                  # mg/kg (A6.4)
PERM_SEED = 12345           # analysis_v08_a3.setup
EL = ("Cu", "Zn")
TEST_UNITS = [("G1empty", 0, 0, "full"), ("G2empty", 0, 0, "full")]


def make_model(cand, args):
    kw = dict(n_estimators=args.hs_trees, rfe_trees=args.hs_rfe_trees, n_jobs=args.n_jobs, elements=EL,
              drop_bands=PRISMA_DROP_AUDIT)
    if cand in CANDS:
        return HypeSpectralInFold(s2_extra=cand, **kw)
    if cand in ("G1empty", "G2empty"):              # A6.4 test: the new columns removed must reproduce B
        return HypeSpectralInFold(s2_extra=cand[:2], s2_extra_cols=(), **kw)
    raise KeyError(cand)


def fit_units():
    return [(c, r, f, "full") for c in CANDS for r in range(3) for f in range(5)]


def uname(c, r, f, part):
    return f"{c}__r{r}f{f}__{part}"


def attach(b, W):
    b.meta["s2_within"] = {"G1": W["G1"], "G2": W["G2"]}
    return b


def run_unit(args, out, b, Y, groups, folds, sig, c, r, f, part, unit_dir):
    from joblib import parallel_config
    te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
    t0 = time.time()
    with parallel_config(backend=args.backend):
        model = make_model(c, args).fit(b, tr, Y[tr], groups[tr])
        t_fit = time.time() - t0
        arr = dict(te=te, fit_rows=tr, t_fit=t_fit, info=json.dumps(getattr(model, "info", {}), default=str),
                   elements=json.dumps(list(EL)), backend=args.backend, n_jobs=args.n_jobs,
                   n_prisma_bands=int(model.keep.sum()), s2_within_signature=sig, smoke=bool(args.smoke),
                   hs_trees=args.hs_trees, hs_rfe_trees=args.hs_rfe_trees, candidate=c)
        for t, d in C.base_outputs(model, b, te, tree_q=TREE_Q).items():
            arr[f"{t}__raw_te"], arr[f"{t}__mu_te"], arr[f"{t}__sd_te"], arr[f"{t}__q_te"] = d["raw"], d["mu"], d["sd"], d["q"]
        hsi, msi = model._raw(b, te[:2])
        for t in EL:
            wi = HS_ORDER.index(t)
            n_base = 20 + HypeSpectralInFold.N_S2 + len(model.bands[wi])
            width = model.design(hsi, msi, wi).shape[1]
            n_new = 0 if c.endswith("empty") else N_NEW[c]
            assert width == n_base + n_new, (c, t, width, n_base, n_new)
            sel = np.asarray(model.sel[wi])
            arr[f"{t}__sel"], arr[f"{t}__n_base"], arr[f"{t}__n_new_kept"] = sel, n_base, int((sel >= n_base).sum())
        ref = np.stack([arr[f"{t}__raw_te"] for t in EL], 1)
        arr["t_pred"] = time.time() - t0 - t_fit
        t1 = time.time()
        mp = unit_dir.parent / "models" / (uname(c, r, f, part) + ".joblib")
        tmp = mp.parent / ".tmp" / mp.name
        tmp.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, tmp, compress=3)
        os.replace(tmp, mp)
        del model
        gc.collect()
        back = joblib.load(mp)
        dmax = float(np.abs(cu_zn(back.predict(b, te)) - ref).max())
        del back
        gc.collect()
        arr["model_bytes"], arr["t_save"], arr["reload_max_abs_diff"] = mp.stat().st_size, time.time() - t1, dmax
        if not dmax <= TOL:
            stop(out, f"{uname(c, r, f, part)}: reloaded model differs from the stored predictions by {dmax:.3e} mg/kg")
    return arr


def stop(out, msg):
    (out / "STOP").write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n", encoding="utf-8")
    raise SystemExit(f"STOP: {msg}")


# ============================================================================ A6.4 equivalence check
def check(args, out):
    old = load_unit(B_UNITS / "B__r0f0__full.npz")
    rows, res = [], {}
    for u in TEST_UNITS:
        p = out / "test_units" / (uname(*u) + ".npz")
        if not p.exists():
            raise SystemExit(f"test unit {p} is missing: run --stage test first")
        new = load_unit(p)
        assert np.array_equal(new["te"], old["te"])
        for k in sorted(k for k in new if k.split("__")[0] in EL and k.split("__")[1] in ("raw_te", "mu_te", "sd_te", "q_te")):
            if k not in old:
                raise SystemExit(f"B's saved unit has no key {k}")
            a, o = new[k].astype(float), old[k].astype(float)
            rows.append(dict(test=u[0], key=k, max_abs_diff=float(np.abs(a - o).max()), n=int(a.size)))
        res[u[0]] = {"t_fit_s": float(new["t_fit"]), "model_gb": float(new["model_bytes"]) / 1e9,
                     "n_new_kept": {t: int(new[f"{t}__n_new_kept"]) for t in EL}}
    T = pd.DataFrame(rows)
    raw = T[T.key.str.endswith("__raw_te")]
    ok = bool(len(raw) == 2 * len(TEST_UNITS) and raw.max_abs_diff.max() <= TOL)
    an = out / "tests" / time.strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)
    T.to_csv(an / "equivalence.csv", index=False)
    b_t = float(old["t_fit"])
    summ = {"pass": ok, "max_abs_diff_raw_mgkg": float(raw.max_abs_diff.max()),
            "max_abs_diff_any_key": float(T.max_abs_diff.max()), "n_keys": int(len(T)), "units": res,
            "b_t_fit_s_same_unit": b_t, "table": str(an / "equivalence.csv")}
    L = ["# A6.4 equivalence test: G1 and G2 with the new columns removed vs B's saved unit (repeat 0, fold 0, full fit)", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a6. Compared: every as-observed Cu and Zn "
         f"key (raw mg/kg, target-space mean, per-tree SD, tree quantiles) of B's unit ({B_UNITS.relative_to(ROOT)}). "
         f"Tolerance {TOL:g} mg/kg on the raw predictions.", "",
         f"**Result: {'PASS' if ok else 'FAIL'}**: max |difference| of the raw predictions "
         f"{summ['max_abs_diff_raw_mgkg']:.3e} mg/kg (any key {summ['max_abs_diff_any_key']:.3e}).", "",
         "| Test | max abs diff raw (mg/kg) | fit (s) | model (GB) |", "|---|---|---|---|"]
    for u in TEST_UNITS:
        d = float(raw[raw.test == u[0]].max_abs_diff.max())
        L.append(f"| {u[0]} | {d:.3e} | {res[u[0]]['t_fit_s']:.0f} | {res[u[0]]['model_gb']:.2f} |")
    L += ["", f"B's same unit (4 workers in parallel): fit {b_t:.0f} s.", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    (out / "tests" / ("PASS.json" if ok else "FAIL.json")).write_text(json.dumps(summ, indent=2))
    (out / "run_summary.txt").write_text(
        f"A6.4 equivalence {'PASS' if ok else 'FAIL'}: G1 and G2 with the new columns removed vs B r0f0 full, max |diff| "
        f"{summ['max_abs_diff_raw_mgkg']:.2e} mg/kg; fit " + ", ".join(f"{k} {v['t_fit_s']:.0f} s" for k, v in res.items()),
        encoding="utf-8")
    print("\n".join(L))
    if not ok:
        raise SystemExit(1)


# ============================================================================ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["test", "check", "fit"], required=True)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--cache-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--claim", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=6)
    ap.add_argument("--backend", default="threading")
    ap.add_argument("--hs-trees", type=int, default=5000)
    ap.add_argument("--hs-rfe-trees", type=int, default=1000)
    ap.add_argument("--smoke", action="store_true", help="PERMUTED labels, repeat 0 fold 0 only, no PASS guard")
    args = ap.parse_args()
    out = Path(args.out)
    if args.smoke and args.stage != "fit":
        raise SystemExit("--smoke is for --stage fit")
    if not args.smoke and args.hs_trees != 5000 or not args.smoke and args.hs_rfe_trees != 1000:
        raise SystemExit("the real fits and the A6.4 test use 5,000 trees and 1,000 RFE trees (as B)")
    if args.smoke and "smoke" not in out.name:
        raise SystemExit("smoke output folder must have 'smoke' in its name")
    for d in ("units", "models", "tests", "test_units"):
        (out / d).mkdir(parents=True, exist_ok=True)
    git = git_info(ROOT)
    t0 = time.time()
    if args.stage == "check":
        return check(args, out)
    if args.stage == "test":
        units, unit_dir = TEST_UNITS, out / "test_units"
    else:
        units, unit_dir = fit_units(), out / "units"
        if args.smoke:
            units = [u for u in units if u[1] == 0 and u[2] == 0]
        elif not (out / "tests" / "PASS.json").exists():
            raise SystemExit("no tests/PASS.json: run --stage test and --stage check first (A6.4)")
    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    W = load_s2_within(args.cache_dir, "train")
    assert W["G1"].shape == (b.n, N_NEW["G1"]) and W["G2"].shape == (b.n, N_NEW["G2"])
    attach(b, W)
    groups = make_groups(b.y, b.patch["prisma"])
    folds = repeated_folds(groups, 5, 3, 0)
    Y = b.y.copy()
    if args.smoke:
        Y = Y[np.random.default_rng(PERM_SEED).permutation(len(Y))]   # labels permuted: no real result is produced
    (out / f"config_{args.stage}_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(
        json.dumps(vars(args) | {
            "version": __version__, **git, "prereg_tag": "prereg-v1-a6", "band_list_B_drop": list(PRISMA_DROP_AUDIT),
            "s2_within_file": W["path"], "s2_within_signature": W["signature"], "G1_columns": W["G1_names"],
            "G2_columns": W["G2_names"], "tolerance_mgkg": TOL, "tree_quantiles": TREE_Q,
            "label_permutation_seed": PERM_SEED if args.smoke else None, "units": [uname(*u) for u in units]},
            indent=2, default=str))
    for u in units:
        if (out / "STOP").exists():
            raise SystemExit("STOP file present: " + (out / "STOP").read_text(encoding="utf-8").strip())
        p = unit_dir / (uname(*u) + ".npz")
        if p.exists() or (args.claim and not claim(p)):
            continue
        try:
            if p.exists():
                continue
            arr = run_unit(args, out, b, Y, groups, folds, W["signature"], *u, unit_dir=unit_dir)
            save_atomic(p, version=__version__, git=json.dumps(git), **arr)
            print(f"{uname(*u)} fit {arr['t_fit']:.0f}s pred {arr['t_pred']:.0f}s save {arr['t_save']:.0f}s "
                  f"model {arr['model_bytes'] / 1e9:.2f} GB new kept Cu {arr['Cu__n_new_kept']} Zn {arr['Zn__n_new_kept']} "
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
