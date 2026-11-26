#!/usr/bin/env python
"""v0.14-close: final Fig. 4, figure captions v2, LaTeX tables, checks of the corrected paper report. NO NEW ANALYSIS.

    python close_v14.py --item mf4|captions|tables|report --out results/v0.14/close/<block timestamp>/<item>

No refit, no new analysis, no bootstrap, no new prediction. Every number is read from a saved file and listed in a check
table (value, source file, rows, column, aggregation, the string shown). Each check is re-read from the source with a fresh
cache before anything is written: numeric max |diff| <= 1e-12, the shown string must equal the re-read value formatted the
same way, string cells must be equal, otherwise STOP. A number that cannot be traced is never estimated.

Items
  mf4       Fig. 4 (M-F4) as run 20261125_110238_v14_figfix_mf4 (same data, same checks) with three display changes asked for
            on 26 Nov 2026: no display shift (every point at its true value; checked on the drawn artists), M1 drawn above
            the reference (higher z-order, white edge on filled markers, marker 80% of the others' size), reader-facing
            method names in the legend ("rule c" removed). Extra check: plotted values equal the 20261125_110238 values.
  captions  docs/paper_report/figure_captions_v2.md (written to the output folder, then copied to docs/; never overwrites):
            caption texts with the reader-facing names, a check table under each caption, a separate Sources block.
  tables    T-I accuracy, T-II coverage under moisture, T-V reference coverage by moisture level (full-mask), T-VI most
            uncertain plots, supplement S-ref (108 rows) and S-cond (156 bins): <id>.tex (IEEE: booktabs, \\footnotesize,
            caption above) + <id>.md + checks_<id>.csv. The .tex files are copied to docs/paper_report/tables/.
            Width check: no LaTeX is installed, so column widths are estimated from text measured at 8 pt in STIX
            (a Times-like font shipped with matplotlib) plus \\tabcolsep; the estimate must fit 3.5 in or 7.16 in.
  report    checks of docs/paper_report/PAPER_REPORT_v2.md (written by hand): abstract word count (whitespace tokens, the
            v1 count method: v1 = 243), every number in the changed passages against its source, banned manuscript terms
            in the new text, v1 files unchanged (sha256 = git HEAD blob), and the v1 -> v2 diff saved for the record.

Reader-facing names (user's brief, 26 Nov 2026): plain CV+; σ̂-scaled CV+ (reference); index-binned calibration (M1);
registered index-binned calibration (M1, I_P); worst-state calibration (A7a); spread-scaled calibration (A7b).
A7 output codes: cvplus, ref, M1_IS2_W, M1_IP_reg, A7a, A7b.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))
import figfix_v14 as FF  # noqa: E402  (plotting helpers and pinned sources of v0.14-figfix; not modified)

TOL = 1e-12
DOCS = "docs/paper_report"
EL = ("Cu", "Zn")
GROUPS = ("s2_full", "s2_1px")
GNAME = {"s2_full": "full-mask", "s2_1px": "one-pixel"}

FULL = {"cvplus": "plain CV+", "ref": "σ̂-scaled CV+ (reference)", "M1_IS2_W": "index-binned calibration (M1)",
        "M1_IP_reg": "registered index-binned calibration (M1, I_P)", "A7a": "worst-state calibration (A7a)",
        "A7b": "spread-scaled calibration (A7b)"}
CODE = {"cvplus": "Plain CV+", "ref": "Reference", "M1_IS2_W": "M1", "M1_IP_reg": "M1, I_P", "A7a": "A7a", "A7b": "A7b"}
MT2_NAME = {"cvplus": "Plain CV+", "ref": "Reference", "M1_IS2_W": "M1 (I_S2, W_s)", "M1_IP_reg": "Registered M1",
            "A7a": "A7a", "A7b": "A7b"}
BANNED = ["not ruled", "rule (c)", "rule c", "A7.6", "A7.7", "A7 rule", "M1_IS2_W", "E_Lob", "W_s"]
BANNED_RE = [r"\b20\d{6}_\d{6}\b", r"results/", r"runs/", r"\.csv\b", r"\.py\b", r"docs/", r"hv2bench/"]

# ---- pinned sources (all saved outputs; nothing is recomputed from predictions)
MT1 = "results/v0.11/paper/mt1/20261119_230050/table_mt1.csv"
MT1_MD = "results/v0.11/paper/mt1/20261119_230050/table_mt1.md"
METRICS = "results/v0.12/metrics/20261121_141336/metrics_summary.csv"
METRICS_REP = "results/v0.12/metrics/20261121_141336/metrics_per_repeat.csv"
MT2 = FF.MT2
MT2_MD = "results/v0.11/paper/mt2/20261119_230052/table_mt2.md"
MT3 = "results/v0.11/paper/mt3/20261119_231259/table_mt3.csv"
CELLSUM = f"{FF.A7_REPORT}/cell_summary.csv"
FOLD = f"{FF.A7_REPORT}/fold_table.csv"
PASSMAP = f"{FF.A7_RULE}/pass_map.csv"
CC = f"{FF.A7_RULE}/coverage_cells.csv"
REFLEV = "results/v0.13/refcheck/20261123_105009/reference_by_level.csv"
CONDCOV = "results/v0.12/condcov/20261121_140946/condcov_summary.csv"
CONDCOV_REP = "results/v0.12/condcov/20261121_140946/report.md"
BINS = "results/v0.13/bins/20261123_101154"
SHIFT = "results/v0.12/shift/20261121_141427/shift_outside_real_range.csv"
FLAGS_FU = "results/v0.13/flags/20261123_101123/coverage_flagged_unflagged.csv"
BUDGET = FF.BUDGET
BUDGET_MD = "results/v0.8/a3/analysis/budget/20261113_094430/table.md"
TRADEOFF_REP = "results/v0.12/tradeoff/20261121_141453/report.md"
LOBFIT = FF.LOBFIT
A3B = "hv2bench/scripts/analysis_v08_a3b.py"
NPZ = f"{FF.MF2_RUN}/spectra_plot.npz"
DATA_PY = "hv2bench/hv2bench/data.py"
OLD_MF4 = "results/v0.14/figfix/20261125_110234/mf4"
OLD_MF3 = "results/v0.14/figfix/20261125_110234/mf3"


def stop(msg):
    raise SystemExit(f"STOP: {msg}")


# ============================================================================ sources and check ledger
_C: dict = {}


def load(src):
    if src not in _C:
        p = ROOT / src
        if p.suffix == ".npz":
            z = np.load(p, allow_pickle=False)
            _C[src] = {k: z[k] for k in z.files}
        elif p.suffix == ".csv":
            _C[src] = pd.read_csv(p, keep_default_na=False, na_values=[""])
        else:
            _C[src] = p.read_text(encoding="utf-8").splitlines()
    return _C[src]


def lines_of(src):
    k = ("lines", src)
    if k not in _C:
        _C[k] = (ROOT / src).read_text(encoding="utf-8").splitlines()
    return _C[k]


def find_line(src, needle):
    """1-based number of the first line of a text source that contains needle (STOP if none)."""
    for i, ln in enumerate(lines_of(src), 1):
        if needle in ln:
            return i
    stop(f"'{needle}' not found in {src}")


def compute(src, rows, col, op):
    if op == "text":
        return all(col in lines_of(src)[i - 1] for i in rows)
    S = load(src)
    if op == "nrows":
        return float(len(S))
    if op == "str":
        return str(S[col].iloc[rows[0]])
    if op == "keys":
        return col in S
    if isinstance(S, dict):
        v = np.asarray(S[col]).ravel()[rows].astype(float)
    else:
        v = S[col].iloc[rows].to_numpy()
    if op == "count_true":
        return float(np.sum(v.astype(bool)))
    v = v.astype(float)
    if op == "value":
        if len(v) != 1:
            stop(f"{src} {col}: 'value' needs one row, got {len(v)}")
        return float(v[0])
    return float({"mean": np.mean, "min": np.min, "max": np.max, "median": np.median, "sum": np.sum,
                  "range": lambda a: np.max(a) - np.min(a)}[op](v))


def fmt(f, v):
    if f == "str":
        return str(v)
    if f in ("f0", "f1", "f2", "f3"):
        return f"{v:.{f[1]}f}"
    if f == "intc":
        return f"{int(round(v)):,}"
    if f == "int":
        return f"{int(round(v))}"
    if f == "pct1":
        return f"{100 * v:.1f}"
    if f == "pct0":
        return f"{100 * v:.0f}"
    if f == "om_pct0":          # share removed = 1 - share left, in %
        return f"{100 * (1 - v):.0f}"
    if f == "g":
        return f"{v:g}"
    stop(f"unknown format {f}")


class Checks:
    """One row per shown number or string: where it is shown, its source, and how it was read."""

    def __init__(self):
        self.rows = []

    def _add(self, **r):
        r["source_rows"] = ";".join(map(str, r.get("source_rows", [])))
        self.rows.append(r)

    def num(self, where, label, src, rows, col, op="value", f="f3", quoted=True):
        rows = [int(x) for x in np.atleast_1d(rows)]
        if len(rows) == 0:
            stop(f"{where} {label}: no source rows")
        v = compute(src, rows, col, op)
        s = fmt(f, v)
        self._add(kind="num", where=where, label=label, shown=s, value=v, source_file=src, source_rows=rows,
                  source_col=col, op=op, fmt=f, quoted=quoted)
        return s

    def numv(self, where, label, src, rows, col, op="value", f="f3", quoted=True):
        """As num, returns (shown, value)."""
        s = self.num(where, label, src, rows, col, op, f, quoted)
        return s, self.rows[-1]["value"]

    def str_(self, where, label, src, row, col):
        s = compute(src, [int(row)], col, "str")
        self._add(kind="str", where=where, label=label, shown=s, value=s, source_file=src, source_rows=[int(row)],
                  source_col=col, op="str", fmt="str")
        return s

    def text(self, where, label, src, needle):
        ln = find_line(src, needle)
        self._add(kind="text", where=where, label=label, shown=needle, value=needle, source_file=src, source_rows=[ln],
                  source_col=needle, op="text", fmt="str")
        return needle

    def key(self, where, label, src, k):
        if not compute(src, [], k, "keys"):
            stop(f"{k} not in {src}")
        self._add(kind="key", where=where, label=label, shown=k, value=k, source_file=src, source_rows=[], source_col=k,
                  op="keys", fmt="str")

    def claim(self, where, label, ok, detail):
        """A derived statement (ordering, count, equality of two read values); its inputs are rows of this ledger."""
        self._add(kind="claim", where=where, label=label, shown=detail, value=bool(ok), source_file="(derived)",
                  source_rows=[], source_col="", op="claim", fmt="str")
        if not ok:
            stop(f"claim failed: {where}: {label}: {detail}")

    def recheck(self):
        _C.clear()
        out = []
        for r in self.rows:
            r = dict(r)
            rows = [int(x) for x in r["source_rows"].split(";")] if r["source_rows"] else []
            if r["kind"] == "num":
                v2 = compute(r["source_file"], rows, r["source_col"], r["op"])
                r["recheck_value"] = v2
                r["abs_diff"] = abs(float(v2) - float(r["value"]))
                r["shown_ok"] = fmt(r["fmt"], v2) == r["shown"]
            elif r["kind"] == "str":
                v2 = compute(r["source_file"], rows, r["source_col"], "str")
                r["recheck_value"] = v2
                r["abs_diff"] = 0.0 if v2 == r["value"] else np.inf
                r["shown_ok"] = v2 == r["shown"]
            elif r["kind"] == "text":
                ok = compute(r["source_file"], rows, r["source_col"], "text")
                r["recheck_value"], r["abs_diff"], r["shown_ok"] = ok, (0.0 if ok else np.inf), ok
            elif r["kind"] == "key":
                ok = compute(r["source_file"], [], r["source_col"], "keys")
                r["recheck_value"], r["abs_diff"], r["shown_ok"] = ok, (0.0 if ok else np.inf), ok
            else:
                r["recheck_value"], r["abs_diff"], r["shown_ok"] = r["value"], (0.0 if r["value"] else np.inf), r["value"]
            out.append(r)
        D = pd.DataFrame(out)
        return D

    def write(self, path):
        D = self.recheck()
        D.to_csv(path, index=False)
        worst = float(D.abs_diff.max()) if len(D) else 0.0
        bad = D[~((D.abs_diff <= TOL) & D.shown_ok.astype(bool))]
        if len(bad):
            stop(f"{path.name}: {len(bad)} checks failed (max |diff| {worst:.3e})\n{bad.head(8).to_string()}")
        numeric = D[D.kind == "num"]
        return {"n_checks": int(len(D)), "n_numeric": int(len(numeric)),
                "max_abs_diff": float(numeric.abs_diff.max()) if len(numeric) else 0.0,
                "max_abs_diff_all": worst}


def rows_of(df, **cond):
    m = np.ones(len(df), bool)
    for k, v in cond.items():
        m &= (df[k] == v).to_numpy()
    return np.where(m)[0]


def one(df, **cond):
    i = rows_of(df, **cond)
    if len(i) != 1:
        stop(f"expected 1 row for {cond}, got {len(i)}")
    return int(i[0])


def banned_hits(text):
    hits = [b for b in BANNED if re.search(r"(?<![\w.])" + re.escape(b) + r"(?![\w])", text)]
    hits += [m.group(0) for rx in BANNED_RE for m in re.finditer(rx, text)]
    return hits


def write_new(path: Path, text: str):
    if path.exists():
        stop(f"{path} exists; never overwritten")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


DRY = False     # --dry-run: debugging only, nothing is copied to docs/


def copy_new(src: Path, dst: Path):
    if DRY:
        print(f"dry run: not copied to {dst}")
        return
    if dst.exists():
        stop(f"{dst} exists; never overwritten")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


# ============================================================================ item mf4
def item_mf4(out: Path):
    plt = FF.mpl()
    L, LC = FF.Ledger(), FF.Ledger()
    E = FF.load(FF.MF4_EFF)
    F = FF.load(f"{FF.A7_REPORT}/fold_table.csv")
    T = FF.load(FF.MT2)
    # ---- reference consistency check (as run 20261125_110238)
    ref_rows = []
    for st in ("heldout", "km"):
        for t in EL:
            for g in GROUPS:
                fi = FF.rows_of(F, method="ref", element=t, g_s2=g, set=st)
                ei = FF.rows_of(E, method="ref", element=t, g_s2=g, set=st)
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
    if not ref_max <= FF.TOL_REF:
        stop(f"reference consistency {ref_max:.3e} > {FF.TOL_REF}: M1 would not be added; brief assumes it is")
    print(f"M-F4 reference consistency: max |diff| {ref_max:.3e} (tolerance {FF.TOL_REF}) -> M1 added", flush=True)

    vals = {}
    for st in ("heldout", "km"):
        for t in EL:
            for g in GROUPS:
                panel = f"{t} {st}"
                for m in ("ref", "A7a", "A7b"):
                    i = FF.rows_of(E, method=m, element=t, g_s2=g, set=st)[0]
                    vals[(st, t, g, m)] = {k: L.add(panel, f"{m} {g}", None, k, float(E[k].iloc[i]), FF.MF4_EFF, [i], k)
                                           for k in ("coverage", "coverage_lo", "coverage_hi", "width_ratio",
                                                     "width_ratio_lo", "width_ratio_hi")}
                fi = FF.rows_of(F, method="M1_IS2_W", element=t, g_s2=g, set=st)
                if len(fi) != 4:
                    stop(f"M1 fold rows {len(fi)} for {st} {t} {g}")
                src = f"{FF.A7_REPORT}/fold_table.csv"
                vals[(st, t, g, "M1_IS2_W")] = {
                    "coverage": L.add(panel, f"M1 {g}", None, "coverage mean over 4 folds", float(F.coverage.iloc[fi].mean()), src, fi, "coverage", "mean"),
                    "coverage_lo": L.add(panel, f"M1 {g}", None, "coverage fold min", float(F.coverage.iloc[fi].min()), src, fi, "coverage", "min"),
                    "coverage_hi": L.add(panel, f"M1 {g}", None, "coverage fold max", float(F.coverage.iloc[fi].max()), src, fi, "coverage", "max"),
                    "width_ratio": L.add(panel, f"M1 {g}", None, "width ratio mean over 4 folds", float(F.width_ratio.iloc[fi].mean()), src, fi, "width_ratio", "mean"),
                    "width_ratio_lo": L.add(panel, f"M1 {g}", None, "width ratio fold min", float(F.width_ratio.iloc[fi].min()), src, fi, "width_ratio", "min"),
                    "width_ratio_hi": L.add(panel, f"M1 {g}", None, "width ratio fold max", float(F.width_ratio.iloc[fi].max()), src, fi, "width_ratio", "max")}
    mt2_method = {"M1_IS2_W": "M1 (I_S2, W_s)", "A7a": "A7a", "A7b": "A7b"}
    for t in EL:
        for g in GROUPS:
            for m in ("M1_IS2_W", "A7a", "A7b"):
                ti = FF.rows_of(T, Element=t, **{"S2 group": FF.S2_NAME[g], "Method": mt2_method[m]})
                for col in ("_is_ref_ho", "_is_ref_km", "_w_ref_ho", "_w_ref_km"):
                    LC.add(f"{t} {g}", m, None, col, float(T[col].iloc[ti[0]]), FF.MT2, ti, col)

    # ---- same data as run 20261125_110238 (its plotted_values.csv)
    old = pd.read_csv(ROOT / OLD_MF4 / "plotted_values.csv")
    new = L.frame()
    if len(old) != len(new):
        stop(f"plotted values: {len(new)} rows, run 20261125_110238 had {len(old)}")
    same = pd.DataFrame({"panel": new.panel, "series": new.series, "quantity": new.quantity, "value_new": new.value,
                         "value_20261125_110238": old.value, "keys_equal": (old.panel.values == new.panel.values)
                         & (old.series.values == new.series.values) & (old.quantity.values == new.quantity.values)})
    same["abs_diff"] = (same.value_new - same.value_20261125_110238).abs()
    same.to_csv(out / "same_data_check.csv", index=False)
    same_max = float(same.abs_diff.max())
    if not (same.keys_equal.all() and same_max <= TOL):
        stop(f"plotted values differ from run 20261125_110238: {same_max:.3e}")

    # ---- draw: every point at its true value; M1 on top, smaller, white edge on filled markers
    LEG = {"ref": r"$\hat{\sigma}$-scaled CV+ (reference)", "M1_IS2_W": "Index-binned calibration (M1)",
           "A7a": "Worst-state calibration (A7a)", "A7b": "Spread-scaled calibration (A7b)"}
    MS, MS_M1 = 5.0, 4.0                       # M1 = 80% of the others' marker size
    methods = ["ref", "A7a", "A7b", "M1_IS2_W"]   # M1 last and with the highest z-order
    fig, axes = plt.subplots(2, 2, figsize=(FF.COL2, 5.3), sharex=True, sharey=True)
    allc = [v["coverage_lo"] for v in vals.values()]
    ylo = np.floor((min(allc) - 0.01) * 50) / 50
    drawn = []
    for i, st in enumerate(("heldout", "km")):
        for j, t in enumerate(EL):
            ax = axes[i, j]
            FF.target_line(ax)
            ax.axvline(1.25, color=FF.GUIDE, lw=0.8, ls=":", zorder=1)
            for m in methods:
                for g in GROUPS:
                    v = vals[(st, t, g, m)]
                    filled = g == "s2_full"
                    is_m1 = m == "M1_IS2_W"
                    kw = FF.marker_kw(m, filled=filled, ms=MS_M1 if is_m1 else MS)
                    if is_m1 and filled:
                        kw.update(mec="white", mew=0.8)
                    z = 4 if is_m1 else 3
                    eb = ax.errorbar(v["width_ratio"], v["coverage"],
                                     xerr=[[v["width_ratio"] - v["width_ratio_lo"]], [v["width_ratio_hi"] - v["width_ratio"]]],
                                     yerr=[[v["coverage"] - v["coverage_lo"]], [v["coverage_hi"] - v["coverage"]]],
                                     ls="none", elinewidth=0.9, capsize=2.5 if is_m1 else 0, capthick=0.9, zorder=z, **kw)
                    if is_m1:
                        for b in eb[2]:
                            b.set_linestyle((0, (2.0, 1.2)))
                    ln = eb[0]
                    drawn.append({"set": st, "element": t, "g_s2": g, "method": m,
                                  "x_drawn": float(np.asarray(ln.get_xdata())[0]), "y_drawn": float(np.asarray(ln.get_ydata())[0]),
                                  "x_value": v["width_ratio"], "y_value": v["coverage"], "zorder": ln.get_zorder(),
                                  "marker_size": ln.get_markersize(), "marker_edge": str(ln.get_markeredgecolor())})
            ax.set_ylim(ylo, 1.0)
            ax.set_title(f"({'abcd'[2 * i + j]}) {t}, {'held-out-soil copies' if st == 'heldout' else 'Kubelka–Munk copies'}",
                         loc="left", pad=3)
            if i == 1:
                ax.set_xlabel("Interval width relative to the reference")
            if j == 0:
                ax.set_ylabel("90% coverage")
    from matplotlib.lines import Line2D
    order = ["ref", "M1_IS2_W", "A7a", "A7b"]
    h = []
    for m in order:
        kw = FF.marker_kw(m, ms=MS_M1 if m == "M1_IS2_W" else MS)
        h.append(Line2D([], [], ls="none", **kw))
    lab = [LEG[m] for m in order]
    h += [Line2D([], [], ls="none", color="#444444", marker="o", ms=5, mec="#444444", mew=1.0),
          Line2D([], [], ls="none", color="#444444", marker="o", ms=5, mfc="white", mec="#444444", mew=1.0),
          Line2D([], [], color=FF.GUIDE, lw=0.8, ls="--"), Line2D([], [], color=FF.GUIDE, lw=0.8, ls=":"),
          Line2D([], [], color="#444444", lw=0.9),
          Line2D([], [], color="#444444", lw=0.9, ls=(0, (2.0, 1.2)), marker="|", ms=5, mew=0.9)]
    lab += ["S2 full-mask (filled)", "S2 one-pixel (open)", "0.90 target", "1.25 × reference width (width limit)",
            "95% plot-bootstrap CI", "M1: range over 4 folds"]
    fig.legend(h, lab, ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.0), columnspacing=1.2,
               handletextpad=0.4, handlelength=1.8)
    fig.tight_layout(rect=(0, 0, 1, 0.865), h_pad=1.0, w_pad=1.0)
    Dd = pd.DataFrame(drawn)
    Dd["abs_diff_x"] = (Dd.x_drawn - Dd.x_value).abs()
    Dd["abs_diff_y"] = (Dd.y_drawn - Dd.y_value).abs()
    Dd.to_csv(out / "drawn_positions.csv", index=False)
    pos_max = float(Dd[["abs_diff_x", "abs_diff_y"]].max().max())
    z_ok = bool((Dd[Dd.method == "M1_IS2_W"].zorder > Dd[Dd.method != "M1_IS2_W"].zorder.max()).all())
    if pos_max != 0.0 or not z_ok:
        stop(f"drawn positions differ from values ({pos_max:.3e}) or M1 not on top ({z_ok})")
    texts = " ".join(t.get_text() for t in FF.drawn_texts(fig))
    hits = banned_hits(texts)
    if hits:
        stop(f"banned terms in figure text: {hits}")
    chk = FF.save_and_check(fig, out, "fig_mf4_tradeoff", FF.COL2, L, {
        "ref_consistency_max_abs_diff": ref_max, "ref_consistency_tolerance": FF.TOL_REF, "m1_added": True,
        "display_dodge": {}, "drawn_position_max_abs_diff": pos_max, "m1_zorder_above_all": z_ok,
        "marker_size_m1_vs_others": [MS_M1, MS], "same_data_as_20261125_110238_max_abs_diff": same_max,
        "banned_terms_in_figure_text": hits})
    plt.close(fig)
    cap = FF.caption_numbers(out, LC)
    return {"checks": chk, "caption_check": cap,
            "summary": f"M-F4 close: no display shift (drawn = value, max |diff| {pos_max:.1e}); M1 on top, 80% size, white "
                       f"edge; ref consistency {ref_max:.1e}; same data as 20261125_110238 {same_max:.1e}; value check "
                       f"{chk['value_check_max_abs_diff']:.1e} ({chk['value_check_rows']} values)"}


# ============================================================================ item captions
def cc_rows(t, m, g, level):
    """coverage_cells rows of the held-out-soil copies at one moisture level (4 folds: held-out soil = level soil)."""
    D = load(CC)
    i = [k for k in rows_of(D, element=t, method=m, g_s2=g, set="heldout")
         if str(D.level.iloc[k]) == f"s{int(D.heldout.iloc[k])}v{level}"]
    if len(i) != 4:
        stop(f"coverage_cells {t} {m} {g} {level}: {len(i)} rows")
    return i


def captions_build(K: Checks):
    T = load(MT2)
    Fo = load(FOLD)
    caps = {}

    # ---------------- Fig. 1
    w = "Fig. 1"
    K.text(w, "30 low-signal PRISMA bands", FF.HANDOFF, "30 low-signal bands on the audit")
    d21 = K.text(w, "post hoc analyses start 21 Nov (v12_condcov)", "runs/RUNS.md", "| 2026-11-21T14:09:44 | v12_condcov |")
    d23 = K.text(w, "post hoc analyses end 23 Nov (v13_flags)", "runs/RUNS.md", "| 2026-11-23T10:11:22 | v13_flags |")
    caps[w] = dict(
        title="Fig. 1 (M-F1). Study overview",
        file="results/v0.14/figfix/20261125_104258/mf1/fig_mf1_overview.pdf",
        text=("Overview of the study. Top: data, model, moisture copies, 90% prediction intervals, evaluation and outputs. "
              "Model B is the benchmark's in-fold configuration without 30 low-signal PRISMA bands; it is fixed for all "
              "moisture analyses. Intervals: plain CV+; σ̂-scaled CV+ (reference), CV+ scaled by the per-plot spread of the "
              "tree predictions, σ̂; index-binned calibration (M1), calibrated on wet copies in bins of a moisture index; "
              "worst-state calibration (A7a) and spread-scaled calibration (A7b), calibrated on per-plot wet copies. Bottom: "
              "pre-registered analyses by date (amendments were added, never changed) and, separately, the post hoc "
              "descriptive analyses (21–23 Nov). Tag names and commits are listed in Supplementary Table S-tags."),
        sources=("results/v0.14/figfix/20261125_104258/mf1/plotted_values.csv (box numbers checked on their source lines: "
                 "docs/HANDOFF.md lines 22, 24, 27, 28, 29, 47; 15 configurations = rows of "
                 "runs/20261031_150634_phase0_final/tables/table1_main_benchmark.csv); dates from `git for-each-ref "
                 "refs/tags/prereg-v1*` (docs/paper_report/prereg_tags.md); post-hoc dates: runs/RUNS.md rows of 2026-11-21 "
                 "(v12_condcov) and 2026-11-23 (v13_flags). Note: the figure boxes were drawn in v0.14-figfix with the earlier "
                 "method labels; the figure was not redrawn in v0.14-close."))

    # ---------------- Fig. 2
    w = "Fig. 2"
    Z = load(NPZ)
    K.num(w, "PRISMA bands drawn (keep mask)", NPZ, list(range(len(Z["keep"]))), "keep", "sum", "int")
    K.num(w, "plot index", NPZ, [0], "sample_index", "value", "int")
    LF = load(LOBFIT)
    s3 = rows_of(LF, soil=3)
    K.num(w, "soil 3 wettest measured spectrum (vol%)", LOBFIT, s3, "smc", "max", "f0")
    K.str_(w, "soil 3 name", LOBFIT, s3[0], "name")
    K.text(w, "'dry' = the soil's driest spectrum (R_d)", A3B, "R_d = the soil's driest spectrum")
    K.text(w, "fit range 400–2490 nm", A3B, "File grid: 400-2490 nm")
    K.text(w, "Lobell levels 5, 9, 16, 23 vol%", A3B, "SMC_LEVELS = (5, 9, 16, 23)")
    for k in ("MARMIT_m1", "MARMIT_m7", "K-M_k1", "K-M_k4", "Lobell_s3v5", "Lobell_s3v23"):
        K.key(w, f"copy {k} saved", NPZ, k)
    M = load(METRICS)
    K.num(w, "full-mask plots", METRICS, [one(M, row="Model B (used in all moisture analyses)", element="Cu", subset="s2_full")],
          "n", "value", "intc")
    caps[w] = dict(
        title="Fig. 2 (M-F2). Moisture copies of one plot and MARMIT fit error",
        file="results/v0.14/figfix/20261125_104258/mf2/fig_mf2_spectra.pdf",
        text=("(a)–(c) PRISMA reflectance of one full-mask training plot as observed (dashed) and its wet copies (light to "
              "dark = drier to wetter); only the 180 bands used by model B are drawn. (a) MARMIT levels m1–m7 (the legend "
              "names m1 and m7; the unlabelled curves between them are m2–m6); (b) Kubelka–Munk levels k1–k4 (unlabelled "
              "curves: k2–k3); (c) Lobell transfer copies at 5, 9, 16 and 23 vol% for soil 3 (Ustic Mollisol). Panel (c) "
              "shows copies derived from the plot's spectrum with the fitted transfer factors, not the measured Lobell "
              "spectra. The plot (index 1141) was chosen by a fixed rule: the full-mask plot whose mean as-observed "
              "reflectance is closest to the median of the 1,502 full-mask plots. Soil 3 was chosen by a fixed rule: the "
              "widest measured moisture range of the four laboratory soils (dry to 70 vol%). (d) Root-mean-square error of "
              "the MARMIT fit to the measured wet laboratory spectra (400–2490 nm), per soil, against the measured soil "
              "moisture."),
        sources=("Spectra: results/v0.11/paper/mf2/20261119_231307/spectra_plot.npz (run 20261119_231305_v11_paper_mf2, "
                 "re-prediction check 1.8e-15 mg/kg ≤ 1e-12, meta.json there; plot rule and index 1141 in the same meta.json). "
                 "Copies were not regenerated, so no new re-prediction was needed. Soil 3 range: "
                 "results/v0.8/a3/analysis/lobfit/20261113_094438/a_fit_per_spectrum.csv, column `smc` (13 wet spectra, "
                 "2–70 vol%) plus the soil's dry reference spectrum (R_d, hv2bench/scripts/analysis_v08_a3b.py line with "
                 "\"R_d = the soil's driest spectrum\"); hence \"dry to 70 vol%\". Fit range: analysis_v08_a3b.py docstring "
                 "(\"File grid: 400-2490 nm\"). Panel (d): results/v0.11/paper/mf2/20261119_231307/panel_b_fit_error.csv. "
                 "1,502 full-mask plots: results/v0.12/metrics/20261121_141336/metrics_summary.csv column `n`."))

    # ---------------- Fig. 3
    w = "Fig. 3"
    # as-observed ranges of M1, A7a, A7b (4 calibration sets each): the largest range is quoted as "at most"
    rng = {}
    for m in ("M1_IS2_W", "A7a", "A7b"):
        for t in EL:
            for g in GROUPS:
                fi = rows_of(Fo, method=m, element=t, g_s2=g, set="obs")
                if len(fi) != 4:
                    stop(f"fold_table obs rows {m} {t} {g}: {len(fi)}")
                rng[(m, t, g)] = (fi, float(Fo.coverage.iloc[fi].max() - Fo.coverage.iloc[fi].min()))
    kmax = max(rng, key=lambda k: rng[k][1])
    s017 = K.num(w, f"largest as-observed range over 4 calibration sets ({kmax})", FOLD, rng[kmax][0], "coverage", "range")
    K.claim(w, "it is the largest of the 12 ranges", all(v[1] <= rng[kmax][1] for v in rng.values()),
            f"{len(rng)} ranges, max {rng[kmax][1]:.6f}")
    V = load(f"{OLD_MF3}/obs_bar_visibility.csv")
    K.claim(w, "ranges mostly hidden by the markers", int(V.visible_beyond_marker.sum()) == 1 and len(V) == 12,
            f"{int(V.visible_beyond_marker.sum())} of {len(V)} bars extend beyond their marker (mf3/obs_bar_visibility.csv)")
    refzn = {L_: K.numv(w, f"reference Zn full-mask {L_} vol%, mean over 4 held-out soils", CC, cc_rows("Zn", "ref", "s2_full", L_),
                        "coverage", "mean", "f3", False) for L_ in FF.LEVELS}
    lo_L = min(refzn, key=lambda k: refzn[k][1])
    hi_L = max(refzn, key=lambda k: refzn[k][1])
    for r_ in K.rows:
        if r_["kind"] == "num" and r_["where"] == w and                 r_["label"].startswith((f"reference Zn full-mask {lo_L} ", f"reference Zn full-mask {hi_L} ")):
            r_["quoted"] = True
    K.claim(w, "Zn full-mask reference below 0.90 at every level; min and max quoted", all(v[1] < 0.9 for v in refzn.values()),
            f"min {refzn[lo_L][0]} at {lo_L}, max {refzn[hi_L][0]} at {hi_L}")
    refcu = {L_: K.num(w, f"reference Cu full-mask {L_} vol%, mean over 4 held-out soils", CC, cc_rows("Cu", "ref", "s2_full", L_),
                       "coverage", "mean") for L_ in FF.LEVELS}
    K.text(w, "levels 5, 9, 16, 23 vol%", A3B, "SMC_LEVELS = (5, 9, 16, 23)")
    for m, ln in (("A7a", "max score over states"), ("A7b", "spread in the scale")):
        i = find_line(MT3, ln) - 2      # csv data row (0-based) = file line - 2 (header)
        K.str_(w, f"{m} verdict", MT3, i, "Status")
    caps[w] = dict(
        title="Fig. 3 (M-F3). Coverage under laboratory-derived moisture",
        file="results/v0.14/figfix/20261125_110234/mf3/fig_mf3_hero.pdf",
        text=("Coverage of 90% prediction intervals of model B under laboratory-derived moisture, for (a) Cu and (c) Zn on "
              "full-mask plots and (b) Cu and (d) Zn on one-pixel plots. Wet copies were made by applying the measured "
              "moisture response of one laboratory soil to the test plots; that soil was left out of the wet calibration "
              "sets of index-binned calibration (M1), worst-state calibration (A7a) and spread-scaled calibration (A7b). "
              "The x-axis gives the moisture of that laboratory soil, not of the field plots. Points: mean over the four "
              "held-out soils; bars: range over them. \"As obs.\": coverage on the unwetted plots (for M1, A7a and A7b, mean "
              f"over the four calibration sets; their ranges, at most {s017}, are mostly hidden by the markers). Dashed line: "
              f"0.90 target. With σ̂-scaled CV+ (reference), full-mask Zn is below target across the moisture range "
              f"({refzn[lo_L][0]}–{refzn[hi_L][0]}) and full-mask Cu is below target at mild moisture ({refcu[5]} and "
              f"{refcu[9]} at 5 and 9 vol%; {refcu[16]} and {refcu[23]} at 16 and 23 vol%). Model B was trained on the "
              "delivered imagery, so the wet copies test extrapolation. A7a and A7b were evaluated against a "
              "pre-registered success rule (verdict for both: partial); the other methods are comparators."),
        sources=("Points and fold bars: results/v0.10/a7/analysis/rule/20261119_103025/coverage_cells.csv (set `heldout`); "
                 "plotted values and their checks in results/v0.14/figfix/20261125_110234/mf3/plotted_values.csv. As observed: "
                 "plain CV+ and reference from results/v0.11/paper/mt2/20261119_230052/table_mt2.csv (`_obs`); M1, A7a, A7b "
                 "from results/v0.10/a7/analysis/report/20261119_103419/fold_table.csv (set `obs`); bar length vs marker "
                 "size in results/v0.14/figfix/20261125_110234/mf3/obs_bar_visibility.csv. Verdicts: "
                 "results/v0.11/paper/mt3/20261119_231259/table_mt3.csv (`Status`); "
                 "results/v0.10/a7/analysis/rule/20261119_103025/pass_map.csv. Levels: "
                 "hv2bench/scripts/analysis_v08_a3b.py `SMC_LEVELS`. The figure legend still uses the v0.14-figfix labels "
                 "(\"Reference (σ̂-scaled)\", \"M1 (moisture-index bins)\"); the figure was not redrawn in v0.14-close."))

    # ---------------- Fig. 4
    w = "Fig. 4"
    K.text(w, "over-covered = fold 97.5% lower bound > 0.95", MT2_MD, "fold 97.5% plot-bootstrap lower bound > 0.95")
    K.text(w, "width limit 1.25 × reference", MT2_MD, "(c) width ≤ 1.25 × reference")
    K.text(w, "coverage mean, width ratio median over the 4 folds; 95% plot bootstrap", TRADEOFF_REP,
           "Coverage: mean over the 4 folds. Width and interval-score ratios: median over the 4 folds")
    over = {}
    for t in EL:
        for g in GROUPS:
            for col in ("_over_ho", "_over_km"):
                for m in ("A7a", "ref"):
                    i = one(T, Element=t, **{"S2 group": FF.S2_NAME[g], "Method": MT2_NAME[m]})
                    over[(m, t, g, col)] = K.str_(w, f"over-covered folds {m} {t} {g} {col}", MT2, i, col)
    K.claim(w, "A7a over-covered in every cell (held-out and K-M)", all(over[("A7a", t, g, c)] != "-" for t in EL
                                                                        for g in GROUPS for c in ("_over_ho", "_over_km")),
            "8 of 8 A7a cells have at least one over-covered fold")
    ref_over = {k: v for k, v in over.items() if k[0] == "ref" and v != "-"}
    K.claim(w, "reference over-covered only in Zn one-pixel held-out", list(ref_over) == [("ref", "Zn", "s2_1px", "_over_ho")],
            f"{ref_over}")
    isr = {}
    for t in EL:
        for g in GROUPS:
            for m in ("M1_IS2_W", "A7a", "A7b"):
                i = one(T, Element=t, **{"S2 group": FF.S2_NAME[g], "Method": MT2_NAME[m]})
                isr[(m, t, g)] = K.numv(w, f"IS ratio held-out {m} {t} {g}", MT2, [i], "_is_ref_ho", "value", "f2", False)

    def span(keys):
        v = [isr[k] for k in keys]
        lo, hi = min(v, key=lambda x: x[1]), max(v, key=lambda x: x[1])
        return f"{lo[0]}–{hi[0]}"
    full = span([(m, t, "s2_full") for m in ("M1_IS2_W", "A7a", "A7b") for t in EL])
    a7b1 = span([("A7b", t, "s2_1px") for t in EL])
    m11 = span([("M1_IS2_W", t, "s2_1px") for t in EL])
    a7a1 = span([("A7a", t, "s2_1px") for t in EL])
    K.claim(w, "full-mask: no ratio below 1.00 after rounding", all(float(isr[(m, t, "s2_full")][0]) >= 1.0
                                                                     for m in ("M1_IS2_W", "A7a", "A7b") for t in EL),
            f"full-mask ratios {full}")
    for m, ln in (("A7a", "max score over states"), ("A7b", "spread in the scale")):
        K.str_(w, f"{m} verdict", MT3, find_line(MT3, ln) - 2, "Status")
    caps[w] = dict(
        title="Fig. 4 (M-F4). Coverage–width trade-off",
        file="results/v0.14/close/<TS>/mf4/fig_mf4_tradeoff.pdf",
        text=("Coverage of 90% intervals against interval width relative to σ̂-scaled CV+ (reference), on (a, b) "
              "held-out-soil copies and (c, d) Kubelka–Munk copies. Filled markers: full-mask plots; open markers: "
              "one-pixel plots. Reference, worst-state calibration (A7a) and spread-scaled calibration (A7b): mean "
              "coverage and median width ratio over the four folds, with 95% plot-bootstrap intervals (solid bars). "
              "Index-binned calibration (M1): mean over the four folds, with dashed bars giving the range over folds (not "
              "bootstrap intervals). Dashed line: 0.90 target; dotted line: 1.25 × the reference width, the width limit "
              "of the pre-registered rule. A7a is over-covered (fold lower bound above 0.95) in every cell, and the "
              "reference in the one-pixel Zn cell on held-out-soil copies. Interval-score ratios to the reference on "
              f"held-out-soil copies (lower is better): full-mask {full} for M1, A7a and A7b, so no method improves on the "
              f"reference there; one-pixel {a7b1} for A7b, {m11} for M1 and {a7a1} for A7a (all values in Table II). The "
              "effect sizes are post hoc; the pre-registered verdict for A7a and A7b is partial."),
        sources=("Reference, A7a, A7b points and bootstrap intervals: results/v0.12/tradeoff/20261121_141453/mf4_effect_data.csv "
                 "(definitions in report.md there; bootstrap of run 20261121_141451_v12_tradeoff, not re-run). M1: "
                 "results/v0.10/a7/analysis/report/20261119_103419/fold_table.csv (method `M1_IS2_W`). Reference consistency "
                 "check, drawn positions, z-order and same-data check: results/v0.14/close/<TS>/mf4/{ref_consistency_check, "
                 "drawn_positions, same_data_check}.csv and checks.json. Interval-score ratios and over-covered folds: "
                 "results/v0.11/paper/mt2/20261119_230052/table_mt2.csv (`_is_ref_ho`, `_over_ho`, `_over_km`); the 0.95 "
                 "and 1.25 definitions: table_mt2.md footnote. Verdicts: table_mt3.csv (as Fig. 3). Note: in the Zn "
                 "full-mask held-out cell A7a is over-covered in 3 of 4 folds (soils 1, 2, 4); in the other seven A7a cells "
                 "in all 4."))

    # ---------------- Fig. 5
    w = "Fig. 5"
    Q = load(FF.MF5_SRC)
    nf = K.num(w, "n per full-mask bin (mean)", FF.MF5_SRC, rows_of(Q, g_s2="s2_full"), "n", "mean", "f0")
    n1 = K.num(w, "n per one-pixel bin (mean)", FF.MF5_SRC, rows_of(Q, g_s2="s2_1px"), "n", "mean", "f0")
    K.num(w, "repeats", FF.MF5_SRC, list(range(len(Q))), "repeats", "max", "int")
    K.text(w, "pre-registered secondary analysis", "PREREGISTRATION.md", "Secondary (descriptive; direction stated in advance)")
    caps[w] = dict(
        title="Fig. 5 (M-F5). Reference coverage by I_S2 quintile",
        file="results/v0.14/figfix/20261125_110234/mf5/fig_mf5_is2_quintiles.pdf",
        text=("Coverage of the 90% intervals of σ̂-scaled CV+ (reference) on the as-observed plots, by quintile of the S2 "
              "moisture index I_S2 within each S2 group (1 = lowest, 5 = highest), for (a) Cu and (b) Zn. Black filled "
              f"circles: S2 full-mask (n ≈ {nf} plots per bin); grey open squares: S2 one-pixel (n ≈ {n1} per bin). Bars: "
              "Clopper–Pearson 95% intervals (mean of the per-repeat bounds over 3 repeats). Dotted line: 0.90 target. "
              "Pre-registered secondary analysis, descriptive. I_S2 varies with soil type as well as moisture, so a high "
              f"quintile does not show that a plot is wet. With about {n1} plots per bin, the one-pixel bins are "
              "inconclusive."),
        sources=("results/v0.10/a7/analysis/rule/20261119_103025/secondary_is2_quintiles.csv (all plotted values; checks in "
                 "results/v0.14/figfix/20261125_110234/mf5/plotted_values.csv). Registered: PREREGISTRATION.md §A7.7 "
                 "(line 2313); outcome lines 2383–2384. I_S2 and soil type: "
                 "results/v0.8/a3/analysis/lobfit/20261113_094438/table.md line 49 (Spearman ρ with lab moisture 0.98–1.00 "
                 "within each soil, 0.70 pooled)."))

    # ---------------- Fig. 6
    w = "Fig. 6"
    Bd = load(BUDGET)

    def brow(t, rk):
        return one(Bd, element=t, repeat="mean", ranking=rk, k=0.2) if rk in ("sigma", "random", "oracle") else \
            one(Bd, element=t, repeat="mean", ranking=rk, k=0.2, alpha=0.1)
    rem = {t: K.num(w, f"{t}: share removed, top 20% by σ̂ (%)", BUDGET, [brow(t, "sigma")], "remaining_mean", "value", "om_pct0")
           for t in EL}
    rnd = {t: K.num(w, f"{t}: share removed, random 20% (%)", BUDGET, [brow(t, "random")], "remaining_mean", "value", "om_pct0")
           for t in EL}
    K.claim(w, "random removes 20% for both elements after rounding", rnd["Cu"] == rnd["Zn"] == "20", f"{rnd}")
    left_s = {t: K.num(w, f"{t}: share left, σ̂", BUDGET, [brow(t, "sigma")], "remaining_mean") for t in EL}
    left_w = {t: K.num(w, f"{t}: share left, reference width", BUDGET, [brow(t, "width_mondrian_cvplus_norm_G_S2")],
                       "remaining_mean") for t in EL}
    K.text(w, "random = mean of 200 orders", BUDGET_MD, "mean of 200 seeded orders")
    caps[w] = dict(
        title="Fig. 6 (M-F6). Sampling budget",
        file="results/v0.14/figfix/20261125_110234/mf6/fig_mf6_budget.pdf",
        text=("Share of the total squared error of model B's log-scale predictions that is left when the highest-ranked "
              "plots are sent to the laboratory (their error is set to 0), for (a) Cu and (b) Zn, as-observed plots. "
              "Rankings: σ̂ (spread of the per-tree predictions), the width of the 90% interval of σ̂-scaled CV+ "
              "(reference), random order (mean of 200 orders) and the oracle (true error). Lines: mean over 3 repeats; "
              f"shaded bands: ± 1 SD over the repeats. Sending the 20% of plots with the highest σ̂ removes {rem['Cu']}% "
              f"(Cu) and {rem['Zn']}% (Zn) of the squared log error, against {rnd['Cu']}% for random selection. The two "
              f"rankings give nearly identical curves (at 20%, share left {left_s['Cu']} vs {left_w['Cu']} for Cu, "
              f"{left_s['Zn']} vs {left_w['Zn']} for Zn), so the σ̂ line lies under the reference squares."),
        sources=("results/v0.8/a3/analysis/budget/20261113_094430/budget.csv (rows `repeat == \"mean\"`, k ≤ 0.5; k = 0.2 "
                 "rows listed in the check table); method description in table.md line 3 of the same folder (log target "
                 "space, random = mean of 200 seeded orders, mean ± SD over 3 repeats). Share removed = 1 − share left."))
    return caps


def item_captions(out: Path):
    K = Checks()
    caps = captions_build(K)
    D = K.recheck()
    stats = K.write(out / "caption_checks.csv")
    # every shown number must occur in its caption text; caption texts must be free of banned terms
    misses, hits = [], {}
    for fig, c in caps.items():
        for _, r in D[(D["where"] == fig) & (D.kind == "num") & D.quoted.fillna(True).astype(bool)].iterrows():
            if r.shown not in c["text"]:
                misses.append((fig, r.label, r.shown))
        hb = banned_hits(c["text"])
        if hb:
            hits[fig] = hb
    if misses or hits:
        stop(f"caption check: numbers not in text {misses}; banned terms {hits}")
    ts = out.parent.name
    lines = ["# Figure captions v2, main text (v0.14-close, 26 Nov 2026)", "",
             "Written for: the manuscript (caption text) and the authors (check tables and Sources). Replaces "
             "figure_captions.md for the manuscript; that file is kept unchanged. Reader-facing method names: plain CV+; "
             "σ̂-scaled CV+ (reference); index-binned calibration (M1); registered index-binned calibration (M1, I_P); "
             "worst-state calibration (A7a); spread-scaled calibration (A7b). Each caption is followed by its checks: every "
             "number was re-read from the file named (max |diff| ≤ 1e-12, and the number shown equals the re-read value "
             "rounded the same way). Coverage values are rounded to 3 decimals, ratios to 2. Generated by "
             f"hv2bench/scripts/close_v14.py --item captions (block results/v0.14/close/{ts}/captions/caption_checks.csv).",
             "", f"Checks: {stats['n_checks']} rows, {stats['n_numeric']} numeric, max |diff| {stats['max_abs_diff']:.1e}.", ""]
    for fig, c in caps.items():
        lines += ["---", "", f"## {c['title']}", "", f"**Caption.** {c['text']}", "",
                  f"**Checks** ({fig}):", "", "| Shown | Quantity | Source (rows; column; op) | |diff| |", "|---|---|---|---|"]
        for _, r in D[D["where"] == fig].iterrows():
            src = r.source_file if r.kind != "claim" else "derived from the rows above"
            loc = f"rows {r.source_rows}; `{r.source_col}`; {r.op}" if r.kind in ("num", "str") else \
                (f"line {r.source_rows}" if r.kind == "text" else ("key" if r.kind == "key" else "claim"))
            diff = f"{r.abs_diff:.1e}" if r.kind == "num" else ("ok" if r.abs_diff == 0 else "FAIL")
            shown = str(r.shown).replace("|", "\\|")
            lines.append(f"| {shown} | {r.label} | {src} ({loc}) | {diff} |")
        lines += ["", f"**Sources.** {c['sources'].replace('<TS>', ts)} Figure file: {c['file'].replace('<TS>', ts)}.", ""]
    md = "\n".join(lines) + "\n"
    write_new(out / "figure_captions_v2.md", md)
    copy_new(out / "figure_captions_v2.md", ROOT / DOCS / "figure_captions_v2.md")
    json.dump({fig: c["text"] for fig, c in caps.items()}, open(out / "caption_texts.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return {"checks": stats, "summary": f"captions v2: 6 captions, {stats['n_checks']} checks ({stats['n_numeric']} numeric), "
                                        f"max |diff| {stats['max_abs_diff']:.1e}; banned terms 0; numbers in text 100%"}


# ============================================================================ item tables
def tex(s: str) -> str:
    """Neutral markup -> LaTeX. Markup: **bold**, ^{sup}, I_P, I_S2, σ̂; unicode punctuation."""
    s = s.replace("I_S2", "\x01S2\x02").replace("I_P", "\x01P\x02")
    s = s.replace("\\", "\\textbackslash{}").replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#")
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"\^\{(.+?)\}", lambda m: "$^{" + m.group(1).replace("†", "\\dagger ") + "}$", s)
    rep = {"\x01S2\x02": "$I_{S2}$", "\x01P\x02": "$I_P$", "σ̂": "$\\hat{\\sigma}$", "±": "$\\pm$", "†": "$^{\\dagger}$",
           "–": "--", "—": "---", "²": "$^{2}$", "×": "$\\times$", "≈": "$\\approx$", "≤": "$\\le$", "≥": "$\\ge$",
           "−": "$-$", "ρ": "$\\rho$", "∋": "$\\ni$"}
    for a, b in rep.items():
        s = s.replace(a, b)
    return s


BR = "\\\\"     # line break inside a header cell (neutral markup: two backslashes)


def cell_tex(h: str) -> str:
    """A header cell; BR = line break (stacked in a one-column tabular)."""
    parts = h.split(BR)
    if len(parts) == 1:
        return tex(h)
    return "\\begin{tabular}[b]{@{}l@{}}" + " \\\\ ".join(tex(x) for x in parts) + "\\end{tabular}"


def mdc(s: str) -> str:
    """Neutral markup -> Markdown cell."""
    s = re.sub(r"\^\{(.+?)\}", r"\1", s)
    return s.replace("|", "\\|")


_W = {}


def text_width_pt(s: str, bold=False) -> float:
    """Width of a plain string at 8 pt in STIX (Times-like), in pt."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextToPath
    key = (s, bold)
    if key not in _W:
        plain = re.sub(r"\*\*(.+?)\*\*", r"\1", re.sub(r"\^\{(.+?)\}", r"\1", s))
        fp = FontProperties(family="STIXGeneral", size=8, weight="bold" if bold else "normal")
        w, _, _ = TextToPath().get_text_width_height_descent(plain, fp, ismath=False)
        _W[key] = float(w)
    return _W[key]


class Table:
    """A table in neutral markup with an IEEE LaTeX and a Markdown renderer."""

    def __init__(self, tid, title, caption, cols, width_in, align, fixed=None, tabcolsep=4.0, longtable=False):
        self.tid, self.title, self.caption, self.cols, self.width_in = tid, title, caption, cols, width_in
        self.align, self.fixed, self.tabcolsep, self.longtable = align, fixed or {}, tabcolsep, longtable
        self.body = []           # ("row", [cells]) | ("group", text) | ("rule",) | ("header", [cells])
        self.notes = []

    def row(self, cells):
        if len(cells) != len(self.cols):
            stop(f"{self.tid}: row has {len(cells)} cells, {len(self.cols)} columns")
        self.body.append(("row", cells))

    def group(self, text):
        self.body.append(("group", text))

    def header(self, cells):
        self.body.append(("header", cells))

    def tex_caption(self):
        """IEEEtran numbers tables itself (TABLE V), so the label prefix is dropped in LaTeX."""
        return re.sub(r"^TABLE [^.]+[.] ", "", self.caption)

    def width_check(self):
        n = len(self.cols)
        colw = [0.0] * n
        for j, h in enumerate(self.cols):
            colw[j] = max(text_width_pt(x) for x in h.split("\\\\"))
        for b in self.body:
            if b[0] in ("row", "header"):
                for j, c in enumerate(b[1]):
                    colw[j] = max(colw[j], max(text_width_pt(x, bold=c.startswith("**")) for x in c.split("\\\\")))
        for j, wcm in self.fixed.items():
            colw[j] = wcm / 2.54 * 72.27
        total = sum(colw) + 2 * self.tabcolsep * n
        group_w = max([text_width_pt(b[1]) for b in self.body if b[0] == "group"] or [0])
        limit = self.width_in * 72.27
        return {"estimated_width_pt": round(total, 1), "group_row_width_pt": round(group_w, 1), "limit_pt": round(limit, 1),
                "fits": total <= limit and group_w <= limit, "font": "STIXGeneral 8 pt (Times-like proxy)",
                "tabcolsep_pt": self.tabcolsep}

    def to_tex(self):
        n = len(self.cols)
        spec = "".join(f"p{{{self.fixed[j]}cm}}" if j in self.fixed else self.align[j] for j in range(n))
        env = "table*" if self.width_in > 3.6 else "table"
        head = " & ".join(cell_tex(h) for h in self.cols) + " \\\\"
        out = []
        if self.longtable:
            out += [f"% {self.title}. Supplement (one-column layout); needs \\usepackage{{booktabs,longtable}}.",
                    "\\begingroup\\footnotesize", f"\\setlength{{\\tabcolsep}}{{{self.tabcolsep:g}pt}}",
                    f"\\begin{{longtable}}{{{spec}}}", f"\\caption{{{tex(self.tex_caption())}}}\\label{{tab:{self.tid}}}\\\\",
                    "\\toprule", head, "\\midrule", "\\endfirsthead", "\\toprule", head, "\\midrule", "\\endhead",
                    "\\bottomrule", "\\endfoot"]
        else:
            out += [f"% {self.title}. IEEE style; needs \\usepackage{{booktabs}}.", f"\\begin{{{env}}}[!t]",
                    f"\\caption{{{tex(self.tex_caption())}}}", f"\\label{{tab:{self.tid}}}", "\\centering", "\\footnotesize",
                    f"\\setlength{{\\tabcolsep}}{{{self.tabcolsep:g}pt}}", f"\\begin{{tabular}}{{{spec}}}", "\\toprule",
                    head, "\\midrule"]
        for b in self.body:
            if b[0] == "row":
                out.append(" & ".join(" ".join(tex(x) for x in c.split(BR)) for c in b[1]) + " \\\\")
            elif b[0] == "header":
                out.append("\\midrule")
                out.append(" & ".join(cell_tex(c) for c in b[1]) + " \\\\")
                out.append("\\midrule")
            elif b[0] == "group":
                out.append(f"\\multicolumn{{{n}}}{{@{{}}l}}{{\\textit{{{tex(b[1])}}}}} \\\\")
        if self.longtable:
            out += ["\\end{longtable}"]
            if self.notes:
                out += ["\\par\\smallskip\\noindent " + " ".join(tex(x) for x in self.notes)]
            out += ["\\endgroup"]
        else:
            out += ["\\bottomrule", "\\end{tabular}"]
            if self.notes:
                wcmd = "\\textwidth" if env == "table*" else "\\columnwidth"
                out += ["\\par\\smallskip", f"\\parbox{{{wcmd}}}{{\\raggedright " + " ".join(tex(x) for x in self.notes) + "}"]
            out += [f"\\end{{{env}}}"]
        return "\n".join(out) + "\n"

    def to_md(self):
        n = len(self.cols)
        out = [f"# {self.title}", "", f"**{self.caption}**", "",
               "| " + " | ".join(mdc(h.replace("\\\\", " ")) for h in self.cols) + " |", "|" + "---|" * n]
        for b in self.body:
            if b[0] in ("row", "header"):
                cells = [mdc(c.replace("\\\\", " ")) for c in b[1]]
                if b[0] == "header":
                    cells = [f"**{c}**" if c else "" for c in cells]
                out.append("| " + " | ".join(cells) + " |")
            elif b[0] == "group":
                out.append(f"| *{mdc(b[1])}* |" + " |" * (n - 1))
        out += [""] + [mdc(x) for x in self.notes]
        return "\n".join(out) + "\n"


def ci(K, where, label, src, i, c="coverage", lo="ci_lo", hi="ci_hi"):
    a = K.num(where, f"{label} coverage", src, [i], c)
    b = K.num(where, f"{label} CI low", src, [i], lo)
    d = K.num(where, f"{label} CI high", src, [i], hi)
    return f"{a} [{b}, {d}]"


def build_t1(K: Checks):
    w = "T-I"
    T1 = load(MT1)
    M = load(METRICS)
    MR = load(METRICS_REP)
    t = Table("T-I", "Table I (M-T1): accuracy",
              "TABLE I. Accuracy of model B and 15 benchmark configurations for soil Cu and Zn (grouped 5-fold × 3-repeat "
              "cross-validation, 1,876 training plots)",
              ["Model", "Tuning", "Cu nMSE", "Zn nMSE", "Six-element\\\\score", "Mean rank\\\\Cu (post hoc)",
               "Mean rank\\\\Zn (post hoc)"], 7.16, ["l", "l", "l", "l", "l", "c", "c"], fixed={0: 3.6, 1: 2.4},
              tabcolsep=3.0)
    t.group("(a) Benchmark")
    cols = ["Model", "Tuning", "Cu nMSE", "Zn nMSE", "Six-element score", "Mean rank Cu", "Mean rank Zn"]
    for i in range(len(T1)):
        t.row([K.str_(w, f"row {i} {c}", MT1, i, c) for c in cols])
    K.claim(w, "16 rows (model B + 15 benchmark configurations)", len(T1) == 16, f"{len(T1)} rows")
    t.header(["(b) Model B (post hoc)", "Metric (post hoc)", "Pooled", "Full-mask", "One-pixel", "", ""])
    B = "Model B (used in all moisture analyses)"
    for el in EL:
        ri = {s: one(M, row=B, element=el, subset=s) for s in ("all", "s2_full", "s2_1px")}
        for lab, col, f in (("R²", "R2_mean", "f3"), ("RMSE (mg/kg)", "RMSE_mgkg_mean", "f3"), ("RPIQ", "RPIQ_mean", "f2")):
            t.row([el, lab] + [K.num(w, f"{el} {col} {s}", METRICS, [ri[s]], col, "value", f)
                               for s in ("all", "s2_full", "s2_1px")] + ["", ""])
        for s in ("all", "s2_full", "s2_1px"):          # summary = mean of the 3 per-repeat values
            pr = rows_of(MR, row=B, element=el, subset=s)
            for col, scol in (("R2", "R2_mean"), ("RMSE_mgkg", "RMSE_mgkg_mean"), ("RPIQ", "RPIQ_mean")):
                a = compute(METRICS_REP, pr, col, "mean")
                b = float(M[scol].iloc[ri[s]])
                K.claim(w, f"{el} {s} {col}: summary = mean of 3 repeats", len(pr) == 3 and abs(a - b) <= TOL,
                        f"|diff| {abs(a - b):.1e}")
    pn = {el: K.num(w, f"{el} pooled nMSE (per repeat, mean of 3)", METRICS, [one(M, row=B, element=el, subset="all")],
                    "nMSE_mean") for el in EL}
    n = {s: K.num(w, f"n {s}", METRICS, [one(M, row=B, element="Cu", subset=s)], "n", "value", "intc")
         for s in ("all", "s2_full", "s2_1px")}
    rerun = K.text(w, "re-run of the in-fold configuration", MT1_MD, "Cu 0.538 ± 0.032, Zn 0.374 ± 0.031")
    t.notes = [
        "(a) nMSE = MSE / MSE of the training-fold mean; each nMSE column gives the mean ± SD of the 15 per-fold nMSEs "
        "(5 folds × 3 repeats); lower is better. Model B = the in-fold configuration with 30 low-signal PRISMA bands removed; "
        "it is the model of every moisture analysis (Cu and Zn only, so no six-element score and no rank). The best benchmark "
        "configuration is the reference for the marks: * Wilcoxon, † Nadeau–Bengio, p < 0.05 after Holm correction over 14 "
        "comparisons. Mean rank = Friedman mean rank over the 15 folds (post hoc; 15 configurations, model B not included). "
        f"A re-run of the in-fold configuration ({rerun}) is in the supplement.",
        "(b) Post hoc metrics of model B: computed per repeat on the pooled out-of-fold predictions of its 5 folds, mean of "
        f"the 3 repeats; RMSE in mg/kg; RPIQ = interquartile range of the observed values / RMSE. Pooled = all {n['all']} "
        f"plots; full-mask = plots with more than two S2 soil pixels (n = {n['s2_full']}); one-pixel = at most two "
        f"(n = {n['s2_1px']}). nMSE computed this way (pooled per repeat, mean of 3 repeats) is {pn['Cu']} for Cu and "
        f"{pn['Zn']} for Zn; the nMSE columns of (a) use the mean of the 15 per-fold values instead."]
    return t


def build_t2(K: Checks):
    w = "T-II"
    T = load(MT2)
    CS = load(CELLSUM)
    PM = load(PASSMAP)
    t = Table("T-II", "Table II (M-T2): coverage under moisture",
              "TABLE II. Coverage of 90% prediction intervals of model B under moisture: plain CV+, σ̂-scaled CV+ "
              "(reference), index-binned calibration (M1), registered index-binned calibration (M1, I_P), worst-state "
              "calibration (A7a) and spread-scaled calibration (A7b)",
              ["Method", "As obs.", "Held-out soil", "K-M", "Width\\\\HO", "Width\\\\K-M", "IS\\\\HO", "IS\\\\K-M",
               "Pre-registered\\\\rule"], 7.16, ["l", "c", "c", "c", "c", "c", "c", "c", "l"], tabcolsep=4.0)
    order = ("cvplus", "ref", "M1_IS2_W", "M1_IP_reg", "A7a", "A7b")
    multi = ("M1_IS2_W", "A7a", "A7b")      # calibration set depends on the held-out soil
    for el in EL:
        for g in GROUPS:
            t.group(f"{el}, {GNAME[g]} plots")
            for m in order:
                i = one(T, Element=el, **{"S2 group": FF.S2_NAME[g], "Method": MT2_NAME[m]})
                tag = f"{el} {g} {m}"
                obs_lo = K.num(w, f"{tag} as observed (min over sets)", MT2, [i], "_obs")
                if m in multi:
                    ci_ = one(CS, method=m, element=el, g_s2=g)
                    obs_hi = K.num(w, f"{tag} as observed max over sets", CELLSUM, [ci_], "obs_cov_max")
                    K.num(w, f"{tag} as observed min (cell_summary cross-check)", CELLSUM, [ci_], "obs_cov_min")
                    obs = f"{obs_lo}–{obs_hi}"
                else:
                    obs = obs_lo
                K.claim(w, f"{tag} as observed = table_mt2 display", obs == str(T["As observed"].iloc[i]),
                        f"{obs} vs {T['As observed'].iloc[i]}")
                cells = [CODE[m], obs]
                for key, ov in (("ho", "_over_ho"), ("km", "_over_km")):
                    lo = K.num(w, f"{tag} {key} min", MT2, [i], f"_{key}_min")
                    hi = K.num(w, f"{tag} {key} max", MT2, [i], f"_{key}_max")
                    s = lo if lo == hi else f"{lo}–{hi}"
                    folds = K.str_(w, f"{tag} over-covered folds {key}", MT2, i, ov)
                    if folds != "-":
                        s += "^{†" + folds + "}"
                    cells.append(s)
                for col in ("_w_ref_ho", "_w_ref_km", "_is_ref_ho", "_is_ref_km"):
                    cells.append(K.num(w, f"{tag} {col}", MT2, [i], col, "value", "f2"))
                if m in ("A7a", "A7b"):
                    p = one(PM, method=m, element=el, g_s2=g)
                    passed = K.str_(w, f"{tag} cell_pass", PASSMAP, p, "cell_pass")
                    a_ = K.str_(w, f"{tag} rule part a", PASSMAP, p, "a")
                    b_ = K.str_(w, f"{tag} rule part b", PASSMAP, p, "b")
                    c_ = K.str_(w, f"{tag} rule part c (width limit)", PASSMAP, p, "c")
                    if passed == "True":
                        rule = "met"
                    elif c_ == "False" and a_ == "True" and b_ == "True":
                        rule = "not met (width limit)"
                    elif c_ == "True" and a_ == "False" and b_ == "False":
                        rule = "not met (coverage)"
                    else:
                        stop(f"{tag}: unexpected rule parts {a_} {b_} {c_}")
                    mt2cell = str(T["A7.6 cell"].iloc[i])
                    K.claim(w, f"{tag} rule outcome = table_mt2", {"met": "pass", "not met (width limit)": "fail (c)",
                                                                   "not met (coverage)": "fail (a, b)"}[rule] == mt2cell,
                            f"{rule} vs {mt2cell}")
                else:
                    rule = "—"
                cells.append(rule)
                t.row(cells)
    rule_txt = K.str_(w, "rule wording (A7a row)", MT3, find_line(MT3, "max score over states") - 2, "Rule")
    K.claim(w, "rule wording has 3/4 folds and 1.25 × ref", "≥ 3/4 folds" in rule_txt and "1.25 × ref" in rule_txt, rule_txt)
    verdicts = [K.str_(w, f"{m} verdict", MT3, find_line(MT3, ln) - 2, "Status")
                for m, ln in (("A7a", "max score over states"), ("A7b", "spread in the scale"))]
    K.claim(w, "verdict partial for A7a and A7b", verdicts == ["PARTIAL", "PARTIAL"], str(verdicts))
    K.text(w, "over-covered definition", MT2_MD, "fold 97.5% plot-bootstrap lower bound > 0.95")
    K.text(w, "width and IS ratio = median over the 4 held-out-soil folds", MT2_MD, "median over the 4 held-out-soil folds")
    t.notes = [
        "As obs. = unwetted test plots. Held-out soil = Lobell-transfer copies of the left-out laboratory soil (5, 9, 16 and "
        "23 vol%), range over the 4 leave-one-soil-out folds. K-M = Kubelka–Munk copies k1–k4, range over the 4 calibration "
        "sets. One value is given where the calibration set does not depend on the held-out soil (plain CV+, reference, "
        "M1, I_P); for M1, A7a and A7b the as-observed entry is the range over their 4 calibration sets. Coverage = share "
        "of test plots inside their interval, mean over 3 repeats.",
        "Width and IS = median interval width and median interval score relative to the reference on the same copies, "
        "median over the 4 folds (HO: held-out-soil copies; K-M: Kubelka–Munk copies); for IS, lower is better.",
        "† Over-covered folds: the fold's 97.5% plot-bootstrap lower bound is above 0.95; superscript numbers = held-out "
        "soils.",
        "Only A7a and A7b were evaluated against the pre-registered success rule. Per cell it requires coverage whose "
        "interval contains 0.90 or lies above it in at least 3 of the 4 folds, on held-out-soil and on K-M copies, and a "
        "width of at most 1.25 times the reference (the width limit of the pre-registered rule). The rule column gives "
        "that cell's outcome; the verdict for both methods is partial (2 of 4 cells). The other methods are comparators "
        "(—)."]
    return t


def build_t5(K: Checks):
    w = "T-V"
    R = load(REFLEV)
    t = Table("T-V", "Table V: reference coverage by moisture level, full-mask plots",
              "TABLE V. Coverage of σ̂-scaled CV+ (reference) 90% intervals on full-mask plots by moisture level",
              ["Level", "Cu", "Zn", "Inside (%)"], 3.5, ["l", "c", "c", "c"], tabcolsep=3.0)
    for ct, gname, levels in (("marmit", "MARMIT", [f"m{i}" for i in range(1, 8)]),
                              ("km", "Kubelka–Munk", [f"k{i}" for i in range(1, 5)])):
        t.group(gname)
        for lv in levels:
            cells = [lv]
            for el in EL:
                i = one(R, copy_type=ct, level=lv, g_s2="s2_full", element=el)
                s = ci(K, w, f"{ct} {lv} {el}", REFLEV, i)
                below = K.str_(w, f"{ct} {lv} {el} CI entirely below 0.90", REFLEV, i, "ci_entirely_below_090")
                K.claim(w, f"{ct} {lv} {el} flag = (ci_hi < 0.90)", (below == "True") == (float(R.ci_hi.iloc[i]) < 0.90),
                        f"{below}, ci_hi {R.ci_hi.iloc[i]:.6f}")
                cells.append(f"**{s}**" if below == "True" else s)
            ic, iz = one(R, copy_type=ct, level=lv, g_s2="s2_full", element="Cu"), one(R, copy_type=ct, level=lv,
                                                                                       g_s2="s2_full", element="Zn")
            fc = K.num(w, f"{ct} {lv} inside share (Cu rows)", REFLEV, [ic], "frac_inside_real_1_99", "value", "pct1")
            fz = K.num(w, f"{ct} {lv} inside share (Zn rows)", REFLEV, [iz], "frac_inside_real_1_99", "value", "pct1")
            K.claim(w, f"{ct} {lv} inside share equal for Cu and Zn copies",
                    float(R.frac_inside_real_1_99.iloc[ic]) == float(R.frac_inside_real_1_99.iloc[iz]), f"{fc} / {fz}")
            cells.append(fc)
            t.row(cells)
    t.group("Lobell transfer (4 soils)")
    for L_ in FF.LEVELS:
        cells = [f"{L_} vol%"]
        for el in EL:
            ii = np.array([one(R, copy_type="lobell", level=f"s{s}v{L_}", g_s2="s2_full", element=el) for s in (1, 2, 3, 4)])
            lo = K.num(w, f"lobell {L_} {el} min over 4 soils", REFLEV, ii, "coverage", "min")
            hi = K.num(w, f"lobell {L_} {el} max over 4 soils", REFLEV, ii, "coverage", "max")
            nb = K.num(w, f"lobell {L_} {el} soils with CI entirely below 0.90", REFLEV, ii, "ci_entirely_below_090",
                       "count_true", "int")
            K.claim(w, f"lobell {L_} {el} count = soils with ci_hi < 0.90", int(nb) == int((R.ci_hi.iloc[ii] < 0.90).sum()),
                    f"{nb}")
            cells.append(f"{lo}–{hi} ({nb}/4)")
        ii = np.array([one(R, copy_type="lobell", level=f"s{s}v{L_}", g_s2="s2_full", element="Cu") for s in (1, 2, 3, 4)])
        jj = np.array([one(R, copy_type="lobell", level=f"s{s}v{L_}", g_s2="s2_full", element="Zn") for s in (1, 2, 3, 4)])
        lo = K.num(w, f"lobell {L_} inside min over 4 soils", REFLEV, ii, "frac_inside_real_1_99", "min", "pct1")
        hi = K.num(w, f"lobell {L_} inside max over 4 soils", REFLEV, ii, "frac_inside_real_1_99", "max", "pct1")
        K.claim(w, f"lobell {L_} inside equal for Cu and Zn copies", np.array_equal(R.frac_inside_real_1_99.iloc[ii].values,
                                                                                    R.frac_inside_real_1_99.iloc[jj].values), "")
        cells.append(f"{lo}–{hi}")
        t.row(cells)
    full = rows_of(R, g_s2="s2_full")
    nmin = K.num(w, "n full-mask (min)", REFLEV, full, "n", "min", "intc")
    nmax = K.num(w, "n full-mask (max)", REFLEV, full, "n", "max", "intc")
    K.claim(w, "n is the same in every full-mask row", nmin == nmax, nmin)
    rep = K.num(w, "repeats", REFLEV, full, "n_repeats", "max", "int")
    one_px = rows_of(R, g_s2="s2_1px")
    p_lo = K.num(w, "one-pixel coverage min (54 rows)", REFLEV, one_px, "coverage", "min")
    p_hi = K.num(w, "one-pixel coverage max (54 rows)", REFLEV, one_px, "coverage", "max")
    K.claim(w, "54 one-pixel rows, 54 full-mask rows", len(one_px) == 54 and len(full) == 54, f"{len(one_px)}, {len(full)}")
    t.notes = [
        f"MARMIT m1–m7 and Kubelka–Munk k1–k4: coverage with Clopper–Pearson 95% interval (mean of the per-repeat bounds "
        f"over {rep} repeats; n = {nmin} plots per repeat); bold: interval entirely below 0.90. Lobell: transfer copies "
        "for each of the 4 laboratory soils at the stated moisture; range (min–max) over the 4 soils and, in brackets, the "
        "number of soils whose interval lies entirely below 0.90. Inside = share of copies whose I_S2 lies inside the 1–99% "
        "range of the real plots (the same copies for Cu and Zn; Lobell: range over the 4 soils). One-pixel coverage is "
        f"{p_lo}–{p_hi} at every level (Table S-ref). Post hoc, descriptive."]
    return t


def build_sref(K: Checks):
    w = "S-ref"
    R = load(REFLEV)
    t = Table("S-ref", "Table S-ref: reference coverage by moisture level, both S2 groups",
              "TABLE S-ref. Coverage of σ̂-scaled CV+ (reference) 90% intervals by moisture model, level, S2 group and "
              "element", ["Copies", "Level", "S2 group", "Element", "n", "Coverage [95% CI]", "Median width\\\\(mg/kg)",
                          "Median σ̂", "Inside (%)"], 7.16, ["l", "l", "l", "l", "r", "c", "r", "r", "r"], tabcolsep=4.0,
              longtable=True)
    CT = {"marmit": "MARMIT", "km": "Kubelka–Munk", "lobell": "Lobell transfer"}
    for i in range(len(R)):
        r = R.iloc[i]
        s = ci(K, w, f"row {i}", REFLEV, i)
        below = K.str_(w, f"row {i} CI entirely below 0.90", REFLEV, i, "ci_entirely_below_090")
        lv = str(r.level)
        lvs = f"soil {lv[1]}, {lv.split('v')[1]} vol%" if r.copy_type == "lobell" else lv
        t.row([CT[r.copy_type], lvs, GNAME[r.g_s2], r.element, K.num(w, f"row {i} n", REFLEV, [i], "n", "value", "intc"),
               f"**{s}**" if below == "True" else s,
               K.num(w, f"row {i} median width", REFLEV, [i], "median_width_mgkg"),
               K.num(w, f"row {i} median sigma-hat", REFLEV, [i], "median_sigma_hat"),
               K.num(w, f"row {i} inside", REFLEV, [i], "frac_inside_real_1_99", "value", "pct1")])
    K.claim(w, "108 rows", len(R) == 108, f"{len(R)}")
    nb = int(R.ci_entirely_below_090.astype(bool).sum())
    K.claim(w, "35 rows with CI entirely below 0.90, all full-mask", nb == 35 and
            set(R.g_s2[R.ci_entirely_below_090.astype(bool)]) == {"s2_full"}, f"{nb}")
    t.notes = ["Coverage and Clopper–Pearson 95% bounds, median width and median σ̂ (log scale) are means over 3 repeats; "
               "n = plots per repeat. Bold: interval entirely below 0.90 (35 of 108 rows, all full-mask). Inside = share "
               "of copies whose I_S2 lies inside the 1–99% range of the real plots. The reference is calibrated on "
               "as-observed plots only. Post hoc, descriptive."]
    return t


def build_t6(K: Checks):
    w = "T-VI"
    D = load(CONDCOV)
    A = load(f"{BINS}/table_A_ci_below_090.csv")
    t = Table("T-VI", "Table VI: most uncertain real plots",
              "TABLE VI. Coverage of 90% intervals on the most uncertain fifth of the unwetted plots (highest σ̂ quintile): "
              "plain CV+, σ̂-scaled CV+ (reference), worst-state calibration (A7a) and spread-scaled calibration (A7b)",
              ["Element, S2 group", "n", "Plain CV+", "Reference", "A7a", "A7b"], 7.16, ["l", "r", "c", "c", "c", "c"],
              tabcolsep=4.0)
    nshown = {}
    for el in EL:
        for g in GROUPS:
            ii = {m: one(D, by="sigma_hat", element=el, g_s2=g, method=m, quintile=5) for m in ("cvplus", "ref", "A7a", "A7b")}
            nn = [float(D.n_plots_mean.iloc[i]) for i in ii.values()]
            K.claim(w, f"{el} {g}: same n for the 4 methods", max(nn) - min(nn) == 0, f"{nn}")
            n = K.num(w, f"{el} {g} mean n", CONDCOV, [ii["cvplus"]], "n_plots_mean", "value", "f0")
            nshown[(el, g)] = n
            t.row([f"{el}, {GNAME[g]}", n] + [ci(K, w, f"{el} {g} {m}", CONDCOV, ii[m], "coverage", "cp95_lo", "cp95_hi")
                                               for m in ("cvplus", "ref", "A7a", "A7b")])
    e = {el: K.num(w, f"{el} σ̂ lower edge of quintile 5", f"{BINS}/table_A_ci_below_090.csv",
                   [rows_of(A, element=el, binning="sigma-hat", quintile=5)[0]], "edge_low") for el in EL}
    K.text(w, "computed per repeat and held-out-soil fold, then averaged", CONDCOV_REP,
           "Coverage and Clopper-Pearson 95% bounds are computed per repeat and held-out-soil fold, then averaged")
    t.notes = [
        "Coverage with Clopper–Pearson 95% interval, computed per repeat and held-out-soil calibration set and then "
        "averaged (3 repeats × 4 sets); n = mean number of plots in the bin per repeat and set. Quintile edges of σ̂ are "
        f"global per element (σ̂ above {e['Cu']} for Cu and {e['Zn']} for Zn), so bin sizes differ between S2 groups: the "
        f"one-pixel bins hold about {nshown[('Cu', 's2_1px')]} (Cu) and {nshown[('Zn', 's2_1px')]} (Zn) plots, and the "
        "Zn one-pixel bin is too small to interpret. Post hoc, descriptive. All 156 bins (σ̂ and predicted-value "
        "quintiles) and the lists of bins below 0.90 are in Table S-cond."]
    return t


def build_scond(K: Checks):
    w = "S-cond"
    D = load(CONDCOV)
    A = load(f"{BINS}/table_A_ci_below_090.csv")
    Bt = load(f"{BINS}/table_B_point_below_ci_includes_090.csv")
    BIN = {"sigma_hat": "σ̂", "predicted": "prediction"}
    BIN_AB = {"sigma_hat": "sigma-hat", "predicted": "predicted value"}
    t = Table("S-cond", "Table S-cond: conditional coverage, all bins",
              "TABLE S-cond. Coverage of 90% intervals on the unwetted plots by quintile of σ̂ and of the prediction, per "
              "element, S2 group and method: plain CV+, σ̂-scaled CV+ (reference), worst-state calibration (A7a), "
              "spread-scaled calibration (A7b)",
              ["Binning", "Element", "S2 group", "Method", "Quintile", "n mean (min–max)", "Coverage [95% CI]",
               "Median width\\\\(mg/kg)", "List"], 7.16, ["l", "l", "l", "l", "c", "r", "c", "r", "c"], tabcolsep=4.0,
              longtable=True)
    na = nb = 0
    for i in range(len(D)):
        r = D.iloc[i]
        key = dict(method=r.method, element=r.element, S2_group=r.g_s2, binning=BIN_AB[r.by], quintile=int(r.quintile))
        ia, ib = rows_of(A, **key), rows_of(Bt, **key)
        lst = "A" if len(ia) else ("B" if len(ib) else "")
        for tab, src, jj in (("A", f"{BINS}/table_A_ci_below_090.csv", ia), ("B", f"{BINS}/table_B_point_below_ci_includes_090.csv", ib)):
            if len(jj):
                a = compute(src, [int(jj[0])], "coverage", "value")
                K.claim(w, f"row {i}: Table {tab} coverage equals the condcov row", abs(a - float(r.coverage)) <= TOL,
                        f"|diff| {abs(a - float(r.coverage)):.1e}")
        na += len(ia) > 0
        nb += len(ib) > 0
        if r.n_plots_mean > 0:
            cov = ci(K, w, f"row {i}", CONDCOV, i, "coverage", "cp95_lo", "cp95_hi")
            wd = K.num(w, f"row {i} median width", CONDCOV, [i], "median_width_mgkg")
        else:
            cov, wd = "empty bin", "—"
        nmean = K.num(w, f"row {i} n mean", CONDCOV, [i], "n_plots_mean", "value", "f1")
        nmin = K.num(w, f"row {i} n min", CONDCOV, [i], "n_min", "value", "int")
        nmax = K.num(w, f"row {i} n max", CONDCOV, [i], "n_max", "value", "int")
        t.row([BIN[r.by], r.element, GNAME[r.g_s2], CODE[r.method], str(int(r.quintile)), f"{nmean} ({nmin}–{nmax})", cov,
               wd, lst])
    K.claim(w, "156 bins; Table A 5 rows, Table B 31 rows all matched", len(D) == 156 and na == len(A) == 5 and nb == len(Bt) == 31,
            f"{len(D)} bins, A {na}/{len(A)}, B {nb}/{len(Bt)}")
    t.notes = ["Coverage with Clopper–Pearson 95% interval, means over 3 repeats × 4 held-out-soil calibration sets; n = "
               "plots per repeat and set. Quintile edges are global per element, so bin sizes differ between S2 groups. "
               "List A: interval entirely below 0.90 (5 bins); list B: point below 0.90, interval includes 0.90 (31 bins). "
               "An empty bin: the lowest predicted-value quintile of one-pixel Zn lies below every one-pixel Zn prediction. "
               "Post hoc, descriptive."]
    return t


def item_tables(out: Path):
    tdir = out
    docs_t = ROOT / DOCS / "tables"
    res = {}
    files = {"T-I": "T-I_accuracy", "T-II": "T-II_coverage_moisture", "T-V": "T-V_reference_by_level",
             "T-VI": "T-VI_most_uncertain", "S-ref": "S-ref_reference_by_level_full", "S-cond": "S-cond_conditional_coverage"}
    builders = {"T-I": build_t1, "T-II": build_t2, "T-V": build_t5, "T-VI": build_t6, "S-ref": build_sref, "S-cond": build_scond}
    built = {}
    for tid, b in builders.items():
        K = Checks()
        t = b(K)
        stats = K.write(tdir / f"checks_{files[tid]}.csv")
        wc = t.width_check()
        if not wc["fits"]:
            stop(f"{tid}: estimated width {wc['estimated_width_pt']} pt > {wc['limit_pt']} pt")
        alltext = " ".join([t.caption] + t.cols + t.notes + [c for bb in t.body if bb[0] in ("row", "header") for c in bb[1]]
                           + [bb[1] for bb in t.body if bb[0] == "group"])
        hits = banned_hits(alltext)
        if hits:
            stop(f"{tid}: banned terms {hits}")
        built[tid] = t
        n_rows = sum(1 for bb in t.body if bb[0] == "row")
        srcs = sorted(set(r["source_file"] for r in K.rows if r["source_file"] != "(derived)"))
        res[tid] = {"file": files[tid], "rows": n_rows, "sources": srcs, **stats, "width": wc}
    for tid, t in built.items():
        write_new(tdir / f"{files[tid]}.tex", t.to_tex())
        write_new(tdir / f"{files[tid]}.md", t.to_md())
    for tid in built:
        copy_new(tdir / f"{files[tid]}.tex", docs_t / f"{files[tid]}.tex")
    (tdir / "tables_summary.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    summ = "; ".join(f"{k} {v['rows']} rows max|diff| {v['max_abs_diff']:.1e}" for k, v in res.items())
    return {"tables": res, "summary": f"tables: {summ}; widths fit (estimate); banned terms 0"}


# ============================================================================ item report
V1 = f"{DOCS}/PAPER_REPORT.md"
V2 = f"{DOCS}/PAPER_REPORT_v2.md"


def git_blob_sha(path):
    b = subprocess.run(["git", "show", f"HEAD:{path}"], cwd=ROOT, capture_output=True).stdout
    return hashlib.sha256(b).hexdigest()


def abstract_of(text):
    lines = text.splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.startswith("**Abstract"))
    ab = []
    for ln in lines[i + 1:]:
        if ln.startswith(">"):
            ab.append(ln.lstrip("> ").strip())
        elif ab:
            break
    return " ".join(ab)


def item_report(out: Path):
    K = Checks()
    v2 = (ROOT / V2).read_text(encoding="utf-8")
    v1 = (ROOT / V1).read_text(encoding="utf-8")
    # v1 files unchanged
    unchanged = {}
    for p in (V1, f"{DOCS}/figure_captions.md", f"{DOCS}/02_claims_matrix.md", f"{DOCS}/03_gaps.md"):
        unchanged[p] = hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == git_blob_sha(p)
    if not all(unchanged.values()):
        stop(f"v1 files changed: {unchanged}")
    ab1, ab2 = abstract_of(v1), abstract_of(v2)
    wc1, wc2 = len(ab1.split()), len(ab2.split())
    if wc1 != 243 or not 150 <= wc2 <= 250:
        stop(f"abstract words v1 {wc1} (expected 243), v2 {wc2} (must be 150–250)")
    M = load(METRICS)
    T = load(MT2)
    D = load(CONDCOV)
    R = load(REFLEV)
    B = "Model B (used in all moisture analyses)"
    w = "abstract"
    for el in EL:
        K.num(w, f"R2 {el}", METRICS, [one(M, row=B, element=el, subset="all")], "R2_mean")
    K.num(w, "plots", METRICS, [one(M, row=B, element="Cu", subset="all")], "n", "value", "intc")
    K.text(w, "one-pixel = at most 2 S2 soil pixels", DATA_PY, 'return self.n_soil["s2"] <= 2')
    for el in EL:
        K.num(w, f"plain CV+ top-σ̂ quintile {el} full-mask", CONDCOV,
              [one(D, by="sigma_hat", element=el, g_s2="s2_full", method="cvplus", quintile=5)], "coverage", "value", "f2")
    K.num(w, "lowest full-mask coverage (0.79)", REFLEV, rows_of(R, g_s2="s2_full"), "coverage", "min", "f2")
    for el in EL:
        K.num(w, f"A7a width {el} full-mask", MT2, [one(T, Element=el, **{"S2 group": "S2 full-mask", "Method": "A7a"})],
              "_w_ref_ho", "value", "f2")
    Bd = load(BUDGET)
    for el in EL:
        for rk in ("sigma", "random"):
            K.num(w, f"budget {el} {rk} share removed", BUDGET, [one(Bd, element=el, repeat="mean", ranking=rk, k=0.2)],
                  "remaining_mean", "value", "om_pct0")
    # ---- 2.3 item 3 (most uncertain plots)
    w = "2.3 item 3"
    for el, g in (("Cu", "s2_full"), ("Zn", "s2_full"), ("Cu", "s2_1px")):
        for m in ("ref", "cvplus"):
            ci(K, w, f"{el} {g} {m}", CONDCOV, one(D, by="sigma_hat", element=el, g_s2=g, method=m, quintile=5), "coverage",
               "cp95_lo", "cp95_hi")
    for el in EL:
        K.num(w, f"n {el} one-pixel top bin", CONDCOV, [one(D, by="sigma_hat", element=el, g_s2="s2_1px", method="ref",
                                                          quintile=5)], "n_plots_mean", "value", "f0")
    # ---- R2b and R2 / 2.8 additions (table_mt2)
    w = "R2b"

    def mt2(el, g, m):
        return one(T, Element=el, **{"S2 group": FF.S2_NAME[g], "Method": MT2_NAME[m]})
    for el in EL:
        K.num(w, f"M1 IS ratio full-mask {el}", MT2, [mt2(el, "s2_full", "M1_IS2_W")], "_is_ref_ho", "value", "f2")
        K.num(w, f"M1 IS ratio one-pixel {el}", MT2, [mt2(el, "s2_1px", "M1_IS2_W")], "_is_ref_ho", "value", "f2")
        K.num(w, f"M1 width one-pixel {el}", MT2, [mt2(el, "s2_1px", "M1_IS2_W")], "_w_ref_ho", "value", "f2")
        K.num(w, f"A7b IS ratio one-pixel {el}", MT2, [mt2(el, "s2_1px", "A7b")], "_is_ref_ho", "value", "f2")
        K.num(w, f"registered M1 as observed one-pixel {el}", MT2, [mt2(el, "s2_1px", "M1_IP_reg")], "_obs")
    K.num(w, "M1 width full-mask Zn", MT2, [mt2("Zn", "s2_full", "M1_IS2_W")], "_w_ref_ho", "value", "f2")
    CS = load(CELLSUM)
    for el, g, m in (("Cu", "s2_full", "M1_IS2_W"), ("Zn", "s2_full", "M1_IS2_W"), ("Zn", "s2_1px", "M1_IS2_W")):
        i = one(CS, method=m, element=el, g_s2=g)
        K.num(w, f"{m} {el} {g} as observed min", CELLSUM, [i], "obs_cov_min")
        K.num(w, f"{m} {el} {g} as observed max", CELLSUM, [i], "obs_cov_max")
    for m, g in (("A7b", "s2_1px"), ("A7a", "s2_full")):          # one range over Cu and Zn
        ii = [one(CS, method=m, element=el, g_s2=g) for el in EL]
        K.num(w, f"{m} {g} as observed min over Cu, Zn", CELLSUM, ii, "obs_cov_min", "min")
        K.num(w, f"{m} {g} as observed max over Cu, Zn", CELLSUM, ii, "obs_cov_max", "max")
    one_px_m1 = [mt2(el, "s2_1px", "M1_IS2_W") for el in EL]
    K.num(w, "M1 one-pixel held-out min over Cu, Zn", MT2, one_px_m1, "_ho_min", "min")
    K.num(w, "M1 one-pixel held-out max over Cu, Zn", MT2, one_px_m1, "_ho_max", "max")
    a7b1 = [mt2(el, "s2_1px", "A7b") for el in EL]
    K.num(w, "A7b one-pixel held-out min", MT2, a7b1, "_ho_min", "min")
    K.num(w, "A7b one-pixel held-out max", MT2, a7b1, "_ho_max", "max")
    fullrows = [mt2(el, "s2_full", m) for el in EL for m in ("cvplus", "M1_IS2_W", "M1_IP_reg", "A7a", "A7b")]
    K.num(w, "full-mask IS ratio min (held-out, all methods but the reference)", MT2, fullrows, "_is_ref_ho", "min", "f2")
    K.num(w, "full-mask IS ratio max", MT2, fullrows, "_is_ref_ho", "max", "f2")
    P3 = load(f"{OLD_MF3}/plotted_values.csv")
    dev = P3[P3.quantity == "coverage mean over 4 held-out folds"].assign(d=lambda x: (x.value - 0.9).abs()).groupby("series").d.mean()
    K.claim(w, "M1 lies closest to 0.90 on the wet copies of Fig. 3 (mean |coverage - 0.90| over 16 points)",
            dev.idxmin() == "M1_IS2_W", "; ".join(f"{k} {v:.4f}" for k, v in dev.items()))
    w = "R2 / 2.8"
    for lv in ("k3", "k4"):
        ci(K, w, f"K-M {lv} Cu full-mask", REFLEV, one(R, copy_type="km", level=lv, g_s2="s2_full", element="Cu"))
    a7a_ho = [mt2(el, g, "A7a") for el in EL for g in GROUPS]
    K.num(w, "A7a held-out min over all cells", MT2, a7a_ho, "_ho_min", "min")
    K.num(w, "A7a held-out max over all cells", MT2, a7a_ho, "_ho_max", "max")
    a7b_full = [mt2(el, "s2_full", "A7b") for el in EL]
    K.num(w, "A7b full-mask held-out min", MT2, a7b_full, "_ho_min", "min")
    K.num(w, "A7b full-mask held-out max", MT2, a7b_full, "_ho_max", "max")
    w = "R4 / j / k"
    FU = load(FLAGS_FU)
    ref = FU[FU.method == "ref"]
    piv = ref.pivot_table(index=["element", "g_s2", "copy_type"], columns="split", values="coverage")
    nhi = int((piv.flagged > piv.unflagged).sum())
    K.claim(w, "unflagged covered less often than flagged (reference) in 10 of 12 cells", nhi == 10 and len(piv) == 12,
            f"{nhi} of {len(piv)}")
    for lv in ("s3v9", "s3v16"):
        K.num(w, f"Zn full-mask {lv}", REFLEV, [one(R, copy_type="lobell", level=lv, g_s2="s2_full", element="Zn")], "coverage")
    S = load(SHIFT)
    sh = rows_of(S, quantity="I_S2", g_s2="s2_full")
    K.num(w, "full-mask wet copies outside the real I_S2 range, min (%)", SHIFT, sh, "frac_outside_real_1_99", "min", "pct0")
    K.num(w, "full-mask wet copies outside the real I_S2 range, max (%)", SHIFT, sh, "frac_outside_real_1_99", "max", "pct0")
    # numbers shown in v2 must occur in v2
    Dk = K.recheck()
    miss = [(r["where"], r.label, r.shown) for _, r in Dk[Dk.kind == "num"].iterrows() if r.shown not in v2]
    stats = K.write(out / "report_checks.csv")
    if miss:
        stop(f"numbers not found in PAPER_REPORT_v2.md: {miss}")
    # banned terms in the new text: abstract and the R2b subsection
    r2b = v2[v2.index("### R2b."):v2.index("### R3.")]
    hits = {"abstract": banned_hits(ab2), "R2b": banned_hits(re.sub(r"\[source:[^\]]*\]", "", r2b))}
    if any(hits.values()):
        stop(f"banned terms in new text: {hits}")
    diff = "".join(difflib.unified_diff(v1.splitlines(True), v2.splitlines(True), "PAPER_REPORT.md", "PAPER_REPORT_v2.md"))
    (out / "v1_to_v2.diff").write_text(diff, encoding="utf-8")
    (out / "abstract_v2.txt").write_text(ab2 + f"\n\n{wc2} words (whitespace tokens; v1 {wc1})\n", encoding="utf-8")
    info = {"abstract_words_v1": wc1, "abstract_words_v2": wc2, "v1_unchanged": unchanged, "banned_terms": hits,
            "diff_lines": diff.count("\n"), **stats}
    return {"checks": info, "summary": f"report v2: abstract {wc2} words (v1 {wc1}); {stats['n_checks']} checks, max |diff| "
                                       f"{stats['max_abs_diff']:.1e}; v1 files unchanged; banned terms 0"}


ITEMS = {"mf4": item_mf4, "captions": item_captions, "tables": item_tables, "report": item_report}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--item", choices=list(ITEMS), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true", help="debugging: write to --out only, never to docs/")
    a = ap.parse_args()
    global DRY
    DRY = a.dry_run
    t0 = time.time()
    out = Path(a.out)
    if not re.search(r"close[/\\]\d{8}_\d{6}[/\\]" + a.item + r"$", out.as_posix()):
        stop(f"--out must be results/v0.14/close/<YYYYmmdd_HHMMSS>/{a.item}")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        stop(f"{out} is not empty; outputs are never overwritten")
    shutil.copy2(__file__, out / Path(__file__).name)
    res = ITEMS[a.item](out)
    from run_conformal import git_info
    meta = {"item": a.item, "args": vars(a), **git_info(ROOT), "seconds": round(time.time() - t0, 1),
            "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), **res}
    (out / "meta.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    try:
        shown = out.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        shown = str(out)
    (out / "run_summary.txt").write_text(res["summary"] + f" | {shown}", encoding="utf-8")
    print(res["summary"], "|", out, f"| {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
