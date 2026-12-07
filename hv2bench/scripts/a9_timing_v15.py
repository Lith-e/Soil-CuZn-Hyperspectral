#!/usr/bin/env python
"""v0.15-a9reg step 4: shapes, fit convergence, spike bands and the wall-time projection of the full A9 prediction
run, from a run_v15_a9 smoke folder. Reads array SHAPES and the stored seconds only: no prediction value is printed
or summarised, and no coverage, drift or width is computed.

    python a9_timing_v15.py --smoke results/v0.15/a9_smoke/<TS> --out <folder> [--workers 4]

Projection (reading): the smoke runs its units with the same number of workers as the full run, so the measured
per-unit seconds include the contention of 4 parallel workers. Full run = 75 inner units x (load + as-observed check
+ n_levels x seconds per copy + lab) + 5 full units x (load + check + lab), divided by the workers, plus the fits stage
and one worker start-up (hick_setup = the fits seconds, plus 60 s for the cached bundle load).
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--smoke", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--workers", type=int, default=4)
a = ap.parse_args()
sm, out = Path(a.smoke), Path(a.out)
out.mkdir(parents=True, exist_ok=True)
fits = json.loads((sm / "fits/fits.json").read_text(encoding="utf-8"))
S = pd.read_csv(sm / "fits/soil_fits.csv")
P = pd.read_csv(sm / "fits/pairs.csv")
T = pd.read_csv(sm / "fits/spike_bands.csv")
rows, shp = [], []
for p in sorted((sm / "hick_units").glob("*.npz")):
    c = json.loads((p.parent / (p.stem + "__check.json")).read_text(encoding="utf-8"))
    with np.load(p) as z:
        sc = z["seconds_copy"]
        rows.append(dict(unit=p.stem, n_te=c["n_te"], n_levels=c["n_levels"], load_s=float(z["load_s"]),
                         obs_s=float(z["seconds_obs"]), copy_s_mean=float(sc.mean()) if sc.size else np.nan,
                         copy_s_max=float(sc.max()) if sc.size else np.nan, lab_s=float(z["seconds_lab"]),
                         total_s=c["seconds"], check_worst=c["worst"], check_passed=c["passed"]))
        groups = {}
        for k in z.files:
            kind = ("te@lob" if "@lob@" in k else "lab" if k.endswith("_lab") else "other")
            if kind != "other":
                groups.setdefault((kind, z[k].shape), []).append(k)
        for (kind, s), ks in groups.items():
            shp.append(dict(unit=p.stem, kind=kind, shape=str(s), n_arrays=len(ks),
                            levels=",".join(sorted({k.split("@lob@")[1] for k in ks})) if kind == "te@lob" else ""))
U, SH = pd.DataFrame(rows), pd.DataFrame(shp)
U.to_csv(out / "unit_timing.csv", index=False)
SH.to_csv(out / "shapes.csv", index=False)
inner, full = U[U.unit.str.contains("inner")], U[U.unit.str.contains("full")]
n_lv = int(fits["n_converged"])
t_in = float((inner.load_s + inner.obs_s + inner.lab_s).mean() + n_lv * inner.copy_s_mean.mean())
t_full = float((full.load_s + full.obs_s + full.lab_s).mean()) if len(full) else t_in
setup_s = float(fits["seconds"]) + 60.0      # hick_setup (= fits seconds) + bundle load (about a minute, cached)
wall = (75 * t_in + 5 * t_full) / a.workers + float(fits["seconds"]) + setup_s
proj = dict(workers=a.workers, levels_full_run=n_lv, seconds_per_copy_mean=float(inner.copy_s_mean.mean()),
            seconds_per_copy_per_plot=float(inner.copy_s_mean.mean() / inner.n_te.mean()),
            load_s_mean=float(U.load_s.mean()), lab_s_inner_mean=float(inner.lab_s.mean()),
            seconds_per_inner_unit_projected=t_in, seconds_per_full_unit=t_full, wall_h=wall / 3600,
            over_12h=bool(wall / 3600 > 12))
(out / "projection.json").write_text(json.dumps(proj, indent=1), encoding="utf-8")
L = ["# A9 smoke: shapes, fit convergence, spike bands, timing (no prediction value, no coverage/drift/width)", "",
     f"Fits: {fits['n_converged']} of {fits['n_pairs']} pairs converged; soils not converged: "
     f"{fits['soils_not_converged'] or 'none'}; dropped pairs: {fits['dropped'] or 'none'}; pairs with a factor <= 0 at "
     f"some file wavelength: {fits['pairs_factor_le0'] or 'none'}.", "",
     S[["soil", "spectra", "smc_max", "r2", "rmse", "c_at_lower_end", "c_at_upper_end", "a_negative", "finite",
        "converged"]].to_markdown(index=False, floatfmt=".4g"), "",
     f"Spike (soil 14, theta 0, 1899-1900 nm, jump {fits['spike_jump']:+.4f}): bands touched", "",
     T.to_markdown(index=False, floatfmt=".4g") if len(T) else "none", "",
     "## Shapes", "", SH.to_markdown(index=False), "",
     "## Timing per unit (4 workers in parallel)", "", U.to_markdown(index=False, floatfmt=".3g"), "",
     "## Projection", "", "\n".join(f"- {k}: {v:.4g}" if isinstance(v, float) else f"- {k}: {v}" for k, v in proj.items()), ""]
(out / "smoke_report.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
s = (f"A9 smoke: {len(U)} units, as-observed check worst {U.check_worst.max():.1e}; fits {fits['n_converged']}/"
     f"{fits['n_pairs']} converged; spike bands {len(T)} ({int(T.in_analysis_model.sum()) if len(T) else 0} in the model); "
     f"{proj['seconds_per_copy_mean']:.2f} s per copy; projected wall {proj['wall_h']:.2f} h with {a.workers} workers")
(out / "run_summary.txt").write_text(s + "\n", encoding="utf-8")
print(s)
