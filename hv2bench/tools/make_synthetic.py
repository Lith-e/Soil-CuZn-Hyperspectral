#!/usr/bin/env python
"""Synthetic data in the exact HYPERVIEW2 file layout, for smoke-testing the pipeline only.
Numbers obtained on it mean nothing scientifically.

    python tools/make_synthetic.py --out /tmp/hv2_synth --wavelengths path/to/wavelengths.json
"""
import argparse
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

TARGETS = ["B", "Cu", "Zn", "Fe", "S", "Mn"]


def soil_curve(wl, om, clay, fe, rng):
    x = (wl - 400) / 2100
    base = 0.08 + 0.25 * x ** 0.6 * (1 - 0.6 * om)
    base -= 0.04 * clay * np.exp(-((wl - 2205) / 25) ** 2)
    base -= 0.03 * fe * np.exp(-((wl - 880) / 80) ** 2)
    base += 0.02 * fe * np.exp(-((wl - 600) / 60) ** 2)
    water = np.exp(-((wl - 1400) / 40) ** 2) + np.exp(-((wl - 1900) / 50) ** 2)
    return np.clip(base * (1 - 0.97 * water), 0, None)


def cube(spec_soil, spec_bg, H, W, n_soil, rng, noise):
    data = np.empty((len(spec_soil), H, W))
    mask = np.ones((H, W), bool)
    flat = rng.permutation(H * W)[:n_soil]
    mask.flat[flat] = False
    for i in range(H):
        for j in range(W):
            s = spec_bg if mask[i, j] else spec_soil
            data[:, i, j] = s * (1 + rng.normal(0, noise)) + rng.normal(0, noise * 0.05, len(s))
    return data, np.broadcast_to(mask, data.shape).copy()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--wavelengths", required=True)
    ap.add_argument("--n-train", type=int, default=240)
    ap.add_argument("--n-test", type=int, default=20)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--label-noise", type=float, default=1.0, help="<1 gives a stronger, learnable signal")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    out = Path(a.out)
    shutil.rmtree(out, ignore_errors=True)
    wlj = json.load(open(a.wavelengths))
    wl = {k: np.array(list(v.values()), float) for k, v in wlj.items()}
    (out).mkdir(parents=True)
    shutil.copy(a.wavelengths, out / "wavelengths.json")
    for split, n in (("train", a.n_train), ("test", a.n_test)):
        lat = rng.random((n, 3))  # om, clay, fe
        for s in (["hsi_airborne", "hsi_satellite", "msi_satellite"] if split == "train" else ["hsi_satellite", "msi_satellite"]):
            (out / split / s).mkdir(parents=True)
        for i in range(n):
            om, clay, fe = lat[i]
            bg = rng.random(3)
            k_p = rng.choice([0, 1, 2], p=[0.31, 0.68, 0.01])
            d, m = cube(soil_curve(wl["hsi_satellite_wavelengths"], om, clay, fe, rng),
                        soil_curve(wl["hsi_satellite_wavelengths"], *bg, rng), 2, 2, k_p, rng, 0.02)
            np.savez(out / split / "hsi_satellite" / f"{i:04d}.npz", data=d.astype(np.float32), mask=m)
            k_s = 1 if rng.random() < 0.2 else int(rng.integers(11, 19))
            H = 2 if k_s == 1 else 6
            d, m = cube(soil_curve(wl["msi_satellite_wavelengths"], om, clay, fe, rng),
                        soil_curve(wl["msi_satellite_wavelengths"], *bg, rng), H, H, k_s, rng, 0.02)
            np.savez(out / split / "msi_satellite" / f"{i:04d}.npz", data=d.astype(np.float32), mask=m)
            if split == "train":
                d, m = cube(soil_curve(wl["hsi_aerial_wavelengths"], om, clay, fe, rng),
                            soil_curve(wl["hsi_aerial_wavelengths"], *bg, rng), 16, 16, 156, rng, 0.01)
                np.savez(out / split / "hsi_airborne" / f"{i:04d}.npz", data=(d * 10000).astype(np.int16), mask=m)
        if split == "train":
            om, clay, fe = lat.T
            e = lambda s: rng.normal(0, s * a.label_noise, n)  # noqa: E731
            y = pd.DataFrame({
                "sample_index": np.arange(n),
                "B": np.round(0.85 + 0.2 * clay - 0.1 * fe + e(0.12), 1).clip(0.3),
                "Cu": np.round(2.6 + 0.4 * om + 0.2 * clay + e(0.3), 1).clip(1.6),
                "Zn": np.exp(1.5 + 0.5 * om + e(0.3)),
                "Fe": np.exp(5.3 + 0.4 * fe + e(0.2)),
                "S": np.exp(3.2 + 0.4 * om - 0.2 * clay + e(0.35)),
                "Mn": 89 + 20 * fe - 10 * om + e(15),
            })
            for a_, b_ in ((3, 50), (10, 77), (20, 120)):  # duplicate label pairs, as in the real data
                if b_ < n:
                    y.loc[b_, TARGETS] = y.loc[a_, TARGETS].values
            y.to_csv(out / "train_gt.csv", index=False)
    print(f"synthetic HYPERVIEW2 layout written to {out}")


if __name__ == "__main__":
    main()
