#!/usr/bin/env python
"""v0.5 Task 5: sampling-budget curve and AUSE from the existing v0.4.1 winner intervals (no fitting).

    python scripts/run_budget.py --intervals results/v0.4/conformal/intervals.parquet --out results/v0.5/budget

Per repeat (each plot appears once, from the outer fold that tested it), for Cu and Zn in target space (log):
  err = (z - mu_z)^2, the winner's squared error.
  Rankings: (i) sigma-hat, (ii) width of cvplus_norm, (iii) width of mondrian_cvplus_norm_G_S2,
            (iv) random (mean over 200 seeded orders), (v) oracle (err itself).
  Widths are computed at alpha = 0.2 and 0.1 (both reported; the figure uses 0.1).
  Remaining MSE at k = 0, 5, ..., 50 %: the top-k% plots are lab-tested (error set to 0); remaining sum of
  err divided by the sum at k = 0. Ties are split proportionally (conformal.sparsification).
  Area = integral over k in [0, 0.5] (trapezoid, k as a fraction) of (random curve - ranking curve).
  AUSE (Ilg et al. 2018, doi:10.1007/978-3-030-01234-2_40) for (i)-(iii): conformal.ause.
Mean and SD over the 3 repeats.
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
from hv2bench import __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import git_info  # noqa: E402

KS = np.round(np.arange(0, 0.501, 0.05), 2)
ELEMENTS = ("Cu", "Zn")
N_RANDOM = 200


def remaining(u, err, ks=KS):
    """Share of the total squared error left after the top-k fraction (highest u) is lab-tested."""
    n = len(err)
    r = np.floor(ks * n)
    kept_mean = C.sparsification(u, err, ks)
    return kept_mean * (n - r) / err.sum()


def rankings(d: pd.DataFrame, alpha: float):
    """d: one repeat, one element, all methods. Returns {name: u} aligned on sample_index."""
    base = d[(d.method == "cvplus_norm") & np.isclose(d.alpha, alpha)].sort_values("sample_index")
    mon = d[(d.method == "mondrian_cvplus_norm_G_S2") & np.isclose(d.alpha, alpha)].sort_values("sample_index")
    assert np.array_equal(base.sample_index.values, mon.sample_index.values)
    err = (base.z.values - base.mu_z.values) ** 2
    return err, {"sigma": base.sigma.values, "width_cvplus_norm": (base.hi_z - base.lo_z).values,
                 "width_mondrian_cvplus_norm_G_S2": (mon.hi_z - mon.lo_z).values}


def figure(B: pd.DataFrame, path: Path, alpha=0.1):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    # same fixed categorical slots as the v0.4 robustness figure (dataviz reference palette); references in grey/ink
    slots = {"sigma": "#2a78d6", "width_cvplus_norm": "#eb6834", "width_mondrian_cvplus_norm_G_S2": "#1baf7a"}
    surface, ink, muted = "#fcfcfb", "#0b0b0b", "#52514e"
    labels = {"sigma": "σ̂", "width_cvplus_norm": "width, CV+ normalised",
              "width_mondrian_cvplus_norm_G_S2": "width, Mondrian CV+ norm. (G_S2)",
              "random": "random (mean of 200)", "oracle": "oracle (true error)"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True, facecolor=surface)
    for ax, t in zip(axes, ELEMENTS):
        ax.set_facecolor(surface)
        d = B[(B.element == t) & (B.repeat == "mean") & (np.isclose(B.alpha, alpha) | B.alpha.isna())]
        for name in ["oracle", "random", *slots]:
            q = d[d.ranking == name].sort_values("k")
            style = dict(color=slots.get(name, ink if name == "oracle" else muted),
                         ls="-" if name in slots else (":" if name == "oracle" else "--"),
                         lw=2, marker="o" if name in slots else None, ms=4)
            ax.plot(100 * q.k, q.remaining_mean, label=labels[name], **style)
        ax.set_title(f"{t} (log space)", fontsize=10, color=ink)
        ax.set_xlabel("plots lab-tested, top k% by ranking", color=muted)
        ax.grid(alpha=0.2, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=muted)
    axes[0].set_ylabel("remaining MSE / MSE at k = 0\n(mean over 3 repeats)", color=ink)
    axes[-1].legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.02, 1), labelcolor=ink)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--intervals", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=0, help="seed of the random orders")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    iv = pd.read_parquet(args.intervals)
    iv = iv[(iv.base == "winner") & iv.element.isin(ELEMENTS)
            & iv.method.isin(["cvplus_norm", "mondrian_cvplus_norm_G_S2"])]
    repeats = sorted(iv.repeat.unique())
    rows, ause_rows = [], []
    for t in ELEMENTS:
        for r in repeats:
            d = iv[(iv.element == t) & (iv.repeat == r)]
            for alpha in C.ALPHAS:
                err, U = rankings(d, alpha)
                n = len(err)
                if n != d.sample_index.nunique():
                    raise AssertionError("every plot must appear exactly once per repeat")
                if alpha == C.ALPHAS[0]:  # alpha-free rankings (sigma-hat, random, oracle), computed once
                    err0 = err
                    rng = np.random.default_rng(args.seed + 1000 * r)
                    ref = np.mean([remaining(rng.permutation(n).astype(float), err) for _ in range(N_RANDOM)], 0)
                    curves = {"random": ref, "oracle": remaining(err, err), "sigma": remaining(U["sigma"], err)}
                    u_of = {"sigma": U["sigma"]}
                else:
                    assert np.array_equal(err, err0), "point predictions must not depend on alpha"
                    curves, u_of = {}, {}
                for name in ("width_cvplus_norm", "width_mondrian_cvplus_norm_G_S2"):
                    curves[name], u_of[name] = remaining(U[name], err), U[name]
                for name, c in curves.items():
                    a = np.nan if name == "random" else float(np.trapezoid(ref - c, KS))
                    al = alpha if name.startswith("width") else np.nan
                    for k, v in zip(KS, c):
                        rows.append(dict(element=t, repeat=r, alpha=al, ranking=name, k=k, remaining=v,
                                         area_vs_random=a, n=n))
                    if name in u_of:
                        ause_rows.append(dict(element=t, repeat=r, alpha=al, ranking=name,
                                              ause=C.ause(u_of[name], err), area_vs_random=a))
    B = pd.DataFrame(rows)
    agg = (B.groupby(["element", "alpha", "ranking", "k"], dropna=False)
           .agg(remaining_mean=("remaining", "mean"), remaining_sd=("remaining", "std"),
                area_mean=("area_vs_random", "mean"), area_sd=("area_vs_random", "std")).reset_index()
           .assign(repeat="mean"))
    B_out = pd.concat([B.assign(repeat=B.repeat.astype(str)), agg], ignore_index=True)
    B_out.to_csv(out / "budget.csv", index=False)
    A = pd.DataFrame(ause_rows)
    A.to_csv(out / "ause.csv", index=False)
    figure(B_out.assign(alpha=B_out.alpha.astype(float)), out / "fig_budget.png")

    # ---------------- table (numbers only)
    git = git_info(Path(__file__).resolve().parents[2])
    L = ["# Sampling-budget curve and AUSE (v0.4.1 winner intervals)", "",
         f"hv2bench {__version__}, git {git['git_hash']} (dirty: {git['git_dirty']}). Input: {args.intervals} "
         f"(winner = hypespectral_infold, seeded PCA, 3 repeats x 5 folds). Per repeat every plot appears once "
         f"(n = {int(B.n.iloc[0])}). Target space (log). Error = squared error of the winner's point prediction. "
         f"Random = mean of {N_RANDOM} seeded orders (seed {args.seed} + 1000 r). Mean ± SD over {len(repeats)} repeats.",
         "", "Area = ∫ (random − ranking) dk over k ∈ [0, 0.5] (k as a fraction; larger = better ranking). "
         "AUSE over removal fractions 0–0.98 (step 0.02), divided by the mean error.", ""]
    for t in ELEMENTS:
        L += [f"## {t}", "", "| Ranking | α | Area vs random | AUSE | remaining MSE at k = 10% | at 20% | at 50% |",
              "|---|---|---|---|---|---|---|"]
        for name in ["oracle", "sigma", "width_cvplus_norm", "width_mondrian_cvplus_norm_G_S2", "random"]:
            for alpha in (C.ALPHAS if name.startswith("width") else [np.nan]):
                q = agg[(agg.element == t) & (agg.ranking == name)
                        & (agg.alpha.isna() if np.isnan(alpha) else np.isclose(agg.alpha, alpha))]
                a = A[(A.element == t) & (A.ranking == name)
                      & (A.alpha.isna() if np.isnan(alpha) else np.isclose(A.alpha, alpha))]
                a = None if a.empty else a
                rem = {k: q[np.isclose(q.k, k)].iloc[0] for k in (0.1, 0.2, 0.5)}
                area = "–" if name == "random" else f"{q.area_mean.iloc[0]:.4f} ± {q.area_sd.iloc[0]:.4f}"
                au = "–" if a is None else f"{a.ause.mean():.4f} ± {a.ause.std():.4f}"
                L.append(f"| {name} | {'–' if np.isnan(alpha) else alpha} | {area} | {au} | "
                         + " | ".join(f"{rem[k].remaining_mean:.3f} ± {rem[k].remaining_sd:.3f}" for k in (0.1, 0.2, 0.5))
                         + " |")
        L.append("")
    (out / "table_budget.md").write_text("\n".join(L), encoding="utf-8")
    meta = {"args": vars(args), "hv2bench_version": __version__, **git, "python": sys.version,
            "platform": platform.platform(), "seconds": round(time.time() - t0, 1), "ks": KS.tolist(),
            "n_random": N_RANDOM}
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    s = []
    for t in ELEMENTS:
        q = agg[(agg.element == t) & (agg.k == 0.5) & (agg.ranking == "sigma")]
        a = A[(A.element == t) & (A.ranking == "sigma")]
        s.append(f"{t}: sigma area {q.area_mean.iloc[0]:.4f}±{q.area_sd.iloc[0]:.4f}, AUSE {a.ause.mean():.3f}")
    (out / "run_summary.txt").write_text("; ".join(s), encoding="utf-8")
    print("\n".join(L))
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
