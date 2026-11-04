"""Follow-up checks on HYPERVIEW2 that the main audit raised (logged with runlog.Run).

    .venv\\Scripts\\python.exe scripts\\audit_extra_checks.py

Needs the caches written by scripts/audit_hyperview2.py (data/features/*).
Writes runs/<timestamp>_audit_extra_checks/extra_checks.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import Run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "HYPERVIEW2"
FEAT = ROOT / "data" / "features"
TARGETS = ["B", "Cu", "Zn", "Fe", "S", "Mn"]
SEED = 0


def main(run: Run) -> None:
    out: dict = {}
    wl = json.loads((DATA / "wavelengths.json").read_text())

    # 1. Airborne: band-varying masks, saturated (15000) and negative values inside the soil mask.
    varying, saturated, negative = [], [], []
    for f in sorted((DATA / "train" / "hsi_airborne").glob("*.npz")):
        with np.load(f) as z:
            d, m = z["data"], z["mask"]
        i = int(f.stem)
        if not (m == m[0]).all():
            varying.append(i)
        s = d[:, ~m[0]]
        if (s >= 15000).any():
            saturated.append(i)
        if (s < 0).any():
            negative.append(i)
    out["airborne"] = {"band_varying_mask": varying, "has_value_15000": saturated,
                       "n_files_with_negative_values": len(negative)}

    # 2. Soil-pixel count distributions (Sentinel-2 is bimodal: ~15 px or exactly 1 px).
    tabs = {(s, m): pd.read_csv(FEAT / f"{s}_{m}_files.csv").set_index("sample_index")
            for s, m in [("train", "hsi_airborne"), ("train", "hsi_satellite"), ("train", "msi_satellite"),
                         ("test", "hsi_satellite"), ("test", "msi_satellite")]}
    out["soil_pixel_counts"] = {f"{s}/{m}": {int(k): int(v) for k, v in t.n_valid.value_counts().sort_index().items()}
                                for (s, m), t in tabs.items()}
    out["patch_shapes"] = {f"{s}/{m}": {f"{h}x{w}": int(v) for (h, w), v in t[["H", "W"]].value_counts().items()}
                           for (s, m), t in tabs.items() if m != "hsi_airborne"}
    s2, pr, air = tabs[("train", "msi_satellite")], tabs[("train", "hsi_satellite")], tabs[("train", "hsi_airborne")]
    one = s2.n_valid <= 2
    out["s2_one_pixel_fields"] = {
        "n_train": int(one.sum()), "n_test": int((tabs[("test", "msi_satellite")].n_valid <= 2).sum()),
        "prisma_fully_masked_rate_in_these": round(float(pr.n_valid[one].eq(0).mean()), 3),
        "prisma_fully_masked_rate_in_others": round(float(pr.n_valid[~one].eq(0).mean()), 3),
        "airborne_soil_px_median_in_these": float(air.n_valid[one].median()),
    }

    # 3. PRISMA low-signal bands (median field-mean reflectance < 0.05), as contiguous runs.
    wl_p = np.array(list(wl["hsi_satellite_wavelengths"].values()))
    xp = np.load(FEAT / "train_hsi_satellite.npz")["mean"]
    med = np.median(xp, 0)
    low = np.where(med < 0.05)[0]
    runs = np.split(low, np.where(np.diff(low) != 1)[0] + 1)
    out["prisma_low_signal_runs"] = [{"bands": [int(r[0]), int(r[-1])], "nm": [round(float(wl_p[r[0]])),
                                      round(float(wl_p[r[-1]]))], "max_median_reflectance": round(float(med[r].max()), 3)}
                                     for r in runs]
    out["prisma_spacing_nm"] = {"min": round(float(np.diff(wl_p).min()), 2), "max": round(float(np.diff(wl_p).max()), 2),
                                "smallest_gap_between_bands": [int(np.argmin(np.diff(wl_p))),
                                                               int(np.argmin(np.diff(wl_p))) + 1]}
    wl_a = np.array(list(wl["hsi_aerial_wavelengths"].values()))
    k = int(np.argmax(np.diff(wl_a) > 4))
    out["airborne_spacing_nm"] = {"below_switch": round(float(np.diff(wl_a[:k]).mean()), 2),
                                  "above_switch": round(float(np.diff(wl_a[k + 1:]).mean()), 2),
                                  "switch_after_band": k, "switch_wavelength_nm": float(wl_a[k])}

    # 4. Duplicate label vectors: are the paired fields spectrally closer than random pairs?
    gt = pd.read_csv(DATA / "train_gt.csv")
    a = np.load(FEAT / "train_hsi_airborne.npz")["mean"]
    rng = np.random.default_rng(SEED)
    i, j = rng.integers(0, len(a), 5000), rng.integers(0, len(a), 5000)
    keep = i != j
    rand_diff = np.abs(a[i[keep]] - a[j[keep]]).max(1)
    dup = gt[gt[TARGETS].duplicated(keep=False)].copy()
    dup["key"] = dup[TARGETS].round(6).astype(str).agg("|".join, axis=1)
    pairs = []
    for _, g in dup.groupby("key"):
        ix = g.sample_index.tolist()
        dmax = float(np.abs(a[ix[0]] - a[ix[1]]).max())
        pairs.append({"fields": ix, "airborne_max_abs_diff": round(dmax, 1),
                      "percentile_vs_random_pairs": round(float((rand_diff < dmax).mean() * 100), 1)})
    out["duplicate_label_pairs"] = pairs

    # 5. Test fields whose PRISMA spectrum is identical to a train field.
    ptr, pte = np.load(FEAT / "train_hsi_satellite.npz"), np.load(FEAT / "test_hsi_satellite.npz")
    keys = {r.tobytes(): int(n) for n, r in zip(ptr["sample_index"], np.round(ptr["mean"], 6))}
    out["test_prisma_identical_to_train"] = [{"test": int(n), "train": keys[r.tobytes()]}
                                             for n, r in zip(pte["sample_index"], np.round(pte["mean"], 6))
                                             if r.tobytes() in keys]

    # 6. Example submission file shipped with the data.
    sub = pd.read_csv(DATA / "submission.csv")
    out["submission_csv"] = {"rows": len(sub), "columns": sub.columns.tolist(),
                             "constant_prediction": bool((sub.drop(columns="sample_index").nunique() == 1).all())}

    run.save_json("extra_checks.json", out)
    print(json.dumps(out, indent=1))
    run.summary = (f"S2 1-px fields {out['s2_one_pixel_fields']['n_train']}; dup-label pairs {len(pairs)}; "
                   f"PRISMA low-signal runs {len(runs)}")


if __name__ == "__main__":
    with Run("audit_extra_checks", config={"seed": SEED}, purpose="Follow-up data-quality checks") as r:
        main(r)
