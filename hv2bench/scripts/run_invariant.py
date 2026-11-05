#!/usr/bin/env python
"""v0.4 Task 3: simple-fix transforms and proxies-as-features, accuracy (15 folds) + robustness (repeat 0).

    python scripts/run_invariant.py --data-dir data/HYPERVIEW2 --cache-dir data/features/hv2bench \
        --out results/v0.4/invariant                       # fit (resumable), then analyse
    python scripts/run_invariant.py ... --analyse-only      # tables, stats and figure from saved parts

Configurations (model names in the outputs):
  et_tuned_{snv,cr,sgd1,clr,proxies}, winner_{snv,cr,sgd1,clr,proxies}   5-fold x 3 repeats
  et_tuned_raw, winner_raw                                                 repeat 0 only (robustness). 15-fold
      references: winner = v0.4.1 Task 1 full-fold fits (results/v0.4/conformal, seeded PCA); et_tuned =
      v0.2 runs/20261029_194006_hv2v2_B1_tuned (reproduced to 1e-13 mg/kg in the Task 1 debug run); the
      repeat-0 refits are checked against both.
et_tuned = ExtraTrees with the v0.2 RS-20 inner grouped random search; winner = hypespectral_infold.
Robustness: robustness.V04_TESTS on repeat 0, test inputs only, for every configuration.
Statistics vs the in-fold winner (v0.4.1 Task 1 full-fold fits): Wilcoxon signed-rank and Nadeau-Bengio
(n_test/n_train = 0.25), Holm within endpoint; non-inferiority bound (PREREGISTRATION.md item 2).
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from hv2bench.features_invariant import (TRANSFORMS, HypeSpectralInFoldProxies, SkModelProxies,  # noqa: E402
                                         Transformed)
from hv2bench.metrics import element_metrics, flatten  # noqa: E402
from hv2bench.registry import build  # noqa: E402
from hv2bench.robustness import V04_TESTS  # noqa: E402
from run_benchmark import collect, evaluate, visibility_subsets  # noqa: E402
from run_conformal import claim, fit_with_retry, git_info, release, save_atomic  # noqa: E402
from summarize import holm  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
REF = {"winner": (ROOT / "results/v0.4/conformal", "winner"),  # v0.4.1: seeded-PCA Task 1 full-fold fits
       "et_tuned": (ROOT / "runs/20261029_194006_hv2v2_B1_tuned/results", "et")}
VARIANTS = list(TRANSFORMS) + ["proxies"]
NI_MARGIN = 0.02
NB_RATIO = 0.25


def make_model(base, variant, seed, args):
    if variant == "proxies":
        if base == "et_tuned":
            return SkModelProxies("et", inputs="prisma+s2", tune=args.tune, n_jobs=args.n_jobs, seed=seed)
        return HypeSpectralInFoldProxies(n_estimators=args.hs_trees, rfe_trees=args.hs_rfe_trees, n_jobs=args.n_jobs)
    m = build("et" if base == "et_tuned" else "hypespectral_infold", "prisma+s2", seed=seed,
              tune=args.tune if base == "et_tuned" else 0, n_jobs=args.n_jobs,
              hs_trees=args.hs_trees, hs_rfe_trees=args.hs_rfe_trees)
    return m if variant == "raw" else Transformed(m, variant)


def configs(repeats):
    out = []
    for r in repeats:
        for base in ("winner", "et_tuned"):
            for v in (["raw"] if r == 0 else []) + VARIANTS:
                out.append((base, v, r))
    return out


# ----------------------------------------------------------------------------- statistics
def nb_test(d, ratio=NB_RATIO):
    """Nadeau-Bengio corrected resampled t: two-sided p and one-sided 95% upper bound of mean(d)."""
    k = len(d)
    se = np.sqrt((1 / k + ratio) * np.var(d, ddof=1))
    p = 2 * stats.t.sf(abs(d.mean() / se), df=k - 1) if se > 0 else np.nan
    return p, d.mean() + stats.t.ppf(0.95, df=k - 1) * se


def load_ref(base):
    """Reference fold metrics (15 folds, subset 'all' and groups) and predictions for <base>_raw.
    winner: v0.4.1 Task 1 full-fold fits (seeded PCA, results/v0.4/conformal); et_tuned: v0.2 B1 run."""
    d, name = REF[base]
    if base == "winner":
        f = pd.read_csv(d / "accuracy.csv").assign(model=f"{base}_raw", inputs="prisma+s2")
        rows = []
        for p in sorted((d / "units").glob("winner__r*f*__full.npz")):
            z = np.load(p)
            r, fo = (int(x) for x in p.name.split("__")[1][1:].split("f"))
            rows.append(pd.DataFrame({"repeat": r, "fold": fo, "sample_index": z["te"],
                                      **{t: z[f"{t}__raw_te"] for t in TARGETS}}))
        P = pd.concat(rows, ignore_index=True)
    else:
        f = pd.read_csv(d / "fold_metrics.csv")
        f = f[(f.model == name) & (f.inputs == "prisma+s2")].assign(model=f"{base}_raw")
        P = pd.read_csv(d / "predictions.csv")
        P = P[(P.model == name) & (P.inputs == "prisma+s2")]
    return f.assign(source=str(d.relative_to(ROOT))), P


def accuracy_tables(fm_new: pd.DataFrame):
    ref_rows = [load_ref(base)[0] for base in REF]
    allf = pd.concat([fm_new[fm_new.model.str.endswith("_raw") == False].assign(source="v0.4"),  # noqa: E712
                      *ref_rows], ignore_index=True)
    allf = allf[allf.subset == "all"]
    wide = {t: allf[allf.target == t].pivot_table(index=["repeat", "fold"], columns="model", values="nmse")
            for t in ("Cu", "Zn", "score")}
    rows = []
    ref = "winner_raw"
    for t, w in wide.items():
        comps = [c for c in w.columns if c != ref and w[c].notna().sum() == 15]
        recs = []
        for c in comps:
            d = (w[c] - w[ref]).dropna().values
            p_nb, ub = nb_test(d)
            recs.append(dict(target=t, model=c, n_folds=len(d), nmse_mean=w[c].mean(), nmse_sd=w[c].std(),
                             ref_nmse_mean=w[ref].mean(), mean_diff=d.mean(),
                             p_wilcoxon=stats.wilcoxon(d).pvalue if np.any(d != 0) else 1.0, p_nb=p_nb,
                             ni_upper95=ub, non_inferior=bool(ub < NI_MARGIN) if t in ("Cu", "Zn") else None))
        if recs:
            hw, hn = holm([r["p_wilcoxon"] for r in recs]), holm(np.nan_to_num([r["p_nb"] for r in recs], nan=1.0))
            for r, a, b_ in zip(recs, hw, hn):
                r["p_wilcoxon_holm"], r["p_nb_holm"] = a, b_
        rows += recs
    return pd.DataFrame(rows), allf


def best_variants(acc: pd.DataFrame):
    """Best two transforms per base by mean (Cu nMSE + Zn nMSE) / 2 over 15 folds (primary endpoints)."""
    a = acc[acc.target.isin(["Cu", "Zn"])].groupby("model").nmse_mean.mean()
    out = {}
    for base in ("winner", "et_tuned"):
        cand = a[[f"{base}_{t}" for t in TRANSFORMS if f"{base}_{t}" in a.index]].sort_values()
        out[base] = list(cand.index[:2])
    return out


def robustness_tables(out: Path, fm_new: pd.DataFrame):
    rb = pd.read_csv(out / "robustness.csv")
    clean = fm_new[(fm_new.subset == "all") & (fm_new.repeat == 0)][["model", "fold", "target", "nmse"]]
    rb = rb.merge(clean.rename(columns={"nmse": "nmse_clean"}), on=["model", "fold", "target"])
    rb["delta"] = rb.nmse - rb.nmse_clean
    agg = (rb[rb.target.isin(["Cu", "Zn", "score"])].groupby(["model", "perturbation", "level", "target"])
           .agg(delta_mean=("delta", "mean"), delta_sd=("delta", "std"), nmse_mean=("nmse", "mean"),
                n_folds=("delta", "size")).reset_index())
    return rb, agg


def figure(agg: pd.DataFrame, models, path: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fams = [("offset", "Additive offset (reflectance)"), ("gain", "Gain (PRISMA, factor)"),
            ("band_drop_random", "Random band removal (fraction)"),
            ("band_drop_contiguous", "Contiguous band removal (fraction)")]
    # categorical slots 1-6 of the dataviz reference palette, fixed order by model (never by rank);
    # line style is a second cue: winner solid, ExtraTrees dashed
    slots = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]
    surface, ink, muted = "#fcfcfb", "#0b0b0b", "#52514e"
    fig, axes = plt.subplots(1, 4, figsize=(15, 3.8), sharey=True, facecolor=surface)
    for ax, (fam, title) in zip(axes, fams):
        ax.set_facecolor(surface)
        for i, m in enumerate(models):
            d = agg[(agg.model == m) & (agg.perturbation == fam) & (agg.target == "score")].copy()
            d["x"] = d.level.astype(float)
            d = d.sort_values("x")
            ax.errorbar(d.x, d.delta_mean, yerr=d.delta_sd, color=slots[i % len(slots)],
                        ls="-" if m.startswith("winner") else "--", marker="o", ms=5, lw=2, capsize=2,
                        elinewidth=1, label=m)
        ax.axhline(0, color=muted, lw=0.8)
        ax.set_title(title, fontsize=10, color=ink)
        ax.set_xlabel("perturbation strength", color=muted)
        ax.grid(alpha=0.2, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=muted)
    axes[0].set_ylabel("Δ six-element score vs clean\n(mean ± SD over 5 folds, repeat 0)", color=ink)
    axes[-1].legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.02, 1), labelcolor=ink)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def write_table(out, acc, agg, best, repro):
    L = ["# Simple-fix transforms and proxies-as-features (v0.4 Task 3)", "",
         f"hv2bench {__version__}. Reference = in-fold Hype-Spectral (winner_raw, 15 folds from the v0.4.1 Task 1 full-fold fits, seeded PCA). "
         "nMSE mean ± SD over 15 folds (grouped 5-fold × 3 repeats). Δ = candidate − winner (> 0 is worse). "
         f"NI = non-inferior: one-sided 95% Nadeau–Bengio upper bound of Δ < {NI_MARGIN} (PREREGISTRATION.md item 2). "
         "Holm adjustment within each endpoint across the listed candidates.", ""]
    for t in ("Cu", "Zn", "score"):
        d = acc[acc.target == t].sort_values("nmse_mean")
        L += [f"## {t}" + (" (primary)" if t in ("Cu", "Zn") else " (six-element, secondary)"), "",
              "| Model | nMSE | Δ vs winner | p Wilcoxon (Holm) | p NB (Holm) | NB 95% upper bound | NI |",
              "|---|---|---|---|---|---|---|"]
        ref = d.ref_nmse_mean.iloc[0] if len(d) else np.nan
        L.append(f"| winner_raw (reference) | {ref:.3f} | | | | | |")
        for _, r in d.iterrows():
            ni = "" if r.non_inferior is None or pd.isna(r.non_inferior) else ("yes" if r.non_inferior else "no")
            L.append(f"| {r.model} | {r.nmse_mean:.3f} ± {r.nmse_sd:.3f} | {r.mean_diff:+.3f} | "
                     f"{r.p_wilcoxon:.3g} ({r.p_wilcoxon_holm:.3g}) | {r.p_nb:.3g} ({r.p_nb_holm:.3g}) | "
                     f"{r.ni_upper95:+.3f} | {ni} |")
        L.append("")
    sel = ["winner_raw", "et_tuned_raw"] + best["winner"] + best["et_tuned"]
    L += ["## Robustness (repeat 0, 5 folds; Δ six-element score vs clean, mean over folds)", "",
          f"Models: raw + best two transforms of each base by mean (Cu + Zn)/2 nMSE: {best}. "
          "All configurations are in robustness.csv.", ""]
    s = agg[(agg.target == "score") & agg.model.isin(sel)]
    tab = s.pivot_table(index=["perturbation", "level"], columns="model", values="delta_mean")
    L.append(tab[[m for m in sel if m in tab.columns]].round(3).to_markdown())
    for t in ("Cu", "Zn"):
        L += ["", f"### Δ {t} nMSE vs clean", ""]
        s = agg[(agg.target == t) & agg.model.isin(sel)]
        tab = s.pivot_table(index=["perturbation", "level"], columns="model", values="delta_mean")
        L.append(tab[[m for m in sel if m in tab.columns]].round(3).to_markdown())
    L += ["", "## Reproduction check (repeat-0 raw refits vs v0.2)", "", "```", json.dumps(repro, indent=1), "```", ""]
    (out / "table_invariant.md").write_text("\n".join(L), encoding="utf-8")


def analyse(out: Path, b, n_plots):
    collect(out)
    fm = pd.read_csv(out / "fold_metrics.csv")
    acc, _ = accuracy_tables(fm)
    acc.to_csv(out / "accuracy.csv", index=False)
    repro = {}
    preds = pd.read_csv(out / "predictions.csv")
    for base in REF:
        ref = load_ref(base)[1]
        ref = ref[ref.repeat == 0]
        mine = preds[preds.model == f"{base}_raw"]
        mm = mine.merge(ref, on=["repeat", "fold", "sample_index"], suffixes=("", "_ref"))
        repro[f"{base}_raw"] = {"n": int(len(mm)), **{t: float(np.max(np.abs(mm[t] - mm[f"{t}_ref"]))) if len(mm) else None
                                                      for t in TARGETS}}
    best = {}
    if (out / "robustness.csv").exists() and len(acc):
        rb, agg = robustness_tables(out, fm)
        agg.to_csv(out / "robustness_summary.csv", index=False)
        best = best_variants(acc)
        sel = ["winner_raw"] + best["winner"] + ["et_tuned_raw"] + best["et_tuned"]
        figure(agg, sel, out / "fig_robustness_delta_score.png")
        write_table(out, acc, agg, best, repro)
    (out / "reproduction_check.json").write_text(json.dumps(repro, indent=1))
    lines = []
    for t in ("Cu", "Zn"):
        d = acc[acc.target == t].sort_values("nmse_mean")
        if len(d):
            r = d.iloc[0]
            lines.append(f"best {t}: {r.model} {r.nmse_mean:.3f} (winner {r.ref_nmse_mean:.3f}, NI {r.non_inferior})")
    (out / "run_summary.txt").write_text("; ".join(lines) + f"; best transforms {best}", encoding="utf-8")
    print("\n".join(lines), "\nreproduction:", repro)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--cache-dir", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--tune", type=int, default=20)
    ap.add_argument("--hs-trees", type=int, default=5000)
    ap.add_argument("--hs-rfe-trees", type=int, default=1000)
    ap.add_argument("--n-jobs", type=int, default=-1)
    ap.add_argument("--only", nargs="*", default=None, help="restrict to these model names (e.g. et_tuned_snv)")
    ap.add_argument("--repeat-list", type=int, nargs="*", default=None, help="subset of repeats to fit")
    ap.add_argument("--fold-list", type=int, nargs="*", default=None, help="subset of folds to fit")
    ap.add_argument("--analyse-only", action="store_true")
    ap.add_argument("--no-analyse", action="store_true", help="worker mode: fit only")
    ap.add_argument("--backend", choices=["loky", "threading"], default="loky")
    ap.add_argument("--claim", action="store_true", help="share parts with other worker processes")
    args = ap.parse_args()
    out = Path(args.out)
    (out / "parts").mkdir(parents=True, exist_ok=True)
    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    for s in ("prisma", "s2"):
        for k, store in (("masked", b.masked), ("patch", b.patch)):
            print(f"{k} {s}: min {np.nanmin(store[s]):.4g}, non-finite {int((~np.isfinite(store[s])).sum())}")
    Y = b.y
    groups = make_groups(Y, b.patch["prisma"])
    folds = repeated_folds(groups, args.folds, args.repeats, args.seed)
    subsets = visibility_subsets(b)
    git = git_info(ROOT)
    cfg = vars(args) | {"hv2bench_version": __version__, **git, "variants": VARIANTS, "references": {
        k: [str(v[0].relative_to(ROOT)), v[1]] for k, v in REF.items()},
        "robustness": [(k, str(l)) for k, l, _ in V04_TESTS]}
    (out / f"config_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(json.dumps(cfg, indent=2))
    env = {"python": sys.version, "platform": platform.platform()}
    for lib in ("numpy", "sklearn", "scipy", "pandas", "matplotlib"):
        env[lib] = __import__(lib).__version__
    (out / "env.json").write_text(json.dumps(env, indent=2))
    print(f"{b.n} plots; git {git}", flush=True)

    t_all = time.time()
    if not args.analyse_only:
        for base, v, r in configs(range(args.repeats)):
            name = f"{base}_{v}"
            if (args.only and name not in args.only) or (args.repeat_list is not None and r not in args.repeat_list):
                continue
            for f in (args.fold_list if args.fold_list is not None else range(args.folds)):
                part = out / "parts" / f"{name}__prisma_s2__r{r}f{f}.npz"
                if part.exists() or (args.claim and not claim(part)):
                    continue
                try:
                    if part.exists():
                        continue
                    te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
                    t0 = time.time()
                    model, attempts = fit_with_retry(lambda: make_model(base, v, args.seed + r, args),
                                                     (b, tr, Y[tr], groups[tr]), args.backend)
                    t_fit = time.time() - t0
                    P = model.predict(b, te)
                    keys = dict(model=name, inputs="prisma+s2", repeat=r, fold=f)
                    rows = evaluate(Y[te], P, Y[tr].mean(0), te, subsets, keys)
                    rob = []
                    if r == 0:
                        for kind, level, fn in V04_TESTS:
                            m = element_metrics(Y[te], model.predict(fn(b), te), Y[tr].mean(0))
                            rob += flatten(m, perturbation=kind, level=str(level), **keys)
                    save_atomic(part, te=te, P=P, rows=json.dumps(rows), rob=json.dumps(rob), t_fit=t_fit,
                                info=json.dumps(getattr(model, "info", {})), version=__version__,
                                backend=args.backend, fit_attempts=attempts, git=json.dumps(git))
                finally:
                    if args.claim:
                        release(part)
                sc = {x["target"]: x["nmse"] for x in rows if x["subset"] == "all"}
                print(f"{name:20s} r{r}f{f}  score {sc['score']:.3f}  Cu {sc['Cu']:.3f}  Zn {sc['Zn']:.3f}  "
                      f"fit {t_fit:5.0f}s  (elapsed {(time.time() - t_all) / 3600:.2f} h)", flush=True)
    if args.no_analyse:
        print("worker done", flush=True)
        return
    analyse(out, b, b.n)
    print("collected", flush=True)


if __name__ == "__main__":
    main()
