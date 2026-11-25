#!/usr/bin/env python
"""v0.14-figfix: re-draw the six main-text figures of the JSTARS manuscript. PLOTTING ONLY.

    python figfix_v14.py --fig mf1|mf2|mf3|mf4|mf5|mf6 --out results/v0.14/figfix/<block timestamp>/<fig>

No refit, no new analysis, no bootstrap, no new prediction. Every plotted number is read from a saved file. Each run
writes plotted_values.csv (value, source file, rows, column, aggregation) and re-reads every source independently to
check it: max |diff| <= 1e-12, otherwise STOP before any figure file is written. Outputs (never overwritten; the
output folder must be empty): <id>.pdf (vector, TrueType fonts), <id>.png (600 dpi), <id>_greyscale.png (luminance
preview), plotted_values.csv, checks.json (value check, font sizes, text inside the figure, PNG edges, size),
caption_numbers.csv (numbers quoted in docs/paper_report/figure_captions.md, checked the same way), meta.json and a
copy of this script.

Fixed styles (user's brief, v0.14-figfix):
  Plain CV+ blue circle; Reference (σ̂-scaled) orange square; M1 (moisture-index bins) teal triangle; Registered M1
  (I_P bins) teal open triangle; A7a pink diamond; A7b green plus. S2 full-mask = filled marker, one-pixel = open.
  The method colours mean nothing else in any figure. Colours chosen for colour-vision deficiency: OKLab ΔE×100 under
  simulated protanopia / deuteranopia >= 12 for every pair of the five (Machado 2009 matrices; check script in the
  run log); identity never rests on colour alone (marker shape per method).
  "M1 (moisture-index bins)" = method M1_IS2_W of the A7 outputs (I_S2 bins on wet copies W_s); "Registered M1"
  = M1_IP_reg (not plotted in these six figures).

Sources (pinned):
  mf3  results/v0.10/a7/analysis/rule/20261119_103025/coverage_cells.csv (set heldout: one row per held-out soil and
       level -> mean and min-max over the 4 folds; the mean is checked against
       results/v0.11/paper/mf3/20261119_231413/fig_mf3_data.csv); as observed: plain CV+ and reference from
       results/v0.11/paper/mt2/20261119_230052/table_mt2.csv (_obs), M1 / A7a / A7b = mean and min-max over the 4
       calibration sets from results/v0.10/a7/analysis/report/20261119_103419/fold_table.csv (set obs), min checked
       against table_mt2 _obs and max against cell_summary.csv obs_cov_max.
  mf4  results/v0.12/tradeoff/20261121_141453/mf4_effect_data.csv (Reference, A7a, A7b: point and 95% plot-bootstrap
       CI as saved); M1 from fold_table.csv (mean over the 4 folds, bar = min-max over folds) ONLY if the reference
       computed the same way from fold_table.csv equals the saved reference point to <= 1e-9.
  mf5  results/v0.10/a7/analysis/rule/20261119_103025/secondary_is2_quintiles.csv
  mf6  results/v0.8/a3/analysis/budget/20261113_094430/budget.csv (rows repeat == "mean", k <= 0.5), layout of
       fig_mf6_budget_v2 (results/v0.14/report/20261124_163607/figures).
  mf2  results/v0.11/paper/mf2/20261119_231307/spectra_plot.npz (copies of plot 1141 saved by run
       20261119_231305_v11_paper_mf2 after its re-prediction check, 1.8e-15 mg/kg) and panel_b_fit_error.csv of the same
       run; soil for panel (c) by a fixed rule from results/v0.8/a3/analysis/lobfit/20261113_094438/
       a_fit_per_spectrum.csv (widest measured moisture range). No copy is regenerated, so no re-prediction is needed.
       No raw Lobell spectrum is plotted (panel (c) = transfer copies of the HYPERVIEW2 plot).
  mf1  design figure; numbers from docs/HANDOFF.md §2-4 lines and the Phase-0 table; dates from git tags; writes
       prereg_tags.md (tag, date, topic, commit) for the supplement.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))

TOL = 1e-12          # plotted value vs source (user's brief)
TOL_REF = 1e-9       # M-F4 reference consistency check (user's brief)
NOM = 0.90
COL1, COL2 = 3.5, 7.16
DPI = 600
MIN_PT = 8.0
EL = ("Cu", "Zn")
S2_ORDER = ("s2_full", "s2_1px")
S2_NAME = {"s2_full": "S2 full-mask", "s2_1px": "S2 one-pixel"}

# ---- method styles (fixed across all figures)
STYLE = {  # colour, marker, legend name
    "cvplus": ("#2C7BD0", "o", "Plain CV+"),
    "ref": ("#E69F00", "s", r"Reference ($\hat{\sigma}$-scaled)"),
    "M1_IS2_W": ("#00807F", "^", "M1 (moisture-index bins)"),
    "M1_IP_reg": ("#00807F", "^", "Registered M1 ($I_P$ bins)"),   # open triangle (not plotted here)
    "A7a": ("#E58FC0", "D", "A7a"),
    "A7b": ("#2F6B1F", "P", "A7b"),
}
GUIDE = "#555555"       # neutral reference lines (0.90 target, 1.25 x reference)
INK = "#1a1a19"

A7_RULE = "results/v0.10/a7/analysis/rule/20261119_103025"
A7_REPORT = "results/v0.10/a7/analysis/report/20261119_103419"
MT2 = "results/v0.11/paper/mt2/20261119_230052/table_mt2.csv"
MF3_OLD = "results/v0.11/paper/mf3/20261119_231413/fig_mf3_data.csv"
MF4_EFF = "results/v0.12/tradeoff/20261121_141453/mf4_effect_data.csv"
MF4_SIZES = "results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv"
MF5_SRC = f"{A7_RULE}/secondary_is2_quintiles.csv"
BUDGET = "results/v0.8/a3/analysis/budget/20261113_094430/budget.csv"
MF2_RUN = "results/v0.11/paper/mf2/20261119_231307"
LOBFIT = "results/v0.8/a3/analysis/lobfit/20261113_094438/a_fit_per_spectrum.csv"
PHASE0 = "runs/20261031_150634_phase0_final/tables/table1_main_benchmark.csv"
HANDOFF = "docs/HANDOFF.md"


def stop(msg):
    raise SystemExit(f"STOP: {msg}")


# ============================================================================ plotted-value ledger and checks
class Ledger:
    """One row per plotted (or quoted) value: where it comes from and how it was aggregated."""

    def __init__(self):
        self.rows = []

    def add(self, panel, series, x, quantity, value, src, rows, col, op="value"):
        rows = [int(r) for r in np.atleast_1d(rows)]
        self.rows.append({"panel": panel, "series": series, "x": x, "quantity": quantity, "value": value,
                          "source_file": src, "source_rows": ";".join(map(str, rows)), "source_col": col, "op": op})
        return value

    def frame(self):
        return pd.DataFrame(self.rows)


_CACHE = {}


def load(src):
    if src not in _CACHE:
        p = ROOT / src
        if p.suffix == ".npz":
            z = np.load(p, allow_pickle=False)
            _CACHE[src] = {k: z[k] for k in z.files}
        elif p.suffix == ".csv":
            _CACHE[src] = pd.read_csv(p)
        else:
            _CACHE[src] = p.read_text(encoding="utf-8").splitlines()
    return _CACHE[src]


def recheck(L: Ledger):
    """Re-read every source (fresh cache) and recompute each ledger value; returns the frame with abs_diff."""
    _CACHE.clear()
    D = L.frame()
    diffs = []
    for _, r in D.iterrows():
        rows = [int(x) for x in str(r.source_rows).split(";")] if str(r.source_rows) != "" else []
        src = load(r.source_file)
        if r.op == "text":                       # value must occur verbatim on the given (1-based) line
            ok = all(str(r.value) in src[i - 1] for i in rows)
            diffs.append(0.0 if ok else np.inf)
            continue
        if r.op == "nrows":
            diffs.append(abs(float(r.value) - len(src)))
            continue
        if isinstance(src, dict):
            v = np.asarray(src[r.source_col], float).ravel()[rows]
        else:
            v = src.iloc[rows][r.source_col].to_numpy(float)
        if r.op == "value":
            if len(v) != 1:
                diffs.append(np.inf)
                continue
            ref = v[0]
        else:
            ref = {"mean": np.mean, "min": np.min, "max": np.max, "median": np.median}[r.op](v)
        diffs.append(abs(float(r.value) - float(ref)))
    D["abs_diff"] = diffs
    return D


def mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
                         "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
                         "legend.title_fontsize": 8, "figure.titlesize": 8, "figure.labelsize": 8,
                         "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                         "lines.linewidth": 1.0, "pdf.fonttype": 42, "ps.fonttype": 42, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.grid": False, "mathtext.default": "regular",
                         "axes.titlelocation": "left"})
    return plt


def drawn_texts(fig):
    """Text artists that are drawn: figure / axes texts, titles, labels, legend texts, tick labels inside the view."""
    from matplotlib.text import Text
    out = list(fig.texts)
    for lg in fig.legends:
        out += list(lg.get_texts()) + [lg.get_title()]
    for ax in fig.axes:
        if not ax.get_visible():
            continue
        out += list(ax.texts) + [ax.title, ax._left_title, ax._right_title, ax.xaxis.label, ax.yaxis.label]
        lg = ax.get_legend()
        if lg is not None:
            out += list(lg.get_texts()) + [lg.get_title()]
        for axis, (lo, hi) in ((ax.xaxis, ax.get_xlim()), (ax.yaxis, ax.get_ylim())):
            lo, hi = min(lo, hi), max(lo, hi)
            for t in axis.get_major_ticks():
                if lo - 1e-9 <= t.get_loc() <= hi + 1e-9 and t.label1.get_visible():
                    out.append(t.label1)
    return [t for t in out if isinstance(t, Text) and t.get_visible() and t.get_text().strip()]


def save_and_check(fig, out: Path, name, width_in, L: Ledger, extra_checks=None):
    """Value check FIRST (stop before writing a figure), then save PDF + PNG and check fonts, text bounds, edges."""
    D = recheck(L)
    D.to_csv(out / "plotted_values.csv", index=False)
    worst = float(D.abs_diff.max()) if len(D) else 0.0
    if not worst <= TOL:
        bad = D[~(D.abs_diff <= TOL)].head(5)
        stop(f"{name}: plotted values differ from the sources (max |diff| {worst:.3e} > {TOL}); no figure written.\n"
             f"{bad.to_string()}")
    w, h = fig.get_size_inches()
    if abs(w - width_in) > 1e-9:
        stop(f"{name}: width {w} in, expected {width_in}")
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    small, outside = [], []
    for t in drawn_texts(fig):
        fs = t.get_fontsize()
        if fs < MIN_PT - 1e-9:
            small.append((t.get_text()[:40], fs))
        bb = t.get_window_extent(r)
        if bb.x0 < -0.5 or bb.y0 < -0.5 or bb.x1 > W + 0.5 or bb.y1 > H + 0.5:
            outside.append(t.get_text()[:40])
    fig.savefig(out / f"{name}.pdf")
    fig.savefig(out / f"{name}.png", dpi=DPI)
    import matplotlib.image as mimg
    img = mimg.imread(out / f"{name}.png")[..., :3]
    lum = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
    e = 3
    edge = np.concatenate([lum[:e].ravel(), lum[-e:].ravel(), lum[:, :e].ravel(), lum[:, -e:].ravel()])
    edge_nonwhite = int((edge < 0.97).sum())
    mimg.imsave(out / f"{name}_greyscale.png", lum, cmap="gray", vmin=0, vmax=1)
    px = (img.shape[1], img.shape[0])
    chk = {"value_check_rows": int(len(D)), "value_check_max_abs_diff": worst, "tolerance": TOL,
           "size_in": [round(w, 4), round(h, 4)], "png_px": list(px),
           "png_px_expected": [round(w * DPI), round(h * DPI)],
           "fonts_below_8pt": small, "texts_outside_figure": outside, "png_edge_nonwhite_px": edge_nonwhite,
           "n_texts_checked": len(drawn_texts(fig)), **(extra_checks or {})}
    chk["layout_ok"] = not small and not outside and edge_nonwhite == 0 and list(px) == chk["png_px_expected"]
    (out / "checks.json").write_text(json.dumps(chk, indent=2, default=str), encoding="utf-8")
    if not chk["layout_ok"]:
        stop(f"{name}: layout check failed: {json.dumps(chk, default=str)}")
    return chk


def caption_numbers(out, L: Ledger):
    D = recheck(L)
    D.to_csv(out / "caption_numbers.csv", index=False)
    worst = float(D.abs_diff.max()) if len(D) else 0.0
    if not worst <= TOL:
        stop(f"caption numbers differ from their sources by {worst:.3e}")
    return worst


def target_line(ax, ls="--", lw=0.8):
    return ax.axhline(NOM, color=GUIDE, lw=lw, ls=ls, zorder=1)


def marker_kw(m, filled=True, ms=4.5):
    c, mk, _ = STYLE[m]
    kw = dict(color=c, marker=mk, ms=ms, mec=c, mew=1.0, mfc=c if filled else "white")
    if mk == "P":
        kw["ms"] = ms + 0.8
    return kw


def rows_of(df, **cond):
    m = np.ones(len(df), bool)
    for k, v in cond.items():
        m &= (df[k] == v).to_numpy()
    return np.where(m)[0]


# ============================================================================ M-F3 hero
HERO = ("cvplus", "ref", "M1_IS2_W", "A7a", "A7b")
LEVELS = (5, 9, 16, 23)


def fig_mf3(out):
    plt = mpl()
    L, LC = Ledger(), Ledger()
    C = load(f"{A7_RULE}/coverage_cells.csv")
    F = load(f"{A7_REPORT}/fold_table.csv")
    T = load(MT2)
    S = load(f"{A7_REPORT}/cell_summary.csv")
    old = load(MF3_OLD)
    mt2_method = {"cvplus": "Plain CV+", "ref": "Reference", "M1_IS2_W": "M1 (I_S2, W_s)", "A7a": "A7a", "A7b": "A7b"}
    mt2_s2 = {"s2_full": "S2 full-mask", "s2_1px": "S2 one-pixel"}
    lev = C["level"].astype(str)
    smc = pd.to_numeric(lev.str.split("v").str[1], errors="coerce")
    data, cross = {}, []
    for t in EL:
        for g in S2_ORDER:
            panel = f"{t} {g}"
            for m in HERO:
                pts = []
                for s in LEVELS:
                    rr = np.where((C.set == "heldout").to_numpy() & (C.method == m).to_numpy() & (C.element == t).to_numpy()
                                  & (C.g_s2 == g).to_numpy() & (smc == s).to_numpy())[0]
                    if len(rr) != 4 or sorted(C.heldout.iloc[rr]) != [1, 2, 3, 4]:
                        stop(f"coverage_cells: {m} {t} {g} {s} vol% has folds {C.heldout.iloc[rr].tolist()}")
                    v = C.coverage.iloc[rr].to_numpy(float)
                    src = f"{A7_RULE}/coverage_cells.csv"
                    mu = L.add(panel, m, s, "coverage mean over 4 held-out folds", float(v.mean()), src, rr, "coverage", "mean")
                    LC.add(panel, m, s, "coverage mean over 4 held-out folds", mu, src, rr, "coverage", "mean")
                    lo = L.add(panel, m, s, "fold min", float(v.min()), src, rr, "coverage", "min")
                    hi = L.add(panel, m, s, "fold max", float(v.max()), src, rr, "coverage", "max")
                    oi = rows_of(old, element=t, g_s2=g, method=m, smc=s)
                    cross.append(abs(mu - float(old.coverage_mean_4_soils.iloc[oi[0]])) if len(oi) == 1 else np.inf)
                    pts.append((s, mu, lo, hi))
                # as observed
                ti = rows_of(T, Element=t, **{"S2 group": mt2_s2[g], "Method": mt2_method[m]})
                fi = rows_of(F, method=m, element=t, g_s2=g, set="obs")
                si = rows_of(S, method=m, element=t, g_s2=g)
                if len(ti) != 1 or len(fi) != 4 or len(si) != 1:
                    stop(f"as observed: {m} {t} {g}: {len(ti)} M-T2 rows, {len(fi)} fold rows, {len(si)} summary rows")
                fv = F.coverage.iloc[fi].to_numpy(float)
                cross.append(abs(fv.min() - float(T._obs.iloc[ti[0]])))          # min = M-T2 "_obs"
                cross.append(abs(fv.max() - float(S.obs_cov_max.iloc[si[0]])))   # max = A7 report obs_cov_max
                if m in ("cvplus", "ref"):
                    if fv.max() - fv.min() > TOL:
                        stop(f"{m} {t} {g}: as-observed coverage differs between calibration sets")
                    v = L.add(panel, m, "as obs.", "as-observed coverage", float(T._obs.iloc[ti[0]]), MT2, ti, "_obs")
                    obs = (v, None, None)
                else:
                    src = f"{A7_REPORT}/fold_table.csv"
                    obs = (L.add(panel, m, "as obs.", "as-observed coverage, mean over 4 calibration sets", float(fv.mean()), src, fi, "coverage", "mean"),
                           L.add(panel, m, "as obs.", "min over 4 calibration sets", float(fv.min()), src, fi, "coverage", "min"),
                           L.add(panel, m, "as obs.", "max over 4 calibration sets", float(fv.max()), src, fi, "coverage", "max"))
                data[(t, g, m)] = (pts, obs)
    cross_max = float(np.max(cross))
    if not cross_max <= TOL:
        stop(f"M-F3 cross-checks (old fig data, M-T2 as observed, A7 report) differ by {cross_max:.3e}")

    # ---- layout (manual, inches): 2 x 2 panels, each = narrow "as obs." axis + broken x axis + moisture axis
    W, H = COL2, 5.25
    fig = plt.figure(figsize=(W, H))
    left, right, top, bottom = 0.56, 0.08, 0.62, 0.42
    colgap, rowgap, sub_w, brk = 0.30, 0.50, 0.42, 0.07
    pw = (W - left - right - colgap) / 2
    ph = (H - top - bottom - rowgap) / 2
    allv = [v for (pts, obs) in data.values() for p in pts for v in p[1:]] + \
           [v for (pts, obs) in data.values() for v in obs if v is not None]
    ylo = np.floor((min(allv) - 0.015) * 20) / 20
    yl = (ylo, 1.005)
    dodge = dict(zip(HERO, np.linspace(-0.9, 0.9, len(HERO))))
    dodge_obs = dict(zip(HERO, np.linspace(-0.6, 0.6, len(HERO))))
    letters = iter("abcd")
    bar_rows = []
    for a, t in enumerate(EL):
        for c, g in enumerate(S2_ORDER):
            x0 = left + c * (pw + colgap)
            y0 = bottom + (1 - a) * (ph + rowgap)
            ax0 = fig.add_axes([x0 / W, y0 / H, sub_w / W, ph / H])
            ax1 = fig.add_axes([(x0 + sub_w + brk) / W, y0 / H, (pw - sub_w - brk) / W, ph / H], sharey=ax0)
            for ax in (ax0, ax1):
                target_line(ax)
                ax.set_ylim(*yl)
            for m in HERO:
                pts, obs = data[(t, g, m)]
                xs = np.array([p[0] for p in pts]) + dodge[m]
                mu = np.array([p[1] for p in pts])
                lo = np.array([p[2] for p in pts])
                hi = np.array([p[3] for p in pts])
                c_ = STYLE[m][0]
                ax1.vlines(xs, lo, hi, color=c_, lw=0.7, zorder=2)
                ax1.plot(xs, mu, lw=1.1, zorder=3, **marker_kw(m))
                xo = dodge_obs[m]
                if obs[1] is not None:
                    ax0.vlines(xo, obs[1], obs[2], color=c_, lw=0.7, zorder=2)
                    # v0.14-figfix touch-up: is the drawn range bar longer than the marker that sits on it?
                    pt_per_unit = ph * 72 / (yl[1] - yl[0])
                    ms_pt = marker_kw(m)["ms"]
                    bar_rows.append({"element": t, "g_s2": g, "method": m, "range_lo": obs[1], "range_hi": obs[2],
                                     "bar_length_pt": (obs[2] - obs[1]) * pt_per_unit, "marker_height_pt": ms_pt,
                                     "drawn": True, "visible_beyond_marker": (obs[2] - obs[1]) * pt_per_unit > ms_pt})
                ax0.plot([xo], [obs[0]], ls="none", zorder=3, **marker_kw(m))
            ax0.set_xlim(-1.0, 1.0)
            ax0.set_xticks([0])
            ax0.set_xticklabels(["as obs."])
            ax1.set_xlim(3.0, 25.0)
            ax1.set_xticks(LEVELS)
            ax1.spines["left"].set_visible(False)
            ax1.tick_params(axis="y", left=False, labelleft=False)
            # axis-break marks on the x axis
            for ax, xpos in ((ax0, 1.0), (ax1, 0.0)):
                ax.plot([xpos - 0.012 * (1 if ax is ax1 else 4.0), xpos + 0.012 * (1 if ax is ax1 else 4.0)],
                        [-0.025, 0.025], transform=ax.transAxes, color=INK, lw=0.7, clip_on=False)
            ax0.set_title(f"({next(letters)}) {t}, {S2_NAME[g]}", loc="left", x=0.0, pad=4)
            if c == 0:
                ax0.set_ylabel("90% coverage")
            else:
                ax0.tick_params(axis="y", labelleft=True)
            if a == 1:
                ax1.set_xlabel("Moisture level of the held-out soil (vol%)")
    h = [plt.Line2D([], [], lw=1.1, **marker_kw(m)) for m in HERO]
    lab = [STYLE[m][2] for m in HERO]
    h.append(plt.Line2D([], [], color=GUIDE, lw=0.8, ls="--"))
    lab.append("0.90 target")
    fig.legend(h, lab, ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.0), handlelength=2.2,
               columnspacing=1.6, handletextpad=0.5)
    B = pd.DataFrame(bar_rows)
    B.to_csv(out / "obs_bar_visibility.csv", index=False)
    print(f"as-observed range bars drawn: {len(B)}; longer than the marker: {int(B.visible_beyond_marker.sum())}", flush=True)
    chk = save_and_check(fig, out, "fig_mf3_hero", COL2, L, {"cross_check_max_abs_diff": cross_max,
                                                            "ylim": list(yl), "obs_bars_drawn": len(B),
                                                            "obs_bars_longer_than_marker": int(B.visible_beyond_marker.sum())})
    plt.close(fig)
    cap = caption_numbers(out, LC)
    return {"checks": chk, "caption_check": cap,
            "summary": f"M-F3 figfix: 5 methods x 4 panels, as-observed point + held-out fold min-max bars; value check "
                       f"{chk['value_check_max_abs_diff']:.1e} ({chk['value_check_rows']} values); cross-checks {cross_max:.1e}"}


# ============================================================================ M-F4 trade-off
MF4_DODGE = {("km", "Cu", "s2_full", "M1_IS2_W"): -0.03}   # touch-up: panel (c), M1 full-mask overlapped the reference


def fig_mf4(out):
    plt = mpl()
    L, LC = Ledger(), Ledger()
    E = load(MF4_EFF)
    F = load(f"{A7_REPORT}/fold_table.csv")
    T = load(MT2)
    # ---- reference consistency check: fold_table mean over the 4 folds vs the saved M-F4 reference point
    ref_rows = []
    for st in ("heldout", "km"):
        for t in EL:
            for g in S2_ORDER:
                fi = rows_of(F, method="ref", element=t, g_s2=g, set=st)
                ei = rows_of(E, method="ref", element=t, g_s2=g, set=st)
                if len(fi) != 4 or len(ei) != 1:
                    stop(f"reference rows: {len(fi)} fold rows, {len(ei)} M-F4 rows for {st} {t} {g}")
                cf, wf = F.coverage.iloc[fi].mean(), F.width_ratio.iloc[fi].mean()
                ce, we = float(E.coverage.iloc[ei[0]]), float(E.width_ratio.iloc[ei[0]])
                ref_rows.append({"set": st, "element": t, "g_s2": g, "coverage_fold_table_mean": cf, "coverage_mf4": ce,
                                 "coverage_abs_diff": abs(cf - ce), "width_ratio_fold_table_mean": wf,
                                 "width_ratio_mf4": we, "width_abs_diff": abs(wf - we)})
    R = pd.DataFrame(ref_rows)
    R.to_csv(out / "ref_consistency_check.csv", index=False)
    ref_max = float(R[["coverage_abs_diff", "width_abs_diff"]].max().max())
    add_m1 = ref_max <= TOL_REF
    print(f"M-F4 reference consistency: max |diff| {ref_max:.3e} (tolerance {TOL_REF}) -> M1 "
          f"{'added' if add_m1 else 'NOT added (values in caption_numbers.csv)'}", flush=True)

    vals = {}
    for st in ("heldout", "km"):
        for t in EL:
            for g in S2_ORDER:
                panel = f"{t} {st}"
                for m in ("ref", "A7a", "A7b"):
                    i = rows_of(E, method=m, element=t, g_s2=g, set=st)[0]
                    v = {k: L.add(panel, f"{m} {g}", None, k, float(E[k].iloc[i]), MF4_EFF, [i], k)
                         for k in ("coverage", "coverage_lo", "coverage_hi", "width_ratio", "width_ratio_lo", "width_ratio_hi")}
                    vals[(st, t, g, m)] = v
                fi = rows_of(F, method="M1_IS2_W", element=t, g_s2=g, set=st)
                if len(fi) != 4:
                    stop(f"M1 fold rows {len(fi)} for {st} {t} {g}")
                led = L if add_m1 else LC
                src = f"{A7_REPORT}/fold_table.csv"
                vals[(st, t, g, "M1_IS2_W")] = {
                    "coverage": led.add(panel, f"M1 {g}", None, "coverage mean over 4 folds", float(F.coverage.iloc[fi].mean()), src, fi, "coverage", "mean"),
                    "coverage_lo": led.add(panel, f"M1 {g}", None, "coverage fold min", float(F.coverage.iloc[fi].min()), src, fi, "coverage", "min"),
                    "coverage_hi": led.add(panel, f"M1 {g}", None, "coverage fold max", float(F.coverage.iloc[fi].max()), src, fi, "coverage", "max"),
                    "width_ratio": led.add(panel, f"M1 {g}", None, "width ratio mean over 4 folds", float(F.width_ratio.iloc[fi].mean()), src, fi, "width_ratio", "mean"),
                    "width_ratio_lo": led.add(panel, f"M1 {g}", None, "width ratio fold min", float(F.width_ratio.iloc[fi].min()), src, fi, "width_ratio", "min"),
                    "width_ratio_hi": led.add(panel, f"M1 {g}", None, "width ratio fold max", float(F.width_ratio.iloc[fi].max()), src, fi, "width_ratio", "max")}
    # caption numbers: interval-score ratios (median over folds) and over-covered folds, from M-T2
    mt2_method = {"ref": "Reference", "M1_IS2_W": "M1 (I_S2, W_s)", "A7a": "A7a", "A7b": "A7b"}
    for t in EL:
        for g in S2_ORDER:
            for m in ("M1_IS2_W", "A7a", "A7b"):
                ti = rows_of(T, Element=t, **{"S2 group": S2_NAME[g], "Method": mt2_method[m]})
                for col in ("_is_ref_ho", "_is_ref_km", "_w_ref_ho", "_w_ref_km"):
                    LC.add(f"{t} {g}", m, None, col, float(T[col].iloc[ti[0]]), MT2, ti, col)

    methods = ["ref", "M1_IS2_W", "A7a", "A7b"] if add_m1 else ["ref", "A7a", "A7b"]
    fig, axes = plt.subplots(2, 2, figsize=(COL2, 5.3), sharex=True, sharey=True)
    allc = [v[k] for v in vals.values() for k in ("coverage_lo",)] if add_m1 else \
        [v["coverage_lo"] for (st, t, g, m), v in vals.items() if m != "M1_IS2_W"]
    ylo = np.floor((min(allc) - 0.01) * 50) / 50
    for i, st in enumerate(("heldout", "km")):
        for j, t in enumerate(EL):
            ax = axes[i, j]
            target_line(ax)
            ax.axvline(1.25, color=GUIDE, lw=0.8, ls=":", zorder=1)
            for m in methods:
                for g in S2_ORDER:
                    v = vals[(st, t, g, m)]
                    kw = marker_kw(m, filled=(g == "s2_full"), ms=5)
                    dx = MF4_DODGE.get((st, t, g, m), 0.0)   # display shift only; plotted_values.csv keeps the value
                    eb = ax.errorbar(v["width_ratio"] + dx, v["coverage"],
                                     xerr=[[v["width_ratio"] - v["width_ratio_lo"]], [v["width_ratio_hi"] - v["width_ratio"]]],
                                     yerr=[[v["coverage"] - v["coverage_lo"]], [v["coverage_hi"] - v["coverage"]]],
                                     ls="none", elinewidth=0.9, capsize=2.5 if m == "M1_IS2_W" else 0, capthick=0.9,
                                     zorder=3, **kw)
                    if m == "M1_IS2_W":
                        for b in eb[2]:
                            b.set_linestyle((0, (2.0, 1.2)))
            ax.set_ylim(ylo, 1.0)
            ax.set_title(f"({'abcd'[2 * i + j]}) {t}, {'held-out-soil copies' if st == 'heldout' else 'Kubelka–Munk copies'}",
                         loc="left", pad=3)
            if i == 1:
                ax.set_xlabel("Interval width relative to the reference")
            if j == 0:
                ax.set_ylabel("90% coverage")
    h = [plt.Line2D([], [], ls="none", **marker_kw(m, ms=5)) for m in methods]
    lab = [STYLE[m][2] for m in methods]
    h += [plt.Line2D([], [], ls="none", color="#444444", marker="o", ms=5, mec="#444444", mew=1.0),
          plt.Line2D([], [], ls="none", color="#444444", marker="o", ms=5, mfc="white", mec="#444444", mew=1.0),
          plt.Line2D([], [], color=GUIDE, lw=0.8, ls="--"), plt.Line2D([], [], color=GUIDE, lw=0.8, ls=":"),
          plt.Line2D([], [], color="#444444", lw=0.9)]
    lab += ["S2 full-mask (filled)", "S2 one-pixel (open)", "0.90 target", "1.25 × reference width (rule c)",
            "95% plot-bootstrap CI"]
    if add_m1:
        from matplotlib.lines import Line2D
        h.append(Line2D([], [], color="#444444", lw=0.9, ls=(0, (2.0, 1.2)), marker="|", ms=5, mew=0.9))
        lab.append("M1: range over 4 folds")
    fig.legend(h, lab, ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.0), columnspacing=1.2,
               handletextpad=0.4, handlelength=1.8)
    fig.tight_layout(rect=(0, 0, 1, 0.895 if add_m1 else 0.91), h_pad=1.0, w_pad=1.0)
    chk = save_and_check(fig, out, "fig_mf4_tradeoff", COL2, L, {"ref_consistency_max_abs_diff": ref_max,
                                                                "ref_consistency_tolerance": TOL_REF, "m1_added": add_m1,
                                                                "display_dodge": {str(k): v for k, v in MF4_DODGE.items()}})
    plt.close(fig)
    cap = caption_numbers(out, LC)
    return {"checks": chk, "caption_check": cap, "ref_consistency_max_abs_diff": ref_max, "m1_added": add_m1,
            "summary": f"M-F4 figfix: ref consistency {ref_max:.1e} -> M1 {'added' if add_m1 else 'not added'}; value "
                       f"check {chk['value_check_max_abs_diff']:.1e} ({chk['value_check_rows']} values)"}


# ============================================================================ M-F5 I_S2 quintiles
def fig_mf5(out):
    plt = mpl()
    L, LC = Ledger(), Ledger()
    Q = load(MF5_SRC)
    if len(Q) != 20 or (Q.repeats != 3).any():
        stop("secondary_is2_quintiles.csv: expected 20 rows with 3 repeats")
    sty = {"s2_full": dict(color="black", marker="o", mfc="black", mec="black", ls="-"),
           "s2_1px": dict(color="#7a7a7a", marker="s", mfc="white", mec="#7a7a7a", ls="--")}
    fig, axes = plt.subplots(1, 2, figsize=(COL1, 2.75), sharey=True)
    nlab = {}
    for g in S2_ORDER:
        gi = rows_of(Q, g_s2=g)
        nlab[g] = LC.add("both", g, None, "mean n per bin", float(Q.n.iloc[gi].mean()), MF5_SRC, gi, "n", "mean")
    for a, t in enumerate(EL):
        ax = axes[a]
        target_line(ax, ls=":", lw=0.7)
        for k, g in enumerate(S2_ORDER):
            ii = [int(rows_of(Q, element=t, g_s2=g, quintile=q)[0]) for q in range(1, 6)]
            cov = np.array([L.add(t, g, q, "coverage", float(Q.coverage.iloc[i]), MF5_SRC, [i], "coverage") for q, i in zip(range(1, 6), ii)])
            lo = np.array([L.add(t, g, q, "CP 95% low", float(Q.ci_lo.iloc[i]), MF5_SRC, [i], "ci_lo") for q, i in zip(range(1, 6), ii)])
            hi = np.array([L.add(t, g, q, "CP 95% high", float(Q.ci_hi.iloc[i]), MF5_SRC, [i], "ci_hi") for q, i in zip(range(1, 6), ii)])
            x = np.arange(1, 6) + (-0.12 if k == 0 else 0.12)
            s = sty[g]
            ax.errorbar(x, cov, yerr=[cov - lo, hi - cov], fmt=s["marker"], ls=s["ls"], color=s["color"], mfc=s["mfc"],
                        mec=s["mec"], ms=4, mew=0.9, lw=0.9, elinewidth=0.8, capsize=0, zorder=3)
        ax.set_xticks([1, 2, 3, 4, 5])
        ax.set_xlim(0.6, 5.4)
        ax.set_title(f"({'ab'[a]}) {t}", loc="left", pad=3)
    axes[0].set_ylabel("90% coverage (reference)")
    fig.supxlabel("$I_{S2}$ quintile within S2 group (1 = lowest, 5 = highest)", fontsize=8, y=0.01, va="bottom")
    h = [plt.Line2D([], [], **{k: v for k, v in sty[g].items()}, ms=4, mew=0.9, lw=0.9) for g in S2_ORDER]
    lab = [f"{S2_NAME[g]} (n ≈ {int(round(nlab[g]))} per bin)" for g in S2_ORDER]
    h.append(plt.Line2D([], [], color=GUIDE, lw=0.7, ls=":"))
    lab.append("0.90 target")
    fig.legend(h, lab, ncol=1, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.0), handlelength=2.2)
    fig.tight_layout(rect=(0, 0.075, 1, 0.80), w_pad=0.8, pad=0.4)
    # touch-up: close the gap between the tick labels and the x label (measured, in points)
    fig.canvas.draw()
    r_ = fig.canvas.get_renderer()
    tick_bottom = min(t.get_window_extent(r_).y0 for ax in axes for t in ax.get_xticklabels() if t.get_text())
    lab_top = fig._supxlabel.get_window_extent(r_).y1
    shift = (tick_bottom - lab_top) / fig.dpi / fig.get_size_inches()[1] - 3 / 72 / fig.get_size_inches()[1]
    for ax in axes:
        b = ax.get_position()
        ax.set_position([b.x0, b.y0 - shift, b.width, b.height + shift])
    fig.canvas.draw()
    tick_bottom = min(t.get_window_extent(r_).y0 for ax in axes for t in ax.get_xticklabels() if t.get_text())
    gap_pt = (tick_bottom - fig._supxlabel.get_window_extent(r_).y1) * 72 / fig.dpi
    chk = save_and_check(fig, out, "fig_mf5_is2_quintiles", COL1, L, {"gap_ticklabels_to_xlabel_pt": gap_pt})
    plt.close(fig)
    cap = caption_numbers(out, LC)
    return {"checks": chk, "caption_check": cap,
            "summary": f"M-F5 figfix: 2 S2 groups x Cu, Zn, CP 95%; value check {chk['value_check_max_abs_diff']:.1e} "
                       f"({chk['value_check_rows']} values)"}


# ============================================================================ M-F6 budget
def fig_mf6(out):
    plt = mpl()
    L, LC = Ledger(), Ledger()
    d = load(BUDGET)
    series = [  # ranking, alpha, label, colour, marker, linestyle (no method colour except the reference's own width)
        ("sigma", None, r"$\hat{\sigma}$ (per-tree SD)", "black", "v", "-"),
        ("width_mondrian_cvplus_norm_G_S2", 0.1, "Reference width (90%)", STYLE["ref"][0], "s", "--"),
        ("random", None, "Random (mean of 200 orders)", "#8c8c8c", "x", "-."),
        ("oracle", None, "Oracle (true error)", "#4d4d4d", "*", ":"),
    ]
    fig, axes = plt.subplots(2, 1, figsize=(COL1, 5.0), sharex=True)
    for ax, el, tag in zip(axes, EL, ("(a)", "(b)")):
        for rk, al, lab, c, mk, ls in series:
            m = (d.repeat.astype(str) == "mean").to_numpy() & (d.element == el).to_numpy() & (d.ranking == rk).to_numpy() \
                & (d.k <= 0.5 + 1e-12).to_numpy() & (d.alpha.isna().to_numpy() if al is None else (d.alpha == al).to_numpy())
            ii = np.where(m)[0]
            ii = ii[np.argsort(d.k.iloc[ii].to_numpy())]
            k = np.array([L.add(el, rk, None, "k", float(d.k.iloc[i]), BUDGET, [i], "k") for i in ii])
            mu = np.array([L.add(el, rk, float(d.k.iloc[i]), "remaining_mean", float(d.remaining_mean.iloc[i]), BUDGET, [i], "remaining_mean") for i in ii])
            sd = np.array([L.add(el, rk, float(d.k.iloc[i]), "remaining_sd", float(d.remaining_sd.iloc[i]), BUDGET, [i], "remaining_sd") for i in ii])
            if rk in ("sigma", "width_mondrian_cvplus_norm_G_S2"):
                j = int(np.argmin(np.abs(k - 0.2)))
                LC.add(el, rk, 0.2, "remaining_mean at k = 0.2", mu[j], BUDGET, [ii[j]], "remaining_mean")
            ax.plot(k * 100, mu, color=c, marker=mk, ls=ls, lw=1.1, ms=4, mfc=c if mk != "s" else c, label=lab)
            ax.fill_between(k * 100, mu - sd, mu + sd, color=c, alpha=0.15, lw=0)
        ax.set_ylim(0, 1.02)
        ax.set_xlim(0, 50)
        ax.set_ylabel("Share of squared log error left")
        ax.set_title(f"{tag} {el}", loc="left", pad=3)
    axes[1].set_xlabel("Plots sent to the laboratory (%)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=1, frameon=False, bbox_to_anchor=(0.5, 0.0), handlelength=2.6,
               handletextpad=0.5)
    fig.tight_layout(rect=(0, 0.15, 1, 1), h_pad=0.8)
    chk = save_and_check(fig, out, "fig_mf6_budget", COL1, L)
    plt.close(fig)
    cap = caption_numbers(out, LC)
    return {"checks": chk, "caption_check": cap,
            "summary": f"M-F6 figfix: budget curves Cu, Zn, 4 rankings, ± SD over 3 repeats; value check "
                       f"{chk['value_check_max_abs_diff']:.1e} ({chk['value_check_rows']} values)"}


# ============================================================================ M-F2 spectra
def fig_mf2(out):
    plt = mpl()
    from matplotlib import colormaps
    L, LC = Ledger(), Ledger()
    NPZ = f"{MF2_RUN}/spectra_plot.npz"
    FIT = f"{MF2_RUN}/panel_b_fit_error.csv"
    z = load(NPZ)
    if int(z["sample_index"]) != 1141:
        stop(f"spectra_plot.npz holds plot {int(z['sample_index'])}, expected 1141")
    meta = json.loads((ROOT / MF2_RUN / "meta.json").read_text(encoding="utf-8"))
    if not (meta["max_abs_diff_mgkg"] <= 1e-12 and meta["sample_index"] == 1141):
        stop("the saved M-F2 run did not pass its re-prediction check")
    # fixed rule for panel (c): the soil with the widest measured moisture range
    A = load(LOBFIT)
    rng = A.groupby("soil").smc.agg(["min", "max"])
    rng["range"] = rng["max"] - rng["min"]
    soil = int(rng["range"].idxmax())
    if (rng["range"] == rng["range"].max()).sum() != 1 or soil != 3:
        stop(f"widest-range soil is {soil} (ranges {rng['range'].to_dict()}), expected soil 3 only")
    si = np.where((A.soil == soil).to_numpy())[0]
    soil_name = str(A["name"].iloc[si[0]])
    LC.add("c", f"soil {soil}", None, "min measured SMC (vol%)", float(A.smc.iloc[si].min()), LOBFIT, si, "smc", "min")
    LC.add("c", f"soil {soil}", None, "max measured SMC (vol%)", float(A.smc.iloc[si].max()), LOBFIT, si, "smc", "max")
    for s_ in sorted(A.soil.unique()):
        ii = np.where((A.soil == s_).to_numpy())[0]
        LC.add("c", f"soil {s_}", None, "min SMC", float(A.smc.iloc[ii].min()), LOBFIT, ii, "smc", "min")
        LC.add("c", f"soil {s_}", None, "max SMC", float(A.smc.iloc[ii].max()), LOBFIT, ii, "smc", "max")

    wl, keep = z["wl"], z["keep"].astype(bool)
    kb = np.where(keep)[0]

    def spec(key, panel):
        v = np.full(len(wl), np.nan)
        for b in kb:
            v[b] = L.add(panel, key, float(wl[b]), "reflectance", float(z[key][b]), NPZ, [b], key)
        return v

    ramp = lambda n: [colormaps["Purples"](x) for x in np.linspace(0.42, 0.95, n)]  # noqa: E731
    fig = plt.figure(figsize=(COL2, 5.0))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 0.8], hspace=0.5, wspace=0.12)
    axes = [fig.add_subplot(gs[0, 0])]
    axes += [fig.add_subplot(gs[0, k], sharey=axes[0]) for k in (1, 2)]
    groups = [("(a) MARMIT", [f"MARMIT_m{i}" for i in range(1, 8)], lambda k: k.split("_")[1], {0, 6}),
              ("(b) Kubelka–Munk", [f"K-M_k{i}" for i in range(1, 5)], lambda k: k.split("_")[1], {0, 3}),
              (f"(c) Lobell transfer, soil {soil}", [f"Lobell_s{soil}v{v}" for v in LEVELS],
               lambda k: k.split("v")[-1] + " vol%", {0, 1, 2, 3})]
    ymax = 0.0
    for ax, (title, keys, short, show) in zip(axes, groups):
        panel = title.split(")")[0] + ")"
        base = spec("as_observed", panel)
        ax.plot(wl, base, color="black", lw=1.4, ls=(0, (4, 1.5)), label="as observed", zorder=3)
        for i, (key, c) in enumerate(zip(keys, ramp(len(keys)))):
            y = spec(key, panel)
            ymax = max(ymax, np.nanmax(y))
            ax.plot(wl, y, color=c, lw=1.0, label=short(key) if i in show else None, zorder=2)
        ax.set_xlim(400, 2500)
        ax.set_xticks([500, 1000, 1500, 2000, 2500])
        ax.set_xticklabels(["500", "1000", "1500", "2000", "2500"])
        ax.set_xlabel("Wavelength (nm)")
        ax.set_title(title, loc="left", pad=3)
        ax.legend(frameon=False, loc="upper center", ncol=3 if len(show) < 4 else 2, handlelength=1.4,
                  columnspacing=0.7, handletextpad=0.4, borderaxespad=0.1)
    axes[0].set_ylabel("Reflectance")
    axes[0].set_ylim(0, 0.56)
    axes[0].set_yticks([0, 0.1, 0.2, 0.3, 0.4, 0.5])
    if ymax > 0.30:
        pass
    for ax in axes[1:]:
        ax.tick_params(axis="y", labelleft=False)
    # (d) MARMIT fit error, content as the saved panel
    P = load(FIT)
    axd = fig.add_subplot(gs[1, :])
    sty = [("black", "v", "-"), ("#4d4d4d", "X", "--"), ("black", "h", ":"), ("#7a7a7a", "*", "-.")]
    for k, s_ in enumerate(sorted(P.soil.unique())):
        ii = np.where((P.soil == s_).to_numpy())[0]
        ii = ii[np.argsort(P.smc.iloc[ii].to_numpy(), kind="stable")]
        x = np.array([L.add("(d)", f"soil {s_}", None, "smc", float(P.smc.iloc[i]), FIT, [i], "smc") for i in ii])
        y = np.array([L.add("(d)", f"soil {s_}", float(P.smc.iloc[i]), "rmse_marmit_file", float(P.rmse_marmit_file.iloc[i]), FIT, [i], "rmse_marmit_file") for i in ii])
        c, mk, ls = sty[k]
        axd.plot(x, y, color=c, marker=mk, ls=ls, ms=4.5, lw=1.0, mfc=c,
                 label=f"soil {s_}: {P['name'].iloc[ii[0]]}")
    axd.set_xlabel("Soil moisture of the measured wet spectrum (SMC, vol%)")
    axd.set_ylabel("MARMIT fit RMSE\n(reflectance)")
    axd.set_ylim(0, 0.058)
    axd.set_title("(d) MARMIT fit error, 400–2490 nm", loc="left", pad=3)
    axd.legend(frameon=False, ncol=2, loc="upper left", handlelength=2.4, columnspacing=1.5)
    fig.subplots_adjust(left=0.10, right=0.975, top=0.955, bottom=0.085)
    chk = save_and_check(fig, out, "fig_mf2_spectra", COL2, L, {"soil_panel_c": soil, "soil_name": soil_name,
                                                               "soil_ranges": rng.to_dict(), "plot": 1141,
                                                               "copies_regenerated": False,
                                                               "saved_repredict_check_mgkg": meta["max_abs_diff_mgkg"]})
    plt.close(fig)
    cap = caption_numbers(out, LC)
    return {"checks": chk, "caption_check": cap, "soil": soil, "soil_name": soil_name,
            "summary": f"M-F2 figfix: plot 1141, panel (c) soil {soil} ({soil_name}) 4 transfer levels; copies read "
                       f"from the saved npz (not regenerated; saved re-prediction check {meta['max_abs_diff_mgkg']:.1e}); "
                       f"value check {chk['value_check_max_abs_diff']:.1e} ({chk['value_check_rows']} values)"}


# ============================================================================ M-F1 overview
TAG_TOPIC = {   # user's brief (v0.14-figfix, item 6), one topic per tag
    "prereg-v1": "protocol: benchmark and interval methods",
    "prereg-v1-a1": "physical proxies, moisture simulation",
    "prereg-v1-a2": "physics-guided augmentation pilot",
    "prereg-v1-a3": "model B, coverage under moisture",
    "prereg-v1-a3-elob": "laboratory-soil test design",
    "prereg-v1-a4": "band attribution",
    "prereg-v1-a5": "moisture-robust features",
    "prereg-v1-a6": "extra S2 information",
    "prereg-v1-a7": "moisture-aware calibration (A7a, A7b)",
}
TIMELINE = [  # (date label, topic lines, tags covered)
    ("4 Nov", "protocol: benchmark\nand interval methods", ["prereg-v1"]),
    ("7 Nov", "physical proxies,\nmoisture simulation", ["prereg-v1-a1"]),
    ("10 Nov", "physics-guided\naugmentation pilot", ["prereg-v1-a2"]),
    ("12 Nov", "model B, coverage\nunder moisture", ["prereg-v1-a3"]),
    ("13 Nov", "laboratory-soil test\ndesign; band attribution", ["prereg-v1-a3-elob", "prereg-v1-a4"]),
    ("16 Nov", "moisture-robust\nfeatures; extra S2\ninformation", ["prereg-v1-a5", "prereg-v1-a6"]),
    ("18 Nov", "moisture-aware\ncalibration\n(A7a, A7b)", ["prereg-v1-a7"]),
]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def fig_mf1(out):
    from matplotlib.patches import FancyBboxPatch
    plt = mpl()
    L = Ledger()
    # ---- tags from git (supplement table) and the timeline dates
    raw = git("for-each-ref", "--sort=creatordate",
              "--format=%(refname:short)|%(objecttype)|%(creatordate:short)|%(objectname)|%(*objectname)",
              "refs/tags/prereg-v1*")
    tags = []
    for ln in raw.splitlines():
        name, typ, date, obj, peeled = ln.split("|")
        commit = peeled or obj
        tags.append({"tag": name, "type": "annotated" if typ == "tag" else "lightweight", "date": date,
                     "topic": TAG_TOPIC.get(name, "?"), "commit": commit,
                     "commit_date": git("show", "-s", "--format=%cs", commit).strip()})
    if [t["tag"] for t in tags] != list(TAG_TOPIC):
        stop(f"git tags {[t['tag'] for t in tags]} differ from {list(TAG_TOPIC)}")
    G = pd.DataFrame(tags)
    G.to_csv(out / "prereg_tags.csv", index=False)
    tagdate = dict(zip(G.tag, G.date))
    for dlab, _, tg in TIMELINE:
        for t in tg:
            d = pd.Timestamp(tagdate[t])
            if f"{d.day} {d.strftime('%b')}" != dlab:
                stop(f"timeline date {dlab} != tag {t} date {tagdate[t]}")
    md = ["# Pre-registration tags (supplement table)", "",
          "Generated by hv2bench/scripts/figfix_v14.py (stage mf1) from `git for-each-ref refs/tags/prereg-v1*`. Date = tag date for "
          "annotated tags, commit date for lightweight tags (they carry no date of their own). Commit = the commit the tag points to. "
          "Topics as in M-F1. Amendments were added, never changed (PREREGISTRATION.md, additions only).", "",
          "| Tag | Type | Date | Topic | Commit |", "|---|---|---|---|---|"]
    md += [f"| `{t['tag']}` | {t['type']} | {t['date']} | {t['topic']} | `{t['commit']}` |" for t in tags]
    (out / "prereg_tags.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # ---- numbers in the boxes, each checked on its source line
    for txt, line in (("1,876", 22), ("230 bands", 24), ("12 bands", 24), ("374", 28), ("1,502", 29),
                      ("5 folds × 3 repeats", 47), ("30 low-signal bands on the audit", 27)):
        L.add("Data/Model B", "text", None, "box text", txt, HANDOFF, [line], "", "text")
    L.add("Model B", "15 models", None, "rows of the Phase-0 table", 15, PHASE0, [], "", "nrows")
    boxes = [
        ("Data", ["HYPERVIEW2", "1,876 plots", "PRISMA:", "230 bands", "Sentinel-2:", "12 bands", "Cu, Zn",
                  "(Mehlich-3)", "full-mask 1,502", "one-pixel 374"]),
        ("Model B", ["15-model", "benchmark,", "grouped 5-fold", "× 3 repeats", "B = in-fold", "search minus",
                     "30 audit bands;", "fixed for all", "moisture", "analyses"]),
        ("Moisture copies", ["MARMIT m1–m7", "Kubelka–Munk", "k1–k4", "Lobell transfer", "4 soils × 5, 9,",
                             "16, 23 vol%"]),
        ("Intervals (90%)", ["plain CV+", "reference", "(σ̂-scaled)", "M1 (wet copies,", "moisture-index", "bins)",
                             "A7a, A7b", "(per-plot wet", "copies)"]),
        ("Evaluation", ["coverage by", "S2 group", "width /", "reference", "interval score", "leave-one-",
                        "soil-out", "K-M held out", "$I_{S2}$ on", "real plots"]),
        ("Outputs", ["coverage under", "moisture", "silent-failure", "checks", "(prediction", "range, input",
                     "flag)", "coverage–width", "trade-off", "sampling", "budget"]),
    ]
    item_breaks = {"Outputs": {2, 7, 9}, "Intervals (90%)": {1, 3, 6}, "Data": {6, 8}, "Model B": {4},
                   "Moisture copies": {1, 3}, "Evaluation": {2, 4, 5, 7, 8}}   # small gap before a new item
    W = COL2
    lh = 8 * 1.22 / 72        # line height, inches
    head_h = 0.34
    need = max(head_h + len(b) * lh + 0.45 * lh * len(item_breaks.get(h_, ())) for h_, b in boxes) + 0.06
    strip_h = 1.62
    H = round(need + strip_h + 0.06, 2)
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    n, m = len(boxes), 0.03
    gap = 0.12
    bw = (W - 2 * m - (n - 1) * gap)
    bw /= n
    y1 = H - 0.03
    y0 = y1 - need
    face = "#f4f3ef"
    body_texts = []
    for i, (head, body) in enumerate(boxes):
        x = m + i * (bw + gap)
        ax.add_patch(FancyBboxPatch((x, y0), bw, y1 - y0, boxstyle="round,pad=0,rounding_size=0.05", fc=face, ec=INK, lw=0.7))
        ax.text(x + bw / 2, y1 - 0.07, head, ha="center", va="top", fontsize=8, fontweight="bold", color=INK)
        ax.plot([x + 0.06, x + bw - 0.06], [y1 - 0.27, y1 - 0.27], color="#b5b3aa", lw=0.5)
        yy = y1 - head_h
        for k, line in enumerate(body):
            if k in item_breaks.get(head, set()):
                yy -= 0.45 * lh
            body_texts.append((ax.text(x + bw / 2, yy, line, ha="center", va="top", fontsize=8, color=INK), x, bw))
            yy -= lh
        if yy < y0:
            stop(f"box {head}: text runs below the box")
        if i < n - 1:
            ax.annotate("", xy=(x + bw + gap - 0.005, (y0 + y1) / 2), xytext=(x + bw + 0.005, (y0 + y1) / 2),
                        arrowprops=dict(arrowstyle="-|>", lw=0.8, color=INK, mutation_scale=7, shrinkA=0, shrinkB=0))
    # ---- timeline strip
    ax.text(m, strip_h - 0.12, "Pre-registered analyses (amendments added, never changed)", fontsize=8, fontweight="bold",
            color=INK, va="center")
    ly = 0.80
    xs = np.linspace(0.78, 4.95, len(TIMELINE))
    ax.plot([xs[0] - 0.15, xs[-1] + 0.15], [ly, ly], color=INK, lw=0.9)
    for k, ((dlab, topic, _), x) in enumerate(zip(TIMELINE, xs)):
        ax.plot([x, x], [ly - 0.05, ly + 0.05], color=INK, lw=0.9)
        up = k % 2 == 0
        ax.text(x, ly + 0.09 if up else ly - 0.09, f"{dlab}\n{topic}", ha="center", va="bottom" if up else "top",
                fontsize=8, color=INK, linespacing=1.15)
    px0, px1 = 5.80, 6.95
    ax.plot([px0, px1], [ly, ly], color="#8a8984", lw=1.6, ls=(0, (2.5, 1.5)))
    ax.text((px0 + px1) / 2, ly - 0.09, "21–23 Nov\npost hoc, descriptive:\ncovariate shift,\nconditional coverage,\nwarning flag",
            ha="center", va="top", fontsize=8, color="#55544f", style="italic", linespacing=1.15)
    # text-fit checks: body lines inside their box; no two strip labels overlap
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    over = []
    for t, x, w in body_texts:
        bb = t.get_window_extent(r)
        if bb.x0 < (x + 0.02) * fig.dpi or bb.x1 > (x + w - 0.02) * fig.dpi:
            over.append(t.get_text())
    strip = [t for t in ax.texts if t.get_position()[1] < strip_h - 0.2]
    clash = []
    for i in range(len(strip)):
        for j in range(i + 1, len(strip)):
            if strip[i].get_window_extent(r).overlaps(strip[j].get_window_extent(r)):
                clash.append((strip[i].get_text()[:20], strip[j].get_text()[:20]))
    if over or clash:
        stop(f"M-F1 text fit: lines wider than their box {over}; overlapping strip labels {clash}")
    chk = save_and_check(fig, out, "fig_mf1_overview", COL2, L, {"box_text_overflow": over, "strip_label_overlaps": clash})
    plt.close(fig)
    return {"checks": chk, "tags": tags,
            "summary": f"M-F1 figfix: 6 boxes, strip of 7 pre-registration dates + post-hoc segment; no tag names; "
                       f"prereg_tags.md ({len(tags)} tags); text checks {chk['value_check_max_abs_diff']:.1e}"}


FIGS = {"mf1": fig_mf1, "mf2": fig_mf2, "mf3": fig_mf3, "mf4": fig_mf4, "mf5": fig_mf5, "mf6": fig_mf6}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fig", choices=list(FIGS), required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        stop(f"{out} is not empty; outputs are never overwritten")
    shutil.copy2(__file__, out / Path(__file__).name)
    res = FIGS[a.fig](out)
    from run_conformal import git_info
    meta = {"fig": a.fig, "args": vars(a), **git_info(ROOT), "seconds": round(time.time() - t0, 1),
            "script_sha256": __import__("hashlib").sha256(Path(__file__).read_bytes()).hexdigest(), **res}
    (out / "meta.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    try:
        shown = out.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        shown = str(out)
    (out / "run_summary.txt").write_text(res["summary"] + f" | {shown}",
                                         encoding="utf-8")
    print(res["summary"], "|", out, f"| {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
