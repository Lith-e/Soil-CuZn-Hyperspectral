#!/usr/bin/env python
"""Regression check of the S2/S15 provenance change (read-only): baseline outputs (old code) against new outputs.

    python check_s2s15_regression.py --baseline <folder> --new <folder> --out <folder>

Compares, per stage (a7report, mt1, mt2, mt3; one timestamp folder each): every CSV cell (numbers to <= TOL, everything
else identical), and the text of .md and .tex files (identical; in report.md only the "report git <hash>" stamp is
ignored). Also checks that the values now read from saved files equal the values formerly typed in the code, and that
analysis_v08_a3b.v3_table, fed with the saved index values, reproduces the saved V3 table (no fit). Exit 1 on any
difference; diff.csv lists each one.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import saved_values as SV  # noqa: E402

TOL = 1e-12
STAGES = ("a7report", "mt1", "mt2", "mt3")
TYPED_O_SIM = {"I_P": -1.0, "I_P2": 1.0, "I_S2": 1.0}             # analysis_v08_a3b.py:103 at commit 14e657f
TYPED_V2 = {"I_P": False, "I_P2": False, "I_S2": True}            # analysis_v08_a3b.py:472 at commit 14e657f
TYPED_A7 = {"A7a": "partial", "A7b": "partial"}                   # paper_v11.py stage_mt3 at commit 14e657f
TYPED_MT2 = {("A7a", "Cu"): "fail (c)", ("A7a", "Zn"): "fail (c)",
             ("A7b", "Cu"): "fail (a, b)", ("A7b", "Zn"): "fail (a, b)"}  # paper_v11.py stage_mt2 at commit 14e657f
V3_VALUES = SV.LOBFIT_V3.parent / "v3_index_values.csv"


def one_dir(root, stage):
    d = [p for p in (Path(root) / stage).iterdir() if p.is_dir()]
    if len(d) != 1:
        raise SystemExit(f"STOP: {root}/{stage} has {len(d)} folders, expected 1")
    return d[0]


def cmp_csv(a, b, label, diffs):
    A, B = pd.read_csv(a), pd.read_csv(b)
    if list(A.columns) != list(B.columns) or len(A) != len(B):
        diffs.append(dict(file=label, where="shape/columns", old=f"{A.shape}", new=f"{B.shape}"))
        return 0, 0.0
    n, worst = 0, 0.0
    for c in A.columns:
        x, y = A[c], B[c]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y) and not pd.api.types.is_bool_dtype(x):
            u, v = x.to_numpy(float), y.to_numpy(float)
            if not np.array_equal(np.isnan(u), np.isnan(v)):
                diffs.append(dict(file=label, where=f"{c} (NaN pattern)", old="", new=""))
            d = np.abs(u - v)
            d = d[~np.isnan(d)]
            n += d.size
            if d.size:
                worst = max(worst, float(d.max()))
                if d.max() > TOL:
                    i = int(np.nanargmax(np.abs(u - v)))
                    diffs.append(dict(file=label, where=f"{c} row {i}", old=repr(u[i]), new=repr(v[i])))
        else:
            sx, sy = x.astype(str).to_numpy(), y.astype(str).to_numpy()
            n += sx.size
            for i in np.where(sx != sy)[0]:
                diffs.append(dict(file=label, where=f"{c} row {int(i)}", old=sx[i], new=sy[i]))
    return n, worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    diffs, rows = [], []
    for s in STAGES:
        da, db = one_dir(a.baseline, s), one_dir(a.new, s)
        names_a = {p.name for p in da.iterdir() if p.suffix in (".csv", ".md", ".tex")}
        names_b = {p.name for p in db.iterdir() if p.suffix in (".csv", ".md", ".tex")}
        if names_a != names_b:
            diffs.append(dict(file=s, where="file list", old=str(sorted(names_a)), new=str(sorted(names_b))))
        for name in sorted(names_a & names_b):
            label = f"{s}/{name}"
            if name.endswith(".csv"):
                n, worst = cmp_csv(da / name, db / name, label, diffs)
                rows.append(dict(file=label, cells=n, max_abs_diff=worst))
            else:
                ta, tb = (da / name).read_text(encoding="utf-8"), (db / name).read_text(encoding="utf-8")
                if name == "report.md":
                    ta, tb = (re.sub(r"report git [0-9a-f]+", "report git X", t) for t in (ta, tb))
                if ta != tb:
                    diffs.append(dict(file=label, where="text", old=f"{len(ta)} chars", new=f"{len(tb)} chars"))
                rows.append(dict(file=label, cells=len(ta), max_abs_diff=0.0 if ta == tb else np.nan))

    def same(what, got, typed):
        ok = got == typed
        if not ok:
            diffs.append(dict(file="saved_values", where=what, old=str(typed), new=str(got)))
        return ok

    same("orientation", SV.orientation(), TYPED_O_SIM)
    same("V2 outcomes", SV.v2_outcomes(), TYPED_V2)
    same("A7 verdicts", SV.a7_verdicts(), TYPED_A7)
    mt2 = pd.read_csv(SV.MT2_RECORD)
    for (m, t), v in TYPED_MT2.items():
        got = mt2[(mt2.Method == m) & (mt2.Element == t) & (mt2["S2 group"] == "S2 full-mask")]["A7.6 cell"].iloc[0]
        same(f"M-T2 {m} {t} full-mask", got, v)

    import analysis_v08_a3b as Q
    vals_df = pd.read_csv(V3_VALUES)
    meta = vals_df[["soil", "smc"]]
    vals = {c: vals_df[c].to_numpy() for c in vals_df.columns if c not in ("soil", "smc")}
    V3 = Q.v3_table(vals, meta, SV.orientation(), SV.v2_outcomes()).drop(columns=["_per"])
    v3_tmp = out / "v3_indices_recomputed.csv"
    V3.to_csv(v3_tmp, index=False)
    n, worst = cmp_csv(SV.LOBFIT_V3, v3_tmp, "v3_indices (saved vs recomputed)", diffs)
    rows.append(dict(file="v3_indices (saved vs recomputed)", cells=n, max_abs_diff=worst))

    pd.DataFrame(rows).to_csv(out / "compared.csv", index=False)
    pd.DataFrame(diffs, columns=["file", "where", "old", "new"]).to_csv(out / "diff.csv", index=False)
    worst_all = float(np.nanmax([r["max_abs_diff"] for r in rows]))
    msg = (f"S2/S15 regression: {len(rows)} files, {sum(r['cells'] for r in rows)} cells or characters compared, "
           f"largest numeric difference {worst_all:.3e}, differences {len(diffs)} -> {'PASS' if not diffs else 'FAIL'}")
    (out / "meta.json").write_text(json.dumps(dict(baseline=a.baseline, new=a.new, tol=TOL, n_diffs=len(diffs),
                                                   max_abs_diff=worst_all), indent=1), encoding="utf-8")
    (out / "run_summary.txt").write_text(msg, encoding="utf-8")
    print(msg)
    if diffs:
        print(pd.DataFrame(diffs).head(30).to_string())
        raise SystemExit(1)


if __name__ == "__main__":
    main()
