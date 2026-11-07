#!/usr/bin/env python
"""v0.5 Task 7: robustness of the bottleneck vs comparators (repeat 0, 5 folds; perturbed TEST inputs only).

    python scripts/run_robustness_v05.py --stage fit --claim ...      (workers share units through lock files)
    python scripts/run_robustness_v05.py --stage analyse ...

Models (refitted on each training fold of repeat 0; the v0.4 / Task 6 runs saved predictions, not models):
  winner_raw, winner_proxies, winner_sgd1, winner_clr (v0.4 Task 3 definitions), and the bottleneck (variant a)
  at the kappa values given by --kappas (Task 6: non-inferior for both Cu and Zn, else the lowest mean
  (Cu + Zn)/2 nMSE). Bottleneck: f refitted as in Task 6 (same seeds and hyperparameter search); g refitted to
  the Task 6 residuals r = z - f_oof (from the Task 6 f unit); lambda per fold and kappa from Task 6. Its clean
  test predictions are checked against the Task 6 units. Six-element score of the bottleneck: Cu, Zn from the
  bottleneck, B, Fe, S, Mn from winner_raw (same fold, same perturbation).
Perturbations (test inputs only): robustness.V04_TESTS; moisture levels m1-m7 (simulate.marmit at the band centres)
on PRISMA and S2 together ("moisture"), and on PRISMA only / S2 only (reported, not used for the hypotheses);
window-specific band removal: all PRISMA bands of one pre-registered window (proxies.WINDOWS) removed and
re-filled by interpolation (robustness.block_dropout), one window at a time.
Outputs: robustness.csv (fold-level and mean +- SD deltas vs clean), table_hypotheses.md, figure.
Hypotheses (PREREGISTRATION.md item 9): per family, D = mean over levels of [delta score(bottleneck) -
delta score(simple fix)], simple fix = winner_sgd1 and winner_clr separately; tie if |D| < 0.02, better if
D <= -0.02, worse if D >= +0.02. Site shift and multispectral sensors are not tested here.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import FOCUS, TARGETS, __version__  # noqa: E402
from hv2bench import bottleneck as BN  # noqa: E402
from hv2bench import simulate as S  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from hv2bench.features_invariant import HypeSpectralInFoldProxies, Transformed  # noqa: E402
from hv2bench.metrics import element_metrics  # noqa: E402
from hv2bench.proxies import WINDOWS  # noqa: E402
from hv2bench.registry import build  # noqa: E402
from hv2bench.robustness import V04_TESTS, block_dropout  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_bottleneck import csts, inner_k, upath  # noqa: E402
from run_conformal import claim, git_info, load_unit, release, save_atomic  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
WINNERS = ["winner_raw", "winner_proxies", "winner_sgd1", "winner_clr"]
TIE = 0.02


def moisture(b, L, eps, sensors):
    nb = b.copy_with()
    for store in (nb.masked, nb.patch):
        for s in sensors:
            if s in store:
                store[s] = S.marmit(np.clip(store[s], 0, None), nb.wl[s], L, eps)
    return nb


def perturbations():
    out = [("clean", "-", lambda b: b)] + list(V04_TESTS)
    for name, L, eps in S.MOISTURE_LEVELS[1:]:
        out.append(("moisture", name, lambda b, L=L, e=eps: moisture(b, L, e, ("prisma", "s2"))))
        out.append(("moisture_prisma_only", name, lambda b, L=L, e=eps: moisture(b, L, e, ("prisma",))))
        out.append(("moisture_s2_only", name, lambda b, L=L, e=eps: moisture(b, L, e, ("s2",))))
    for w, (lo, hi) in WINDOWS.items():
        out.append(("window_removal", f"{w}_{lo}-{hi}", lambda b, lo=lo, hi=hi: block_dropout(b, lo, hi)))
    return out


def make_winner(name, args):
    if name == "winner_proxies":
        return HypeSpectralInFoldProxies(n_estimators=args.hs_trees, rfe_trees=args.hs_rfe_trees, n_jobs=args.n_jobs)
    m = build("hypespectral_infold", "prisma+s2", seed=0, n_jobs=args.n_jobs, hs_trees=args.hs_trees,
              hs_rfe_trees=args.hs_rfe_trees)
    return m if name == "winner_raw" else Transformed(m, name.split("_")[1])


def run_unit(args, b, groups, folds, model, f, bn_info):
    from joblib import parallel_config
    te, tr = np.where(folds[0] == f)[0], np.where(folds[0] != f)[0]
    arr = dict(te=te)
    t0 = time.time()
    with parallel_config(backend=args.backend):
        if model in WINNERS:
            m = make_winner(model, args).fit(b, tr, b.y[tr], groups[tr])
            predict = lambda bb: m.predict(bb, te)  # noqa: E731
        else:
            concepts, cons = bn_info["concepts"], bn_info["cons"]
            F6 = load_unit(upath(Path(args.bottleneck), "a", 0, f, "f"))
            C = BN.concept_matrix(b, np.arange(b.n), concepts)
            fm = {}
            for t in FOCUS:
                z = np.log(b.y[:, TARGETS.index(t)])
                fm[t], _ = BN.fit_f(C[tr], z[tr], groups[tr], csts(concepts, cons, True, t), 50_000 + f, n_jobs=args.n_jobs)
            res = {t: np.log(b.y[tr, TARGETS.index(t)]) - F6[f"{t}__f_oof"] for t in FOCUS}
            g = BN.HypeSpectralInFoldResidual(n_estimators=args.hs_trees, rfe_trees=args.hs_rfe_trees, n_jobs=args.n_jobs)
            g.fit_targets(b, tr, res, groups[tr])

            def predict(bb):
                Cb = BN.concept_matrix(bb, te, concepts)
                gp = g.predict_targets(bb, te)
                return {t: np.stack([fm[t].predict(Cb), gp[t]]) for t in FOCUS}
            G6 = load_unit(upath(Path(args.bottleneck), "a", 0, f, "g_full"))
            clean = predict(b)
            arr["check_max_abs_diff"] = max(max(np.abs(clean[t][0] - F6[f"{t}__f_te"]).max(),
                                                np.abs(clean[t][1] - G6[f"{t}__g"]).max()) for t in FOCUS)
    arr["t_fit"] = time.time() - t0
    for fam, lvl, fn in perturbations():
        p = predict(fn(b))
        key = f"{fam}@{lvl}"
        if model in WINNERS:
            arr[f"P@{key}"] = p
        else:
            for t in FOCUS:
                arr[f"P@{key}@{t}"] = p[t]  # (2, n_te): f and g in log space
    return arr


def analyse(args, out, b, folds, bn_info):
    lam = pd.read_csv(Path(args.bottleneck) / "accuracy.csv")
    lam = lam[(lam.variant == "a") & (lam.repeat == 0)]
    rows = []
    for f in range(5):
        te, tr = np.where(folds[0] == f)[0], np.where(folds[0] != f)[0]
        mean_tr = b.y[tr].mean(0)
        U = {m: load_unit(out / "units" / f"{m}__f{f}.npz") for m in WINNERS + ["bottleneck"]}
        for fam, lvl, _ in perturbations():
            key = f"{fam}@{lvl}"
            preds = {m: U[m][f"P@{key}"] for m in WINNERS}
            for kap in args.kappas:
                l_ = float(lam[(lam.fold == f) & np.isclose(lam.kappa, kap) & (lam.element == "Cu")].lam.iloc[0])
                l2 = float(lam[(lam.fold == f) & np.isclose(lam.kappa, kap) & (lam.element == "Zn")].lam.iloc[0])
                P = preds["winner_raw"].copy()
                for t, lv in (("Cu", l_), ("Zn", l2)):
                    fg = U["bottleneck"][f"P@{key}@{t}"]
                    P[:, TARGETS.index(t)] = np.exp(fg[0] + lv * fg[1])
                preds[f"bottleneck_k{kap:g}"] = P
            for m, P in preds.items():
                em = element_metrics(b.y[te], P, mean_tr)
                rows.append(dict(model=m, fold=f, family=fam, level=lvl, Cu=em["Cu"]["nmse"], Zn=em["Zn"]["nmse"],
                                 score=em["score"]))
    R = pd.DataFrame(rows)
    clean = R[R.family == "clean"].set_index(["model", "fold"])[["Cu", "Zn", "score"]]
    for c in ("Cu", "Zn", "score"):
        R[f"d_{c}"] = R[c].values - clean.loc[list(zip(R.model, R.fold)), c].values
    agg = (R[R.family != "clean"].groupby(["model", "family", "level"])
           [["d_Cu", "d_Zn", "d_score"]].agg(["mean", "std"]).reset_index())
    agg.columns = ["_".join(c).strip("_") for c in agg.columns]
    R.to_csv(out / "robustness_folds.csv", index=False)
    agg.to_csv(out / "robustness.csv", index=False)
    return R, agg


def hypotheses(R, kappas):
    fam_mean = (R[R.family != "clean"].groupby(["model", "family", "fold"]).d_score.mean()   # mean over levels
                .groupby(["model", "family"]).mean())
    H = [("gain", "tie", "gain"), ("offset", "tie", "additive offset"), ("moisture", "better", "moisture (PRISMA + S2)"),
         ("window_removal", "worse", "window-specific band removal")]
    rows = []
    for kap in kappas:
        bn = f"bottleneck_k{kap:g}"
        for fam, expect, label in H:
            for sf in ("winner_sgd1", "winner_clr"):
                D = float(fam_mean[(bn, fam)] - fam_mean[(sf, fam)])
                obs = "tie" if abs(D) < TIE else ("better" if D <= -TIE else "worse")
                rows.append(dict(kappa=kap, hypothesis=f"{label}: bottleneck {expect}", simple_fix=sf, D=D,
                                 observed=obs, verdict="supported" if obs == expect else "not supported"))
        for label in ("site shift: bottleneck better", "multispectral sensors: bottleneck worse"):
            rows.append(dict(kappa=kap, hypothesis=label, simple_fix="", D=np.nan, observed="",
                             verdict="not tested in Task 7" + (" (week 3)" if "multispectral" in label else "")))
    return pd.DataFrame(rows)


def figure(agg, models, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fams = [("offset", "Additive offset"), ("gain", "Gain (PRISMA)"), ("moisture", "Moisture (MARMIT, PRISMA + S2)"),
            ("window_removal", "Window removal (one window)")]
    slots = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]  # v0.4 figure slots, fixed order
    surface, ink, muted = "#fcfcfb", "#0b0b0b", "#52514e"
    fig, axes = plt.subplots(1, 4, figsize=(17, 4), sharey=True, facecolor=surface)
    for ax, (fam, title) in zip(axes, fams):
        ax.set_facecolor(surface)
        for i, m in enumerate(models):
            d = agg[(agg.model == m) & (agg.family == fam)].reset_index(drop=True)
            x = np.arange(len(d)) if fam in ("moisture", "window_removal") else d.level.astype(float).values
            ax.errorbar(x, d.d_score_mean, yerr=d.d_score_std, color=slots[i % len(slots)],
                        ls="-" if m.startswith("bottleneck") else "--", marker="o", ms=4, lw=2, capsize=2,
                        elinewidth=1, label=m)
            if fam in ("moisture", "window_removal") and i == 0:
                ax.set_xticks(np.arange(len(d)), [str(v).split("_")[0] for v in d.level], rotation=60, fontsize=7)
        ax.axhline(0, color=muted, lw=0.8)
        ax.set_title(title, fontsize=10, color=ink)
        ax.grid(alpha=0.2, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=muted)
    axes[0].set_ylabel("Δ six-element score vs clean\n(mean ± SD over 5 folds, repeat 0)", color=ink)
    axes[-1].legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.02, 1), labelcolor=ink)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["fit", "analyse"], required=True)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--cache-dir", default=None)
    ap.add_argument("--validation", required=True)
    ap.add_argument("--bottleneck", required=True, help="Task 6 output folder")
    ap.add_argument("--kappas", type=float, nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--claim", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=6)
    ap.add_argument("--backend", default="threading")
    ap.add_argument("--hs-trees", type=int, default=5000)
    ap.add_argument("--hs-rfe-trees", type=int, default=1000)
    args = ap.parse_args()
    out = Path(args.out)
    (out / "units").mkdir(parents=True, exist_ok=True)
    git = git_info(ROOT)
    t0 = time.time()
    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    groups = make_groups(b.y, b.patch["prisma"])
    folds = repeated_folds(groups, 5, 3, 0)
    dec = json.loads((Path(args.validation) / "decisions.json").read_text())
    bn_info = {"concepts": dec["concepts"], "cons": {p: dec["decisions"][p]["constraint"] for p in dec["concepts"]}}
    (out / f"config_{args.stage}_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(
        json.dumps(vars(args) | {"version": __version__, **git, **bn_info}, indent=2))
    if args.stage == "fit":
        for model in WINNERS + ["bottleneck"]:
            for f in range(5):
                p = out / "units" / f"{model}__f{f}.npz"
                if p.exists() or (args.claim and not claim(p)):
                    continue
                try:
                    if p.exists():
                        continue
                    arr = run_unit(args, b, groups, folds, model, f, bn_info)
                    save_atomic(p, version=__version__, git=json.dumps(git), **arr)
                finally:
                    if args.claim:
                        release(p)
                print(f"{model} f{f} {arr['t_fit']:.0f}s (elapsed {(time.time() - t0) / 3600:.2f} h)", flush=True)
    else:
        R, agg = analyse(args, out, b, folds, bn_info)
        H = hypotheses(R, args.kappas)
        H.to_csv(out / "hypotheses.csv", index=False)
        figure(agg, [f"bottleneck_k{k:g}" for k in args.kappas] + WINNERS, out / "fig_robustness_v05.png")
        chk = {f: float(load_unit(out / "units" / f"bottleneck__f{f}.npz")["check_max_abs_diff"]) for f in range(5)}
        L = ["# Robustness of the bottleneck vs comparators (Task 7, repeat 0, 5 folds)", "",
             f"hv2bench {__version__}, git {git['git_hash']}. Bottleneck κ: {', '.join(f'{k:g}' for k in args.kappas)}. "
             f"Bottleneck clean predictions vs Task 6 units, max |diff| (log): {max(chk.values()):.2e}. "
             f"Tie = |D| < {TIE} in six-element score, D = mean over levels of Δ score(bottleneck) − Δ score(simple fix).", "",
             "| κ | Hypothesis (item 9) | Simple fix | D | Observed | Verdict |", "|---|---|---|---|---|---|"]
        for r in H.itertuples():
            L.append(f"| {r.kappa:g} | {r.hypothesis} | {r.simple_fix} | {'' if pd.isna(r.D) else f'{r.D:+.3f}'} | "
                     f"{r.observed} | {r.verdict} |")
        L += ["", "Per-perturbation Δ Cu, Δ Zn and Δ score (mean ± SD over folds): robustness.csv.", ""]
        (out / "table_hypotheses.md").write_text("\n".join(L), encoding="utf-8")
        (out / "run_summary.txt").write_text("; ".join(f"k{r.kappa:g} {r.hypothesis.split(':')[0]} vs {r.simple_fix}: {r.verdict}"
                                                       for r in H.itertuples() if r.simple_fix), encoding="utf-8")
        print("\n".join(L))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
