"""Compare the output folders of two runs of the same analysis stage, file by file. No model, no label, no fit.

    python compare_outputs.py --pair <name>=<old folder>::<new folder> [--pair ...] --out <folder>

For every file of either folder: byte-identical or not; for tables (csv, parquet, npz) also the largest absolute and
relative difference over all numeric cells and the number of non-numeric cells that differ; for text (md, json) the
number of lines that differ. Writes <out>/analysis/compare/<timestamp>/{files.csv, table.md, meta.json} (a NEW folder)
and <out>/run_summary.txt. Only aggregates of differences are written; no data value is copied.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

TABLES = (".csv", ".parquet", ".npz")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def num_diff(a, b):
    """(max abs diff, max rel diff, cells that differ) of two numeric arrays of the same shape; NaN equals NaN."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    both_nan = np.isnan(a) & np.isnan(b)
    with np.errstate(invalid="ignore"):
        d = np.where(both_nan | (a == b), 0.0, np.abs(a - b))
    d = np.where(np.isnan(d), np.inf, d)  # NaN on one side only
    with np.errstate(divide="ignore", invalid="ignore"):
        rel = np.where(d == 0, 0.0, d / np.maximum(np.abs(a), np.abs(b)))
    rel = np.where(np.isnan(rel), np.inf, rel)
    return (float(d.max()) if d.size else 0.0, float(rel.max()) if rel.size else 0.0, int((d > 0).sum()))


def frame_diff(A, B):
    if list(A.columns) != list(B.columns) or len(A) != len(B):
        return dict(shape_equal=False, note=f"shape or columns differ: {A.shape} vs {B.shape}")
    mx = mr = 0.0
    nn = ns = 0
    for c in A.columns:
        if pd.api.types.is_numeric_dtype(A[c]) and pd.api.types.is_numeric_dtype(B[c]):
            d, r, n = num_diff(A[c].values, B[c].values)
            mx, mr, nn = max(mx, d), max(mr, r), nn + n
        else:
            ns += int((A[c].astype(str).values != B[c].astype(str).values).sum())
    return dict(shape_equal=True, max_abs_diff=mx, max_rel_diff=mr, numeric_cells_differ=nn, other_cells_differ=ns)


def compare_file(p, q):
    ext = p.suffix.lower()
    if ext == ".csv":
        return frame_diff(pd.read_csv(p), pd.read_csv(q))
    if ext == ".parquet":
        return frame_diff(pd.read_parquet(p), pd.read_parquet(q))
    if ext == ".npz":
        a, b = np.load(p, allow_pickle=False), np.load(q, allow_pickle=False)
        if sorted(a.files) != sorted(b.files):
            return dict(shape_equal=False, note="npz keys differ")
        mx = mr = 0.0
        nn = ns = 0
        for k in a.files:
            if a[k].shape != b[k].shape:
                return dict(shape_equal=False, note=f"shape differs in {k}")
            if np.issubdtype(a[k].dtype, np.number):
                d, r, n = num_diff(a[k], b[k])
                mx, mr, nn = max(mx, d), max(mr, r), nn + n
            else:
                ns += int(np.sum(a[k] != b[k]))
        return dict(shape_equal=True, max_abs_diff=mx, max_rel_diff=mr, numeric_cells_differ=nn, other_cells_differ=ns)
    if ext in (".md", ".json", ".txt"):
        la, lb = p.read_text(encoding="utf-8").splitlines(), q.read_text(encoding="utf-8").splitlines()
        n = sum(x != y for x, y in zip(la, lb)) + abs(len(la) - len(lb))
        return dict(lines=max(len(la), len(lb)), lines_differ=n)
    return {}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pair", action="append", required=True, help="<name>=<old folder>::<new folder>")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    t0 = time.time()
    out = Path(args.out)
    an = out / "analysis" / "compare" / time.strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)
    rows = []
    for spec in args.pair:
        name, rest = spec.split("=", 1)
        old, new = (Path(x) for x in rest.split("::"))
        if not old.is_dir() or not new.is_dir() or old.resolve() == new.resolve():
            raise SystemExit(f"{name}: need two different existing folders: {old} | {new}")
        for fn in sorted({p.name for p in old.iterdir()} | {p.name for p in new.iterdir()}):
            p, q = old / fn, new / fn
            row = dict(stage=name, file=fn, old=old.as_posix(), new=new.as_posix(), in_old=p.exists(), in_new=q.exists())
            if p.exists() and q.exists():
                row["bytes_identical"] = sha(p) == sha(q)
                row |= compare_file(p, q)
            rows.append(row)
            print(row, flush=True)
    R = pd.DataFrame(rows)
    for c, v in dict(bytes_identical=False, shape_equal=False, max_abs_diff=np.nan, max_rel_diff=np.nan,
                     numeric_cells_differ=0, other_cells_differ=0, lines_differ=np.nan).items():
        if c not in R:
            R[c] = v
    R.to_csv(an / "files.csv", index=False)
    is_tab = R.file.str.lower().str.endswith(TABLES)
    L = ["# Comparison of two runs of the same stage (no model, no label)", "",
         "| Stage | Files in old / new | Data tables | Byte-identical tables | Same shape and columns | Largest abs. difference "
         "| Largest rel. difference | Numeric cells that differ | Other cells that differ | Lines of table.md that differ |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    summ = []
    for name, g in R.groupby("stage", sort=False):
        t = g[is_tab[g.index]]
        ok = bool((t.shape_equal == True).all()) and bool(g.in_old.all() and g.in_new.all())  # noqa: E712
        mx = float(t.max_abs_diff.max()) if ok and len(t) else float("nan")
        mr = float(t.max_rel_diff.max()) if ok and len(t) else float("nan")
        nb = int((t.bytes_identical == True).sum())  # noqa: E712
        md = g[g.file == "table.md"].lines_differ
        md = "n/a" if md.empty or md.isna().all() else str(int(md.iloc[0]))
        L.append(f"| {name} | {int(g.in_old.sum())} / {int(g.in_new.sum())} | {len(t)} | {nb} | {'yes' if ok else 'NO'} | {mx:.3g} | {mr:.3g} | "
                 f"{int(t.numeric_cells_differ.fillna(0).sum()) if ok else 'n/a'} | {int(t.other_cells_differ.fillna(0).sum()) if ok else 'n/a'} | {md} |")
        summ.append(f"{name}: {len(t)} tables, {nb} byte-identical, largest abs diff {mx:.3g}" + ("" if ok else " (FILES OR SHAPES DIFFER)"))
    L += ["", "Every file is listed in files.csv. meta.json holds the run time, the folder and the git hash, so it always differs;",
          "a figure (png) is compared by bytes only.", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    res = {"summary": "comparison of re-runs with the original outputs: " + "; ".join(summ) + f" | {an.as_posix()}"}
    (an / "meta.json").write_text(json.dumps({"pairs": args.pair, "seconds": round(time.time() - t0, 1), "result": res}, indent=2),
                                  encoding="utf-8")
    (out / "run_summary.txt").write_text(res["summary"], encoding="utf-8")
    print("\n".join(L))
    print(res["summary"])


if __name__ == "__main__":
    main()
