#!/usr/bin/env python
"""Outcomes read from saved run files instead of being typed into code (audit items S2 and S15; 21 Nov 2026).

Covers: the orientation o of the moisture indices (was analysis_v08_a3b.O_SIM), their V2 outcomes (was the dict v2 in
analysis_v08_a3b.stage_lobfit), and the expected verdicts of the paper tables M-T2 and M-T3 (were typed in paper_v11.py).

Every path is pinned in the block below; nothing looks up a "latest" folder. Each value is read from its source of record
and cross-checked against a second saved file. Any missing file, missing key or disagreement stops the run with the file
and the values.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------- pinned sources (one block; explicit run folders)
ROOT = Path(__file__).resolve().parents[2]
INDEX_META = ROOT / "results/v0.8/a3/analysis/index/20261112_155439/meta.json"           # o and V2, source of record
INDEX_V2 = ROOT / "results/v0.8/a3/analysis/index/20261112_155439/v2_across_plots.csv"   # V2 per S2 group x model
LOBFIT_META = ROOT / "results/v0.8/a3/analysis/lobfit/20261113_094438/meta.json"         # o as used by the V3 run
LOBFIT_V3 = ROOT / "results/v0.8/a3/analysis/lobfit/20261113_094438/v3_indices.csv"      # V2 as used by the V3 run
A7_RULE_META = ROOT / "results/v0.10/a7/analysis/rule/20261119_103025/meta.json"         # A7a / A7b verdicts
A7_REPORT_META = ROOT / "results/v0.10/a7/analysis/report/20261119_103419/meta.json"     # same verdicts, as reported
MT2_RECORD = ROOT / "results/v0.11/paper/mt2/20261119_230052/table_mt2.csv"              # published M-T2 cell verdicts
MT3_RECORD = ROOT / "results/v0.11/paper/mt3/20261119_231259/table_mt3.csv"              # published M-T3 rows

INDICES = ("I_P", "I_P2", "I_S2")


def _rel(p):
    return Path(p).resolve().relative_to(ROOT).as_posix()


def _fail(path, what, saved, got):
    raise SystemExit(f"STOP: {_rel(path)}: {what}: saved {saved!r}, other value {got!r}")


def _json(path):
    if not Path(path).exists():
        raise SystemExit(f"STOP: pinned file is missing: {_rel(path)}")
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _csv(path):
    if not Path(path).exists():
        raise SystemExit(f"STOP: pinned file is missing: {_rel(path)}")
    return pd.read_csv(path)


def _index_status():
    m = _json(INDEX_META)
    try:
        return {n: m["result"]["status"][n] for n in INDICES}
    except KeyError as e:
        raise SystemExit(f"STOP: {_rel(INDEX_META)}: no result.status entry {e}") from e


def orientation():
    """Orientation o per index from the simulated part (A3.2), cross-checked with the V3 run's record."""
    o = {n: float(s["o"]) for n, s in _index_status().items()}
    used = _json(LOBFIT_META).get("orientation_from_simulation")
    if used is None:
        raise SystemExit(f"STOP: {_rel(LOBFIT_META)}: no orientation_from_simulation")
    for n in INDICES:
        if n not in used or float(used[n]) != o[n]:
            _fail(LOBFIT_META, f"orientation of {n}", o[n], used.get(n))
    return o


def v2_outcomes():
    """V2 per index (A3.2), cross-checked with the per-group table (all four S2 group x model rows hold) and V3 table."""
    v2 = {n: bool(s["V2"]) for n, s in _index_status().items()}
    T = _csv(INDEX_V2)
    T = T[T["plots"] != "all plots"]
    V3 = _csv(LOBFIT_V3).set_index("Index")
    for n in INDICES:
        q = T[T["index"] == n]
        if len(q) != 4:
            _fail(INDEX_V2, f"rows of {n} (2 S2 groups x 2 models)", 4, len(q))
        if bool(q["holds"].all()) != v2[n]:
            _fail(INDEX_V2, f"V2 of {n}", v2[n], bool(q["holds"].all()))
        rec = V3.loc[n, "V2 (simulated)"]
        if (rec == "holds") != v2[n]:
            _fail(LOBFIT_V3, f"V2 of {n}", v2[n], rec)
    return v2


def a7_verdicts():
    """A7.6 verdict per method from the rule run, cross-checked with the report run's copy."""
    v = _json(A7_RULE_META).get("verdict")
    if not v:
        raise SystemExit(f"STOP: {_rel(A7_RULE_META)}: no verdict")
    rep = _json(A7_REPORT_META).get("source_meta", {}).get("verdict")
    if rep != v:
        _fail(A7_REPORT_META, "A7 verdicts", v, rep)
    return v


def check_mt2(D):
    """Every 'A7.6 cell' of a newly built M-T2 must equal the published table."""
    R = _csv(MT2_RECORD)
    keys = ["Element", "S2 group", "Method"]
    if len(R) != len(D):
        _fail(MT2_RECORD, "rows", len(R), len(D))
    m = R[keys + ["A7.6 cell"]].merge(D[keys + ["A7.6 cell"]], on=keys, how="outer", suffixes=("_saved", "_new"),
                                      validate="one_to_one")
    for _, r in m.iterrows():
        if r["A7.6 cell_saved"] != r["A7.6 cell_new"]:
            _fail(MT2_RECORD, f"A7.6 cell {r.Method} {r.Element} {r['S2 group']}", r["A7.6 cell_saved"], r["A7.6 cell_new"])


def check_mt3(D):
    """Status and Result of every row of a newly built M-T3 must equal the published table; A7 rows follow the rule run."""
    R = _csv(MT3_RECORD)
    if list(R["Attempt"]) != list(D["Attempt"]):
        _fail(MT3_RECORD, "attempts", list(R["Attempt"]), list(D["Attempt"]))
    for (_, a), (_, b) in zip(R.iterrows(), D.iterrows()):
        for c in ("Status", "Result"):
            if a[c] != b[c]:
                _fail(MT3_RECORD, f"{c} of '{a['Attempt']}'", a[c], b[c])
