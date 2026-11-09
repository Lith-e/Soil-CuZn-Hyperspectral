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
