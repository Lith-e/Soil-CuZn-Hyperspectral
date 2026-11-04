"""PRISMA-only view of the Zn / Cu regression problem (logged with runlog.Run).

    .venv\\Scripts\\python.exe scripts\\zn_cu_prisma_analysis.py

Needs the caches from scripts/audit_hyperview2.py (data/features/*_hsi_satellite*).
Outputs: reports/zn_cu/*.png and runs/<timestamp>_zn_cu_prisma_analysis/analysis.json

Sections
 1. Zn / Cu target distributions (quantisation, skew, outliers, joint relation)
 2. Per-band correlation of PRISMA spectra with Zn / Cu (reflectance, 1st derivative, continuum removed)
 3. Vegetation / mixing level of the PRISMA plots (NDVI)
 4. Bilinear-decomposition preview: X ≈ C·Sᵀ (non-negative, NMF) on training PRISMA pixels
 5. Spectral redundancy (PCA) -> how small an efficient model can be
 6. Probe: does the number of PRISMA soil pixels (0/1/2) change predictability? (ridge, 5-fold)
The probe models are diagnostics only, not proposed methods.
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
from sklearn.decomposition import NMF, PCA  # noqa: E402
from sklearn.linear_model import RidgeCV  # noqa: E402
from sklearn.model_selection import KFold  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import Run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "HYPERVIEW2"
FEAT = ROOT / "data" / "features"
OUT = ROOT / "reports" / "zn_cu"
SEED = 0
TARGETS = ["Zn", "Cu"]
# Low-signal PRISMA bands found by scripts/audit_extra_checks.py (water vapour + sensor end).
DROP_BANDS = list(range(99, 108)) + list(range(142, 159)) + list(range(226, 230))

BLUE, ORANGE, AQUA, INK, INK2, GRID, SURF = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#52514e", "#e6e5e0", "#fcfcfb"
plt.rcParams.update({
    "figure.facecolor": SURF, "axes.facecolor": SURF, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9,
    "axes.titlesize": 10, "lines.linewidth": 2,
})


def continuum_removed(x: np.ndarray, wl: np.ndarray) -> np.ndarray:
    """Divide each spectrum by its upper convex hull (standard continuum removal)."""
    out = np.empty_like(x)
    for i, s in enumerate(x):
        hull = [0]
        for k in range(1, len(wl)):
            while len(hull) >= 2:
                a, b = hull[-2], hull[-1]
                # remove b if it lies below the line a -> k
                if (s[b] - s[a]) * (wl[k] - wl[a]) <= (s[k] - s[a]) * (wl[b] - wl[a]):
                    hull.pop()
                else:
                    break
            hull.append(k)
        cont = np.interp(wl, wl[hull], s[hull])
        out[i] = s / np.maximum(cont, 1e-6)
    return out


def load_pixels(split: str, keep: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """All PRISMA pixels of a split: (pixels, bands), their field index, and soil flag."""
    xs, fid, soil = [], [], []
    for f in sorted((DATA / split / "hsi_satellite").glob("*.npz")):
        with np.load(f) as z:
            d, m = z["data"], z["mask"]
        p = d.reshape(d.shape[0], -1).T[:, keep]
        xs.append(p)
        fid.append(np.full(len(p), int(f.stem)))
        soil.append(~m[0].ravel())
    return np.vstack(xs), np.concatenate(fid), np.concatenate(soil)


def main(run: Run) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    res: dict = {}
    wl_all = np.array(list(json.loads((DATA / "wavelengths.json").read_text())["hsi_satellite_wavelengths"].values()))
    keep = np.setdiff1d(np.arange(230), DROP_BANDS)
    wl = wl_all[keep]
    gt = pd.read_csv(DATA / "train_gt.csv").set_index("sample_index").sort_index()
    f = np.load(FEAT / "train_hsi_satellite.npz")
    assert (f["sample_index"] == gt.index.values).all()
    X, nvalid = f["mean"][:, keep].astype(float), f["n_valid"]
    Y = gt[TARGETS].to_numpy(float)
    res["bands_used"] = {"n": int(len(keep)), "dropped": DROP_BANDS}

    # 1. targets ------------------------------------------------------------
    print("1. targets", flush=True)
    t = {}
    for j, name in enumerate(TARGETS):
        v = Y[:, j]
        q1, q3 = np.percentile(v, [25, 75])
        u = np.unique(v)
        t[name] = {
            "quantiles": {p: float(np.percentile(v, p)) for p in [1, 5, 25, 50, 75, 95, 99]},
            "n_distinct": int(len(u)), "step": float(np.round(np.diff(u).min(), 4)),
            "skew": float(stats.skew(v)), "skew_log": float(stats.skew(np.log(v))),
            "n_outliers_iqr": int(((v < q1 - 1.5 * (q3 - q1)) | (v > q3 + 1.5 * (q3 - q1))).sum()),
            "share_of_baseline_mse_from_top5pct": float(((v - v.mean()) ** 2)[v >= np.percentile(v, 95)].sum()
                                                        / ((v - v.mean()) ** 2).sum()),
        }
    t["Zn_Cu_pearson"] = float(np.corrcoef(Y[:, 0], Y[:, 1])[0, 1])
    t["Zn_Cu_pearson_log"] = float(np.corrcoef(np.log(Y[:, 0]), np.log(Y[:, 1]))[0, 1])
    t["Zn_Cu_spearman"] = float(stats.spearmanr(Y[:, 0], Y[:, 1]).statistic)
    others = gt[["B", "Fe", "S", "Mn"]]
    t["spearman_with_other_elements"] = {n: {o: round(float(stats.spearmanr(gt[n], others[o]).statistic), 3)
                                             for o in others} for n in TARGETS}
    res["targets"] = t

    fig, axs = plt.subplots(2, 2, figsize=(9, 5.5))
    for j, name in enumerate(TARGETS):
        v = Y[:, j]
        axs[0, j].hist(v, bins=60 if name == "Zn" else np.arange(v.min() - .05, v.max() + .1, .1),
                       color=BLUE, edgecolor=SURF, linewidth=0.4)
        axs[0, j].set_title(f"{name} (mg/kg): skew {stats.skew(v):.2f}, {len(np.unique(v))} distinct values")
        axs[1, j].hist(np.log(v), bins=40, color=AQUA, edgecolor=SURF, linewidth=0.4)
        axs[1, j].set_title(f"log {name}: skew {stats.skew(np.log(v)):.2f}")
    fig.tight_layout()
    fig.savefig(OUT / "zn_cu_distributions.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.6, 4.2))
    jit = np.random.default_rng(SEED).uniform(-0.04, 0.04, len(Y))
    ax.scatter(Y[:, 0], Y[:, 1] + jit, s=6, alpha=0.35, color=BLUE, linewidths=0)
    ax.set_xscale("log")
    ax.set_xlabel("Zn (mg/kg, log axis)")
    ax.set_ylabel("Cu (mg/kg, jittered ±0.04)")
    ax.set_title(f"Zn vs Cu: Spearman ρ = {t['Zn_Cu_spearman']:.2f}")
    fig.tight_layout()
    fig.savefig(OUT / "zn_vs_cu.png", dpi=150)
    plt.close(fig)

    # 2. per-band correlation ----------------------------------------------
    print("2. band correlations", flush=True)
    reps = {"reflectance": X, "1st derivative": np.gradient(X, wl, axis=1),
            "continuum removed": continuum_removed(X, wl)}
    corr = {}
    fig, axs = plt.subplots(1, 2, figsize=(12, 3.6), sharey=True)
    for j, name in enumerate(TARGETS):
        ly = np.log(Y[:, j])
        corr[name] = {}
        for (rname, R), col in zip(reps.items(), [BLUE, ORANGE, AQUA]):
            r = np.array([stats.spearmanr(R[:, b], ly).statistic for b in range(R.shape[1])])
            k = int(np.nanargmax(np.abs(r)))
            corr[name][rname] = {"max_abs_rho": round(float(np.abs(r[k])), 3), "at_nm": round(float(wl[k]), 1),
                                 "median_abs_rho": round(float(np.nanmedian(np.abs(r))), 3)}
            axs[j].plot(wl, np.abs(r), color=col, linewidth=1.5, label=rname)
        for lo, hi in [(1350, 1438), (1794, 1941)]:
            axs[j].axvspan(lo, hi, color=GRID, alpha=0.8, linewidth=0)
        axs[j].set_title(f"|Spearman ρ| of PRISMA bands with log {name}")
        axs[j].set_xlabel("wavelength (nm); grey = dropped water bands")
        axs[j].legend(frameon=False)
    axs[0].set_ylabel("|ρ|")
    fig.tight_layout()
    fig.savefig(OUT / "band_correlation.png", dpi=150)
    plt.close(fig)
    res["band_correlation"] = corr

    # 3. vegetation / mixing (NDVI) -----------------------------------------
    print("3. NDVI", flush=True)
    red, nir = int(np.argmin(np.abs(wl - 665))), int(np.argmin(np.abs(wl - 865)))
    ndvi = (X[:, nir] - X[:, red]) / (X[:, nir] + X[:, red])
    res["ndvi"] = {
        "bands_nm": [float(wl[red]), float(wl[nir])],
        "quantiles": {p: round(float(np.percentile(ndvi, p)), 3) for p in [5, 25, 50, 75, 95]},
        "share_lt_0.3_bare_or_sparse": round(float((ndvi < 0.3).mean()), 3),
        "share_gt_0.6_dense_vegetation": round(float((ndvi > 0.6).mean()), 3),
        "spearman_with": {n: round(float(stats.spearmanr(ndvi, Y[:, j]).statistic), 3) for j, n in enumerate(TARGETS)},
    }
    fig, ax = plt.subplots(figsize=(5.2, 3.4))
    ax.hist(ndvi, bins=50, color=BLUE, edgecolor=SURF, linewidth=0.4)
    ax.axvline(0.3, color=INK2, linestyle="--", linewidth=1)
    ax.axvline(0.6, color=INK2, linestyle="--", linewidth=1)
    ax.set_xlabel("NDVI of the plot's PRISMA spectrum")
    ax.set_ylabel("plots")
    ax.set_title("How green are the PRISMA plot spectra?")
    fig.tight_layout()
    fig.savefig(OUT / "ndvi.png", dpi=150)
    plt.close(fig)

    # 4. bilinear decomposition preview (NMF on training pixels) -------------
    print("4. NMF preview", flush=True)
    P, pid, psoil = load_pixels("train", keep)
    P = np.clip(P, 0, None)
    res["pixels"] = {"train_pixels": int(len(P)), "train_soil_pixels": int(psoil.sum())}
    errs = {}
    for k in range(2, 9):
        nmf = NMF(k, init="nndsvda", max_iter=800, random_state=SEED)
        C = nmf.fit_transform(P)
        errs[k] = float(np.linalg.norm(P - C @ nmf.components_) / np.linalg.norm(P))
    res["nmf_relative_error_by_k"] = {int(k): round(v, 4) for k, v in errs.items()}
    k = 3
    nmf = NMF(k, init="nndsvda", max_iter=800, random_state=SEED)
    C = nmf.fit_transform(P)
    S = nmf.components_
    A = C / C.sum(1, keepdims=True)  # abundances (sum to one), for interpretation only
    # name components by their NDVI
    s_ndvi = (S[:, nir] - S[:, red]) / (S[:, nir] + S[:, red])
    order = np.argsort(s_ndvi)
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.4))
    for c, col in zip(order, [ORANGE, AQUA, BLUE]):
        axs[0].plot(wl, S[c] / S[c].max(), color=col, linewidth=1.6, label=f"component {c} (NDVI {s_ndvi[c]:.2f})")
        axs[1].hist(A[:, c], bins=40, histtype="step", color=col, linewidth=2, label=f"component {c}")
    axs[0].set_title(f"NMF (k={k}) component spectra, scaled")
    axs[0].set_xlabel("wavelength (nm)")
    axs[0].legend(frameon=False)
    axs[1].set_title("Per-pixel abundance of each component")
    axs[1].set_xlabel("abundance (normalised to sum 1)")
    axs[1].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "bilinear_preview_nmf.png", dpi=150)
    plt.close(fig)
    veg = order[-1]
    res["nmf_k3"] = {"component_ndvi": {int(c): round(float(s_ndvi[c]), 3) for c in range(k)},
                     "vegetation_component": int(veg),
                     "pixel_vegetation_abundance_quantiles": {p: round(float(np.percentile(A[:, veg], p)), 3)
                                                              for p in [5, 25, 50, 75, 95]}}

    # 5. spectral redundancy ------------------------------------------------
    print("5. PCA", flush=True)
    ev = np.cumsum(PCA().fit(StandardScaler().fit_transform(X)).explained_variance_ratio_)
    res["pca_components_for_variance"] = {str(v): int(np.searchsorted(ev, v) + 1) for v in [0.95, 0.99, 0.999]}

    # 6. probe: predictability by number of soil pixels ----------------------
    print("6. probe by soil-pixel group", flush=True)
    Ly = np.log(Y)
    pred = np.zeros_like(Ly)
    base = np.zeros_like(Ly)
    for tr, te in KFold(5, shuffle=True, random_state=SEED).split(X):
        m = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 4, 20))).fit(X[tr], Ly[tr])
        pred[te] = np.exp(m.predict(X[te]))
        base[te] = Y[tr].mean(0)
    probe = {}
    for g, mask in [("all", np.ones(len(Y), bool)), ("0 soil px", nvalid == 0), ("1 soil px", nvalid == 1),
                    ("2 soil px", nvalid == 2)]:
        s = ((Y[mask] - pred[mask]) ** 2).mean(0) / ((Y[mask] - base[mask]) ** 2).mean(0)
        probe[g] = {"n": int(mask.sum()), **{n: round(float(v), 3) for n, v in zip(TARGETS, s)}}
    res["probe_ridge_log_target_by_soil_pixels"] = probe
    res["target_means_by_soil_pixels"] = {int(g): {n: round(float(Y[nvalid == g, j].mean()), 3)
                                                   for j, n in enumerate(TARGETS)} for g in [0, 1, 2]}

    run.save_json("analysis.json", res)
    print(json.dumps(res, indent=1))
    run.summary = (f"max|rho| Zn {max(v['max_abs_rho'] for v in corr['Zn'].values())}, "
                   f"Cu {max(v['max_abs_rho'] for v in corr['Cu'].values())}; probe Zn {probe['all']['Zn']}, "
                   f"Cu {probe['all']['Cu']}")


if __name__ == "__main__":
    with Run("zn_cu_prisma_analysis", config={"seed": SEED, "drop_bands": DROP_BANDS, "targets": TARGETS},
             purpose="PRISMA-only Zn/Cu data analysis for report") as r:
        main(r)
