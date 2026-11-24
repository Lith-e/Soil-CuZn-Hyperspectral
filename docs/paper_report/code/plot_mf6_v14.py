"""M-F6 re-render (v0.14 report, step 4): sampling-budget curve of model B, from the saved table only.

Source: results/v0.8/a3/analysis/budget/20261113_094430/budget.csv (run 20261113_094429_v08_a3_budget).
No fit, no prediction, no recomputation: rows with repeat == "mean" are plotted as stored (remaining_mean,
remaining_sd = SD over the 3 repeats). Reason for the re-render: the existing figure (fig_budget.png in the same
folder) is a PNG only, in the v0.5 layout; the paper needs vector PDF at IEEE single-column width.
Palette: Okabe-Ito (colour-blind safe); each series also has its own marker and line style (greyscale).
Version 2 (layout only): legend below the panels, shorter x label; files *_v2.*; v1 files kept, superseded.
Check: the plotted value at k = 0.2 must equal table.md (0.628 Cu, 0.560 Zn for sigma-hat); else stop.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[5]
SRC = "results/v0.8/a3/analysis/budget/20261113_094430/budget.csv"
SERIES = [  # ranking, alpha, label, colour, marker, linestyle
    ("oracle", None, "Oracle (true error)", "#000000", "s", ":"),
    ("sigma", None, r"$\hat{\sigma}$ (per-tree SD)", "#0072B2", "o", "-"),
    ("width_mondrian_cvplus_norm_G_S2", 0.1, "Width, reference method (90%)", "#D55E00", "^", "--"),
    ("random", None, "Random (mean of 200 orders)", "#999999", "x", "-."),
]

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
a = ap.parse_args()
out = Path(a.out) / "figures"
out.mkdir(parents=True, exist_ok=True)
d = pd.read_csv(ROOT / SRC)
d = d[(d.repeat == "mean") & (d.k <= 0.5)]
rows = []
for rk, al, lab, *_ in SERIES:
    s = d[(d.ranking == rk) & ((d.alpha.isna()) if al is None else (d.alpha == al))]
    rows.append(s.assign(label=lab)[["element", "ranking", "alpha", "label", "k", "remaining_mean", "remaining_sd"]])
data = pd.concat(rows)
for el, exp in (("Cu", 0.628), ("Zn", 0.560)):
    v = data[(data.element == el) & (data.ranking == "sigma") & (data.k.round(2) == 0.2)].remaining_mean.iloc[0]
    assert round(v, 3) == exp, (el, v)
data.to_csv(out / "fig_mf6_budget_v2_data.csv", index=False)

plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.linewidth": 0.6, "pdf.fonttype": 42})
fig, axes = plt.subplots(2, 1, figsize=(3.5, 4.9), sharex=True)
for ax, el, tag in zip(axes, ("Cu", "Zn"), ("(a)", "(b)")):
    for rk, al, lab, c, mk, ls in SERIES:
        s = data[(data.element == el) & (data.label == lab)].sort_values("k")
        ax.plot(s.k * 100, s.remaining_mean, color=c, marker=mk, ls=ls, lw=1.2, ms=4, label=lab)
        ax.fill_between(s.k * 100, s.remaining_mean - s.remaining_sd, s.remaining_mean + s.remaining_sd, color=c,
                        alpha=0.15, lw=0)
    ax.set_ylim(0, 1.02)
    ax.set_xlim(0, 50)
    ax.grid(color="#dddddd", lw=0.4)
    ax.set_ylabel("Share of squared log error left")
    ax.text(0.02, 0.04, f"{tag} {el}", transform=ax.transAxes, fontsize=8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
axes[1].set_xlabel("Plots sent to the laboratory, highest rank first (%)")
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=2, fontsize=7, frameon=False)
fig.tight_layout(rect=(0, 0.08, 1, 1))
fig.savefig(out / "fig_mf6_budget_v2.pdf")
fig.savefig(out / "fig_mf6_budget_v2.png", dpi=600)
print(f"M-F6 written: {out}; check k=0.2 sigma Cu 0.628 / Zn 0.560 passed")
