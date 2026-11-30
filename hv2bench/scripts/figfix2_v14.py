#!/usr/bin/env python
"""v0.14-figfix2 (30 Nov 2026): label fixes for the main-text Figs. 1, 2, 3, 4. PLOTTING ONLY.
No refit, no new analysis, no bootstrap, no new prediction, no new moisture copy. Earlier outputs are never edited.

    python figfix2_v14.py --fig mf1|mf2|mf3|mf4 --out results/v0.14/figfix2/<block timestamp>/<fig>

Method (as touchup_v14.py): the code of the CURRENT render is taken unchanged (figfix_v14.fig_mf1 + the touchup_v14 box
replacements; figfix_v14.fig_mf2; figfix_v14.fig_mf3 with the touchup legend names; close_v14.item_mf4) and the brief's
edits are applied as exact source-text replacements (each must occur exactly once, else STOP).
  1. A reference render of the current code (temporary folder) must reproduce the saved PNG of the figure it replaces
     (sha256; informative if not) and its plotted values.
  2. The new render re-runs the source value check of the original code (max |diff| <= 1e-12 or STOP before any file).
  3. plotted_values.csv of the new render = that of the replaced figure (same rows, sources, values; Fig. 1: the text
     rows listed in MF1_PV_REMOVED / MF1_PV_ADDED are the only difference, because the box text changes).
  4. Layout reference vs new: figure size, axes positions, every line / collection / patch / legend handle (colour, marker,
     size, edge, line style, data) and every text (string, position, size) identical, except the listed changes.
  5. save_and_check of figfix_v14: fonts >= 8 pt, no text outside the figure, white PNG edge, 600 dpi.
The edits per figure are in EDITS (brief of 30 Nov 2026).
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import inspect
import json
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))
import close_v14 as CL  # noqa: E402  (code of the current Fig. 4; not modified)
import figfix_v14 as FF  # noqa: E402  (code of the current Figs. 1-3; not modified)
import touchup_v14 as TU  # noqa: E402  (method-name replacements of the current Figs. 1 and 3; not modified)

TOL = 1e-12
stop = FF.stop
OLD = {  # folder of the figure each new render replaces (docs/paper_report/figures/FIGURES.md)
    "mf1": "results/v0.14/touchup/20261126_151557/mf1",
    "mf2": "results/v0.14/figfix/20261125_104258/mf2",
    "mf3": "results/v0.14/touchup/20261126_151557/mf3",
    "mf4": "results/v0.14/close/20261126_111053/mf4",
}
NAME = {"mf1": "fig_mf1_overview", "mf2": "fig_mf2_spectra", "mf3": "fig_mf3_hero", "mf4": "fig_mf4_tradeoff"}

# ---------------------------------------------------------------- edits (old source text, new source text)
MF1_SRC = [
    ('        ("Model B", ["15-model", "benchmark,", "grouped 5-fold", "× 3 repeats", "B = in-fold", "search minus",\n'
     '                     "30 audit bands;", "fixed for all", "moisture", "analyses"]),',
     '        ("Analysis model", ["15-configuration", "benchmark,", "grouped 5-fold", "× 3 repeats", "in-fold Hype-",\n'
     '                            "Spectral, 180", "PRISMA bands;", "fixed for all", "moisture", "analyses"]),'),
    ('"Model B": {4}', '"Analysis model": {4}'),
    # ledger: the audit-band text is no longer drawn; the new box text is checked on its source lines instead
    ('("5 folds × 3 repeats", 47), ("30 low-signal bands on the audit", 27)):',
     '("5 folds × 3 repeats", 47), ("180 PRISMA bands", 59)):'),
    ('    L.add("Model B", "15 models", None, "rows of the Phase-0 table", 15, PHASE0, [], "", "nrows")\n',
     '    L.add("Model B", "15 models", None, "rows of the Phase-0 table", 15, PHASE0, [], "", "nrows")\n'
     '    L.add("Analysis model", "text", None, "box text", "in-fold Hype-Spectral pipeline, 180 PRISMA bands",\n'
     '          "docs/paper_report/PAPER_REPORT_v3.md", [85], "", "text")\n'),
]
MF1_TIMELINE = ("12 Nov", "model B, coverage\nunder moisture", "analysis model,\ncoverage under\nmoisture")
MF1_TEXTS = {  # drawn text old -> new (Model B box and the 12 Nov timeline label)
    "Model B": "Analysis model", "15-model": "15-configuration", "B = in-fold": "in-fold Hype-",
    "search minus": "Spectral, 180", "30 audit bands;": "PRISMA bands;",
    "12 Nov\nmodel B, coverage\nunder moisture": "12 Nov\nanalysis model,\ncoverage under\nmoisture"}
MF1_PV_REMOVED = [("Data/Model B", "30 low-signal bands on the audit")]
MF1_PV_ADDED = [("Data/Model B", "180 PRISMA bands"), ("Analysis model", "in-fold Hype-Spectral pipeline, 180 PRISMA bands")]

MF2_SRC = [('axd.set_xlabel("Soil moisture of the measured wet spectrum (SMC, vol%)")',
            'axd.set_xlabel("Volumetric moisture of the measured wet spectrum (vol%)")')]
MF2_TEXTS = {"Soil moisture of the measured wet spectrum (SMC, vol%)": "Volumetric moisture of the measured wet spectrum (vol%)"}

MF3_SRC = [('ax0.set_ylabel("90% coverage")', 'ax0.set_ylabel("Coverage of 90% intervals")')]
MF3_TEXTS = {"90% coverage": "Coverage of 90% intervals"}

MF4_SRC = [
    ("    # ---- draw: every point at its true value; M1 on top, smaller, white edge on filled markers\n",
     "    # ---- draw: every point at its true value; M1 on top (v0.14-figfix2: same marker size and edge as the others)\n"),
    ("    MS, MS_M1 = 5.0, 4.0                       # M1 = 80% of the others' marker size\n",
     "    MS, MS_M1 = 5.0, 5.0                       # v0.14-figfix2: M1 at the same marker size as the others\n"),
    ('                    if is_m1 and filled:\n                        kw.update(mec="white", mew=0.8)\n', ""),
    # the range-bar caps take the marker edge width: keep the full-mask M1 caps at 0.8 pt as before (bars unchanged)
    ("                    if is_m1:\n                        for b in eb[2]:\n                            b.set_linestyle((0, (2.0, 1.2)))\n",
     "                    if is_m1:\n                        for b in eb[2]:\n                            b.set_linestyle((0, (2.0, 1.2)))\n"
     "                        if filled:\n                            for cp in eb[1]:\n"
     "                                cp.set_markeredgewidth(0.8)   # figfix2: caps as before\n"),
    ('f"M-F4 close: no display shift (drawn = value, max |diff| {pos_max:.1e}); M1 on top, 80% size, white "\n'
     '                       f"edge; ref',
     'f"M-F4 figfix2: no display shift (drawn = value, max |diff| {pos_max:.1e}); M1 on top, same marker size "\n'
     '                       f"and edge as the others; ref'),
]
MF4_TEXTS = {}
SEARCH = ("Model B", "model B", "B =", "audit")


def sha(p: Path):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def patched(func, edits, extra_globals=None):
    src = inspect.getsource(func)
    for old, new in edits:
        if src.count(old) != 1:
            stop(f"{func.__name__}: source text found {src.count(old)} times (need 1): {old[:70]!r}")
        src = src.replace(old, new)
    g = dict(func.__globals__)
    g.update(extra_globals or {})
    exec(compile(src, f"{func.__name__}_figfix2", "exec"), g)
    return g[func.__name__], src, g


def current_and_new(which):
    """(reference function = code of the current render, new function, reference source, new source)."""
    if which == "mf1":
        ref_fn, ref_src = TU.fig_mf1_renamed()          # current Fig. 1 = figfix fig_mf1 + touchup box names
        tl = [(d, t, tg) for d, t, tg in FF.TIMELINE]
        k = [i for i, x in enumerate(tl) if x[0] == MF1_TIMELINE[0] and x[1] == MF1_TIMELINE[1]]
        if len(k) != 1:
            stop("timeline entry for 12 Nov not found once")
        tl[k[0]] = (tl[k[0]][0], MF1_TIMELINE[2], tl[k[0]][2])
        src = ref_src
        for old, new in MF1_SRC:
            if src.count(old) != 1:
                stop(f"fig_mf1: source text found {src.count(old)} times: {old[:70]!r}")
            src = src.replace(old, new)
        g = dict(FF.__dict__)
        g["TIMELINE"] = tl
        exec(compile(src, "fig_mf1_figfix2", "exec"), g)
        return ref_fn, g["fig_mf1"], ref_src, src
    if which == "mf2":
        fn, src, _ = patched(FF.fig_mf2, MF2_SRC)
        return FF.fig_mf2, fn, inspect.getsource(FF.fig_mf2), src
    if which == "mf3":
        style = {m: (c, mk, TU.NEW_LEG[m]) for m, (c, mk, _) in FF.STYLE.items()}   # touchup legend names
        ref_fn, ref_src, _ = patched(FF.fig_mf3, [], {"STYLE": style})
        fn, src, _ = patched(FF.fig_mf3, MF3_SRC, {"STYLE": style})
        return ref_fn, fn, ref_src, src
    fn, src, _ = patched(CL.item_mf4, MF4_SRC)
    return CL.item_mf4, fn, inspect.getsource(CL.item_mf4), src


# ---------------------------------------------------------------- layout capture
CAP = {}


def capture(fig):
    from matplotlib.collections import Collection
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    fig.canvas.draw()
    r12 = lambda a: tuple(None if np.isnan(v) else v for v in np.round(np.asarray(a, float).ravel(), 12).tolist())  # noqa: E731
    axes = [list(np.round(a.get_position().bounds, 12)) for a in fig.axes]
    arts = []
    for ai, a in enumerate(fig.axes):
        for ar in a.get_children():
            if isinstance(ar, Line2D):
                arts.append({"kind": "line", "ax": ai, "color": str(ar.get_color()), "marker": str(ar.get_marker()),
                             "ms": float(ar.get_markersize()), "mfc": str(ar.get_markerfacecolor()),
                             "mec": str(ar.get_markeredgecolor()), "mew": float(ar.get_markeredgewidth()),
                             "ls": str(ar.get_linestyle()), "lw": float(ar.get_linewidth()), "z": ar.get_zorder(),
                             "xy": r12(ar.get_xydata())})
            elif isinstance(ar, Collection):
                segs = ar.get_segments() if hasattr(ar, "get_segments") else []
                arts.append({"kind": "collection", "ax": ai, "fc": r12(ar.get_facecolor()), "ec": r12(ar.get_edgecolor()),
                             "lw": r12(ar.get_linewidth()), "ls": str(ar.get_linestyle()), "z": ar.get_zorder(),
                             "segs": tuple(r12(s) for s in segs),
                             "paths": tuple(r12(p.vertices) for p in ar.get_paths()) if not segs else ()})
            elif isinstance(ar, Patch) and ar is not a.patch:
                arts.append({"kind": "patch", "ax": ai, "fc": str(ar.get_facecolor()), "ec": str(ar.get_edgecolor()),
                             "lw": float(ar.get_linewidth())})
    for lg in fig.legends + [a.get_legend() for a in fig.axes if a.get_legend() is not None]:
        for hd in lg.legend_handles:
            d = {"kind": "legend handle", "type": type(hd).__name__}
            for k in ("color", "marker", "markersize", "markerfacecolor", "markeredgecolor", "markeredgewidth",
                      "linestyle", "linewidth"):
                f = getattr(hd, f"get_{k}", None)
                if f is not None:
                    try:
                        v = f()
                        d[k] = float(v) if isinstance(v, (int, float, np.floating)) else str(v)
                    except Exception:  # noqa: BLE001
                        pass
            arts.append(d)
    texts = [(t.get_text(), tuple(np.round(t.get_position(), 9)), float(t.get_fontsize()), float(t.get_rotation()),
              t.get_fontweight()) for t in FF.drawn_texts(fig)]
    return {"size": list(fig.get_size_inches()), "axes": axes, "artists": arts, "texts": texts}


def render(fn, which, out: Path, tag):
    orig = FF.save_and_check

    def wrap(fig, o, name, width_in, L, extra_checks=None):
        CAP[(which, tag)] = capture(fig)
        return orig(fig, o, name, width_in, L, extra_checks)
    FF.save_and_check = wrap
    fn.__globals__["save_and_check"] = wrap
    try:
        return fn(out)
    finally:
        FF.save_and_check = orig
        fn.__globals__["save_and_check"] = orig


def pv_compare(new: pd.DataFrame, old: pd.DataFrame, which):
    """Rows, sources and values of plotted_values.csv: new vs the replaced figure."""
    keys = [c for c in old.columns if c not in ("value", "abs_diff")]
    removed = added = []
    if which == "mf1":
        isrem = old.apply(lambda r: (r.panel, str(r.value)) in MF1_PV_REMOVED, axis=1)
        isadd = new.apply(lambda r: (r.panel, str(r.value)) in MF1_PV_ADDED, axis=1)
        removed, added = old[isrem], new[isadd]
        if len(removed) != len(MF1_PV_REMOVED) or len(added) != len(MF1_PV_ADDED):
            stop(f"mf1 plotted values: {len(removed)} removed, {len(added)} added rows found")
        old, new = old[~isrem].reset_index(drop=True), new[~isadd].reset_index(drop=True)
    same_keys = len(new) == len(old) and new[keys].astype(str).equals(old[keys].astype(str))
    num_o = pd.to_numeric(old.value, errors="coerce")
    num_n = pd.to_numeric(new.value, errors="coerce")
    d = float(np.nanmax(np.abs(num_n - num_o))) if num_o.notna().any() else 0.0
    txt = new.value[num_o.isna()].astype(str).equals(old.value[num_o.isna()].astype(str))
    return same_keys and d <= TOL and txt and bool((num_n.isna() == num_o.isna()).all()), d, len(new), removed, added


def csv_equal(a_: pd.DataFrame, b_: pd.DataFrame, allow_cols=(), allow_rows=None):
    """Equal tables; columns in allow_cols may differ only on rows where allow_rows(row) is True."""
    if a_.shape != b_.shape or list(a_.columns) != list(b_.columns):
        return False, np.inf, 0
    nd = 0
    dmax = 0.0
    for c in a_.columns:
        ok_rows = a_.apply(allow_rows, axis=1) if (allow_rows is not None and c in allow_cols) else pd.Series(False, a_.index)
        if pd.api.types.is_numeric_dtype(a_[c]) and pd.api.types.is_numeric_dtype(b_[c]):
            dd = np.abs(a_[c].to_numpy(float) - b_[c].to_numpy(float))
            bad = ~((dd <= TOL) | (np.isnan(a_[c].to_numpy(float)) & np.isnan(b_[c].to_numpy(float))))
            if (~ok_rows).any():
                dmax = max(dmax, float(np.nanmax(dd[~ok_rows.to_numpy()])) if (~ok_rows).sum() else 0.0)
        else:
            bad = (a_[c].astype(str) != b_[c].astype(str)).to_numpy()
        bad = np.asarray(bad, bool) & ~ok_rows.to_numpy(bool)
        nd += int(bad.sum())
    return nd == 0, dmax, nd


def item(which, out: Path):
    old = ROOT / OLD[which]
    name = NAME[which]
    ref_fn, new_fn, ref_src, new_src = current_and_new(which)
    rows = []

    def chk(label, ok, detail, diff=0.0, hard=True):
        rows.append({"check": label, "ok": bool(ok), "detail": detail, "abs_diff": float(diff)})
        if hard and not ok:
            pd.DataFrame(rows).to_csv(out / "checks_failed.csv", index=False)
            stop(f"{which}: {label}: {detail}")

    with tempfile.TemporaryDirectory() as td:
        render(ref_fn, which, Path(td), "ref")
        ref_png = sha(Path(td) / f"{name}.png") == sha(old / f"{name}.png")
        ref_pdf_size = (Path(td) / f"{name}.pdf").stat().st_size
        ok_ref, d_ref, n_ref, _, _ = pv_compare(pd.read_csv(Path(td) / "plotted_values.csv"),
                                                pd.read_csv(old / "plotted_values.csv"), "ref")
    chk("reference render (current code) gives the plotted values of the replaced figure", ok_ref, f"{n_ref} rows", d_ref)
    chk("reference render (current code) reproduces the saved PNG byte for byte", ref_png,
        "sha256 equal" if ref_png else "differs (layout compared below instead)", hard=False)
    res = render(new_fn, which, out, "new")
    cn = res["checks"]
    A, B = CAP[(which, "ref")], CAP[(which, "new")]
    chk("value check vs sources (fresh re-read of every source file; figfix ledger)", cn["value_check_max_abs_diff"] <= TOL,
        f"{cn['value_check_rows']} values", cn["value_check_max_abs_diff"])
    ok, d, n, rem, add = pv_compare(pd.read_csv(out / "plotted_values.csv"), pd.read_csv(old / "plotted_values.csv"), which)
    det = f"{n} rows equal"
    if which == "mf1":
        det += (f"; removed (text no longer drawn): {list(rem.value)}; added (new box text, checked on its source line): "
                f"{[(r.value, r.source_file, r.source_rows) for r in add.itertuples()]}")
    chk("plotted values identical to the replaced figure (plotted_values.csv: rows, sources, columns, values)", ok, det, d)
    extra = {"mf1": ["prereg_tags.csv"], "mf2": ["caption_numbers.csv"], "mf3": ["caption_numbers.csv", "obs_bar_visibility.csv"],
             "mf4": ["caption_numbers.csv", "ref_consistency_check.csv", "same_data_check.csv", "drawn_positions.csv"]}[which]
    for f in extra:
        a_, b_ = pd.read_csv(old / f), pd.read_csv(out / f)
        if f == "drawn_positions.csv":   # marker size / edge of M1 change by design; positions must not
            e, dd, nd = csv_equal(a_, b_, ("marker_size", "marker_edge"), lambda r: r.method == "M1_IS2_W")
        else:
            e, dd, nd = csv_equal(a_, b_)
        chk(f"{f} equal to the replaced figure" + (" (M1 marker size/edge excepted)" if f == "drawn_positions.csv" else ""),
            e, f"{a_.shape}; {nd} differing cells", dd)
    co = json.loads((old / "checks.json").read_text())
    chk("figure size and PNG pixels equal to the replaced figure (600 dpi)",
        co["size_in"] == cn["size_in"] and co["png_px"] == cn["png_px"] and cn["png_px"] == cn["png_px_expected"],
        f"{cn['size_in']} in, {cn['png_px']} px")
    if "ylim" in co:
        chk("y limits equal", co["ylim"] == cn["ylim"], f"{cn['ylim']}")
    chk("layout checks: fonts >= 8 pt, no text outside the figure, white PNG edge (nothing clipped)", cn["layout_ok"],
        f"fonts<8 {cn['fonts_below_8pt']}; outside {cn['texts_outside_figure']}; non-white edge px {cn['png_edge_nonwhite_px']}")
    ax_d = float(np.max(np.abs(np.array(A["axes"]) - np.array(B["axes"])))) if A["axes"] else 0.0
    chk("axes positions identical (reference vs new)", len(A["axes"]) == len(B["axes"]) and ax_d <= TOL,
        f"{len(B['axes'])} axes", ax_d)
    # artists: identical, except M1 marker size / edge in Fig. 4
    diffs = []
    if len(A["artists"]) != len(B["artists"]):
        chk("same number of drawn artists", False, f"{len(A['artists'])} vs {len(B['artists'])}")
    for a, b in zip(A["artists"], B["artists"]):
        if a == b:
            continue
        ch = {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}
        diffs.append({"kind": a["kind"], "marker": a.get("marker"), "changed": ch})
    allowed = []
    if which == "mf4":
        teal = FF.STYLE["M1_IS2_W"][0].lower()
        for x in diffs:
            m1 = x["marker"] == "^" and set(x["changed"]) <= {"ms", "mec", "mew", "markersize", "markeredgecolor",
                                                               "markeredgewidth"}
            sz = all(v == (4.0, 5.0) for k, v in x["changed"].items() if k in ("ms", "markersize"))
            edge = all(str(v[1]).lower() == teal or v[1] == 1.0 for k, v in x["changed"].items() if k in ("mec", "mew", "markeredgecolor",
                                                                                   "markeredgewidth"))
            allowed.append(m1 and sz and edge)
    unexpected = [x for x, ok_ in zip(diffs, allowed + [False] * (len(diffs) - len(allowed))) if not ok_]
    pd.DataFrame(diffs).to_csv(out / "artist_changes.csv", index=False)
    chk("lines, markers, colours, collections, patches, legend handles identical except the listed change",
        not unexpected, f"{len(B['artists'])} artists; {len(diffs)} changed (all allowed: {not unexpected}); "
                        f"unexpected {unexpected[:3]}")
    # texts
    mp = {"mf1": MF1_TEXTS, "mf2": MF2_TEXTS, "mf3": MF3_TEXTS, "mf4": MF4_TEXTS}[which]
    tchg, tbad = [], []
    if len(A["texts"]) != len(B["texts"]):
        chk("same number of drawn texts", False, f"{len(A['texts'])} vs {len(B['texts'])}")
    for a, b in zip(A["texts"], B["texts"]):
        if a == b:
            continue
        if a[1:] == b[1:] and mp.get(a[0]) == b[0]:
            tchg.append({"old": a[0], "new": b[0], "position": a[1], "size_pt": a[2]})
        else:
            tbad.append((a, b))
    T = pd.DataFrame(tchg)
    T.to_csv(out / "labels_changed.csv", index=False)
    n_expected = {"mf1": len(MF1_TEXTS), "mf2": 1, "mf3": 2, "mf4": 0}[which]
    chk("texts: only the listed labels changed (same position, size, rotation, weight)", not tbad and len(T) == n_expected,
        f"{len(B['texts'])} texts; {len(T)} changed (expected {n_expected}); unexpected {tbad[:3]}")
    # search for remaining 'Model B' / 'model B' / 'B =' / 'audit'
    drawn = [t[0] for t in B["texts"]]
    hits_fig = sorted({f"{s!r} in drawn text {t!r}" for t in drawn for s in SEARCH if s in t})
    chk("no 'Model B', 'model B', 'B =', 'audit' in the drawn texts" if which == "mf1" else "search terms in drawn texts",
        not hits_fig or which != "mf1", f"{hits_fig}")
    hits_src = []
    for i, ln in enumerate(new_src.splitlines(), 1):
        for s in SEARCH:
            if s in ln:
                hits_src.append({"where": f"new {which} function source line {i}", "term": s, "line": ln.strip()})
    if which == "mf1":
        for k, v in FF.TAG_TOPIC.items():
            for s in SEARCH:
                if s in v:
                    hits_src.append({"where": f"figfix_v14.TAG_TOPIC[{k!r}] (prereg_tags.csv/.md, not drawn)", "term": s,
                                     "line": v})
        for i, ln in enumerate(Path(__file__).read_text(encoding="utf-8").splitlines(), 1):
            for s in SEARCH:
                if s in ln:
                    hits_src.append({"where": f"figfix2_v14.py line {i}", "term": s, "line": ln.strip()[:140]})
    pd.DataFrame(hits_src, columns=["where", "term", "line"]).to_csv(out / "search_terms.csv", index=False)
    (out / "source_diff.txt").write_text("".join(difflib.unified_diff(ref_src.splitlines(True), new_src.splitlines(True),
                                                                     "current render code", "figfix2")), encoding="utf-8")
    C = pd.DataFrame(rows)
    C.to_csv(out / "checks.csv", index=False)
    info = {"n_checks": len(C), "all_ok_hard": True, "reference_png_equal_saved": ref_png, "reference_pdf_bytes": ref_pdf_size,
            "replaced": OLD[which], "figure_checks": cn, "labels_changed": tchg, "artists_changed": len(diffs),
            "search_hits_drawn": hits_fig, "search_hits_source": len(hits_src)}
    summ = (f"{which.upper()} figfix2: {len(T)} labels changed, {len(diffs)} artists changed (allowed); {len(C)} checks; "
            f"value check {cn['value_check_max_abs_diff']:.1e} ({cn['value_check_rows']} values); plotted values = "
            f"{OLD[which]} (max |diff| {d:.1e}); reference render PNG = saved {ref_png}; PDF + 600 dpi PNG")
    return {"checks": info, "summary": summ}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fig", choices=list(OLD), required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()
    out = Path(a.out)
    if not re.search(r"figfix2[/\\]\d{8}_\d{6}[/\\]" + a.fig + r"$", out.as_posix()):
        stop(f"--out must be results/v0.14/figfix2/<YYYYmmdd_HHMMSS>/{a.fig}")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        stop(f"{out} is not empty; outputs are never overwritten")
    shutil.copy2(__file__, out / Path(__file__).name)
    res = item(a.fig, out)
    from run_conformal import git_info
    meta = {"fig": a.fig, "args": vars(a), **git_info(ROOT), "seconds": round(time.time() - t0, 1),
            "script_sha256": sha(Path(__file__)), "figfix_v14_sha256": sha(Path(FF.__file__)),
            "touchup_v14_sha256": sha(Path(TU.__file__)), "close_v14_sha256": sha(Path(CL.__file__)), **res}
    (out / "meta.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    try:
        shown = out.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        shown = str(out)
    (out / "run_summary.txt").write_text(res["summary"] + f" | {shown}", encoding="utf-8")
    print(res["summary"], "|", out, f"| {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
