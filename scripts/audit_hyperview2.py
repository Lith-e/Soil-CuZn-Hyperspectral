"""Audit the HYPERVIEW2 dataset: file structure, masks, targets, leakage risks, quick baselines.

Run from the project root:
    .venv\\Scripts\\python.exe scripts\\audit_hyperview2.py

Resumable (CLAUDE.md rule 7): per-modality scans are cached in data/features/ and each finished
baseline row is cached in reports/audit/quick_baselines.csv, so a re-run skips finished work.
Logged (rule 6): every run gets a folder in runs/ via runlog.Run.

Outputs:
    reports/audit/summary.json       all numbers in machine-readable form
    reports/audit/*.png              figures
    data/features/<split>_<mod>.npz  per-field mean/std spectra (reused later for modelling)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from scipy import stats  # noqa: E402
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor  # noqa: E402
from sklearn.linear_model import RidgeCV  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from sklearn.model_selection import KFold, cross_val_predict  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import Run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "HYPERVIEW2"
OUT = ROOT / "reports" / "audit"
FEAT = ROOT / "data" / "features"
SEED = 0
TARGETS = ["B", "Cu", "Zn", "Fe", "S", "Mn"]
SPLITS = {"train": ["hsi_airborne", "hsi_satellite", "msi_satellite"], "test": ["hsi_satellite", "msi_satellite"]}
WL_KEY = {"hsi_airborne": "hsi_aerial_wavelengths", "hsi_satellite": "hsi_satellite_wavelengths",
          "msi_satellite": "msi_satellite_wavelengths"}
LABEL = {"hsi_airborne": "Airborne HSI (HySpex)", "hsi_satellite": "PRISMA HSI", "msi_satellite": "Sentinel-2 MSI"}

# Palette from the dataviz reference instance (light mode).
BLUE, ORANGE, INK, INK2, GRID = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#e6e5e0"
plt.rcParams.update({
    "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "axes.edgecolor": GRID,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "font.size": 9, "axes.titlesize": 10, "lines.linewidth": 2,
})


# ---------------------------------------------------------------- scanning
def scan(split: str, mod: str) -> tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    """Read every field of one split/modality. Returns per-file stats and per-field mean/std spectra.

    Mask convention (numpy masked array): True = masked = NOT soil. If a field has no soil pixel,
    we fall back to all pixels and flag it, so every field still gets a spectrum.
    """
    rows, means, stds = [], [], []
    zero_count = None  # per band: number of fields where the band has an exact 0 in the used pixels
    for f in sorted((DATA / split / mod).glob("*.npz")):
        with np.load(f) as z:
            d, m = z["data"], z["mask"]
        c, h, w = d.shape
        soil = ~m[0]
        n_valid = int(soil.sum())
        pix = d.reshape(c, -1)
        sel = pix[:, soil.ravel()] if n_valid else pix
        zero_count = (sel == 0).any(1).astype(int) + (0 if zero_count is None else zero_count)
        rows.append(dict(
            sample_index=int(f.stem), bands=c, H=h, W=w, n_pixels=h * w, n_valid=n_valid,
            fully_masked=n_valid == 0, mask_same_all_bands=bool((m == m[0]).all()),
            all_finite=bool(np.isfinite(d).all()), dtype=str(d.dtype),
            vmin=float(sel.min()), vmax=float(sel.max()), mb=f.stat().st_size / 1e6,
        ))
        means.append(sel.mean(1))
        stds.append(sel.std(1))
    df = pd.DataFrame(rows)
    return df, np.stack(means).astype(np.float32), np.stack(stds).astype(np.float32), zero_count


def scan_cached(split: str, mod: str) -> tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    """scan() with a disk cache. The cache is reused only if the number of files on disk is unchanged."""
    npz_path, csv_path = FEAT / f"{split}_{mod}.npz", FEAT / f"{split}_{mod}_files.csv"
    n_on_disk = sum(1 for _ in (DATA / split / mod).glob("*.npz"))
    if npz_path.exists() and csv_path.exists():
        df = pd.read_csv(csv_path)
        if len(df) == n_on_disk:
            print(f"  cached: {split}/{mod} ({n_on_disk} files)", flush=True)
            with np.load(npz_path) as z:
                return df, z["mean"], z["zero_count"]
    print(f"  scanning {split}/{mod} ({n_on_disk} files) ...", flush=True)
    df, mu, sd, zc = scan(split, mod)
    np.savez_compressed(npz_path, sample_index=df.sample_index.values, mean=mu, std=sd,
                        n_valid=df.n_valid.values, zero_count=zc)
    df.to_csv(csv_path, index=False)
    return df, mu, zc


def describe_files(df: pd.DataFrame) -> dict:
    q = lambda s: {k: float(v) for k, v in s.quantile([0, .05, .25, .5, .75, .95, 1]).items()}  # noqa: E731
    return {
        "n_files": len(df), "bands": sorted(df.bands.unique().tolist()), "dtype": sorted(df.dtype.unique()),
        "height": q(df.H), "width": q(df.W), "soil_pixels": q(df.n_valid),
        "n_fully_masked": int(df.fully_masked.sum()),
        "n_with_le_4_soil_pixels": int((df.n_valid <= 4).sum()),
        "mask_same_all_bands": bool(df.mask_same_all_bands.all()), "all_finite": bool(df.all_finite.all()),
        "value_min": float(df.vmin.min()), "value_max": float(df.vmax.max()), "total_mb": float(df.mb.sum()),
        "index_min": int(df.sample_index.min()), "index_max": int(df.sample_index.max()),
        "index_contiguous": bool((np.diff(np.sort(df.sample_index)) == 1).all()),
    }


def align(tables: dict, feats: dict, split: str, extra_index=None) -> tuple[np.ndarray, dict]:
    """Restrict all modalities of a split to the sample indices present in every one of them."""
    common = set.intersection(*(set(tables[(split, m)].sample_index) for m in SPLITS[split]))
    if extra_index is not None:
        common &= set(extra_index)
    common = np.array(sorted(common))
    out = {}
    for m in SPLITS[split]:
        pos = pd.Series(np.arange(len(tables[(split, m)])), index=tables[(split, m)].sample_index.values)
        out[m] = feats[(split, m)][pos.loc[common].values]
    return common, out


# ---------------------------------------------------------------- checks
def duplicate_keys(x: np.ndarray, decimals: int = 6) -> list[bytes]:
    return [r.tobytes() for r in np.round(x, decimals)]


def score(y: np.ndarray, pred: np.ndarray, base: np.ndarray) -> np.ndarray:
    """HYPERVIEW-style per-target score: MSE(model) / MSE(mean predictor). Lower is better, 1 = baseline.

    Same formula as the official starter pack (data/HYPERVIEW2/starter_pack.py, lines 170-189).
    """
    return ((y - pred) ** 2).mean(0) / ((y - base) ** 2).mean(0)


def cv_scores(x: np.ndarray, y: np.ndarray, model, folds) -> np.ndarray:
    pred, base = np.zeros_like(y), np.zeros_like(y)
    for tr, te in folds:
        model.fit(x[tr], y[tr])
        pred[te] = model.predict(x[te])
        base[te] = y[tr].mean(0)
    return score(y, pred, base)


# ---------------------------------------------------------------- main
def main(run: Run) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    FEAT.mkdir(parents=True, exist_ok=True)
    summary: dict = {"files": {}}
    wl = json.loads((DATA / "wavelengths.json").read_text())
    wavelengths = {m: np.array(list(wl[k].values()), dtype=float) for m, k in WL_KEY.items()}
    summary["wavelength_counts"] = {m: len(v) for m, v in wavelengths.items()}

    # 1. scan files (cached) ------------------------------------------------
    print("step 1: scan files", flush=True)
    tables, feats = {}, {}
    for split, mods in SPLITS.items():
        for mod in mods:
            df, mu, zc = scan_cached(split, mod)
            tables[(split, mod)], feats[(split, mod)] = df, mu
            info = describe_files(df)
            # Bands with exact zeros in >5% of fields (e.g. water-absorption bands clipped to 0).
            wl_m = wavelengths[mod] if len(wavelengths[mod]) == len(zc) else np.arange(len(zc))
            bad = np.where(zc > 0.05 * len(df))[0]
            info["bands_with_zeros_in_gt5pct_fields"] = {int(b): {"wavelength": float(wl_m[b]),
                                                                 "fields": int(zc[b])} for b in bad}
            summary["files"][f"{split}/{mod}"] = info

    # 2. index alignment ----------------------------------------------------
    print("step 2: index alignment", flush=True)
    gt = pd.read_csv(DATA / "train_gt.csv").set_index("sample_index")
    idx_tr, ftr = align(tables, feats, "train", extra_index=gt.index)
    idx_te, fte = align(tables, feats, "test")
    summary["index_alignment"] = {
        "train_fields_in_all_modalities_and_gt": len(idx_tr), "train_gt_rows": len(gt),
        "test_fields_in_all_modalities": len(idx_te),
        "test_indices_overlap_train_indices": int(len(set(idx_te) & set(gt.index))),
    }
    # Plot size: Sentinel-2 pixels are 10 m (README), so soil pixels x 100 m^2 estimates the plot area.
    # Dividing by the airborne soil-pixel count of the same field gives an implied airborne pixel size.
    s2 = tables[("train", "msi_satellite")].set_index("sample_index").n_valid
    air = tables[("train", "hsi_airborne")].set_index("sample_index").n_valid
    both = s2.index.intersection(air.index)
    area = s2.loc[both] * 100.0
    summary["plot_size_estimate"] = {
        "s2_area_m2_median": float(area.median()), "s2_area_m2_p5_p95": [float(area.quantile(.05)),
                                                                          float(area.quantile(.95))],
        "implied_airborne_pixel_m_median": float(np.sqrt(area / air.loc[both]).median()),
        "note": "estimate only: S2 masks are coarse, so per-field areas are noisy",
    }
    complete = len(idx_tr) == len(gt)
    summary["download_complete"] = bool(complete)
    if not complete:
        print(f"  WARNING: only {len(idx_tr)}/{len(gt)} train fields available - results are partial", flush=True)

    # 3. targets ------------------------------------------------------------
    print("step 3: targets", flush=True)
    y_all = gt.sort_index()[TARGETS].to_numpy(float)  # stats on all labels, independent of download
    tstats = {}
    for i, t in enumerate(TARGETS):
        v = y_all[:, i]
        steps = np.diff(np.unique(v))
        tstats[t] = dict(mean=v.mean(), std=v.std(), min=v.min(), max=v.max(), cv=v.std() / v.mean(),
                         skew=stats.skew(v), skew_log=stats.skew(np.log(v)), n_unique=len(np.unique(v)),
                         smallest_step=float(steps.min()),
                         lag1_autocorr_by_index=float(np.corrcoef(v[:-1], v[1:])[0, 1]))
    summary["targets"] = {t: {k: round(float(v), 4) for k, v in s.items()} for t, s in tstats.items()}
    spear = pd.DataFrame(stats.spearmanr(y_all).statistic, index=TARGETS, columns=TARGETS)
    summary["target_spearman"] = spear.round(3).to_dict()
    summary["n_train_fields_with_duplicate_label_vector"] = int(pd.DataFrame(y_all).duplicated(keep=False).sum())

    y = gt.loc[idx_tr, TARGETS].to_numpy(float)

    # 4. duplicate spectra (several fields sharing the same satellite pixels) -----
    print("step 4: duplicate spectra", flush=True)
    dups = {}
    for mod in ["hsi_satellite", "msi_satellite"]:
        k_tr, k_te = duplicate_keys(ftr[mod]), duplicate_keys(fte[mod])
        s = pd.Series(k_tr)
        counts = s.map(s.value_counts())
        groups = s[counts > 1].unique()
        same_lab = [bool(np.allclose(y[(s == g).values], y[(s == g).values][0])) for g in groups]
        tr_set = set(k_tr)
        dups[mod] = dict(train_fields_sharing_spectrum=int((counts > 1).sum()), train_dup_groups=len(groups),
                         groups_with_identical_labels=int(sum(same_lab)),
                         test_fields_with_spectrum_seen_in_train=int(sum(k in tr_set for k in k_te)))
    summary["duplicate_spectra"] = dups

    # 5. train/test shift (adversarial validation) ---------------------------
    print("step 5: train-vs-test shift", flush=True)
    xs_tr = np.hstack([ftr["hsi_satellite"], ftr["msi_satellite"]])
    xs_te = np.hstack([fte["hsi_satellite"], fte["msi_satellite"]])
    xa, ya = np.vstack([xs_tr, xs_te]), np.r_[np.zeros(len(xs_tr)), np.ones(len(xs_te))]
    clf = RandomForestClassifier(300, min_samples_leaf=3, n_jobs=-1, random_state=SEED)
    p = cross_val_predict(clf, xa, ya, cv=KFold(5, shuffle=True, random_state=SEED), method="predict_proba")[:, 1]
    summary["adversarial_auc_train_vs_test"] = round(float(roc_auc_score(ya, p)), 4)

    # 6. quick baselines (each finished row cached) ---------------------------
    print("step 6: quick baselines", flush=True)
    n = len(y)
    folds = {"random 5-fold": list(KFold(5, shuffle=True, random_state=SEED).split(np.arange(n))),
             "index-block 5-fold": list(KFold(5, shuffle=False).split(np.arange(n)))}  # contiguous index blocks
    feature_sets = {"S2": ftr["msi_satellite"], "PRISMA": ftr["hsi_satellite"], "PRISMA+S2": xs_tr,
                    "Airborne (train-only)": ftr["hsi_airborne"]}
    models = {
        "Ridge": lambda: make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 4, 15))),
        "RandomForest": lambda: RandomForestRegressor(400, min_samples_leaf=3, max_features=0.3,
                                                      n_jobs=-1, random_state=SEED),
    }
    cache = OUT / "quick_baselines.csv"
    bdf = pd.read_csv(cache) if cache.exists() else pd.DataFrame()
    for fname, x in feature_sets.items():
        for mname, mk in models.items():
            for cvname, fl in folds.items():
                done = (not bdf.empty) and ((bdf.features == fname) & (bdf.model == mname) & (bdf.cv == cvname)
                                            & (bdf.n_fields == n)).any()
                if done:
                    print(f"  cached: {fname} / {mname} / {cvname}", flush=True)
                    continue
                s = cv_scores(x, y, mk(), fl)
                row = dict(features=fname, model=mname, cv=cvname, n_fields=n, seed=SEED, score=float(s.mean()),
                           **{t: float(v) for t, v in zip(TARGETS, s)})
                bdf = pd.concat([bdf, pd.DataFrame([row])], ignore_index=True)
                bdf.to_csv(cache, index=False)  # save after every row so an interruption loses nothing
                print(f"  {fname:22s} {mname:12s} {cvname:18s} score={s.mean():.4f}", flush=True)
    cur = bdf[bdf.n_fields == n]
    summary["quick_baselines"] = cur.round(4).to_dict(orient="records")
    cur.to_csv(run.dir / "quick_baselines.csv", index=False)

    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, default=lambda o: o.item()))
    run.save_json("summary.json", summary)

    print("step 7: figures", flush=True)
    make_figures(tables, feats, wavelengths, y_all, spear)
    best = cur[~cur.features.str.startswith("Airborne")].sort_values("score").iloc[0]
    run.summary = (f"{n} train fields; best satellite baseline {best.features}/{best.model} "
                   f"({best.cv}) score={best.score:.3f}")
    print(f"done -> {OUT}")


# ---------------------------------------------------------------- figures
def make_figures(tables, feats, wavelengths, y, spear) -> None:
    # Targets: one histogram per element.
    fig, axs = plt.subplots(2, 3, figsize=(10, 5.2))
    for ax, t, v in zip(axs.flat, TARGETS, y.T):
        ax.hist(v, bins=40, color=BLUE, edgecolor="#fcfcfb", linewidth=0.5)
        ax.set_title(f"{t}  (skew {stats.skew(v):.2f})")
        ax.set_xlabel("mg/kg")
    fig.suptitle("Training targets (n = %d fields)" % len(y), x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(OUT / "targets_hist.png", dpi=150)
    plt.close(fig)

    # Spearman correlations between elements.
    fig, ax = plt.subplots(figsize=(4.6, 4))
    im = ax.imshow(spear.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(6), TARGETS)
    ax.set_yticks(range(6), TARGETS)
    ax.grid(False)
    for i in range(6):
        for j in range(6):
            ax.text(j, i, f"{spear.values[i, j]:.2f}", ha="center", va="center", fontsize=8,
                    color="white" if abs(spear.values[i, j]) > 0.6 else INK)
    fig.colorbar(im, ax=ax, shrink=0.8, label="Spearman ρ")
    ax.set_title("Correlation between elements")
    fig.tight_layout()
    fig.savefig(OUT / "target_correlation.png", dpi=150)
    plt.close(fig)

    # Soil pixels per field, per modality, train vs test.
    mods = ["hsi_airborne", "hsi_satellite", "msi_satellite"]
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.2))
    for ax, mod in zip(axs, mods):
        tr = tables[("train", mod)].n_valid
        bins = (np.unique(np.quantile(tr, np.linspace(0, 1, 30))) if tr.max() > 60
                else np.arange(-0.5, tr.max() + 1.5))
        ax.hist(tr, bins=bins, color=BLUE, alpha=0.85, label="train", edgecolor="#fcfcfb", linewidth=0.4)
        if ("test", mod) in tables:
            ax.hist(tables[("test", mod)].n_valid, bins=bins, histtype="step", color=ORANGE, linewidth=2,
                    label="test")
        ax.set_title(LABEL[mod])
        ax.set_xlabel("soil pixels per field")
        ax.legend(frameon=False)
    axs[0].set_ylabel("fields")
    fig.tight_layout()
    fig.savefig(OUT / "soil_pixels_per_field.png", dpi=150)
    plt.close(fig)

    # Mean spectra: median and IQR across fields, train vs test.
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.4))
    for ax, mod in zip(axs, mods):
        wl = wavelengths[mod]
        for split, col in [("train", BLUE), ("test", ORANGE)]:
            if (split, mod) not in feats:
                continue
            x = feats[(split, mod)]
            if x.shape[1] == len(wl):
                wl_use = wl
                ax.set_xlabel("wavelength (nm)")
            else:
                wl_use = np.arange(x.shape[1])
                ax.set_xlabel(f"band index ({x.shape[1]} bands vs {len(wl)} wavelengths listed)")
            q25, q50, q75 = np.quantile(x, [.25, .5, .75], axis=0)
            ax.fill_between(wl_use, q25, q75, color=col, alpha=0.15, linewidth=0)
            ax.plot(wl_use, q50, "o-" if x.shape[1] < 20 else "-", color=col, label=split, markersize=4)
        ax.set_title(LABEL[mod])
        ax.legend(frameon=False)
    axs[0].set_ylabel("field-mean value (median, IQR)")
    fig.tight_layout()
    fig.savefig(OUT / "mean_spectra.png", dpi=150)
    plt.close(fig)

    # One example field in all three modalities (band nearest 660 nm), with the soil mask outlined.
    common = set.intersection(*(set(tables[("train", m)].sample_index) for m in mods))
    df = tables[("train", "hsi_airborne")]
    df = df[df.sample_index.isin(common)].sort_values("n_valid")
    idx = int(df.sample_index.iloc[len(df) // 2])
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.4))
    for ax, mod in zip(axs, mods):
        with np.load(DATA / "train" / mod / f"{idx:04d}.npz") as z:
            d, m = z["data"], z["mask"]
        wl = wavelengths[mod]
        b = int(np.argmin(np.abs(wl - 660))) if len(wl) == d.shape[0] else min(3, d.shape[0] - 1)
        ax.imshow(d[b], cmap="gray")
        if (~m[0]).any() and m[0].any():
            ax.contour(~m[0], levels=[0.5], colors=[ORANGE], linewidths=1.5)
        ax.set_title(f"{LABEL[mod]}\n{d.shape[1]}×{d.shape[2]} px, {int((~m[0]).sum())} soil px")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
    fig.suptitle(f"Field {idx}: band ≈660 nm, orange = soil mask", x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(OUT / "example_field.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    with Run("audit_hyperview2", config={"seed": SEED, "data": str(DATA)},
             purpose="Dataset structure audit + quick baselines") as r:
        main(r)
