"""Read-only check: are masked (non-soil) pixels stored as 0 in the raw HYPERVIEW2 cubes? S2 and, for comparison, PRISMA.

For every plot of a split (default train) and each sensor: count pixels with mask == True (not soil; numpy MaskedArray
convention, as in data/HYPERVIEW2/starter_pack.py) and mask == False (soil), how many of them are exactly 0 in all
bands, and in how many plots every masked (resp. soil) pixel is 0. Also checks that the mask is the same in every band
and prints mask counts and a few raw values for three example plots (no-soil, one soil pixel, most masked).

Written for the A6 outcome note: the G2 non-soil mean columns (hv2bench/hv2bench/data.py s2_within_plot) were 0 for
every plot. Inputs only (no labels), no fit. Outputs in --out: check.json, table.md, run_summary.txt.

    python hv2bench/scripts/check_s2_mask_zeros.py --data-dir data/HYPERVIEW2 --out <folder>
"""
import argparse
import json
from pathlib import Path

import numpy as np

SENSORS = {"s2": ("msi_satellite", [0, 3, 7]), "prisma": ("hsi_satellite", [10, 60, 150])}  # folder, example bands


def scan(folder: Path):
    files = sorted(folder.glob("*.npz"))
    t = dict(plots=0, masked_px=0, masked_px_all_bands_zero=0, soil_px=0, soil_px_all_bands_zero=0,
             plots_with_masked_px=0, plots_every_masked_px_zero=0, plots_with_soil_px=0, plots_every_soil_px_zero=0,
             plots_no_soil_px=0, plots_one_soil_px=0, plots_mask_differs_between_bands=0)
    per = []
    for f in files:
        with np.load(f, allow_pickle=False) as z:
            d, m = z["data"], np.broadcast_to(z["mask"].astype(bool), z["data"].shape)
        t["plots_mask_differs_between_bands"] += int(not (m == m[:1]).all())
        m0 = m[0]
        mz, sz = (d[:, m0] == 0).all(0), (d[:, ~m0] == 0).all(0)
        n_m, n_s = int(m0.sum()), int((~m0).sum())
        t["plots"] += 1
        t["masked_px"] += n_m
        t["masked_px_all_bands_zero"] += int(mz.sum())
        t["soil_px"] += n_s
        t["soil_px_all_bands_zero"] += int(sz.sum())
        t["plots_with_masked_px"] += int(n_m > 0)
        t["plots_every_masked_px_zero"] += int(n_m > 0 and mz.all())
        t["plots_with_soil_px"] += int(n_s > 0)
        t["plots_every_soil_px_zero"] += int(n_s > 0 and sz.all())
        t["plots_no_soil_px"] += int(n_s == 0)
        t["plots_one_soil_px"] += int(n_s == 1)
        per.append({"file": f.name, "n_soil": n_s, "n_masked": n_m, "n_px": int(m0.size)})
    return t, per


def example(path: Path, bands, k=2):
    with np.load(path, allow_pickle=False) as z:
        d, m = z["data"], np.broadcast_to(z["mask"].astype(bool), z["data"].shape)
    m0 = m[0]
    px = lambda sel: [{"pixel": [int(i), int(j)], "values": [round(float(v), 6) for v in d[bands, i, j]]}
                      for i, j in np.argwhere(sel)[:k]]
    return {"file": path.name, "shape": list(d.shape), "dtype": str(d.dtype), "mask_true": int(m0.sum()),
            "mask_false": int((~m0).sum()), "bands": bands, "masked_pixels": px(m0), "soil_pixels": px(~m0)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", default="data/HYPERVIEW2")
    ap.add_argument("--split", default="train")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    root, out = Path(a.data_dir) / a.split, Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    res = {s: scan(root / folder) for s, (folder, _) in SENSORS.items()}
    tot = {s: t for s, (t, _) in res.items()}
    for s, t in tot.items():
        print(s, json.dumps(t))

    # examples: one plot without soil pixel (PRISMA; train S2 has none), one with one S2 soil pixel, most masked S2
    s2, pr = res["s2"][1], res["prisma"][1]
    picks = {"no soil pixel (PRISMA)": next((p["file"] for p in pr if p["n_soil"] == 0), None),
             "one S2 soil pixel": next((p["file"] for p in s2 if p["n_soil"] == 1), None),
             "most masked S2 (>1 soil pixel)": max((p for p in s2 if p["n_soil"] > 1),
                                                   key=lambda p: p["n_masked"] / p["n_px"])["file"]}
    ex = {lab: {s: example(root / folder / f, b) for s, (folder, b) in SENSORS.items()}
          for lab, f in picks.items() if f is not None}

    (out / "check.json").write_text(json.dumps({"split": a.split, "data_dir": a.data_dir, "totals": tot,
                                                "examples": ex}, indent=2), encoding="utf-8")

    def frac(n, d):
        return f"{n:,} / {d:,} ({100 * n / d:.1f}%)" if d else "n/a"
    rows = [("mask == True pixels exactly 0 in all bands", "masked_px_all_bands_zero", "masked_px"),
            ("plots where every mask == True pixel is 0", "plots_every_masked_px_zero", "plots_with_masked_px"),
            ("mask == False (soil) pixels exactly 0 in all bands", "soil_px_all_bands_zero", "soil_px"),
            ("plots where every soil pixel is 0", "plots_every_soil_px_zero", "plots_with_soil_px")]
    L = [f"# Masked-pixel zero check ({a.split}, {tot['s2']['plots']} plots)", "",
         "| | S2 | PRISMA |", "|---|---|---|"]
    L += [f"| {lab} | {frac(tot['s2'][n], tot['s2'][d])} | {frac(tot['prisma'][n], tot['prisma'][d])} |"
          for lab, n, d in rows]
    L += [f"| plots with no / one soil pixel | {tot['s2']['plots_no_soil_px']} / {tot['s2']['plots_one_soil_px']} | "
          f"{tot['prisma']['plots_no_soil_px']} / {tot['prisma']['plots_one_soil_px']} |",
          f"| plots whose mask differs between bands | {tot['s2']['plots_mask_differs_between_bands']} | "
          f"{tot['prisma']['plots_mask_differs_between_bands']} |", "", "## Examples", ""]
    for lab, e in ex.items():
        for s, v in e.items():
            L.append(f"- {lab}, {s} {v['file']} {v['shape']}: mask True {v['mask_true']}, False {v['mask_false']}; "
                     f"bands {v['bands']} masked {[p['values'] for p in v['masked_pixels']]}, "
                     f"soil {[p['values'] for p in v['soil_pixels']]}")
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))

    t, p = tot["s2"], tot["prisma"]
    (out / "run_summary.txt").write_text(
        f"S2 masked px all-zero {t['masked_px_all_bands_zero']}/{t['masked_px']}, plots {t['plots_every_masked_px_zero']}"
        f"/{t['plots_with_masked_px']}; S2 soil px all-zero {t['soil_px_all_bands_zero']}/{t['soil_px']}; "
        f"PRISMA masked px all-zero {p['masked_px_all_bands_zero']}/{p['masked_px']}", encoding="utf-8")


if __name__ == "__main__":
    main()
