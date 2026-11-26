#!/usr/bin/env python
"""v0.14-touchup (26 Nov 2026): T-VI without the Zn one-pixel row, abstract without group labels, Fig. 1 / Fig. 3 with the
reader-facing method names. NO NEW ANALYSIS: no refit, no new analysis, no new prediction. Earlier outputs are never edited.

    python touchup_v14.py --item tvi|abstract|mf1|mf3 --out results/v0.14/touchup/<block timestamp>/<item>

Every number is re-read from a saved file (ledgers of close_v14.py / figfix_v14.py, fresh cache, max |diff| <= 1e-12) and
listed in <out>/checks.csv; anything that cannot be traced stops the run.

Items
  tvi       T-VI_v2.tex + T-VI_v2.md: the v0.14-close T-VI (close_v14.build_t6, same source condcov_summary.csv) without
            the Zn one-pixel row, plus the footnote "Zn, one-pixel: about 5 plots in this bin; omitted (see Table S-cond)."
            (5 re-read from the source). Extra check: the three kept rows equal the v0.14-close T-VI rows string for string.
            The .tex is copied to docs/paper_report/tables/T-VI_v2.tex (new file).
  abstract  docs/paper_report/PAPER_REPORT_v3.md = PAPER_REPORT_v2.md (must equal git HEAD) with the abstract changed
            only (the two group-label replacements in V3_EDITS), its heading word count updated, and a v3 block at the top
            (Changes from v2, old and new abstract). Checks: word count 150-250 (whitespace tokens, the v1/v2 method),
            numbers in the abstract identical v2 vs v3 and re-read from their sources, no "full-mask"/"one-pixel" in the
            v3 abstract, v3 below the top block = v2 except the listed lines.
  mf1, mf3  figfix_v14.fig_mf1 / fig_mf3 (the code of the current renders) with the method names replaced: mf3 via the
            legend names in STYLE, mf1 via the "Intervals (90%)" box lines (source text replaced, exact match asserted).
            Same data, layout, colours and markers: the figfix value checks are re-run, the plotted values are compared
            with the saved v0.14 renders, and a reference render with the old labels (temporary folder, not kept) is
            compared with the new one: figure size, axes positions, artist colours/markers and all texts except the
            renamed labels must be identical.

Reader-facing names (figure_captions_v2.md): plain CV+; σ̂-scaled CV+ (reference); index-binned calibration (M1);
registered index-binned calibration (M1, I_P); worst-state calibration (A7a); spread-scaled calibration (A7b).
In figure legends the first letter is capitalised, as in the v0.14-close Fig. 4 legend (close_v14.py, LEG).
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import inspect
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))
import close_v14 as CL  # noqa: E402  (ledger, tables, sources of v0.14-close; not modified)
import figfix_v14 as FF  # noqa: E402  (plotting code of the current Fig. 1 / Fig. 3 renders; not modified)

TOL = 1e-12
DOCS = "docs/paper_report"
OLD_TVI_MD = "results/v0.14/close/20261126_111053/tables/T-VI_most_uncertain.md"
OLD_MF = {"mf1": "results/v0.14/figfix/20261125_104258/mf1", "mf3": "results/v0.14/figfix/20261125_110234/mf3"}
FIGNAME = {"mf1": "fig_mf1_overview", "mf3": "fig_mf3_hero"}
V2 = f"{DOCS}/PAPER_REPORT_v2.md"
V3 = f"{DOCS}/PAPER_REPORT_v3.md"
stop = CL.stop


def sha(p: Path):
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ============================================================================ item tvi
def build_t6_v2(K: CL.Checks):
    """close_v14.build_t6 with the Zn one-pixel row dropped and one footnote added (same source, same ledger)."""
    w = "T-VI_v2"
    D = CL.load(CL.CONDCOV)
    A = CL.load(f"{CL.BINS}/table_A_ci_below_090.csv")
    t = CL.Table("T-VI", "Table VI: most uncertain real plots",
                 "TABLE VI. Coverage of 90% intervals on the most uncertain fifth of the unwetted plots (highest σ̂ quintile): "
                 "plain CV+, σ̂-scaled CV+ (reference), worst-state calibration (A7a) and spread-scaled calibration (A7b)",
                 ["Element, S2 group", "n", "Plain CV+", "Reference", "A7a", "A7b"], 7.16, ["l", "r", "c", "c", "c", "c"],
                 tabcolsep=4.0)
    nshown = {}
    for el in CL.EL:
        for g in CL.GROUPS:
            ii = {m: CL.one(D, by="sigma_hat", element=el, g_s2=g, method=m, quintile=5) for m in ("cvplus", "ref", "A7a", "A7b")}
            nn = [float(D.n_plots_mean.iloc[i]) for i in ii.values()]
            K.claim(w, f"{el} {g}: same n for the 4 methods", max(nn) - min(nn) == 0, f"{nn}")
            n = K.num(w, f"{el} {g} mean n", CL.CONDCOV, [ii["cvplus"]], "n_plots_mean", "value", "f0")
            nshown[(el, g)] = n
            if (el, g) == ("Zn", "s2_1px"):          # v0.14-touchup: row dropped (n shown only in the footnote)
                continue
            t.row([f"{el}, {CL.GNAME[g]}", n] + [CL.ci(K, w, f"{el} {g} {m}", CL.CONDCOV, ii[m], "coverage", "cp95_lo", "cp95_hi")
                                                  for m in ("cvplus", "ref", "A7a", "A7b")])
    e = {el: K.num(w, f"{el} σ̂ lower edge of quintile 5", f"{CL.BINS}/table_A_ci_below_090.csv",
                   [CL.rows_of(A, element=el, binning="sigma-hat", quintile=5)[0]], "edge_low") for el in CL.EL}
    K.text(w, "computed per repeat and held-out-soil fold, then averaged", CL.CONDCOV_REP,
           "Coverage and Clopper-Pearson 95% bounds are computed per repeat and held-out-soil fold, then averaged")
    t.notes = [   # first note: v0.14-close text unchanged
        "Coverage with Clopper–Pearson 95% interval, computed per repeat and held-out-soil calibration set and then "
        "averaged (3 repeats × 4 sets); n = mean number of plots in the bin per repeat and set. Quintile edges of σ̂ are "
        f"global per element (σ̂ above {e['Cu']} for Cu and {e['Zn']} for Zn), so bin sizes differ between S2 groups: the "
        f"one-pixel bins hold about {nshown[('Cu', 's2_1px')]} (Cu) and {nshown[('Zn', 's2_1px')]} (Zn) plots, and the "
        "Zn one-pixel bin is too small to interpret. Post hoc, descriptive. All 156 bins (σ̂ and predicted-value "
        "quintiles) and the lists of bins below 0.90 are in Table S-cond.",
        f"Zn, one-pixel: about {nshown[('Zn', 's2_1px')]} plots in this bin; omitted (see Table S-cond)."]
    return t


def md_rows(md_text):
    return [ln for ln in md_text.splitlines() if ln.startswith("| ") and not ln.startswith("| Element")]


def item_tvi(out: Path):
    K = CL.Checks()
    t = build_t6_v2(K)
    old_rows = md_rows((ROOT / OLD_TVI_MD).read_text(encoding="utf-8"))
    new_md = t.to_md()
    new_rows = md_rows(new_md)
    kept = [r for r in old_rows if not r.startswith("| Zn, one-pixel")]
    K.claim("T-VI_v2", "old T-VI had 4 rows, one of them Zn one-pixel", len(old_rows) == 4 and len(kept) == 3,
            f"{len(old_rows)} old rows")
    K.claim("T-VI_v2", "kept rows equal the v0.14-close T-VI rows (string for string)", new_rows == kept,
            f"{len(new_rows)} new rows vs {len(kept)} kept")
    K.claim("T-VI_v2", "no Zn one-pixel row in the new table", not any("Zn, one-pixel" in r for r in new_rows), "0 rows")
    stats = K.write(out / "checks.csv")
    wc = t.width_check()
    if not wc["fits"]:
        stop(f"T-VI_v2: estimated width {wc['estimated_width_pt']} pt > {wc['limit_pt']} pt")
    alltext = " ".join([t.caption] + t.cols + t.notes + [c for bb in t.body if bb[0] == "row" for c in bb[1]])
    hits = CL.banned_hits(alltext)
    if hits:
        stop(f"T-VI_v2: banned terms {hits}")
    tex = t.to_tex()
    CL.write_new(out / "T-VI_v2.tex", tex)
    CL.write_new(out / "T-VI_v2.md", new_md)
    CL.copy_new(out / "T-VI_v2.tex", ROOT / DOCS / "tables" / "T-VI_v2.tex")
    old_tex = (ROOT / DOCS / "tables" / "T-VI_most_uncertain.tex").read_text(encoding="utf-8")
    (out / "v1_to_v2.diff").write_text("".join(difflib.unified_diff(old_tex.splitlines(True), tex.splitlines(True),
                                                                    "T-VI_most_uncertain.tex", "T-VI_v2.tex")), encoding="utf-8")
    info = {"rows": len(new_rows), "width": wc, **stats, "sources": sorted({r["source_file"] for r in K.rows} - {"(derived)"})}
    return {"checks": info, "summary": f"T-VI_v2: {len(new_rows)} rows (Zn one-pixel dropped, footnote added); {stats['n_checks']} "
                                       f"checks ({stats['n_numeric']} numeric), max |diff| {stats['max_abs_diff']:.1e}; kept rows = "
                                       f"v0.14-close rows; width fits (estimate); copied to docs/paper_report/tables/T-VI_v2.tex"}


# ============================================================================ item abstract
V3_EDITS = [  # (old text, new text) inside the v2 abstract; each must occur exactly once in v2
    ("including the most uncertain fifth in the full-mask group, where plain CV+",
     "including the most uncertain fifth of plots with more than two Sentinel-2 soil pixels, where plain CV+"),
    ("the intervals under-cover plots with more than two Sentinel-2 soil pixels (full-mask group): for Zn",
     "the intervals under-cover these plots: for Zn"),
]
HEAD_OLD = "**Abstract draft v2 (248 words;"
GROUP_LABELS = ("full-mask", "one-pixel", "full mask", "one pixel")
NUM_RE = r"(?<![\w-])(?:\d[\d,.]*\d|\d)"   # numbers; not the digit of Sentinel-2 or Mehlich-3


def git_blob(path):
    return subprocess.run(["git", "show", f"HEAD:{path}"], cwd=ROOT, capture_output=True, check=True).stdout


def abstract_lines(lines):
    i = next(k for k, ln in enumerate(lines) if ln.startswith("**Abstract"))
    j = i + 1
    while not lines[j].startswith(">"):
        j += 1
    k = j
    while k < len(lines) and lines[k].startswith(">"):
        k += 1
    return i, j, k            # heading line, first and one-past-last abstract line


def item_abstract(out: Path, ts: str):
    K = CL.Checks()
    w = "abstract v3"
    v2b = (ROOT / V2).read_bytes()
    if hashlib.sha256(v2b).hexdigest() != hashlib.sha256(git_blob(V2)).hexdigest():
        stop("PAPER_REPORT_v2.md differs from git HEAD")
    v2 = v2b.decode("utf-8")
    L2 = v2.split("\n")
    hi, a0, a1 = abstract_lines(L2)
    ab2_text = "\n".join(L2[a0:a1])
    ab3_text = ab2_text
    for old, new in V3_EDITS:
        if v2.count(old) != 1 or ab2_text.count(old) != 1:
            stop(f"edit text must occur once in v2 and in its abstract: {old!r}")
        ab3_text = ab3_text.replace(old, new)
    ab2, ab3 = CL.abstract_of(v2), CL.abstract_of(v2.replace(ab2_text, ab3_text))
    wc2, wc3 = len(ab2.split()), len(ab3.split())
    if wc2 != 248 or not 150 <= wc3 <= 250:
        stop(f"abstract words v2 {wc2} (expected 248), v3 {wc3} (must be 150–250)")
    literal = ab2.replace("in the full-mask group,", "of plots with more than two Sentinel-2 soil pixels,") \
                 .replace("pixels (full-mask group):", "pixels:")
    wc_literal = len(literal.split())
    labels3 = [g for g in GROUP_LABELS if g in ab3.lower()]
    K.claim(w, "no group labels in the v3 abstract", not labels3, f"found {labels3}")
    K.claim(w, "v2 abstract had the label 'full-mask group' twice", ab2.count("full-mask group") == 2,
            f"{ab2.count('full-mask group')}")
    n2, n3 = re.findall(NUM_RE, ab2), re.findall(NUM_RE, ab3)
    K.claim(w, "numbers in the abstract identical v2 vs v3 (same tokens, same order)", n2 == n3, f"{len(n3)} numbers: {n3}")
    K.claim(w, "word count 150–250 (whitespace tokens, v1/v2 method)", 150 <= wc3 <= 250, f"v2 {wc2}, v3 {wc3}")
    K.claim(w, "abstract sentences changed: 2 of the v2 abstract (text outside the two edits identical)",
            ab3 == ab2.replace(V3_EDITS[0][0], V3_EDITS[0][1]).replace(V3_EDITS[1][0], V3_EDITS[1][1]), "replace-only")
    # numbers re-read from their sources (as close_v14 item report, abstract part)
    M, T, D, R = CL.load(CL.METRICS), CL.load(CL.MT2), CL.load(CL.CONDCOV), CL.load(CL.REFLEV)
    B = "Model B (used in all moisture analyses)"
    shown = []
    for el in CL.EL:
        shown.append(K.num(w, f"R2 {el}", CL.METRICS, [CL.one(M, row=B, element=el, subset="all")], "R2_mean"))
    shown.append(K.num(w, "plots", CL.METRICS, [CL.one(M, row=B, element="Cu", subset="all")], "n", "value", "intc"))
    K.text(w, "'more than two Sentinel-2 soil pixels' = not one-pixel (one-pixel = at most 2)", CL.DATA_PY,
           'return self.n_soil["s2"] <= 2')
    for el in CL.EL:
        shown.append(K.num(w, f"plain CV+ top-σ̂ quintile {el}, plots with > 2 S2 soil pixels", CL.CONDCOV,
                           [CL.one(D, by="sigma_hat", element=el, g_s2="s2_full", method="cvplus", quintile=5)], "coverage",
                           "value", "f2"))
    shown.append(K.num(w, "lowest coverage, plots with > 2 S2 soil pixels (0.79)", CL.REFLEV, CL.rows_of(R, g_s2="s2_full"),
                       "coverage", "min", "f2"))
    for el in CL.EL:
        shown.append(K.num(w, f"A7a width {el}, plots with > 2 S2 soil pixels", CL.MT2,
                           [CL.one(T, Element=el, **{"S2 group": "S2 full-mask", "Method": "A7a"})], "_w_ref_ho", "value", "f2"))
    Bd = CL.load(CL.BUDGET)
    for el in CL.EL:
        for rk in ("sigma", "random"):
            shown.append(K.num(w, f"budget {el} {rk} share removed", CL.BUDGET,
                               [CL.one(Bd, element=el, repeat="mean", ranking=rk, k=0.2)], "remaining_mean", "value", "om_pct0"))
    miss = [s for s in shown if s not in ab3]
    K.claim(w, "every re-read number occurs in the v3 abstract", not miss, f"missing {miss}")
    # ---- build v3: top block + v2 with the abstract lines replaced and the heading count updated
    if not L2[hi].startswith(HEAD_OLD):
        stop(f"abstract heading line changed: {L2[hi][:60]}")
    body = L2[:a0] + ab3_text.split("\n") + L2[a1:]
    body[hi] = L2[hi].replace("**Abstract draft v2 (248 words;", f"**Abstract draft v3 ({wc3} words;")
    top = [
        '# Paper report v3 (v0.14-touchup): "Estimating Soil Copper and Zinc from PRISMA and Sentinel-2 under Varying Soil Moisture"',
        "",
        f"**Version 3, 26 Nov 2026.** A copy of PAPER_REPORT_v2.md (26 Nov 2026, kept unchanged) with the abstract changed "
        f"only. Built and checked by `hv2bench/scripts/touchup_v14.py --item abstract` (results/v0.14/touchup/{ts}/abstract/: "
        "checks.csv, v2_to_v3.diff). Analysis phase closed: no refit, no new analysis, no new prediction.",
        "",
        "**Changes from v2**",
        "",
        "| # | Where | Change |",
        "|---|---|---|",
        f"| 1 | 2.1 abstract | \"{V3_EDITS[0][0]}\" → \"{V3_EDITS[0][1]}\" (group label replaced by its definition in words) |",
        f"| 2 | 2.1 abstract | \"{V3_EDITS[1][0]}\" → \"{V3_EDITS[1][1]}\" (label removed; the definition moved to the first "
        "use in item 1, so this sentence refers back to it) **[DECISION]**, see below |",
        f"| 3 | 2.1 abstract heading | \"Abstract draft v2 (248 words;\" → \"Abstract draft v3 ({wc3} words;\" |",
        "| 4 | top | this block (title, version note, this list, old and new abstract) |",
        "",
        "No other wording or number changed: the numbers in the abstract are the same tokens in the same order "
        f"({len(n3)} numbers), and below the line the text equals PAPER_REPORT_v2.md except the abstract lines and its heading. "
        "The single-pixel plots are not named in the abstract (v2 did not name them either), so no wording for them was "
        "needed. The *Note (v2)* under the abstract (\"full-mask group\" used before its definition) is kept as written; it "
        "describes the v2 wording and no longer applies.",
        "",
        f"**[DECISION] word limit.** Replacing both labels word for word (item 1 as above, and \"(full-mask group):\" "
        f"simply deleted in item 2) gives {wc_literal} words, over the 250-word limit. Item 2 therefore says \"these plots\", "
        f"which refers to the group defined in item 1 and gives {wc3} words. If you prefer a different shortening, say which "
        "words to change.",
        "",
        f"**Abstract v2 (old, {wc2} words):**",
        "",
        ab2_text,
        "",
        f"**Abstract v3 (new, {wc3} words):**",
        "",
        ab3_text,
        "",
        "---",
        "",
    ]
    v3 = "\n".join(top + body)
    tmp = out / "PAPER_REPORT_v3.md"
    CL.write_new(tmp, v3)
    # re-read the written v3 and check it
    v3r = tmp.read_text(encoding="utf-8")
    L3 = v3r.split("\n")
    n_top = len("\n".join(top).split("\n"))      # the quoted abstracts in the top block span several lines
    rest = L3[n_top:]
    changed = [i for i, (x, y) in enumerate(zip(L2, rest)) if x != y]
    exp = [hi] + [i for i in range(a0, a1) if L2[i] != body[i]]
    K.claim(w, "v3 below the top block = v2 except the abstract heading and the changed abstract lines",
            len(rest) == len(L2) and changed == exp, f"changed v2 lines (1-based) {[i + 1 for i in changed]}")
    K.claim(w, "abstract re-read from the written v3 equals the checked abstract", CL.abstract_of("\n".join(rest)) == ab3,
            f"{len(CL.abstract_of(chr(10).join(rest)).split())} words")
    hits = CL.banned_hits(ab3)
    K.claim(w, "banned manuscript terms in the v3 abstract", not hits, f"{hits}")
    stats = K.write(out / "checks.csv")
    (out / "v2_to_v3.diff").write_text("".join(difflib.unified_diff(v2.splitlines(True), v3r.splitlines(True),
                                                                    "PAPER_REPORT_v2.md", "PAPER_REPORT_v3.md")), encoding="utf-8")
    (out / "abstracts.txt").write_text(f"v2 ({wc2} words)\n{ab2}\n\nv3 ({wc3} words)\n{ab3}\n\nliteral replacement, not used "
                                       f"({wc_literal} words)\n{literal}\n", encoding="utf-8")
    CL.copy_new(tmp, ROOT / V3)
    if not CL.DRY and sha(ROOT / V3) != sha(tmp):
        stop("docs copy of PAPER_REPORT_v3.md differs from the checked file")
    info = {"abstract_words_v2": wc2, "abstract_words_v3": wc3, "abstract_words_literal_not_used": wc_literal,
            "changed_v2_lines_1based": [i + 1 for i in changed], "v2_sha256": sha(ROOT / V2), "v3_sha256": sha(tmp), **stats}
    return {"checks": info, "summary": f"PAPER_REPORT_v3: abstract {wc3} words (v2 {wc2}; literal replacement {wc_literal}, not "
                                       f"used [DECISION]); no group labels; numbers v2 = v3; {stats['n_checks']} checks, "
                                       f"max |diff| {stats['max_abs_diff']:.1e}; v2 unchanged (= HEAD)"}


# ============================================================================ items mf1, mf3
NEW_LEG = {"cvplus": "Plain CV+", "ref": r"$\hat{\sigma}$-scaled CV+ (reference)", "M1_IS2_W": "Index-binned calibration (M1)",
           "M1_IP_reg": "Registered index-binned calibration (M1, $I_P$)", "A7a": "Worst-state calibration (A7a)",
           "A7b": "Spread-scaled calibration (A7b)"}
MF1_OLD_BOX = ('("Intervals (90%)", ["plain CV+", "reference", "(σ̂-scaled)", "M1 (wet copies,", "moisture-index", "bins)",\n'
               '                             "A7a, A7b", "(per-plot wet", "copies)"]),')
MF1_NEW_BOX = ('("Intervals (90%)", ["plain CV+", "σ̂-scaled CV+", "(reference)", "index-binned", "calibration (M1)",\n'
               '                             "worst-state", "calibration (A7a)", "spread-scaled", "calibration (A7b)"]),')
MF1_OLD_BRK = '"Intervals (90%)": {1, 3, 6}'
MF1_NEW_BRK = '"Intervals (90%)": {1, 3, 5, 7}'


def fig_mf1_renamed():
    src = inspect.getsource(FF.fig_mf1)
    for old, new in ((MF1_OLD_BOX, MF1_NEW_BOX), (MF1_OLD_BRK, MF1_NEW_BRK)):
        if src.count(old) != 1:
            stop(f"figfix_v14.fig_mf1: expected text not found exactly once: {old[:50]!r}")
        src = src.replace(old, new)
    g = dict(FF.__dict__)
    exec(compile(src, "fig_mf1_renamed", "exec"), g)
    return g["fig_mf1"], src


CAPTURE = {}


def _capture_layout(fig):
    """Figure size, axes positions, every line/patch style and every text (string, position, size) of a figure."""
    fig.canvas.draw()
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    axes = [list(np.round(a.get_position().bounds, 12)) for a in fig.axes]
    arts = []
    for a in fig.axes:
        for ar in a.get_children():
            if isinstance(ar, Line2D):
                arts.append(("line", ar.get_color(), ar.get_marker(), str(ar.get_markerfacecolor()), ar.get_linestyle(),
                             float(ar.get_linewidth()), tuple(np.round(np.asarray(ar.get_xydata(), float).ravel(), 12))))
            elif isinstance(ar, Patch) and ar is not a.patch:
                arts.append(("patch", str(ar.get_facecolor()), str(ar.get_edgecolor())))
    for lg in fig.legends:
        for hd in lg.legend_handles:
            arts.append(("legend handle", str(getattr(hd, "get_color", lambda: "")()), str(getattr(hd, "get_marker", lambda: "")()),
                         str(getattr(hd, "get_markerfacecolor", lambda: "")())))
    texts = [(t.get_text(), tuple(np.round(t.get_position(), 9)), float(t.get_fontsize())) for t in FF.drawn_texts(fig)]
    return {"size": list(fig.get_size_inches()), "axes": axes, "artists": arts, "texts": texts}


def run_fig(which, out: Path, renamed: bool):
    """Run the figfix figure function into out; capture the layout just before saving."""
    orig_save = FF.save_and_check
    orig_style = dict(FF.STYLE)

    def save_wrap(fig, o, name, width_in, L, extra_checks=None):
        CAPTURE[(which, renamed)] = _capture_layout(fig)
        return orig_save(fig, o, name, width_in, L, extra_checks)
    FF.save_and_check = save_wrap
    try:
        if which == "mf3":
            if renamed:
                for m, (c, mk, _) in orig_style.items():
                    FF.STYLE[m] = (c, mk, NEW_LEG[m])
            res = FF.fig_mf3(out)
        else:
            fn, _ = fig_mf1_renamed() if renamed else (FF.fig_mf1, None)
            fn.__globals__["save_and_check"] = save_wrap
            res = fn(out)
    finally:
        FF.save_and_check = orig_save
        FF.STYLE.clear()
        FF.STYLE.update(orig_style)
    return res


def item_fig(which, out: Path):
    old = ROOT / OLD_MF[which]
    name = FIGNAME[which]
    # reference render with the old labels (temporary, not kept): proves the comparison is like for like
    with tempfile.TemporaryDirectory() as td:
        ref_res = run_fig(which, Path(td), renamed=False)
        ref_png_equal_saved = sha(Path(td) / f"{name}.png") == sha(old / f"{name}.png")
        ref_pv = pd.read_csv(Path(td) / "plotted_values.csv")
    res = run_fig(which, out, renamed=True)
    A, Bc = CAPTURE[(which, False)], CAPTURE[(which, True)]
    rows = []

    def chk(label, ok, detail, diff=0.0):
        rows.append({"check": label, "ok": bool(ok), "detail": detail, "abs_diff": float(diff)})
        if not ok:
            stop(f"{which}: {label}: {detail}")
    # data: the figfix value checks were re-run inside the figure function (stop if > 1e-12)
    pv_new = pd.read_csv(out / "plotted_values.csv")
    pv_old = pd.read_csv(old / "plotted_values.csv")
    chk("value check re-run (figfix ledger, fresh re-read of every source)", res["checks"]["value_check_max_abs_diff"] <= TOL,
        f"{res['checks']['value_check_rows']} values", res["checks"]["value_check_max_abs_diff"])
    keys = [c for c in pv_old.columns if c not in ("value", "abs_diff")]
    same_keys = pv_new[keys].astype(str).equals(pv_old[keys].astype(str))
    num = pd.to_numeric(pv_old.value, errors="coerce")
    d = float(np.nanmax(np.abs(pd.to_numeric(pv_new.value, errors="coerce") - num))) if num.notna().any() else 0.0
    txt_same = pv_new.value[num.isna()].astype(str).equals(pv_old.value[num.isna()].astype(str))
    chk("same data as the saved v0.14 render (plotted_values.csv: same rows, sources, columns; values)",
        len(pv_new) == len(pv_old) and same_keys and d <= TOL and txt_same, f"{len(pv_new)} rows; text values equal {txt_same}", d)
    for f in ("caption_numbers.csv", "obs_bar_visibility.csv", "prereg_tags.csv"):
        if (old / f).exists():
            a_, b_ = pd.read_csv(old / f), pd.read_csv(out / f)
            nc = [c for c in a_.columns if pd.api.types.is_numeric_dtype(a_[c])]
            dd = float(np.nanmax(np.abs(a_[nc].to_numpy(float) - b_[nc].to_numpy(float)))) if nc else 0.0
            same = a_.drop(columns=nc).astype(str).equals(b_.drop(columns=nc).astype(str)) and a_.shape == b_.shape
            chk(f"{f} equal to the saved v0.14 render", same and dd <= TOL, f"{a_.shape}", dd)
    co, cn = json.loads((old / "checks.json").read_text()), res["checks"]
    chk("figure size and PNG pixels equal to the saved render", co["size_in"] == cn["size_in"] and co["png_px"] == cn["png_px"],
        f"{cn['size_in']} in, {cn['png_px']} px")
    if "ylim" in co:
        chk("y limits equal to the saved render", co["ylim"] == cn["ylim"], f"{cn['ylim']}")
    chk("layout checks (fonts >= 8 pt, no text outside, white PNG edge)", cn["layout_ok"],
        f"fonts<8 {cn['fonts_below_8pt']}; outside {cn['texts_outside_figure']}; edge {cn['png_edge_nonwhite_px']}")
    # like-for-like: reference render (old labels) vs new render
    chk("reference render (old labels) reproduces the saved v0.14 PNG byte for byte", ref_png_equal_saved,
        "sha256 equal" if ref_png_equal_saved else "differs (informative; layout compared below)")
    ax_d = float(np.max(np.abs(np.array(A["axes"]) - np.array(Bc["axes"])))) if A["axes"] else 0.0
    chk("axes positions identical (old labels vs new labels)", len(A["axes"]) == len(Bc["axes"]) and ax_d <= TOL,
        f"{len(Bc['axes'])} axes", ax_d)
    chk("lines, markers, colours, patches and legend handles identical", A["artists"] == Bc["artists"],
        f"{len(Bc['artists'])} artists")
    ta = [t[0] for t in A["texts"]]
    tb = [t[0] for t in Bc["texts"]]
    if which == "mf3":
        old_l = [orig for orig in (FF.STYLE[m][2] for m in FF.HERO)]
        new_l = [NEW_LEG[m] for m in FF.HERO]
    else:
        old_l = ["reference", "(σ̂-scaled)", "M1 (wet copies,", "moisture-index", "bins)", "A7a, A7b", "(per-plot wet", "copies)"]
        new_l = ["σ̂-scaled CV+", "(reference)", "index-binned", "calibration (M1)", "worst-state", "calibration (A7a)",
                 "spread-scaled", "calibration (A7b)"]
    pairs = [(o, n) for o, n in zip(old_l, new_l) if o != n]          # unchanged names ("Plain CV+") stay in "other texts"
    old_l, new_l = [p[0] for p in pairs], [p[1] for p in pairs]
    if which == "mf1":   # only the lines of the "Intervals (90%)" box (the Evaluation box also has a line "reference")
        xb = {t[1][0] for t in A["texts"] if t[0] == "Intervals (90%)"}
        mine = lambda t, labs: t[0] in labs and t[1][0] in xb  # noqa: E731
    else:
        mine = lambda t, labs: t[0] in labs  # noqa: E731
    rest_a = [t for t in A["texts"] if not mine(t, old_l)]
    rest_b = [t for t in Bc["texts"] if not mine(t, new_l)]
    K_old = [t for t in A["texts"] if mine(t, old_l)]
    K_new = [t for t in Bc["texts"] if mine(t, new_l)]
    chk("renamed texts: same count, one each", len(K_old) == len(old_l) and len(K_new) == len(new_l),
        f"old {len(K_old)}, new {len(K_new)}")
    chk("all other texts identical (string, position, size)", rest_a == rest_b, f"{len(rest_b)} other texts")
    left = [t[0] for t in Bc["texts"] if mine(t, old_l)]
    chk("old method labels gone (in the renamed box / legend), new ones drawn", not left and set(new_l) <= set(tb),
        f"old left {left}; new: {[x for x in tb if x in new_l]}")
    pd.DataFrame({"old_label": pd.Series(old_l), "new_label": pd.Series(new_l)}).to_csv(out / "labels_changed.csv", index=False)
    if which == "mf1":
        _, src = fig_mf1_renamed()
        (out / "fig_mf1_source_diff.txt").write_text("".join(difflib.unified_diff(
            inspect.getsource(FF.fig_mf1).splitlines(True), src.splitlines(True), "figfix_v14.fig_mf1", "renamed")), encoding="utf-8")
    C = pd.DataFrame(rows)
    C.to_csv(out / "checks.csv", index=False)
    pv_ref_d = float(np.nanmax(np.abs(pd.to_numeric(ref_pv.value, errors="coerce") - num))) if num.notna().any() else 0.0
    docs_note = "not copied to docs/ (no docs folder holds the final figures)"
    info = {"n_checks": len(C), "max_abs_diff": float(C.abs_diff.max()), "reference_render_values_vs_saved": pv_ref_d,
            "reference_png_equal_saved": ref_png_equal_saved, "figure_checks": cn, "old_render": OLD_MF[which],
            "docs_copy": docs_note}
    return {"checks": info, "summary": f"{which.upper()} touch-up: reader-facing names ({len(new_l)} labels); {len(C)} checks, "
                                       f"value check {cn['value_check_max_abs_diff']:.1e} ({cn['value_check_rows']} values), "
                                       f"same data as {OLD_MF[which]} (max |diff| {d:.1e}); layout, colours, markers identical "
                                       f"to an old-label render; PDF + 600 dpi PNG"}


ITEMS = ("tvi", "abstract", "mf1", "mf3")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--item", choices=ITEMS, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true", help="debugging: write to --out only, never to docs/")
    a = ap.parse_args()
    CL.DRY = a.dry_run
    t0 = time.time()
    out = Path(a.out)
    m = re.search(r"touchup[/\\](\d{8}_\d{6})[/\\]" + a.item + r"$", out.as_posix())
    if not m:
        stop(f"--out must be results/v0.14/touchup/<YYYYmmdd_HHMMSS>/{a.item}")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        stop(f"{out} is not empty; outputs are never overwritten")
    shutil.copy2(__file__, out / Path(__file__).name)
    if a.item == "tvi":
        res = item_tvi(out)
    elif a.item == "abstract":
        res = item_abstract(out, m.group(1))
    else:
        res = item_fig(a.item, out)
    from run_conformal import git_info
    meta = {"item": a.item, "args": vars(a), **git_info(ROOT), "seconds": round(time.time() - t0, 1),
            "script_sha256": sha(Path(__file__)), "close_v14_sha256": sha(Path(CL.__file__)),
            "figfix_v14_sha256": sha(Path(FF.__file__)), **res}
    (out / "meta.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    try:
        shown = out.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        shown = str(out)
    (out / "run_summary.txt").write_text(res["summary"] + f" | {shown}", encoding="utf-8")
    print(res["summary"], "|", out, f"| {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
