#!/usr/bin/env python
"""v0.9: Amendment A6 features (PREREGISTRATION.md, "Amendment A6", tag prereg-v1-a6). Inputs only; no label is read.

    python prep_a6.py --data-dir data/HYPERVIEW2 --cache-dir data/features/hv2bench --out <run results folder>

For each split (train, test) the S2 cubes are read from the raw files and the A6.1 columns are written to
<cache-dir>/<split>_s2_within.npz (next to the existing <split>_features.npz), see hv2bench.data.s2_within_plot:
  G1 (36 columns): per band SD (ddof 0), 25th and 75th percentile of the soil pixels (one-pixel plots: SD 0,
                   percentiles = the pixel value);
  G2 (13 columns): per band mean of the masked (non-soil) pixels (B's soil mean if the plot has none) and the
                   soil-pixel fraction.
A cache file that exists is never overwritten (skipped; delete it by hand to rebuild). The test split is extracted
only to report the same checks; no A6 analysis uses it.

Checks written to <out>/checks.json and <out>/table.md: plots, plots with no non-soil pixel, one-pixel plots, NaN/inf,
column ranges, the soil mean recomputed here against the cached masked S2 mean that B uses (must agree to 1e-12),
and how many plots have masked pixels that are exactly 0 in all 12 bands.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import __version__  # noqa: E402
from hv2bench.data import S2_WITHIN_FILE, extract_s2_within, load_bundle, s2_within_names  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis_v07 import md_table  # noqa: E402
from run_conformal import git_info  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def signature(g1, g2):
    h = hashlib.sha256()
    for a in (g1, g2):
        h.update(np.ascontiguousarray(a, np.float64).tobytes())
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--cache-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out, cache = Path(args.out), Path(args.cache_dir)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    n1, n2 = s2_within_names()
    checks, rng_rows = {}, []
    for split in ("train", "test"):
        p = cache / S2_WITHIN_FILE.format(split=split)
        if p.exists():
            print(f"{p} exists: skipped (never overwritten)", flush=True)
            with np.load(p, allow_pickle=False) as z:
                d = {k: z[k] for k in z.files}
            status = "existing file reused"
        else:
            d = extract_s2_within(args.data_dir, split)
            d |= {"g1_names": np.array(n1), "g2_names": np.array(n2), "signature": signature(d["g1"], d["g2"]),
                  "version": __version__, "git_hash": git_info(ROOT)["git_hash"]}
            tmp = p.parent / (p.stem + ".tmp.npz")
            np.savez_compressed(tmp, **d)
            tmp.replace(p)
            status = "written"
            print(f"{p} written", flush=True)
        g1, g2 = d["g1"], d["g2"]
        assert g1.shape[1] == 36 and g2.shape[1] == 13, (g1.shape, g2.shape)
        assert signature(g1, g2) == str(d["signature"])
        b = load_bundle(args.data_dir, split, cache_dir=args.cache_dir, sensors=("prisma", "s2"))
        sm_diff = float(np.abs(d["soil_mean"] - b.masked["s2"]).max())
        one = d["n_soil"] == 1
        ns = d["n_soil"]
        c = {"status": status, "file": str(p.resolve().relative_to(ROOT)).replace("\\", "/"), "signature": str(d["signature"]),
             "plots": int(len(g1)), "plots_no_nonsoil_pixel": int((d["n_nonsoil"] == 0).sum()),
             "plots_one_soil_pixel": int(one.sum()), "plots_two_soil_pixels": int((ns == 2).sum()),
             "plots_s2_one_pixel_group (n_soil <= 2)": int((ns <= 2).sum()),
             "nan": int(np.isnan(g1).sum() + np.isnan(g2).sum()), "inf": int(np.isinf(g1).sum() + np.isinf(g2).sum()),
             "one_pixel_sd_all_zero": bool((g1[one, :12] == 0).all()),
             "one_pixel_p25_eq_p75_eq_soil_mean": bool((g1[one, 12:24] == d["soil_mean"][one]).all()
                                                       and (g1[one, 24:36] == d["soil_mean"][one]).all()),
             "soil_mean_vs_cached_masked_s2_max_abs_diff": sm_diff,
             "plots_with_all_masked_pixels_exactly_zero": int(d["nonsoil_all_zero"].sum()),
             "G2_nonsoil_mean_max_abs": float(np.abs(g2[:, :12]).max()),
             "soil_fraction_min_max": [float(g2[:, 12].min()), float(g2[:, 12].max())]}
        if sm_diff > 1e-12:
            raise SystemExit(f"{split}: soil mean differs from the cached masked S2 mean by {sm_diff:.3e}")
        checks[split] = c
        for names, G in ((n1, g1), (n2, g2)):
            for j, n in enumerate(names):
                rng_rows.append(dict(split=split, column=n, min=G[:, j].min(), p50=np.median(G[:, j]), max=G[:, j].max(),
                                     n_distinct=len(np.unique(G[:, j]))))
    R = pd.DataFrame(rng_rows)
    R.to_csv(out / "column_ranges.csv", index=False)
    (out / "checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    tr = checks["train"]
    rows = [{"Check": k, **{s: str(checks[s][k]) for s in ("train", "test")}} for k in tr if k not in ("file",)]
    rt = R[R.split == "train"].copy()
    for k in ("min", "p50", "max"):
        rt[k] = rt[k].map(lambda v: f"{v:.4g}")
    L = ["# A6 features (prereg-v1-a6): S2 within-plot columns, inputs only", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Files: "
         + ", ".join(checks[s]["file"] for s in ("train", "test")) + ". The test split is extracted for the checks only.",
         "", md_table(pd.DataFrame(rows)), "", "## Column ranges (train)", "",
         md_table(rt[["column", "min", "p50", "max", "n_distinct"]]), ""]
    if tr["plots_with_all_masked_pixels_exactly_zero"] == tr["plots"]:
        L += ["**Note:** in every plot all masked (non-soil) S2 pixels are exactly 0 in all 12 bands, so the G2 non-soil "
              "mean spectrum is 0 for every plot (12 constant columns); G2's only varying column is the soil-pixel "
              "fraction.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    (out / "run_summary.txt").write_text(
        f"A6 features: train {tr['plots']} plots, no non-soil pixel {tr['plots_no_nonsoil_pixel']}, one soil pixel "
        f"{tr['plots_one_soil_pixel']}, NaN {tr['nan']}, inf {tr['inf']}, masked pixels all exactly 0 in "
        f"{tr['plots_with_all_masked_pixels_exactly_zero']} plots; soil mean vs B's cache {tr['soil_mean_vs_cached_masked_s2_max_abs_diff']:.1e}",
        encoding="utf-8")
    print("\n".join(L))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
