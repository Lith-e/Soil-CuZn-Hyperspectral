"""v0.2 A4: subset analysis of saved predictions (no training).

For every configuration (model / inputs, tagged with its source run and hv2bench version) and every
subset (vis_V0, vis_V1+, s2_1px, s2_full; same definitions as run_benchmark.visibility_subsets), for Cu
and Zn: n, true mean, true SD, prediction mean, bias (pred - true), within-subset R2 (around the
subset's own true mean), nMSE vs the training-fold mean, and RMSE. Each repeat is pooled over its 5
folds (every plot is predicted once per repeat); the table reports the mean over repeats.
Also: Mann-Whitney U and two-sample KS tests of the TRUE Cu and Zn distributions, s2_1px vs s2_full
(and vis_V0 vs vis_V1+).

    python scripts/subset_analysis.py --data-dir data/HYPERVIEW2 --cache-dir data/features/hv2bench \
        --results runs/A/results runs/B/results [--models et hypespectral ...]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))
from runlog import Run  # noqa: E402
from hv2bench import TARGETS  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from run_benchmark import visibility_subsets  # noqa: E402

ELEMENTS = ["Cu", "Zn"]
SUBSETS = ["vis_V0", "vis_V1+", "s2_1px", "s2_full"]


def tag(results: Path) -> tuple[str, str]:
    cfg = json.loads((results / "config.json").read_text())
    return results.parent.name, cfg.get("hv2bench_version", "0.1.0")


def analyse(results: Path, y: np.ndarray, subsets: dict, models) -> pd.DataFrame:
    run_name, ver = tag(results)
    cfg = json.loads((results / "config.json").read_text())
    pred = pd.read_csv(results / "predictions.csv")
    folds = pd.read_csv(results / "folds.csv").sort_values("sample_index")
    if len(folds) != len(y):
        raise ValueError(f"{results}: {len(folds)} plots in folds.csv but {len(y)} labels (different dataset?)")
    if models:
        pred = pred[pred.model.isin(models)]
    rows = []
    for (m, inp, r), g in pred.groupby(["model", "inputs", "repeat"]):
        fid = folds[f"fold_r{r}"].values
        idx = g.sample_index.values
        # training-fold mean for every predicted plot (its own fold's training set)
        fold_mean = {f: y[fid != f].mean(0) for f in np.unique(g.fold.values)}
        base = np.stack([fold_mean[f] for f in g.fold.values])
        for s in SUBSETS:
            sel = subsets[s][idx]
            for e in ELEMENTS:
                j = TARGETS.index(e)
                yt, yp, yb = y[idx[sel], j], g[e].values[sel], base[sel, j]
                sse = ((yp - yt) ** 2).sum()
                rows.append(dict(run=run_name, version=ver, tune=cfg.get("tune", 0), scan=cfg.get("scan", "ref"),
                                 model=m, inputs=inp, repeat=r, subset=s, element=e, n=int(sel.sum()),
                                 true_mean=yt.mean(), true_sd=yt.std(ddof=1), pred_mean=yp.mean(), bias=(yp - yt).mean(),
                                 r2_within=1 - sse / ((yt - yt.mean()) ** 2).sum(),
                                 nmse_vs_train_mean=sse / ((yt - yb) ** 2).sum(), rmse=np.sqrt(sse / len(yt))))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--cache-dir", required=True)
    ap.add_argument("--results", nargs="+", required=True)
    ap.add_argument("--models", nargs="*", default=None)
    a = ap.parse_args()
    with Run("subset_analysis", config=vars(a), purpose="v0.2 A4: Cu/Zn subset analysis of saved predictions") as run:
        b = load_bundle(a.data_dir, "train", cache_dir=a.cache_dir)
        y = b.y
        subsets = visibility_subsets(b)
        # each --results entry may be "path" or "path::model1,model2" (per-folder model filter)
        parts = []
        for r in a.results:
            path, _, ms = r.partition("::")
            parts.append(analyse(Path(path), y, subsets, ms.split(",") if ms else a.models))
        d = pd.concat(parts, ignore_index=True)
        d.to_csv(run.dir / "subset_analysis_by_repeat.csv", index=False)
        keys = ["run", "version", "tune", "scan", "model", "inputs", "subset", "element"]
        agg = d.groupby(keys).agg(n=("n", "first"), n_repeats=("repeat", "nunique"), true_mean=("true_mean", "mean"),
                                  true_sd=("true_sd", "mean"), pred_mean=("pred_mean", "mean"), bias=("bias", "mean"),
                                  r2_within=("r2_within", "mean"), nmse_vs_train_mean=("nmse_vs_train_mean", "mean"),
                                  rmse=("rmse", "mean")).reset_index()
        agg.to_csv(run.dir / "subset_analysis.csv", index=False)

        tests = []
        for e in ELEMENTS:
            yt = y[:, TARGETS.index(e)]
            for s1, s2 in (("s2_1px", "s2_full"), ("vis_V0", "vis_V1+")):
                x1, x2 = yt[subsets[s1]], yt[subsets[s2]]
                mw, ks = stats.mannwhitneyu(x1, x2, alternative="two-sided"), stats.ks_2samp(x1, x2)
                tests.append(dict(element=e, a=s1, b=s2, n_a=len(x1), n_b=len(x2), mean_a=x1.mean(), mean_b=x2.mean(),
                                  sd_a=x1.std(ddof=1), sd_b=x2.std(ddof=1), median_a=np.median(x1), median_b=np.median(x2),
                                  mannwhitney_U=mw.statistic, mannwhitney_p=mw.pvalue, ks_D=ks.statistic, ks_p=ks.pvalue))
        tests = pd.DataFrame(tests)
        tests.to_csv(run.dir / "subset_distribution_tests.csv", index=False)

        show = agg.copy()
        show["config"] = show.model + " / " + show.inputs + " (v" + show.version.str[:3] + \
            np.where(show.tune > 0, ", tuned", "") + np.where(show.scan == "fast", ", fast scan", "") + ")"
        md = ["# Subset analysis (Cu, Zn)\n",
              "Mean over repeats; each repeat pools its 5 test folds. R2_within uses the subset's own true mean; "
              "nMSE uses each plot's training-fold mean (benchmark definition). Bias = mean(pred - true), mg/kg.\n",
              "## True-label distributions\n", tests.round(4).to_markdown(index=False), ""]
        for e in ELEMENTS:
            t = show[show.element == e][["config", "subset", "n", "true_mean", "true_sd", "pred_mean", "bias",
                                        "r2_within", "nmse_vs_train_mean", "rmse"]]
            md += [f"## {e}\n", t.round(3).to_markdown(index=False), ""]
        (run.dir / "subset_analysis.md").write_text("\n".join(md), encoding="utf-8")
        print("\n".join(md[:5]))
        run.summary = f"{agg[['run', 'model', 'inputs']].drop_duplicates().shape[0]} configs analysed"


if __name__ == "__main__":
    main()
