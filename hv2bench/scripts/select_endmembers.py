#!/usr/bin/env python
"""v0.5 Task 0 (PREREGISTRATION.md A1.8): apply the splib07a endmember selection rule (hv2bench/usgs.py).

    python scripts/select_endmembers.py --lib data/USGS_splib07/ASCIIdata_splib07a --out results/v0.5/endmembers

Writes all_records.csv (every chapter M and V spectrum with its decision and reason), selection.csv (the
included spectra with SHA-256) and selection.md. No spectrum is modelled.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import __version__  # noqa: E402
from hv2bench.usgs import scan  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import git_info  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lib", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    D = pd.DataFrame(scan(a.lib))
    D.to_csv(out / "all_records.csv", index=False)
    S = D[D.included].sort_values(["type", "record"])
    S.to_csv(out / "selection.csv", index=False)
    git = git_info(Path(__file__).resolve().parents[2])
    L = [f"# splib07a endmembers selected by the A1.8 rule", "",
         f"hv2bench {__version__}, git {git['git_hash']}. Library {a.lib}. Chapters scanned: M (minerals), V "
         f"(vegetation): {len(D)} spectra.", ""]
    for t, g in S.groupby("type"):
        L += [f"## {t} ({len(g)})", "", "| Record | Sample name | Instrument | Purity | File |", "|---|---|---|---|---|"]
        L += [f"| {r.record} | {r.name} | {r.instrument} | {r.purity} | {r.file} |" for r in g.itertuples()]
        L.append("")
    X = D[(~D.included) & D.type.notna()]
    L += [f"## Matched a type but excluded ({len(X)})", "", "| Type | Record | Sample name | Reason |", "|---|---|---|---|"]
    L += [f"| {r.type} | {r.record} | {r.name} | {r.reason} |" for r in X.sort_values(["type", "record"]).itertuples()]
    (out / "selection.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    counts = S.groupby("type").size().to_dict()
    (out / "meta.json").write_text(json.dumps({"version": __version__, **git, "lib": a.lib, "counts": counts}, indent=2))
    (out / "run_summary.txt").write_text("A1.8 selection: " + ", ".join(f"{k} {v}" for k, v in counts.items()),
                                         encoding="utf-8")
    print(counts)


if __name__ == "__main__":
    main()
