#!/usr/bin/env python
"""v0.16-a10reg: export the outer CV folds (hv2bench.cv.repeated_folds(make_groups(y, PRISMA patch), 5, 3, 0); the folds of
every B result) as fold_indices.csv with columns sample_index, repeat, fold. Inputs only; no label value is written.

sample_index = row of the training bundle (hv2bench.data.load_bundle(..., "train")), 0..1875, the index used in every
saved unit (te, cal) and interval file (sample_index).

Checks (STOP on any failure): every plot is in exactly one fold per repeat; for each of the 15 outer folds, te of the
saved full unit and of all 5 inner units of B (results/v0.8/a3/units) equals the exported fold, and the union of the
inner units' cal equals the exported training rows.

    python export_folds_v16.py --out <folder> [--docs docs/fold_indices.csv]     (--docs: never overwritten)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402

ROOT = A.ROOT


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--docs", default=None)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    b = load_bundle(ROOT / "data/HYPERVIEW2", "train", cache_dir=ROOT / "data/features/hv2bench")
    folds = repeated_folds(make_groups(b.y, b.patch["prisma"]), 5, 3, 0)
    n = len(b.y)
    rows = []
    for r in range(3):
        f_r = np.asarray(folds[r])
        if f_r.shape != (n,) or set(np.unique(f_r)) != set(range(5)):
            raise SystemExit(f"STOP: repeat {r}: fold vector is not one fold 0-4 per plot")
        rows.append(pd.DataFrame(dict(sample_index=np.arange(n), repeat=r, fold=f_r.astype(int))))
    T = pd.concat(rows, ignore_index=True)
    checks = []
    for r in range(3):
        for f in range(5):
            full, inner, te, cal, k_of = A.fold_units(ROOT / "results/v0.8/a3/units", r, f, "B")
            exp_te = T[(T.repeat == r) & (T.fold == f)].sample_index.values
            exp_tr = T[(T.repeat == r) & (T.fold != f)].sample_index.values
            ok = (np.array_equal(np.sort(te), exp_te) and all(np.array_equal(np.sort(u["te"]), exp_te) for u in inner)
                  and np.array_equal(np.sort(cal), exp_tr) and len(np.unique(cal)) == len(cal))
            checks.append(dict(repeat=r, fold=f, n_test=len(exp_te), n_train=len(exp_tr), units_checked=1 + len(inner), match=ok))
            if not ok:
                raise SystemExit(f"STOP: r{r}f{f}: saved units differ from the exported fold")
    p = out / "fold_indices.csv"
    T.to_csv(p, index=False, lineterminator="\n")
    pd.DataFrame(checks).to_csv(out / "fold_checks.csv", index=False)
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    info = dict(rows=len(T), plots=n, repeats=3, folds=5, sha256=sha, checks_passed=len(checks),
                source="hv2bench.cv.repeated_folds(make_groups(b.y, b.patch['prisma']), 5, 3, 0)")
    if a.docs:
        d = Path(a.docs)
        if d.exists():
            raise SystemExit(f"STOP: {d} exists; never overwritten")
        shutil.copyfile(p, d)
        info["docs_copy"] = str(d)
        info["docs_sha256"] = hashlib.sha256(d.read_bytes()).hexdigest()
    (out / "meta.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    s = f"fold_indices.csv: {len(T)} rows ({n} plots x 3 repeats); 15/15 folds match the saved B units (full + 5 inner); sha256 {sha[:16]}"
    (out / "run_summary.txt").write_text(s + "\n", encoding="utf-8")
    print(s)


if __name__ == "__main__":
    main()
