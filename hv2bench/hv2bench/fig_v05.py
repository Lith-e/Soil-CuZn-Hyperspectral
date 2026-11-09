"""v0.5 Task 7 robustness figure (numpy, pandas-style table, matplotlib only; no scikit-learn import).

Used by scripts/run_robustness_v05.py (analyse stage) and scripts/redraw_robustness_v05.py (redraw from robustness.csv).
"""
from __future__ import annotations

import numpy as np

FAMILIES = [("offset", "Additive offset"), ("gain", "Gain (PRISMA)"), ("moisture", "Moisture (MARMIT, PRISMA + S2)"),
            ("window_removal", "Window removal (one window)")]
SLOTS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]  # v0.4 figure slots, fixed order
SURFACE, INK, MUTED = "#fcfcfb", "#0b0b0b", "#52514e"


def window_label(level) -> str:
    """'Fe1_hull_450-650' -> 'Fe1_hull 450–650 nm' (full pre-registered window name and range, proxies.WINDOWS)."""
    name, rng = str(level).rsplit("_", 1)
    return f"{name} {rng.replace('-', '–')} nm"


def figure(agg, models, path):
    """agg: model, family, level, d_score_mean, d_score_std (robustness.csv). One panel per family, shared y."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 4, figsize=(20, 5.2), sharey=True, facecolor=SURFACE,
                             gridspec_kw={"width_ratios": [1, 1, 1.2, 2]})
    for ax, (fam, title) in zip(axes, FAMILIES):
        ax.set_facecolor(SURFACE)
        for i, m in enumerate(models):
            d = agg[(agg.model == m) & (agg.family == fam)].reset_index(drop=True)
            if fam in ("offset", "gain"):  # numeric levels: plot in numeric order
                d = d.assign(_x=d.level.astype(float)).sort_values("_x").reset_index(drop=True)
                x = d._x.values
            else:
                d = d.sort_values("level", key=lambda s: s.astype(str)).reset_index(drop=True)
                x = np.arange(len(d))
            ax.errorbar(x, d.d_score_mean, yerr=d.d_score_std, color=SLOTS[i % len(SLOTS)],
                        ls="-" if m.startswith("bottleneck") else "--", marker="o", ms=4, lw=2, capsize=2,
                        elinewidth=1, label=m)
            if fam == "moisture" and i == 0:
                ax.set_xticks(x, [str(v) for v in d.level], fontsize=8)
            if fam == "window_removal" and i == 0:
                ax.set_xticks(x, [window_label(v) for v in d.level], rotation=55, ha="right",
                              rotation_mode="anchor", fontsize=7.5)
        ax.axhline(0, color=MUTED, lw=0.8)
        ax.set_title(title, fontsize=10, color=INK)
        ax.grid(alpha=0.2, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=MUTED)
    axes[0].set_ylabel("Δ six-element score vs clean\n(mean ± SD over 5 folds, repeat 0)", color=INK)
    axes[-1].legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.02, 1), labelcolor=INK)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------- v0.5.2 (C6): paper version
PAPER_NAMES = {"bottleneck_k0.5": "Bottleneck (κ = 0.5)", "winner_raw": "Winner (raw)",
               "winner_proxies": "Winner + proxies", "winner_sgd1": "Winner + SG derivative",
               "winner_clr": "Winner + CLR"}
CLEAN_X = {"offset": 0.0, "gain": 1.0}  # clean input on the offset / gain axes (Δ = 0 by definition)


def figure_v2(agg, models, path, metric="score"):
    """C6 version of `figure`: paper legend names, clean point (Δ = 0) in the offset and gain panels, markers
    only (no lines) in the window-removal panel. metric "score": Δ six-element score, mean ± SD over folds
    (d_score_*); metric "cuzn": Δ mean nMSE of Cu and Zn = (d_Cu_mean + d_Zn_mean) / 2, no error bars (the
    fold-level SD of the Cu + Zn mean is not in robustness.csv)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 4, figsize=(20, 5.2), sharey=True, facecolor=SURFACE,
                             gridspec_kw={"width_ratios": [1, 1, 1.2, 2]})
    for ax, (fam, title) in zip(axes, FAMILIES):
        ax.set_facecolor(SURFACE)
        for i, m in enumerate(models):
            d = agg[(agg.model == m) & (agg.family == fam)].reset_index(drop=True)
            if metric == "score":
                y, e = d.d_score_mean.to_numpy(float), d.d_score_std.to_numpy(float)
            elif "d_cuzn_mean" in d:  # v0.5.3 A3: fold-level Cu + Zn deltas recomputed from the Task 7 units
                y, e = d.d_cuzn_mean.to_numpy(float), d.d_cuzn_std.to_numpy(float)
            else:
                y, e = ((d.d_Cu_mean + d.d_Zn_mean) / 2).to_numpy(float), None
            if fam in CLEAN_X:
                x = np.r_[d.level.astype(float).to_numpy(), CLEAN_X[fam]]
                y = np.r_[y, 0.0]
                e = None if e is None else np.r_[e, 0.0]
                o = np.argsort(x)
                x, y, e = x[o], y[o], (None if e is None else e[o])
                labels = None
            else:
                o = np.argsort(d.level.astype(str).to_numpy(), kind="stable")
                y, e = y[o], (None if e is None else e[o])
                labels = d.level.astype(str).to_numpy()[o]
                x = np.arange(len(o))
            ls = "none" if fam == "window_removal" else ("-" if m.startswith("bottleneck") else "--")
            ax.errorbar(x, y, yerr=e, color=SLOTS[i % len(SLOTS)], ls=ls, marker="o", ms=5 if ls == "none" else 4,
                        lw=2, capsize=2, elinewidth=1, label=PAPER_NAMES.get(m, m))
            if i == 0 and fam == "moisture":
                ax.set_xticks(x, list(labels), fontsize=8)
            if i == 0 and fam == "window_removal":
                ax.set_xticks(x, [window_label(v) for v in labels], rotation=55, ha="right",
                              rotation_mode="anchor", fontsize=7.5)
        if fam in CLEAN_X:
            ax.axvline(CLEAN_X[fam], color=MUTED, lw=0.8, ls=":")
            ax.text(CLEAN_X[fam], 1.0, " clean", transform=ax.get_xaxis_transform(), fontsize=7.5, color=MUTED,
                    va="top", ha="left")
        ax.axhline(0, color=MUTED, lw=0.8)
        ax.set_title(title, fontsize=10, color=INK)
        ax.grid(alpha=0.2, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=MUTED)
    ylab = ("Δ six-element score vs clean\n(mean ± SD over 5 folds, repeat 0)" if metric == "score"
            else "Δ mean nMSE of Cu and Zn vs clean\n(mean ± SD over 5 folds, repeat 0)" if "d_cuzn_std" in agg
            else "Δ mean nMSE of Cu and Zn vs clean\n(mean over 5 folds, repeat 0)")
    axes[0].set_ylabel(ylab, color=INK)
    axes[-1].legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.02, 1), labelcolor=INK)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
