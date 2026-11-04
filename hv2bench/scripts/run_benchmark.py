#!/usr/bin/env python
"""Phase-0 benchmark: every model x input under the same repeated grouped CV.

Example (full benchmark, classical models):
    python scripts/run_benchmark.py --data-dir data/HYPERVIEW2 --out results/phase0 \
        --models hypespectral plsr ridge svr rf et hgb --inputs prisma s2 prisma+s2 --robustness

Deep models (needs PyTorch):
    python scripts/run_benchmark.py --data-dir data/HYPERVIEW2 --out results/phase0 \
        --models cnn1d rnn sformer s2mamba gmamba edl --inputs prisma+s2 prisma --robustness

Runs are resumable: each (model, inputs, repeat, fold) unit is saved under <out>/parts/ and skipped
when present. Re-run summarize.py afterwards.
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench.cv import folds_frame, make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from hv2bench.metrics import element_metrics, flatten  # noqa: E402
from hv2bench.registry import available, build  # noqa: E402
from hv2bench.robustness import DEFAULT_TESTS  # noqa: E402

MIN_GROUP = 30  # visibility groups smaller than this (whole dataset) are merged, fixed before results


def visibility_subsets(b):
    vis = b.visibility()
    if (vis == "V2").sum() < MIN_GROUP:
        vis = np.where(vis == "V2", "V1+", np.where(vis == "V1", "V1+", vis))
    subsets = {f"vis_{v}": vis == v for v in np.unique(vis)}
    subsets["s2_1px"] = b.s2_single_pixel()
    subsets["s2_full"] = ~b.s2_single_pixel()
    return subsets


def evaluate(y_true, y_pred, train_mean, test_idx, subsets, keys):
    rows = flatten(element_metrics(y_true, y_pred, train_mean), subset="all", **keys)
    for name, m in subsets.items():
        sel = m[test_idx]
        if sel.sum() >= 5:
            rows += flatten(element_metrics(y_true[sel], y_pred[sel], train_mean), subset=name, **keys)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache-dir", default=None, help="feature cache (default <data-dir>/../features_cache)")
    ap.add_argument("--models", nargs="+", default=["hypespectral", "plsr", "ridge", "svr", "rf", "et", "hgb"])
    ap.add_argument("--inputs", nargs="+", default=["prisma+s2"])
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--cv", choices=["grouped", "random"], default="grouped")
    ap.add_argument("--prisma-policy", choices=["masked", "patch"], default="masked",
                    help="masked: soil-pixel mean, patch mean if 0 soil px; patch: always patch mean (winner)")
    ap.add_argument("--tune", type=int, default=0, help="random-search iterations per model in inner grouped CV")
    ap.add_argument("--robustness", action="store_true", help="perturbation tests on repeat 0")
    ap.add_argument("--hs-trees", type=int, default=5000)
    ap.add_argument("--hs-rfe-trees", type=int, default=1000)
    ap.add_argument("--epochs", type=int, default=300)
    ap.add_argument("--patience", type=int, default=30)
    ap.add_argument("--device", default=None)
    ap.add_argument("--scan", choices=["ref", "fast"], default="ref",
                    help="Mamba selective scan: ref = pure PyTorch loop, fast = mamba_ssm CUDA kernel (Linux)")
    ap.add_argument("--n-jobs", type=int, default=-1)
    ap.add_argument("--limit", type=int, default=0, help="debug: use only the first N plots")
    args = ap.parse_args()

    for m in args.models:
        if m not in available():
            ap.error(f"unknown model {m}; available: {available()}")

    out = Path(args.out)
    (out / "parts").mkdir(parents=True, exist_ok=True)
    cache = args.cache_dir or str(Path(args.data_dir).resolve().parent / "features_cache")
    b = load_bundle(args.data_dir, "train", cache_dir=cache, prisma_policy=args.prisma_policy)
    N = b.n if not args.limit else min(args.limit, b.n)
    all_idx = np.arange(N)
    Y = b.y[:N]
    groups = make_groups(Y, b.patch["prisma"][:N])
    folds = repeated_folds(groups, args.folds, args.repeats, args.seed, grouped=args.cv == "grouped")
    folds_frame(folds, groups).to_csv(out / "folds.csv", index=False)
    subsets = {k: v[:N] for k, v in visibility_subsets(b).items()}

    config = vars(args) | {"hv2bench_version": __version__, "n_plots": int(N), "n_groups": int(groups.max() + 1),
                           "subset_sizes": {k: int(v.sum()) for k, v in subsets.items()}}
    (out / "config.json").write_text(json.dumps(config, indent=2))
    env = {"python": sys.version, "platform": platform.platform()}
    for lib in ("numpy", "sklearn", "scipy", "pandas", "torch", "xgboost", "lightgbm"):
        try:
            env[lib] = __import__(lib).__version__
        except ImportError:
            pass
    (out / "env.json").write_text(json.dumps(env, indent=2))
    print(f"{N} plots, {groups.max() + 1} groups, {args.folds} folds x {args.repeats} repeats ({args.cv}); "
          f"PRISMA policy={args.prisma_policy}; subsets: {config['subset_sizes']}")

    for model_name in args.models:
        for inputs in args.inputs:
            if model_name.startswith("hypespectral") and inputs != "prisma+s2":
                continue
            for r in range(args.repeats):
                for f in range(args.folds):
                    tag = f"{model_name}__{inputs.replace('+', '_')}__r{r}f{f}"
                    part = out / "parts" / f"{tag}.npz"
                    if part.exists():
                        continue
                    te = all_idx[folds[r] == f]
                    tr = all_idx[folds[r] != f]
                    # v0.3: tune_seed is per outer fold (deep --tune samples its configurations from it)
                    model = build(model_name, inputs, seed=args.seed + r, tune=args.tune, n_jobs=args.n_jobs,
                                  hs_trees=args.hs_trees, hs_rfe_trees=args.hs_rfe_trees, epochs=args.epochs,
                                  patience=args.patience, device=args.device, scan=args.scan,
                                  tune_seed=args.seed + 100 * r + f)
                    t0 = time.time()
                    model.fit(b, tr, Y[tr], groups[tr])
                    t_fit = time.time() - t0
                    P = model.predict(b, te)
                    keys = dict(model=model_name, inputs=inputs, repeat=r, fold=f)
                    rows = evaluate(Y[te], P, Y[tr].mean(0), te, subsets, keys)
                    rob = []
                    if args.robustness and r == 0:
                        for kind, level, fn in DEFAULT_TESTS:
                            Pp = model.predict(fn(b), te)
                            m = element_metrics(Y[te], Pp, Y[tr].mean(0))
                            rob += flatten(m, perturbation=kind, level=str(level), **keys)
                    info = json.dumps(getattr(model, "info", {}))  # v0.2: in-fold choices; v0.3: deep tuning + epochs_run
                    np.savez(part, te=te, P=P, rows=json.dumps(rows), rob=json.dumps(rob), t_fit=t_fit, info=info,
                             version=__version__)
                    sc = [x for x in rows if x["subset"] == "all" and x["target"] == "score"][0]["nmse"]
                    cu = [x for x in rows if x["subset"] == "all" and x["target"] == "Cu"][0]["nmse"]
                    zn = [x for x in rows if x["subset"] == "all" and x["target"] == "Zn"][0]["nmse"]
                    print(f"{tag:40s} score {sc:.3f}  Cu {cu:.3f}  Zn {zn:.3f}  ({t_fit:.0f}s)", flush=True)

    collect(out)


def collect(out: Path):
    rows, rob, preds, times, infos = [], [], [], [], []
    for p in sorted((out / "parts").glob("*.npz")):
        z = np.load(p, allow_pickle=False)
        model, inputs, rf = p.stem.split("__")
        r, f = int(rf[1:rf.index("f")]), int(rf[rf.index("f") + 1:])
        ver = {"hv2bench_version": str(z["version"])} if "version" in z.files else {}  # v0.3: version per row
        rows += [x | ver for x in json.loads(str(z["rows"]))]
        rob += [x | ver for x in json.loads(str(z["rob"]))]
        d = pd.DataFrame(z["P"], columns=TARGETS)
        d.insert(0, "sample_index", z["te"])
        d.insert(0, "fold", f), d.insert(0, "repeat", r)
        d.insert(0, "inputs", inputs.replace("_", "+")), d.insert(0, "model", model)
        preds.append(d)
        times.append(dict(model=model, inputs=inputs.replace("_", "+"), repeat=r, fold=f, fit_seconds=float(z["t_fit"]), **ver))
        if "info" in z.files and str(z["info"]) not in ("", "{}"):
            infos.append(dict(model=model, inputs=inputs.replace("_", "+"), repeat=r, fold=f, **ver,
                              info=json.loads(str(z["info"]))))
    pd.DataFrame(rows).to_csv(out / "fold_metrics.csv", index=False)
    if rob:
        pd.DataFrame(rob).to_csv(out / "robustness.csv", index=False)
    if preds:
        pd.concat(preds).to_csv(out / "predictions.csv", index=False)
    pd.DataFrame(times).to_csv(out / "runtime.csv", index=False)
    if infos:
        (out / "model_info.json").write_text(json.dumps(infos, indent=1))
    print(f"collected {len(times)} units -> {out}")


if __name__ == "__main__":
    main()
