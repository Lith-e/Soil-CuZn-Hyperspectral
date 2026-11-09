#!/usr/bin/env python
"""hv2bench v0.5.1 week-2 diagnostics D1-D5 (diagnostics only; reads published v0.5 / v0.4 outputs, never edits them).

    python scripts/diagnostics_v051.py --check D1 --out results/v0.5.1/diagnostics/D1_shift_classifier ...
    python scripts/diagnostics_v051.py --check summary --root results/v0.5.1/diagnostics

D1  site-shift classifier: the 52 input columns of v05 Task 4, mask-related artefacts per group (raw files), and the
    same classifier (run_site_shift.shift_classifier: StandardScaler + LogisticRegression, C grid, 5-fold
    StratifiedGroupKFold, seed 60000) refitted on (a) PRISMA patch-mean bands, (b) S2 soil-masked mean bands,
    (c) mask-derived statistics (reference). The only model fitted in this script.
D2  site-shift error decomposition from results/v0.5/site_shift/units/winner__full.npz (mg/kg, the scale of the
    reported nMSE 1.107); grouped bootstrap (CV groups of the target plots, 2000 resamples, seed 0) for Cu and Zn.
D3  interval widths under site shift: CV+, normalised CV+ and local recalibration recomputed from the saved Task 4
    units with the Task 4 functions and draw seed (coverage checked against metrics.csv), plus the v0.4.1 winner
    CV+ intervals on S2 full-mask plots (results/v0.4/conformal/intervals.parquet, repeat 0) as reference.
D4  OM_vis under the Task 7 perturbations (run_robustness_v05.perturbations: moisture m1-m7 on PRISMA + S2, gain,
    offset), repeat-0 folds, vs the training-fold OM_vis distribution; Spearman of the per-plot OM_vis shift with the
    change in the Task 7 bottleneck predictions (saved units).
D5  the two Task 2 figures quoted for OM_vis (0.70 and 0.60), traced to results/v0.5/mixing/mixing.csv.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hv2bench import FOCUS, TARGETS, __version__  # noqa: E402

SS = ROOT / "results/v0.5/site_shift"
BOOT_SEED, N_BOOT = 0, 2000


def git_info():
    from run_conformal import git_info as gi
    return gi(ROOT)


def setup(args):
    from hv2bench.cv import make_groups
    from hv2bench.data import load_bundle
    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    groups = make_groups(b.y, b.patch["prisma"])
    tgt_mask = b.s2_single_pixel()
    return b, groups, np.where(~tgt_mask)[0], np.where(tgt_mask)[0]


def md_table(df: pd.DataFrame, floatfmt=".3f") -> str:
    esc = lambda v: v.replace("|", "\\|") if isinstance(v, str) else v  # noqa: E731  (|ρ| inside cells)
    d = df.copy()
    d.columns = [esc(c) for c in d.columns]
    for c in d.columns:
        if d[c].dtype == object or pd.api.types.is_string_dtype(d[c]):  # pandas 3: text columns are "str"
            d[c] = d[c].map(esc)
    return d.to_markdown(index=False, floatfmt=floatfmt)


# ============================================================================ D1
MASK_CACHE = ROOT / "data/features/hv2bench_v051/mask_stats.parquet"


def _mask_stats_one(path: Path, scale: float, tag: str) -> dict:
    with np.load(path) as z:
        d = z["data"].astype(np.float64) * scale
        m = z["mask"].astype(bool)
    if m.shape != d.shape:
        m = np.broadcast_to(m, d.shape)
    soil = ~m
    nb, H, W = d.shape
    soil_px = soil.any(0)
    n_soil = int(soil_px.sum())
    cnt = soil.sum((1, 2))
    with np.errstate(invalid="ignore", divide="ignore"):
        mmean = np.where(cnt > 0, np.where(soil, d, 0).sum((1, 2)) / cnt, d.mean((1, 2)))
    pmean = d.mean((1, 2))
    flat, sflat = d.reshape(nb, -1), np.where(soil, d, np.nan).reshape(nb, -1)
    with np.errstate(invalid="ignore"):
        sd_soil = np.nanstd(sflat, 1) if n_soil >= 2 else np.full(nb, np.nan)
    return {f"{tag}_H": H, f"{tag}_W": W, f"{tag}_n_pix": H * W, f"{tag}_n_soil": n_soil,
            f"{tag}_soil_frac": n_soil / (H * W), f"{tag}_mask_band_varying": bool((m != m[:1]).any()),
            f"{tag}_nan": int(np.isnan(d).sum()), f"{tag}_zero_frac_all": float((d == 0).mean()),
            f"{tag}_zero_frac_soil": float(((d == 0) & soil).sum() / max(soil.sum(), 1)),
            f"{tag}_zero_frac_nonsoil": float(((d == 0) & m).sum() / max(m.sum(), 1)),
            f"{tag}_zero_bands_patchmean": int((pmean == 0).sum()), f"{tag}_zero_bands_maskedmean": int((mmean == 0).sum()),
            f"{tag}_const_bands_patch": int((flat.std(1) == 0).sum()),
            f"{tag}_const_bands_soil": (int((sd_soil == 0).sum()) if n_soil >= 2 else np.nan),
            f"{tag}_sd_patch": float(flat.std(1).mean()),
            f"{tag}_sd_soil": (float(np.nanmean(sd_soil)) if n_soil >= 2 else np.nan)}


def mask_stats(data_dir: Path, n: int) -> pd.DataFrame:
    """Per-plot mask / padding statistics from the raw files (cached; skipped if the cache exists)."""
    if MASK_CACHE.exists():
        df = pd.read_parquet(MASK_CACHE)
        if len(df) == n:
            return df
    from hv2bench.data import SENSORS
    rows = []
    for i in range(n):
        r = {"sample_index": i}
        for tag, sensor in (("s2", "s2"), ("pr", "prisma")):
            folder, _, scale = SENSORS[sensor]
            r |= _mask_stats_one(data_dir / "train" / folder / f"{i:04d}.npz", scale, tag)
        rows.append(r)
        if i % 300 == 0:
            print(f"  mask stats {i}/{n}", flush=True)
    df = pd.DataFrame(rows)
    MASK_CACHE.parent.mkdir(parents=True, exist_ok=True)
    tmp = MASK_CACHE.with_suffix(".tmp.parquet")
    df.to_parquet(tmp)
    os.replace(tmp, MASK_CACHE)
    return df


MASK_FEATURES = ["s2_H", "s2_W", "s2_n_pix", "s2_n_soil", "s2_soil_frac", "s2_zero_frac_all", "s2_sd_patch",
                 "pr_H", "pr_W", "pr_n_pix", "pr_n_soil", "pr_soil_frac", "pr_zero_frac_all",
                 "pr_zero_bands_patchmean", "pr_sd_patch"]


def check_d1(args, out):
    from run_site_shift import FEATURE_NAMES, pca_features, shift_classifier
    from hv2bench.data import PRISMA_DROP_WINNER
    b, groups, src, tgt = setup(args)
    F = pca_features(b, src)
    saved = np.load(SS / "units/winner__full.npz")["pca_features"]
    dmax = float(np.max(np.abs(F - saved)))
    assert dmax < 1e-8, f"PCA features differ from the saved Task 4 features ({dmax})"

    # --- 1. the classifier's input columns
    cols = ([dict(feature=f"pca_hsi_PC{i + 1}", source="PCA20 of PRISMA whole-patch mean, all 230 bands "
                  "(b.patch['prisma'], fitted on source plots)") for i in range(20)]
            + [dict(feature=f"pca_hsi_f_PC{i + 1}", source=f"PCA20 of PRISMA whole-patch mean, {230 - len(PRISMA_DROP_WINNER)} "
                    "bands (winner band filter)") for i in range(20)]
            + [dict(feature=f"pca_msi_PC{i + 1}", source="PCA12 of StandardScaler(S2 soil-masked mean, 12 bands)")
               for i in range(12)])
    C = pd.DataFrame(cols)
    C["mask_derived"] = False
    C["note"] = np.where(C.feature.str.startswith("pca_msi"),
                         "input = mean over S2 soil pixels: a single pixel for the target plots (no averaging); "
                         "no count, NaN, padding, variance or zero-fill column", "patch mean over all pixels; "
                         "no count, NaN, padding or variance column")
    assert list(C.feature) == FEATURE_NAMES
    C.to_csv(out / "classifier_columns.csv", index=False)

    # --- 2. artefacts per group (raw files)
    M = mask_stats(Path(args.data_dir), b.n)
    assert np.array_equal(M.s2_n_soil.values, b.n_soil["s2"]) and np.array_equal(M.pr_n_soil.values, b.n_soil["prisma"])
    M["group"] = np.where(b.s2_single_pixel(), "target (S2 one-pixel)", "source (S2 full-mask)")
    # classifier inputs themselves
    M["in_pr_patchmean_zero_bands"] = (b.patch["prisma"] == 0).sum(1)
    M["in_pr_patchmean_nan"] = np.isnan(b.patch["prisma"]).sum(1)
    M["in_s2_maskedmean_zero_bands"] = (b.masked["s2"] == 0).sum(1)
    M["in_s2_maskedmean_nan"] = np.isnan(b.masked["s2"]).sum(1)
    M.to_csv(out / "mask_stats_by_plot.csv", index=False)
    summ = []
    for col, label, how in [
            ("s2_n_soil", "S2 soil pixels (median [min, max])", "range"),
            ("s2_n_pix", "S2 patch pixels (median [min, max])", "range"),
            ("s2_soil_frac", "S2 soil fraction (median)", "median"),
            ("s2_zero_frac_nonsoil", "S2: share of non-soil values that are exactly 0 (median)", "median"),
            ("s2_zero_frac_soil", "S2: share of soil values that are exactly 0 (mean)", "mean"),
            ("in_s2_maskedmean_zero_bands", "S2 classifier input: plots with ≥1 band exactly 0", "any"),
            ("s2_nan", "S2 raw: plots with any NaN", "any"),
            ("in_s2_maskedmean_nan", "S2 classifier input: plots with any NaN", "any"),
            ("s2_const_bands_patch", "S2 raw patch: plots with ≥1 constant band", "any"),
            ("s2_const_bands_soil", "S2 soil pixels: plots with ≥1 constant band (needs ≥2 soil px)", "any_nan"),
            ("pr_n_soil", "PRISMA soil pixels (median [min, max])", "range"),
            ("pr_n_pix", "PRISMA patch pixels (median [min, max])", "range"),
            ("pr_zero_frac_all", "PRISMA raw: share of values exactly 0 (mean)", "mean"),
            ("pr_zero_frac_all", "PRISMA raw: plots with any exact 0", "any"),
            ("in_pr_patchmean_zero_bands", "PRISMA classifier input: plots with ≥1 band exactly 0", "any"),
            ("in_pr_patchmean_zero_bands", "PRISMA classifier input: zero bands per plot (mean)", "mean"),
            ("pr_nan", "PRISMA raw: plots with any NaN", "any"),
            ("pr_const_bands_patch", "PRISMA raw patch: plots with ≥1 constant band", "any"),
            ("pr_mask_band_varying", "PRISMA mask differs between bands (plots)", "any"),
            ("s2_mask_band_varying", "S2 mask differs between bands (plots)", "any")]:
        rec = {"statistic": label}
        for g in ("source (S2 full-mask)", "target (S2 one-pixel)"):
            v = M.loc[M.group == g, col]
            if how == "range":
                rec[g] = f"{v.median():g} [{v.min():g}, {v.max():g}]"
            elif how == "median":
                rec[g] = f"{v.median():.3f}"
            elif how == "mean":
                rec[g] = f"{v.mean():.4f}"
            elif how == "any_nan":
                rec[g] = "n/a (< 2 soil px)" if v.isna().all() else f"{int((v.dropna() > 0).sum())} / {v.notna().sum()}"
            else:
                rec[g] = f"{int((v.astype(float) > 0).sum())} / {len(v)}"
        summ.append(rec)
    A = pd.DataFrame(summ)
    A.to_csv(out / "artefacts_by_group.csv", index=False)
    # which PRISMA bands are exactly 0 in the classifier input
    zb = (b.patch["prisma"] == 0)
    band_zero = pd.DataFrame({"band": np.arange(zb.shape[1]), "wl_nm": b.wl["prisma"],
                              "source_plots_zero": zb[src].sum(0), "target_plots_zero": zb[tgt].sum(0)})
    band_zero[(band_zero.source_plots_zero > 0) | (band_zero.target_plots_zero > 0)].to_csv(
        out / "prisma_patchmean_zero_bands.csv", index=False)

    # --- 3. refit the same classifier on feature subsets
    wl_p, wl_s = b.wl["prisma"], b.wl["s2"]
    sets = {"Task 4 (52 PCA features), refit": (F, FEATURE_NAMES),
            "(a) PRISMA patch-mean bands (230)": (b.patch["prisma"], [f"PRISMA_{w:.0f}nm" for w in wl_p]),
            "(b) S2 soil-masked mean bands (12)": (b.masked["s2"], [f"S2_{w:.0f}nm" for w in wl_s]),
            "(c) mask-derived statistics (reference)": (M[MASK_FEATURES].to_numpy(float), MASK_FEATURES)}
    nz = ~(zb.any(0))
    sets["(a') PRISMA patch-mean bands never exactly 0 in any plot"] = (b.patch["prisma"][:, nz],
                                                                         [f"PRISMA_{w:.0f}nm" for w in wl_p[nz]])
    res, tops = [], []
    for name, (X, names) in sets.items():
        t0 = time.time()
        _, info, clf = shift_classifier(np.asarray(X, float), src, tgt, groups)
        coef = clf[-1].coef_.ravel()
        o = np.argsort(-np.abs(coef))[:10]
        res.append(dict(feature_set=name, n_features=X.shape[1], C=info["C"], auc_oof=info["auc_oof_bestC"],
                        auc_oof_min_over_C=min(info["cv_auc_oof"].values()), auc_insample=info["auc_insample"],
                        seconds=round(time.time() - t0, 1)))
        for rk, i in enumerate(o, 1):
            tops.append(dict(feature_set=name, rank=rk, feature=names[i], std_coef=float(coef[i])))
        print(f"  {name}: AUC {info['auc_oof_bestC']:.4f} (C={info['C']:g})", flush=True)
    R, T = pd.DataFrame(res), pd.DataFrame(tops)
    R.to_csv(out / "classifier_auc.csv", index=False)
    T.to_csv(out / "classifier_top10.csv", index=False)
    top_str = (T.groupby("feature_set", sort=False)
               .apply(lambda d: ", ".join(f"{r.feature} {r.std_coef:+.2f}" for r in d.itertuples()), include_groups=False))
    R["top 10 standardised coefficients (+ = towards target)"] = R.feature_set.map(top_str)

    L = ["## D1. Site-shift classifier (AUC 1.000 check)", "",
         f"Classifier inputs (Task 4, hv2bench/scripts/run_site_shift.py:115-121, `pca_features`): "
         "52 columns = pca_hsi PC1–20 (PRISMA whole-patch mean, 230 bands), pca_hsi_f PC1–20 (same, winner band "
         f"filter, {230 - len(PRISMA_DROP_WINNER)} bands), pca_msi PC1–12 (standardised S2 soil-masked mean). "
         "None is a mask statistic (no pixel count, NaN or padding pattern, variance or zero-fill column): "
         "classifier_columns.csv. But the target group itself is defined by the mask (S2 soil pixels ≤ 2, "
         "hv2bench/hv2bench/data.py:88-89), and pca_msi of a target plot is one "
         "S2 pixel, not an average.", "",
         f"Features recomputed and checked against the saved Task 4 features (max |diff| {dmax:.1e}).", "",
         "Artefacts by group (raw files; mask_stats_by_plot.csv):", "", md_table(A), "",
         "Same classifier refitted (C grid 1e-4…1e2, 13 values; 5-fold StratifiedGroupKFold, seed 60000; log loss):",
         "", md_table(R[["feature_set", "n_features", "C", "auc_oof", "auc_oof_min_over_C",
                         "top 10 standardised coefficients (+ = towards target)"]], ".4f"), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"auc": {r.feature_set: r.auc_oof for r in R.itertuples()}, "pca_max_abs_diff": dmax}


# ============================================================================ D2
def decomp(y, p, src_mean):
    e = p - y
    mse = float((e ** 2).mean())
    bias = float(e.mean())
    return dict(bias=bias, bias2=bias ** 2, err_var=float(e.var()), mse=mse,
                nmse_src=mse / float(((y - src_mean) ** 2).mean()), nmse_tgt=mse / float(y.var()),
                bias_share=bias ** 2 / mse)


def check_d2(args, out):
    b, groups, src, tgt = setup(args)
    U = np.load(SS / "units/winner__full.npz")
    assert np.array_equal(U["te"], tgt)
    Y = b.y
    rep = pd.read_csv(SS / "metrics.csv")
    rep = rep[rep.kind == "point"].set_index("element")
    rows, boot = [], []
    order = FOCUS + [t for t in TARGETS if t not in FOCUS]
    g = groups[tgt]
    ug = np.unique(g)
    members = [np.where(g == x)[0] for x in ug]
    rng = np.random.default_rng(BOOT_SEED)
    picks = [np.concatenate([members[j] for j in rng.integers(0, len(ug), len(ug))]) for _ in range(N_BOOT)]
    for t in order:
        j = TARGETS.index(t)
        y, p, sm = Y[tgt, j], U[f"{t}__raw_te"], Y[src, j].mean()
        d = decomp(y, p, sm)
        assert abs(d["nmse_src"] - rep.loc[t, "nmse_vs_source_mean"]) < 1e-9, t
        assert abs(d["nmse_tgt"] - rep.loc[t, "nmse_vs_target_mean"]) < 1e-9, t
        r = dict(element=t, mean_y_target=float(y.mean()), mean_y_source=float(sm), mean_pred=float(p.mean()), **d)
        if t in FOCUS:
            B = pd.DataFrame([decomp(y[k], p[k], sm) for k in picks])
            for c in ("bias", "bias2", "err_var", "mse", "nmse_src", "nmse_tgt", "bias_share"):
                lo, hi = np.percentile(B[c], [2.5, 97.5])
                r[f"{c}_lo"], r[f"{c}_hi"] = float(lo), float(hi)
        rows.append(r)
    D = pd.DataFrame(rows)
    D.to_csv(out / "decomposition.csv", index=False)

    def cell(r, c, f="{:.3f}"):
        s = f.format(r[c])
        lo = r.get(f"{c}_lo", np.nan)
        return s + (f" [{f.format(lo)}, {f.format(r[f'{c}_hi'])}]" if pd.notna(lo) else "")
    T = pd.DataFrame([{"Element": r["element"], "mean y target / source / mean pred": f"{r['mean_y_target']:.2f} / {r['mean_y_source']:.2f} / {r['mean_pred']:.2f}",
                       "bias (pred − y)": cell(r, "bias"), "bias²": cell(r, "bias2"), "error variance": cell(r, "err_var"),
                       "MSE": cell(r, "mse"), "nMSE vs source mean": cell(r, "nmse_src"),
                       "nMSE vs target mean (MSE/var y)": cell(r, "nmse_tgt"), "bias² share of MSE": cell(r, "bias_share")}
                      for r in D.to_dict("records")])
    L = ["## D2. Site-shift error decomposition", "",
         f"Saved Task 4 predictions (results/v0.5/site_shift/units/winner__full.npz, `{{t}}__raw_te`), mg/kg, "
         f"{len(tgt)} target plots; MSE = bias² + error variance (population variance). nMSE values match "
         "results/v0.5/site_shift/metrics.csv to 1e-9. Cu and Zn: grouped bootstrap 95% CI "
         f"({N_BOOT} resamples of the {len(ug)} CV groups among the target plots, seed {BOOT_SEED}; source mean held fixed).",
         "", md_table(T), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"rows": D[["element", "nmse_src", "nmse_tgt", "bias_share"]].to_dict("records")}


# ============================================================================ D3
def iv_stats(method, t, alpha, lo, hi, z, source, extra=None):
    from hv2bench import conformal as Cf
    cov = (lo <= z) & (z <= hi)
    k, n = int(cov.sum()), len(z)
    ci = Cf.clopper_pearson(k, n)
    wz = hi - lo
    wm = Cf.from_target(hi, t) - Cf.from_target(lo, t)
    return dict(source=source, element=t, alpha=alpha, nominal=1 - alpha, method=method, n=n, coverage=k / n,
                cov_ci_lo=ci[0], cov_ci_hi=ci[1], width_log_mean=float(wz.mean()), width_log_median=float(np.median(wz)),
                width_mgkg_mean=float(wm.mean()), width_mgkg_median=float(np.median(wm)),
                winkler_log=float(Cf.winkler(lo, hi, z, alpha).mean()), **(extra or {}))


def check_d3(args, out):
    from hv2bench import conformal as Cf
    from run_site_shift import DRAW_SEED, NS
    from hv2bench.cv import repeated_folds
    from run_site_shift import INNER_SEED
    b, groups, src, tgt = setup(args)
    Y = b.y
    K = 5
    k_of = repeated_folds(groups[src], K, 1, seed=INNER_SEED)[0]
    U = {u: np.load(SS / f"units/winner__{u}.npz") for u in ["full"] + [f"inner{k}" for k in range(K)]}
    cal = np.concatenate([U[f"inner{k}"]["cal"] for k in range(K)])
    k_cal = np.concatenate([np.full(len(U[f"inner{k}"]["cal"]), k) for k in range(K)])
    rep = pd.read_csv(SS / "metrics.csv")
    rows, loc_rows = [], []
    rng = np.random.default_rng(DRAW_SEED)  # same draw sets as Task 4 (drawn once, in this order)
    draw_sets = {n: [rng.choice(len(tgt), n, replace=False) for _ in range(args.n_draws)] for n in NS}
    for j, t in enumerate(TARGETS):
        z_te = Cf.to_target(Y[tgt, j], t)
        mu_k = np.stack([U[f"inner{k}"][f"{t}__mu_te"] for k in range(K)])
        sd_k = np.stack([U[f"inner{k}"][f"{t}__sd_te"] for k in range(K)])
        mu_cal = np.concatenate([U[f"inner{k}"][f"{t}__mu_cal"] for k in range(K)])
        sd_cal = np.concatenate([U[f"inner{k}"][f"{t}__sd_cal"] for k in range(K)])
        R = np.abs(Cf.to_target(Y[cal, j], t) - mu_cal)
        beta = 0.1 * float(np.median(sd_cal))
        Rn, scale_k = R / (sd_cal + beta), sd_k + beta
        mu_f, sd_f = U["full"][f"{t}__mu_te"], U["full"][f"{t}__sd_te"]
        for a in Cf.ALPHAS:
            for meth, (lo, hi) in (("cvplus", Cf.cvplus_interval(mu_k, k_cal, R, a)),
                                   ("cvplus_norm", Cf.cvplus_interval(mu_k, k_cal, Rn, a, scale_k))):
                r = iv_stats(meth, t, a, lo, hi, z_te, "site shift: target plots (Task 4)")
                q = rep[(rep.kind == "interval") & (rep.method == meth) & (rep.element == t) & np.isclose(rep.alpha, a)].iloc[0]
                assert int(q.covered) == round(r["coverage"] * r["n"]), (t, meth, a)
                rows.append(r)
            for n in NS:
                kq = Cf.k_upper(n, a)
                acc = {m: [] for m in ("local_split", "local_split_norm")}
                for pick in draw_sets[n]:
                    rest = np.setdiff1d(np.arange(len(tgt)), pick)
                    r_plain = np.abs(z_te[pick] - mu_f[pick])
                    beta_n = 0.1 * float(np.median(sd_f[pick]))
                    r_norm = r_plain / (sd_f[pick] + beta_n)
                    for meth, q, scale in (("local_split", Cf._kth_smallest(r_plain, kq), 1.0),
                                           ("local_split_norm", Cf._kth_smallest(r_norm, kq), sd_f[rest] + beta_n)):
                        lo, hi = mu_f[rest] - q * scale, mu_f[rest] + q * scale
                        acc[meth].append(iv_stats(meth, t, a, lo, hi, z_te[rest], "site shift"))
                for meth, L in acc.items():
                    A = pd.DataFrame(L)
                    loc_rows.append(dict(source="site shift: target plots (Task 4)", element=t, alpha=a, nominal=1 - a,
                                         method=f"{meth} (n = {n})", n_cal=n, n=int(A.n.iloc[0]), n_draws=len(A),
                                         coverage=A.coverage.mean(), cov_p05=A.coverage.quantile(.05),
                                         cov_p95=A.coverage.quantile(.95),
                                         width_log_mean=A.width_log_mean.mean(), width_log_median=A.width_log_median.median(),
                                         width_mgkg_mean=A.width_mgkg_mean.mean(), width_mgkg_median=A.width_mgkg_median.median(),
                                         winkler_log=A.winkler_log.mean(), n_inf_draws=int((~np.isfinite(A.width_log_mean)).sum())))
    # check local coverage against the published draws.csv
    dr = pd.read_csv(SS / "draws.csv")
    pub = dr.groupby(["method", "element", "alpha", "n_cal"]).coverage.mean()
    for r in loc_rows:
        m = r["method"].split(" ")[0]
        assert abs(pub.loc[(m, r["element"], r["alpha"], r["n_cal"])] - r["coverage"]) < 1e-12, r["method"]
    # in-distribution reference: v0.4.1 winner CV+ on S2 full-mask plots, repeat 0
    iv = pd.read_parquet(ROOT / "results/v0.4/conformal/intervals.parquet",
                         filters=[("base", "==", "winner"), ("repeat", "==", 0)])
    ref = []
    for t in TARGETS:
        for a in Cf.ALPHAS:
            for meth in ("cvplus", "cvplus_norm"):
                d = iv[(iv.element == t) & (iv.method == meth) & np.isclose(iv.alpha, a) & (iv.g_s2 == "s2_full")]
                r = iv_stats(meth, t, a, d.lo_z.values, d.hi_z.values, d.z.values,
                             "in distribution: v0.4.1 winner CV+, S2 full-mask plots, repeat 0")
                wm = d.hi_mgkg.values - d.lo_mgkg.values
                assert np.allclose(wm, Cf.from_target(d.hi_z.values, t) - Cf.from_target(d.lo_z.values, t), rtol=1e-9)
                ref.append(r)
    D = pd.concat([pd.DataFrame(rows), pd.DataFrame(loc_rows), pd.DataFrame(ref)], ignore_index=True)
    D.to_csv(out / "intervals_summary.csv", index=False)

    show = D[D.element.isin(FOCUS) & (~D.method.str.startswith("local") | D.n_cal.isin([10, 50]))].copy()
    show["coverage [95% CI]"] = [
        (f"{r.coverage:.3f} [{r.cov_ci_lo:.3f}, {r.cov_ci_hi:.3f}]" if pd.isna(r.n_cal)
         else f"{r.coverage:.3f} [{r.cov_p05:.3f}, {r.cov_p95:.3f}]†") for r in show.itertuples()]
    show["where"] = np.where(show.source.str.startswith("in distribution"), "in-dist. (full-mask)", "site shift (target)")
    show = show.sort_values(["element", "alpha", "where"], ascending=[True, False, False], kind="stable")
    T = show[["element", "nominal", "where", "method", "n", "coverage [95% CI]", "width_log_mean", "width_log_median",
              "width_mgkg_mean", "width_mgkg_median", "winkler_log"]].rename(columns={
                  "width_log_mean": "mean width (log)", "width_log_median": "median width (log)",
                  "width_mgkg_mean": "mean width mg/kg", "width_mgkg_median": "median width mg/kg",
                  "winkler_log": "Winkler (log)"})
    L = ["## D3. Interval widths under site shift", "",
         "Task 4 intervals recomputed from the saved units with the Task 4 functions and draw seed (coverage equal "
         "to results/v0.5/site_shift/metrics.csv and draws.csv); reference = results/v0.4/conformal/intervals.parquet "
         "(v0.4.1 winner, CV+ calibrated in-fold on all plots), S2 full-mask test plots, repeat 0. Width and Winkler "
         "score in log space (Cu and Zn are modelled as log mg/kg); mg/kg = back-transformed bounds. "
         "Local recalibration: means over 200 draws, evaluated on the other 374 − n plots; † = 5th–95th percentile "
         "of draw coverage, not a Clopper–Pearson interval. All n and all elements: intervals_summary.csv.", "",
         md_table(T), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"n_rows": len(D)}


# ============================================================================ D4
def om_vis(R, wl):
    from hv2bench import proxies as PX
    from hv2bench.data import prisma_keep
    V = PX.valid_mask(R, prisma_keep(R.shape[1], "audit"))
    with np.errstate(invalid="ignore", divide="ignore"):
        return PX.window_mean(R, V, wl, "OM") / PX.window_mean(R, V, wl, "OM_swir")


def check_d4(args, out):
    from scipy.stats import spearmanr
    from hv2bench import proxies as PX
    from hv2bench.cv import repeated_folds
    from run_robustness_v05 import perturbations
    b, groups, src, tgt = setup(args)
    wl = b.wl["prisma"]
    folds = repeated_folds(groups, 5, 3, 0)[0]
    om0 = om_vis(b.patch["prisma"], wl)
    chk = PX.prisma_proxies(b.patch["prisma"][:200], wl)["OM_vis"]
    assert np.allclose(om0[:200], chk, equal_nan=True), "OM_vis differs from proxies.prisma_proxies"
    keep = [(fam, lvl, fn) for fam, lvl, fn in perturbations() if fam in ("moisture", "gain", "offset")]
    lam = pd.read_csv(ROOT / "results/v0.5/bottleneck/accuracy.csv")
    lam = lam[(lam.variant == "a") & (lam.repeat == 0) & np.isclose(lam.kappa, args.kappa)]
    U = {f: np.load(ROOT / f"results/v0.5/robustness/units/bottleneck__f{f}.npz") for f in range(5)}
    tr_stats = {}
    for f in range(5):
        tr = np.where(folds != f)[0]
        v = om0[tr][np.isfinite(om0[tr])]
        tr_stats[f] = dict(min=v.min(), max=v.max(), p1=np.percentile(v, 1), p99=np.percentile(v, 99),
                           mean=v.mean(), sd=v.std())
        assert np.array_equal(U[f]["te"], np.where(folds == f)[0])
    rows, per_plot = [], []
    levels = [("clean", "-", lambda x: x)] + keep
    for fam, lvl, fn in levels:
        om = om_vis(fn(b).patch["prisma"], wl)
        recs = []
        for f in range(5):
            te = np.where(folds == f)[0]
            s = tr_stats[f]
            x, x0 = om[te], om0[te]
            d = dict(fold=f, sample_index=te, om=x, shift_sd=(x - x0) / s["sd"], z=(x - s["mean"]) / s["sd"],
                     out_minmax=(x < s["min"]) | (x > s["max"]), out_p1p99=(x < s["p1"]) | (x > s["p99"]))
            for t in FOCUS:
                lm = float(lam[(lam.fold == f) & (lam.element == t)].lam.iloc[0])
                key = "P@clean@-" if fam == "clean" else f"P@{fam}@{lvl}"
                P, P0 = U[f][f"{key}@{t}"], U[f][f"P@clean@-@{t}"]
                d[f"dpred_{t}"] = (P[0] + lm * P[1]) - (P0[0] + lm * P0[1])
            recs.append(pd.DataFrame(d))
        Dl = pd.concat(recs)
        Dl.insert(0, "level", str(lvl))
        Dl.insert(0, "family", fam)
        per_plot.append(Dl)
        fin = np.isfinite(Dl.om)
        r = dict(family=fam, level=str(lvl), n=len(Dl), n_nan=int((~fin).sum()),
                 frac_outside_minmax=float(Dl.out_minmax[fin].mean()), frac_outside_p1p99=float(Dl.out_p1p99[fin].mean()),
                 median_shift_sd=float(Dl.shift_sd[fin].median()), median_z=float(Dl.z[fin].median()))
        for t in FOCUS:
            if fam == "clean":
                r[f"spearman_shift_dpred_{t}"] = np.nan
            else:
                m = fin & np.isfinite(Dl[f"dpred_{t}"])
                r[f"spearman_shift_dpred_{t}"] = float(spearmanr(Dl.shift_sd[m], Dl[f"dpred_{t}"][m]).statistic)
            r[f"median_dpred_{t}"] = float(Dl[f"dpred_{t}"].median())
        rows.append(r)
    P = pd.concat(per_plot, ignore_index=True)
    P.to_parquet(out / "om_vis_per_plot.parquet")
    D = pd.DataFrame(rows)
    D.to_csv(out / "om_vis_shift.csv", index=False)
    pd.DataFrame(tr_stats).T.rename_axis("fold").to_csv(out / "train_om_vis_stats.csv")
    figure_d4(P, tr_stats, out / "fig_om_vis_moisture.png")
    T = D.rename(columns={"frac_outside_minmax": "outside train [min, max]", "frac_outside_p1p99": "outside train [p1, p99]",
                          "median_shift_sd": "median shift (train SD)", "spearman_shift_dpred_Cu": "ρ(shift, Δ pred Cu)",
                          "spearman_shift_dpred_Zn": "ρ(shift, Δ pred Zn)", "median_dpred_Cu": "median Δ pred Cu (log)",
                          "median_dpred_Zn": "median Δ pred Zn (log)"})
    T = T[["family", "level", "outside train [min, max]", "outside train [p1, p99]", "median shift (train SD)",
           "ρ(shift, Δ pred Cu)", "ρ(shift, Δ pred Zn)", "median Δ pred Cu (log)", "median Δ pred Zn (log)"]]
    L = ["## D4. OM_vis under moisture", "",
         "Repeat-0 test folds (all 1,876 plots, each once), Task 7 perturbations through the same code "
         "(run_robustness_v05.perturbations: MARMIT moisture on PRISMA + S2, gain, offset; deterministic, no seed). "
         "OM_vis from the whole-patch PRISMA mean as in the bottleneck (proxies.window_mean, checked against "
         "proxies.prisma_proxies). Fractions are pooled over folds, each fold against its own training-fold OM_vis "
         "(train_om_vis_stats.csv); shift = (OM_vis perturbed − OM_vis clean) / training SD. "
         f"Δ pred = change in the Task 7 bottleneck prediction (κ = {args.kappa:g}, f + λg, log mg/kg; saved units); "
         "ρ = Spearman over the 1,876 plots. m1 is included for completeness.", "",
         md_table(T), "", "Figure: fig_om_vis_moisture.png.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"rows": len(D)}


def figure_d4(P, tr_stats, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    surface, ink, muted, blue = "#fcfcfb", "#0b0b0b", "#52514e", "#2a78d6"
    lv = ["-"] + [f"m{i}" for i in range(1, 8)]
    d = P[P.family.isin(["clean", "moisture"])]
    zs = [d[d.level == l].z.dropna() for l in lv]
    # training ranges in the same z units (per fold, then the widest / narrowest across folds)
    zmin = [(s["min"] - s["mean"]) / s["sd"] for s in tr_stats.values()]
    zmax = [(s["max"] - s["mean"]) / s["sd"] for s in tr_stats.values()]
    z1 = [(s["p1"] - s["mean"]) / s["sd"] for s in tr_stats.values()]
    z99 = [(s["p99"] - s["mean"]) / s["sd"] for s in tr_stats.values()]
    fig, ax = plt.subplots(figsize=(8, 4.6), facecolor=surface)
    ax.set_facecolor(surface)
    x = np.arange(len(lv))
    ax.axhspan(np.mean(zmin), np.mean(zmax), color=muted, alpha=0.10, lw=0)
    ax.axhspan(np.mean(z1), np.mean(z99), color=muted, alpha=0.14, lw=0)
    ax.text(len(lv) - 0.55, np.mean(zmax), "training [min, max]", ha="right", va="bottom", fontsize=8, color=muted)
    ax.text(len(lv) - 0.55, np.mean(z99), "training [1st, 99th pct]", ha="right", va="bottom", fontsize=8, color=muted)
    q = np.array([np.percentile(v, [5, 25, 50, 75, 95]) for v in zs])
    ax.fill_between(x, q[:, 0], q[:, 4], color=blue, alpha=0.15, lw=0)
    ax.fill_between(x, q[:, 1], q[:, 3], color=blue, alpha=0.30, lw=0)
    ax.plot(x, q[:, 2], color=blue, lw=2, marker="o", ms=5)
    ax.text(x[-1] + 0.1, q[-1, 2], "median", color=ink, fontsize=8, va="center")
    ax.text(x[-1] + 0.1, q[-1, 4], "5–95%", color=muted, fontsize=8, va="center")
    ax.text(x[-1] + 0.1, q[-1, 3], "25–75%", color=muted, fontsize=8, va="center")
    ax.set_xticks(x, ["dry (m0)"] + lv[1:])
    ax.set_xlim(-0.3, len(lv) - 0.2)
    ax.set_xlabel("MARMIT moisture level (Task 7, PRISMA + S2)", color=muted)
    ax.set_ylabel("OM_vis of test plots\n(training-fold mean = 0, units of training SD)", color=ink)
    ax.set_title("OM_vis rises with moisture; only the upper tail leaves the training range (repeat 0, 1,876 plots)",
                 fontsize=10, color=ink)
    ax.axhline(0, color=muted, lw=0.8)
    ax.grid(alpha=0.2, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=muted)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


# ============================================================================ D5
def check_d5(args, out):
    mx = pd.read_csv(ROOT / "results/v0.5/mixing/mixing.csv")
    mx = mx[mx.proxy == "OM_vis"]
    rows = []
    for snr in sorted(mx.snr.unique()):
        d = mx[mx.snr == snr]
        mo = d[d.factor == "moisture"]
        assert mo.record.nunique() == 1  # moisture alone: one ρ per level over the OSSL soils (no endmember)
        r = mo.loc[mo.abs_rho.idxmin()]
        rows.append(dict(snr=snr, condition="moisture alone (m1–m7, bare soil)", statistic="min over levels of |ρ| (one value per level)",
                         value=r.abs_rho, at=str(r.moisture),
                         wettest_m7=float(mo[mo.moisture == "m7"].abs_rho.iloc[0]) if "m7" in set(mo.moisture) else np.nan))
        for fac, lab in (("vegetation", "green cover alone (0.1–0.8)"), ("residue", "dry residue alone (0.1–0.8)"),
                         ("vegetation_x_moisture", "green cover × moisture")):
            e = d[d.factor == fac]
            med = e.groupby(["level", "moisture"], dropna=False).abs_rho.median()
            k = med.idxmin()
            rows.append(dict(snr=snr, condition=lab, statistic="min over conditions of the median |ρ| across endmember spectra",
                             value=float(med.min()), at=f"cover {k[0]}, {k[1]}"))
            rows.append(dict(snr=snr, condition=lab, statistic="min over conditions and spectra of |ρ|",
                             value=float(e.abs_rho.min()), at=f"record {e.loc[e.abs_rho.idxmin()].record}"))
    D = pd.DataFrame(rows)
    D.to_csv(out / "reconcile.csv", index=False)
    L = ["## D5. Reconcile 0.60 vs 0.70", "",
         "Source: results/v0.5/mixing/mixing.csv (Task 2, OM_vis vs organic carbon, OSSL CC-BY spectra). "
         "The week-2 summary said “OM_vis holds (median |ρ| ≥ 0.60 everywhere)” (task table) and “the ranking held "
         "up when wet (median |ρ| ≥ 0.70)” (Task 7 text).", "", md_table(D, ".3f"), "",
         "Where each number comes from:", "",
         "- **0.70** = moisture alone on bare soil: the lowest |ρ| over m1–m7 is 0.703 (SNR 100) / 0.704 (SNR 200), "
         "at m4, not at the wettest level (m7: 0.719). There is one ρ per level (all OSSL soils, no endmember), "
         "so it is not a median across spectra.",
         "- **0.60** = green cover × moisture: the lowest median |ρ| across the 12 green-vegetation spectra is "
         "0.596 (SNR 100) / 0.598 (SNR 200), at 80 % cover on m4 soil. It is just below 0.60, so “≥ 0.60 "
         "everywhere” was wrong.",
         "- Neither statistic is a minimum over spectra: single spectra go lower (0.415 for record 20930 at 80 % "
         "cover; 0.219 with moisture).", "",
         "Proposed sentence: “In the Task 2 simulation, |ρ| between OM_vis and organic carbon stayed ≥ 0.70 "
         "under moisture alone (lowest 0.703, at m4); the median across endmember spectra stayed ≥ 0.69 under "
         "green cover alone and ≥ 0.73 under residue alone, and fell to 0.596 for 80 % green cover on moist "
         "soil (m4, SNR 100). No condition's median fell below 0.5, but one green-vegetation spectrum (record "
         "20930, blue-spruce needles) did: 0.42 at 80 % cover, 0.22 with moisture.”", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"rows": len(D)}


# ============================================================================ summary
CHECKS = {"D1": "D1_shift_classifier", "D2": "D2_error_decomposition", "D3": "D3_interval_widths",
          "D4": "D4_om_vis_moisture", "D5": "D5_reconcile_rho"}


def summary(args):
    root = Path(args.root)
    runs = sorted((ROOT / "runs").glob("*_v051_*"))
    L = ["# hv2bench v0.5.1 week-2 diagnostics (D1–D5)", "",
         f"hv2bench {__version__}, git {git_info()['git_hash']}. Diagnostics only: no regression model refitted, "
         "no published v0.5 output edited. The only model fitted is the logistic shift classifier in D1. "
         "D6 (Task 7 figure) was done earlier: runs/20261109_100021_v05_robustness_figure_v2.", ""]
    for c, folder in CHECKS.items():
        f = root / folder / "table.md"
        run = [r.name for r in runs if r.name.endswith(f"_v051_{c}")]
        L += [f.read_text(encoding="utf-8").rstrip(), "", f"Output folder: {folder}/. Run folder: runs/{run[-1] if run else '?'}.", ""]
    (root / "diagnostics_summary.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {root / 'diagnostics_summary.md'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", choices=list(CHECKS) + ["summary"], required=True)
    ap.add_argument("--data-dir", default=str(ROOT / "data/HYPERVIEW2"))
    ap.add_argument("--cache-dir", default=str(ROOT / "data/features/hv2bench"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--root", default=str(ROOT / "results/v0.5.1/diagnostics"))
    ap.add_argument("--n-draws", type=int, default=200)
    ap.add_argument("--kappa", type=float, default=0.5)
    args = ap.parse_args()
    if args.check == "summary":
        return summary(args)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    git = git_info()
    res = {"D1": check_d1, "D2": check_d2, "D3": check_d3, "D4": check_d4, "D5": check_d5}[args.check](args, out)
    meta = {"args": vars(args), "version": __version__, **git, "boot_seed": BOOT_SEED, "n_boot": N_BOOT,
            "seconds": round(time.time() - t0, 1), "result": res}
    (out / "meta.json").write_text(json.dumps(meta, indent=2, default=str))
    (out / "run_summary.txt").write_text(f"{args.check}: " + json.dumps(res, default=str)[:400], encoding="utf-8")
    print((out / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
