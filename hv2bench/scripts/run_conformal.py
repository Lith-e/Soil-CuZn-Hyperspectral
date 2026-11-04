#!/usr/bin/env python
"""v0.4 Task 1: conformal intervals for a base model under the benchmark's grouped 5-fold x 3 repeats.

Per outer fold (r, f) the base pipeline is fitted 7 times ("units"), each cached in <out>/units/:
  full     on the whole outer training set: point predictions (accuracy table) + per-tree quantiles
  split    on a grouped 80% of the outer training set; calibration on the other 20%; also CQR
           (HistGradientBoosting quantile models on this fit's final feature matrix, target space)
  inner0-4 CV+: the FULL pipeline refitted without inner grouped fold k (K = 5)
Intervals and metrics are then computed from the cached units (cheap; re-run any time).

    python scripts/run_conformal.py --base winner --data-dir data/HYPERVIEW2 \
        --cache-dir data/features/hv2bench --out results/v0.4/conformal

Bases: winner (hypespectral_infold), et_tuned (ExtraTrees, RS-20 inner search as v0.2), ridge (smoke).
Resumable: finished units are skipped. Ctrl+C loses at most the unit in progress.
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench.cv import inner_split, make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from hv2bench.metrics import element_metrics, flatten  # noqa: E402
from hv2bench.registry import build  # noqa: E402

TREE_Q = (0.05, 0.1, 0.9, 0.95)  # alpha/2, 1-alpha/2 for alpha = 0.1, 0.2
BASES = {"winner": "hypespectral_infold", "et_tuned": "et", "ridge": "ridge"}
SUBSETS = ("all", "s2_1px", "s2_full", "vis_V0", "vis_V1+")


def git_info(root: Path) -> dict:
    exe = shutil.which("git") or r"C:\Program Files\Git\cmd\git.exe"
    try:
        h = subprocess.run([exe, "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run([exe, "-C", str(root), "status", "--porcelain", "--untracked-files=no"],
                               capture_output=True, text=True).stdout.strip()
        return {"git_hash": h or None, "git_dirty": bool(dirty)}
    except OSError:
        return {"git_hash": None, "git_dirty": None}


def q_idx(alpha):
    return TREE_Q.index(round(alpha / 2, 6)), TREE_Q.index(round(1 - alpha / 2, 6))


def claim(path: Path) -> bool:
    """Work sharing between parallel worker processes: atomically create <dir>/.locks/<name>.lock holding
    our PID. A lock whose PID is no longer running (crash, Ctrl+C) is taken over."""
    import psutil
    lock = path.parent / ".locks" / (path.name + ".lock")
    lock.parent.mkdir(exist_ok=True)
    for _ in range(2):
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            return True
        except FileExistsError:
            try:
                pid = int(lock.read_text() or 0)
            except (OSError, ValueError):
                return False
            if pid and psutil.pid_exists(pid):
                return False
            lock.unlink(missing_ok=True)  # stale lock
    return False


def release(path: Path):
    (path.parent / ".locks" / (path.name + ".lock")).unlink(missing_ok=True)


def save_atomic(path: Path, **arrays):
    tmp = path.parent / ".tmp" / path.name  # outside the folder's *.npz glob, same volume for os.replace
    tmp.parent.mkdir(exist_ok=True)
    np.savez(tmp, **arrays)
    os.replace(tmp, path)


# ----------------------------------------------------------------------------- fitting units
def unit_indices(unit, tr, groups, r, f, K, split_frac):
    """Returns (fit rows, calibration rows) as absolute sample indices."""
    if unit == "full":
        return tr, np.array([], int)
    if unit == "split":
        a, c = inner_split(groups[tr], split_frac, seed=20_000 + 100 * r + f)
        return tr[a], tr[c]
    k = int(unit[5:])
    k_of = repeated_folds(groups[tr], K, 1, seed=10_000 + 100 * r + f)[0]
    return tr[k_of != k], tr[k_of == k]


def fit_with_retry(make, fit_args, backend: str, tries: int = 3):
    """Fit under the chosen joblib backend. With loky on Windows a worker pool occasionally breaks
    (BrokenProcessPool / WinError 6, FIXES.md K4); the fit is deterministic, so it is simply retried."""
    from joblib import parallel_config
    from joblib.externals.loky import get_reusable_executor
    from joblib.externals.loky.process_executor import BrokenProcessPool
    for attempt in range(1, tries + 1):
        model = make()
        try:
            with parallel_config(backend=backend):
                model.fit(*fit_args)
            return model, attempt
        except (BrokenProcessPool, OSError) as e:
            print(f"  worker pool failure on attempt {attempt}: {e!r}; retrying", flush=True)
            get_reusable_executor().shutdown(wait=True, kill_workers=True)
            if attempt == tries:
                raise


def run_unit(args, b, Y, groups, unit, r, f, tr, te, path, git):
    fit, cal = unit_indices(unit, tr, groups, r, f, args.inner_k, args.split_frac)
    make = lambda: build(BASES[args.base], "prisma+s2", seed=args.seed + r, tune=args.tune,  # noqa: E731
                         n_jobs=args.n_jobs, hs_trees=args.hs_trees, hs_rfe_trees=args.hs_rfe_trees)
    t0 = time.time()
    model, attempts = fit_with_retry(make, (b, fit, Y[fit], groups[fit]), args.backend)
    t_fit = time.time() - t0
    arrs = dict(te=te, cal=cal, fit=fit, t_fit=t_fit, version=__version__, git=json.dumps(git),
                backend=args.backend, fit_attempts=attempts,
                info=json.dumps(getattr(model, "info", {})))
    o_te = C.base_outputs(model, b, te, tree_q=TREE_Q if unit == "full" else None)
    o_cal = C.base_outputs(model, b, cal) if len(cal) else None
    for t in TARGETS:
        arrs[f"{t}__raw_te"], arrs[f"{t}__mu_te"], arrs[f"{t}__sd_te"] = o_te[t]["raw"], o_te[t]["mu"], o_te[t]["sd"]
        if "q" in o_te[t]:
            arrs[f"{t}__q_te"] = o_te[t]["q"]
        if o_cal is not None:
            arrs[f"{t}__mu_cal"], arrs[f"{t}__sd_cal"] = o_cal[t]["mu"], o_cal[t]["sd"]
    t_cqr = 0.0
    if unit == "split":  # CQR on this fit's final feature matrix, in target space
        from sklearn.ensemble import HistGradientBoostingRegressor
        t1 = time.time()
        F_fit, F_cal, F_te = (C.final_features(model, b, ix) for ix in (fit, cal, te))
        for t in TARGETS:
            z_fit = C.to_target(Y[fit, TARGETS.index(t)], t)
            qc, qt = [], []
            for q in TREE_Q:
                h = HistGradientBoostingRegressor(loss="quantile", quantile=q, random_state=0).fit(F_fit[t], z_fit)
                qc.append(h.predict(F_cal[t]))
                qt.append(h.predict(F_te[t]))
            arrs[f"{t}__cqr_cal"], arrs[f"{t}__cqr_te"] = np.array(qc), np.array(qt)
        t_cqr = time.time() - t1
    arrs["t_cqr"] = t_cqr
    save_atomic(path, **arrs)
    del model
    gc.collect()
    return t_fit, t_cqr


# ----------------------------------------------------------------------------- assembly
def load_unit(path):
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def fold_intervals(U, Y, groups_lab, r, f, K, base):
    """All methods for one outer fold. Returns (metric rows, interval frame, accuracy rows)."""
    full, split = U["full"], U["split"]
    inner = [U[f"inner{k}"] for k in range(K)]
    te = full["te"]
    cal = np.concatenate([u["cal"] for u in inner])
    k_of = np.concatenate([np.full(len(u["cal"]), k) for k, u in enumerate(inner)])
    tr = np.setdiff1d(np.arange(len(Y)), te)
    assert np.array_equal(np.sort(cal), tr), "inner calibration folds must cover the outer training set"
    sub_masks = {"all": np.ones(len(te), bool), "s2_1px": groups_lab["G_S2"][te] == "s2_1px",
                 "s2_full": groups_lab["G_S2"][te] == "s2_full", "vis_V0": groups_lab["G_PR"][te] == "V0",
                 "vis_V1+": groups_lab["G_PR"][te] == "V1+"}
    merges = {g: C.merge_groups(groups_lab[g][cal], order) for g, order in
              (("G_S2", ["s2_1px", "s2_full"]), ("G_PR", ["V0", "V1+"]))}
    P = np.stack([full[f"{t}__raw_te"] for t in TARGETS], 1)
    acc = flatten(element_metrics(Y[te], P, Y[tr].mean(0)), base=base, repeat=r, fold=f, subset="all")
    rows, frames = [], []
    for j, t in enumerate(TARGETS):
        z_te = C.to_target(Y[te, j], t)
        mu, sd = full[f"{t}__mu_te"], full[f"{t}__sd_te"]
        has_trees = bool(np.all(np.isfinite(sd)))
        err = (z_te - mu) ** 2
        z_cal_s = C.to_target(Y[split["cal"], j], t)
        mu_k = np.stack([u[f"{t}__mu_te"] for u in inner])
        mu_cal = np.concatenate([u[f"{t}__mu_cal"] for u in inner])
        R = np.abs(C.to_target(Y[cal, j], t) - mu_cal)
        if has_trees:
            sd_k = np.stack([u[f"{t}__sd_te"] for u in inner])
            sd_cal = np.concatenate([u[f"{t}__sd_cal"] for u in inner])
            beta = 0.1 * float(np.median(sd_cal))  # PREREGISTRATION.md item 11 (out-of-sample sigma)
            Rn, scale_k = R / (sd_cal + beta), sd_k + beta
        for a in C.ALPHAS:
            iv = {}
            if has_trees:
                i_lo, i_hi = q_idx(a)
                iv["none"] = (full[f"{t}__q_te"][i_lo], full[f"{t}__q_te"][i_hi])
            iv["split"] = C.split_interval(split[f"{t}__mu_cal"], z_cal_s, split[f"{t}__mu_te"], a)
            i_lo, i_hi = q_idx(a)
            iv["cqr"] = C.cqr_interval(split[f"{t}__cqr_cal"][i_lo], split[f"{t}__cqr_cal"][i_hi], z_cal_s,
                                       split[f"{t}__cqr_te"][i_lo], split[f"{t}__cqr_te"][i_hi], a)
            iv["cvplus"] = C.cvplus_interval(mu_k, k_of, R, a)
            if has_trees:
                iv["cvplus_norm"] = C.cvplus_interval(mu_k, k_of, Rn, a, scale_k)
            for g, mp in merges.items():
                cg = np.array([mp[x] for x in groups_lab[g][cal]])
                tg = np.array([mp[x] for x in groups_lab[g][te]])
                iv[f"mondrian_cvplus_{g}"] = C.mondrian_cvplus(mu_k, k_of, R, a, cg, tg)
                if has_trees:
                    iv[f"mondrian_cvplus_norm_{g}"] = C.mondrian_cvplus(mu_k, k_of, Rn, a, cg, tg, scale_k)
            for meth, (lo, hi) in iv.items():
                u_rank = sd if (meth == "none" or "_norm" in meth) else (hi - lo)
                for s, msk in sub_masks.items():
                    if msk.sum() == 0:
                        continue
                    m = C.interval_metrics(lo[msk], hi[msk], z_te[msk], t, a, u_rank[msk], err[msk])
                    rows.append(dict(base=base, repeat=r, fold=f, element=t, method=meth, alpha=a,
                                     nominal=1 - a, subset=s, beta=beta if has_trees else np.nan,
                                     merge_G_S2=json.dumps(merges["G_S2"]), merge_G_PR=json.dumps(merges["G_PR"]),
                                     **m))
                frames.append(pd.DataFrame(dict(
                    base=base, repeat=r, fold=f, sample_index=te, element=t, method=meth, alpha=a,
                    lo_z=lo, hi_z=hi, lo_mgkg=C.from_target(lo, t), hi_mgkg=C.from_target(hi, t),
                    y_mgkg=Y[te, j], z=z_te, mu_z=mu, sigma=sd,
                    g_s2=groups_lab["G_S2"][te], g_pr=groups_lab["G_PR"][te])))
    return rows, pd.concat(frames, ignore_index=True), acc


def pooled(iv: pd.DataFrame) -> pd.DataFrame:
    iv = iv.assign(cov=(iv.lo_z <= iv.z) & (iv.z <= iv.hi_z), w_mgkg=iv.hi_mgkg - iv.lo_mgkg)
    sel = {"all": np.ones(len(iv), bool), "s2_1px": iv.g_s2 == "s2_1px", "s2_full": iv.g_s2 == "s2_full",
           "vis_V0": iv.g_pr == "V0", "vis_V1+": iv.g_pr == "V1+"}
    out = []
    for s in SUBSETS:
        d = iv[np.asarray(sel[s])]
        for key, g in d.groupby(["base", "repeat", "element", "method", "alpha"]):
            k, n = int(g["cov"].sum()), len(g)
            lo, hi = C.clopper_pearson(k, n)
            out.append(dict(zip(["base", "repeat", "element", "method", "alpha"], key), subset=s, n=n, covered=k,
                            coverage=k / n, cov_ci_lo=lo, cov_ci_hi=hi,
                            width_mgkg_median=float(g.w_mgkg.median()), width_mgkg_mean=float(g.w_mgkg.mean())))
    p = pd.DataFrame(out)
    m = (p.groupby(["base", "element", "method", "alpha", "subset"], as_index=False)
         [["n", "coverage", "cov_ci_lo", "cov_ci_hi", "width_mgkg_median", "width_mgkg_mean"]].mean()
         .assign(repeat="mean"))
    return pd.concat([p, m], ignore_index=True)


METHOD_ORDER = ["none", "split", "cqr", "cvplus", "cvplus_norm", "mondrian_cvplus_G_S2", "mondrian_cvplus_norm_G_S2",
                "mondrian_cvplus_G_PR", "mondrian_cvplus_norm_G_PR"]


def table_md(p: pd.DataFrame, base: str, n_rep: int) -> str:
    m = p[p.repeat.astype(str) == "mean"]
    lines = [f"# Conformal intervals: {base} (Cu, Zn)", "",
             f"Pooled coverage per repeat (every plot once), mean over {n_rep} repeat(s); CI = mean of the "
             "per-repeat Clopper-Pearson 95% bounds. Width = median interval width in mg/kg.", ""]
    for t in ("Cu", "Zn"):
        for s in SUBSETS:
            d = m[(m.element == t) & (m.subset == s)]
            if d.empty:
                continue
            lines += [f"## {t}, subset {s} (n = {int(d.n.iloc[0])} per repeat)", "",
                      "| Method | 80%: coverage [95% CI] | 80%: width mg/kg | 90%: coverage [95% CI] | 90%: width mg/kg |",
                      "|---|---|---|---|---|"]
            for meth in [x for x in METHOD_ORDER if x in set(d.method)]:
                cells = []
                for a in (0.2, 0.1):
                    q = d[(d.method == meth) & (np.isclose(d.alpha, a))]
                    if q.empty:
                        cells += ["", ""]
                        continue
                    q = q.iloc[0]
                    cells += [f"{q.coverage:.3f} [{q.cov_ci_lo:.3f}, {q.cov_ci_hi:.3f}]", f"{q.width_mgkg_median:.2f}"]
                lines.append(f"| {meth} | " + " | ".join(cells) + " |")
            lines.append("")
    return "\n".join(lines)


def assemble(out: Path, Y, groups_lab, n_folds, repeats, K, base, ref_preds=None):
    rows, frames, acc = [], [], []
    done = []
    for r in repeats:
        for f in range(n_folds):
            paths = {u: out / "units" / f"{base}__r{r}f{f}__{u}.npz" for u in ["full", "split"] + [f"inner{k}" for k in range(K)]}
            if not all(p.exists() for p in paths.values()):
                continue
            U = {u: load_unit(p) for u, p in paths.items()}
            a, b_, c = fold_intervals(U, Y, groups_lab, r, f, K, base)
            rows += a
            frames.append(b_)
            acc += c
            done.append((r, f))
    if not done:
        print("no complete folds to assemble yet")
        return None
    fm = pd.DataFrame(rows)
    fm.to_csv(out / "fold_metrics.csv", index=False)
    iv = pd.concat(frames, ignore_index=True)
    iv.to_parquet(out / "intervals.parquet", index=False)
    pd.DataFrame(acc).to_csv(out / "accuracy.csv", index=False)
    full_reps = [r for r in repeats if all((r, f) in done for f in range(n_folds))]
    if full_reps:
        p = pooled(iv[iv.repeat.isin(full_reps)])
        p.to_csv(out / "pooled_coverage.csv", index=False)
        (out / "table_conformal.md").write_text(table_md(p, base, len(full_reps)), encoding="utf-8")
    if ref_preds:  # reproduction check of the point predictions against an earlier run
        ref = pd.read_csv(ref_preds[0])
        ref = ref[(ref.model == ref_preds[1]) & (ref.inputs == "prisma+s2")]
        P = iv[(iv.method == "cvplus") & (iv.alpha == C.ALPHAS[0])]
        diffs = {}
        for t in TARGETS:
            mine = P[P.element == t][["repeat", "fold", "sample_index", "mu_z"]]
            mm = mine.merge(ref[["repeat", "fold", "sample_index", t]], on=["repeat", "fold", "sample_index"])
            diffs[t] = float(np.max(np.abs(C.from_target(mm.mu_z.values, t) - mm[t].values))) if len(mm) else None
        (out / "reproduction_check.json").write_text(json.dumps({"ref": ref_preds, "max_abs_diff_mgkg": diffs}, indent=1))
        print("reproduction vs", ref_preds[1], "max |diff| mg/kg:", diffs)
    a = pd.DataFrame(acc)
    sc = a[a.target.isin(["Cu", "Zn", "score"])].groupby("target").nmse.mean()
    cov = fm[(fm.subset == "all") & fm.element.isin(["Cu", "Zn"])].groupby(["element", "method", "alpha"]).coverage.mean()
    print(f"assembled {len(done)} folds; point nMSE: " + ", ".join(f"{k} {v:.3f}" for k, v in sc.items()))
    for (t, meth, al), v in cov.items():
        print(f"  {t:3s} {meth:28s} nominal {1 - al:.2f}  mean fold coverage {v:.3f}")
    cu = cov.get(("Cu", "cvplus", 0.1), np.nan)
    zn = cov.get(("Zn", "cvplus", 0.1), np.nan)
    (out / "run_summary.txt").write_text(
        f"{base}: {len(done)} folds; Cu nMSE {sc.get('Cu', np.nan):.3f}, Zn {sc.get('Zn', np.nan):.3f}; "
        f"CV+ 90% coverage Cu {cu:.3f}, Zn {zn:.3f}", encoding="utf-8")
    return fm


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", choices=list(BASES), required=True)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--cache-dir", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--repeat-list", type=int, nargs="*", default=None, help="subset of repeats to fit")
    ap.add_argument("--fold-list", type=int, nargs="*", default=None, help="subset of outer folds to fit")
    ap.add_argument("--units", nargs="*", default=None, help="subset of units to fit (full split inner0..)")
    ap.add_argument("--no-assemble", action="store_true")
    ap.add_argument("--claim", action="store_true",
                    help="share units with other worker processes on the same --out via lock files")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--inner-k", type=int, default=5)
    ap.add_argument("--split-frac", type=float, default=0.2)
    ap.add_argument("--tune", type=int, default=20, help="random-search budget for et_tuned (v0.2 RS-20)")
    ap.add_argument("--hs-trees", type=int, default=5000)
    ap.add_argument("--hs-rfe-trees", type=int, default=1000)
    ap.add_argument("--n-jobs", type=int, default=-1)
    ap.add_argument("--backend", choices=["loky", "threading"], default="loky",
                    help="joblib backend for the in-fit searches (loky = v0.2 behaviour; same results either way)")
    ap.add_argument("--check-folds", default=None, help="folds.csv of an earlier run; must match exactly")
    ap.add_argument("--ref-preds", nargs=2, default=None, metavar=("PREDICTIONS_CSV", "MODEL"),
                    help="earlier predictions.csv and model name, for a point-prediction reproduction check")
    args = ap.parse_args()
    if args.base != "et_tuned":
        args.tune = 0

    out = Path(args.out)
    (out / "units").mkdir(parents=True, exist_ok=True)
    root = Path(__file__).resolve().parents[2]
    git = git_info(root)
    cache = args.cache_dir or str(Path(args.data_dir).resolve().parent / "features_cache")
    b = load_bundle(args.data_dir, "train", cache_dir=cache)
    Y = b.y
    groups = make_groups(Y, b.patch["prisma"])
    folds = repeated_folds(groups, args.folds, args.repeats, args.seed)
    if args.check_folds:
        ref = pd.read_csv(args.check_folds)
        same = all(np.array_equal(ref[f"fold_r{r}"].values, folds[r]) for r in range(args.repeats))
        print(f"folds identical to {args.check_folds}: {same}")
        if not same:
            raise SystemExit("fold assignment differs from the reference run")
    vis = b.visibility()
    groups_lab = {"G_S2": np.where(b.s2_single_pixel(), "s2_1px", "s2_full"),
                  "G_PR": np.where(vis == "V0", "V0", "V1+")}  # V2 merged into V1+ (PREREGISTRATION.md item 4)
    units = args.units or (["full", "split"] + [f"inner{k}" for k in range(args.inner_k)])
    repeats = args.repeat_list if args.repeat_list is not None else list(range(args.repeats))
    fold_list = args.fold_list if args.fold_list is not None else list(range(args.folds))

    cfg = vars(args) | {"hv2bench_version": __version__, **git, "n_plots": int(b.n),
                        "n_groups": int(groups.max() + 1), "tree_quantiles": TREE_Q, "alphas": C.ALPHAS,
                        "inner_seed": "10000 + 100 r + f", "split_seed": "20000 + 100 r + f",
                        "group_sizes": {g: {k: int(v) for k, v in zip(*np.unique(l, return_counts=True))}
                                        for g, l in groups_lab.items()}}
    (out / f"config_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(json.dumps(cfg, indent=2))
    env = {"python": sys.version, "platform": platform.platform(), "cpu_count": os.cpu_count()}
    for lib in ("numpy", "sklearn", "scipy", "pandas", "pyarrow"):
        env[lib] = __import__(lib).__version__
    (out / "env.json").write_text(json.dumps(env, indent=2))
    print(f"{b.n} plots, {groups.max() + 1} groups; base={args.base}; git {git}; group sizes {cfg['group_sizes']}",
          flush=True)

    t_all = time.time()
    for r in repeats:
        for f in fold_list:
            te = np.where(folds[r] == f)[0]
            tr = np.where(folds[r] != f)[0]
            for u in units:
                path = out / "units" / f"{args.base}__r{r}f{f}__{u}.npz"
                if path.exists() or (args.claim and not claim(path)):
                    continue
                try:
                    if path.exists():  # finished by another worker between the check and the claim
                        continue
                    t_fit, t_cqr = run_unit(args, b, Y, groups, u, r, f, tr, te, path, git)
                finally:
                    if args.claim:
                        release(path)
                print(f"{args.base} r{r}f{f} {u:7s} fit {t_fit:7.1f}s  cqr {t_cqr:5.1f}s  "
                      f"(elapsed {(time.time() - t_all) / 3600:.2f} h)", flush=True)
    if not args.no_assemble:
        assemble(out, Y, groups_lab, args.folds, repeats, args.inner_k, args.base, args.ref_preds)
    print("done", flush=True)


if __name__ == "__main__":
    main()
