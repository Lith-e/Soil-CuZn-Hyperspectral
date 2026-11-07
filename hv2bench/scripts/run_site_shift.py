#!/usr/bin/env python
"""v0.5 Task 4: site-shift test (PREREGISTRATION.md item 10).

Source = the 1,502 S2 full-mask plots, target = the 374 S2 one-pixel plots (Bundle.s2_single_pixel).
One split, no repeats. Base = the winner (hypespectral_infold, seeded PCA v0.4.1).

Stages (all resumable; fitted units are cached in <out>/units/ and never refitted):
  --stage classifier  shift classifier only (cheap): AUC and effective sample size (stop rule d)
  --stage fit         the 6 winner fits: "full" on all source plots, "inner0-4" = CV+ refits without inner
                      grouped fold k (K = 5, folds = cv.repeated_folds(groups[source], 5, 1, seed=40000))
  --stage assemble    metrics, intervals, local recalibration, table and figure from the cached units

Intervals (target space: log for Cu, Zn, Fe, S; back-transformed to mg/kg), alpha = 0.2 and 0.1:
  cvplus, cvplus_norm          CV+ (Barber et al. 2021) on the source plots, plain / normalised scores
                               (PREREGISTRATION.md item 11: beta = 0.1 x median out-of-sample sigma-hat)
  wcvplus, wcvplus_norm        [NOT COMPUTED, PREREGISTRATION.md A1.9: out-of-fold AUC 1.000] weighted CV+: the CV+ bounds with the calibration points weighted by
                               w(x) = p/(1-p) and the test point's own weight placed at +-infinity
                               (Tibshirani et al. 2019, arXiv:1904.06019, weighted quantile). Carried over
                               to K-fold CV+ by analogy with JAW, the weighted jackknife+ of Prinster, Liu,
                               Saria 2022 (arXiv:2207.10716); JAW's guarantee is proved for jackknife+
                               (leave-one-out), not for K-fold CV+. Equal weights give exactly the
                               unweighted CV+ order statistics (tests/test_site_shift.py).
  local_split, local_split_norm  local recalibration: n target plots (n in 10, 20, 50, 100; 200 draws),
                               split-conformal quantile of |z - mu_full| (/ (sigma_full + beta_n)) from those
                               n plots only, evaluated on the other 374 - n.
Shift classifier: StandardScaler + LogisticRegression on the winner's PCA features (PCA20 of the PRISMA patch
mean, PCA20 of the winner-filtered PRISMA bands, PCA12 of the scaled S2 mean; fitted on the source plots
exactly as in HypeSpectral.fit_transformers), C by 5-fold stratified grouped CV (log loss). No S2 pixel count
or mask statistic is used.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import FOCUS, TARGETS, __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from hv2bench.metrics import element_metrics  # noqa: E402
from hv2bench.models_classical import HypeSpectral  # noqa: E402
from hv2bench.registry import build  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import claim, fit_with_retry, git_info, load_unit, release, save_atomic  # noqa: E402

INNER_SEED = 40_000
DRAW_SEED = 50_000
CLF_SEED = 60_000
NS = (10, 20, 50, 100)
C_GRID = np.logspace(-4, 2, 13)


# ----------------------------------------------------------------------------- weighted CV+
def weighted_quantile_inf(V: np.ndarray, P: np.ndarray, p_inf: np.ndarray, level: float) -> np.ndarray:
    """Per column j: inf{v : sum_i P[i,j] 1[V[i,j] <= v] >= level}, with extra mass p_inf[j] at +inf.
    V, P: (n, m); P[:, j] + p_inf[j] = 1. Returns +inf where the finite mass never reaches `level`."""
    o = np.argsort(V, axis=0, kind="stable")
    Vs, Ps = np.take_along_axis(V, o, 0), np.take_along_axis(P, o, 0)
    cum = np.cumsum(Ps, 0)
    tol = 1e-12  # guard against float round-off when weights are equal (exact rank equivalence)
    hit = cum >= level - tol
    idx = hit.argmax(0)
    out = Vs[idx, np.arange(V.shape[1])]
    return np.where(hit.any(0), out, np.inf)


def weighted_cvplus(mu_te_k, k_of_cal, R, alpha, w_cal, w_te, scale_te_k=None):
    """Weighted CV+ bounds for m test points (see module docstring)."""
    M = mu_te_k[k_of_cal]
    D = R[:, None] if scale_te_k is None else R[:, None] * scale_te_k[k_of_cal]
    tot = w_cal.sum() + w_te                                  # (m,)
    P = w_cal[:, None] / tot[None, :]
    p_inf = w_te / tot
    hi = weighted_quantile_inf(M + D, P, p_inf, 1 - alpha)
    lo = -weighted_quantile_inf(-(M - D), P, p_inf, 1 - alpha)
    return lo, hi


# ----------------------------------------------------------------------------- data / splits
def setup(args):
    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    Y = b.y
    groups = make_groups(Y, b.patch["prisma"])
    tgt_mask = b.s2_single_pixel()
    src, tgt = np.where(~tgt_mask)[0], np.where(tgt_mask)[0]
    k_of = repeated_folds(groups[src], args.inner_k, 1, seed=INNER_SEED)[0]
    shared = set(groups[src]) & set(groups[tgt])
    return b, Y, groups, src, tgt, k_of, shared


def unit_rows(unit, src, k_of):
    if unit == "full":
        return src, np.array([], int)
    k = int(unit[5:])
    return src[k_of != k], src[k_of == k]


# ----------------------------------------------------------------------------- classifier
def pca_features(b, src):
    hs = HypeSpectral()
    hsi, msi = HypeSpectral._raw(b, src)
    hs.fit_transformers(hsi, msi)
    allx = np.arange(b.n)
    H, M = HypeSpectral._raw(b, allx)
    return np.hstack([hs.pca_hsi.transform(H), hs.pca_hsi_f.transform(H[:, hs.keep]),
                      hs.pca_msi.transform(hs.msi_scaler.transform(M))])


def shift_classifier(F, src, tgt, groups):
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score, log_loss
    from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    rows = np.concatenate([src, tgt])
    X, lab, g = F[rows], np.r_[np.zeros(len(src)), np.ones(len(tgt))].astype(int), groups[rows]
    cv = list(StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=CLF_SEED).split(X, lab, g))
    mk = lambda c: make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=20000))  # noqa: E731
    cv_ll, cv_auc = {}, {}
    for c in C_GRID:
        p = cross_val_predict(mk(c), X, lab, cv=cv, method="predict_proba")[:, 1]
        cv_ll[float(c)], cv_auc[float(c)] = float(log_loss(lab, p)), float(roc_auc_score(lab, p))
    c_best = min(cv_ll, key=cv_ll.get)
    clf = mk(c_best).fit(X, lab)
    p_all = np.clip(clf.predict_proba(F)[:, 1], 1e-12, 1 - 1e-12)
    w = p_all / (1 - p_all)
    w_src = w[src]
    ess = float(w_src.sum() ** 2 / (w_src ** 2).sum())
    info = dict(C=c_best, cv_logloss=cv_ll, cv_auc_oof=cv_auc, auc_oof_bestC=cv_auc[c_best],
                auc_insample=float(roc_auc_score(lab, p_all[rows])), ess_calibration=ess,
                n_calibration=int(len(src)), n_features=int(F.shape[1]),
                w_src_quantiles=dict(zip(["min", "5%", "50%", "95%", "max"],
                                         map(float, np.quantile(w_src, [0, .05, .5, .95, 1])))),
                w_tgt_quantiles=dict(zip(["min", "5%", "50%", "95%", "max"],
                                         map(float, np.quantile(w[tgt], [0, .05, .5, .95, 1])))))
    return w, info, clf


WEIGHTED_NA = "not applicable: no covariate overlap (out-of-fold AUC 1.000, weights unbounded)"
BLOCKS = {"PRISMA PCA20, all bands (pca_hsi)": slice(0, 20),
          "PRISMA PCA20, winner-filtered bands (pca_hsi_f)": slice(20, 40),
          "S2 PCA12 (pca_msi)": slice(40, 52)}
FEATURE_NAMES = ([f"pca_hsi_PC{i + 1}" for i in range(20)] + [f"pca_hsi_f_PC{i + 1}" for i in range(20)]
                 + [f"pca_msi_PC{i + 1}" for i in range(12)])


def descriptive_check(b, F, src, tgt, groups, w_saved, out):
    """Descriptive shift check (no fitting beyond the classifier): out-of-fold AUC per feature block (C chosen
    as for the main classifier), the 3 largest standardised coefficients of the main classifier, and the
    mean +- 1 SD PRISMA and S2 spectra of source vs target (figure)."""
    w, info, clf = shift_classifier(F, src, tgt, groups)
    if not np.allclose(w, w_saved, rtol=1e-9, atol=0):
        raise AssertionError("refitted classifier weights differ from the classifier stage")
    coef = clf[-1].coef_.ravel()  # StandardScaler comes first, so these are standardised coefficients
    top = np.argsort(-np.abs(coef))[:3]
    blocks = {}
    for name, sl in BLOCKS.items():
        _, bi, _ = shift_classifier(F[:, sl], src, tgt, groups)
        blocks[name] = dict(C=bi["C"], auc_oof=bi["auc_oof_bestC"])
    chk = dict(auc_oof_all=info["auc_oof_bestC"], blocks=blocks,
               top_coefficients=[dict(feature=FEATURE_NAMES[i], coef=float(coef[i])) for i in top],
               intercept=float(clf[-1].intercept_[0]))
    (out / "shift_check.json").write_text(json.dumps(chk, indent=2))
    spectra_figure(b, src, tgt, out / "fig_site_shift_spectra.png")
    return chk


def spectra_figure(b, src, tgt, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from hv2bench.data import prisma_keep
    slots = {"source": "#2a78d6", "target": "#eb6834"}  # dataviz reference slots 1-2, fixed order
    lab = {"source": f"source: S2 full-mask (n = {len(src)})", "target": f"target: S2 one-pixel (n = {len(tgt)})"}
    surface, ink, muted = "#fcfcfb", "#0b0b0b", "#52514e"
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), facecolor=surface)
    keep = prisma_keep(len(b.wl["prisma"]), "audit")
    panels = (("PRISMA, whole-patch mean (winner input)", b.wl["prisma"], b.patch["prisma"], keep),
              ("Sentinel-2, soil-masked mean (winner input)", b.wl["s2"], b.masked["s2"],
               np.ones(len(b.wl["s2"]), bool)))
    for ax, (title, wl, X, kp) in zip(axes, panels):
        ax.set_facecolor(surface)
        for g, idx in (("source", src), ("target", tgt)):
            m, sd = X[idx].mean(0), X[idx].std(0)
            m, sd = np.where(kp, m, np.nan), np.where(kp, sd, np.nan)  # audit water bands shown as gaps
            ax.fill_between(wl, m - sd, m + sd, color=slots[g], alpha=0.18, lw=0)
            ax.plot(wl, m, color=slots[g], lw=2, marker="o" if len(wl) < 20 else None, ms=4, label=lab[g])
        ax.set_title(title, fontsize=10, color=ink)
        ax.set_xlabel("wavelength (nm)", color=muted)
        ax.grid(alpha=0.2, lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(colors=muted)
    axes[0].set_ylabel("reflectance (mean ± 1 SD over plots)", color=ink)
    axes[-1].legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.02, 1), labelcolor=ink)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------- fitting
def run_unit(args, b, Y, groups, unit, src, tgt, k_of, path, git):
    fit, cal = unit_rows(unit, src, k_of)
    make = lambda: build("hypespectral_infold", "prisma+s2", seed=args.seed, n_jobs=args.n_jobs,  # noqa: E731
                         hs_trees=args.hs_trees, hs_rfe_trees=args.hs_rfe_trees)
    t0 = time.time()
    model, attempts = fit_with_retry(make, (b, fit, Y[fit], groups[fit]), args.backend)
    arrs = dict(te=tgt, cal=cal, fit=fit, t_fit=time.time() - t0, version=__version__, git=json.dumps(git),
                backend=args.backend, fit_attempts=attempts, info=json.dumps(getattr(model, "info", {})))
    o_te = C.base_outputs(model, b, tgt)
    o_cal = C.base_outputs(model, b, cal) if len(cal) else None
    for t in TARGETS:
        arrs[f"{t}__raw_te"], arrs[f"{t}__mu_te"], arrs[f"{t}__sd_te"] = o_te[t]["raw"], o_te[t]["mu"], o_te[t]["sd"]
        if o_cal is not None:
            arrs[f"{t}__mu_cal"], arrs[f"{t}__sd_cal"] = o_cal[t]["mu"], o_cal[t]["sd"]
    if unit == "full":  # the winner's own PCA features, to check the classifier input
        allx = np.arange(b.n)
        H, M = model._raw(b, allx)
        arrs["pca_features"] = np.hstack([model.pca_hsi.transform(H), model.pca_hsi_f.transform(H[:, model.keep]),
                                          model.pca_msi.transform(model.msi_scaler.transform(M))])
    save_atomic(path, **arrs)
    return arrs["t_fit"]


# ----------------------------------------------------------------------------- assembly
def point_rows(Y, src, tgt, P):
    m_src = element_metrics(Y[tgt], P, Y[src].mean(0))
    m_tgt = element_metrics(Y[tgt], P, Y[tgt].mean(0))
    return [dict(kind="point", element=t, n=len(tgt), nmse_vs_source_mean=m_src[t]["nmse"],
                 nmse_vs_target_mean=m_tgt[t]["nmse"], rmse=m_src[t]["rmse"], r2=m_src[t]["r2"],
                 mae=m_src[t]["mae"]) for t in TARGETS]


def interval_row(method, t, alpha, lo, hi, z, extra=None):
    cov = (lo <= z) & (z <= hi)
    k, n = int(cov.sum()), len(z)
    ci = C.clopper_pearson(k, n)
    w = C.from_target(hi, t) - C.from_target(lo, t)
    return dict(kind="interval", method=method, element=t, alpha=alpha, nominal=1 - alpha, n=n, covered=k,
                coverage=k / n, cov_ci_lo=ci[0], cov_ci_hi=ci[1], width_mgkg_median=float(np.median(w)),
                width_mgkg_mean=float(np.mean(w)), n_inf=int((~np.isfinite(w)).sum()), **(extra or {}))


def assemble(args, out, Y, src, tgt, k_of, w, clf_info):
    K = args.inner_k
    U = {u: load_unit(out / "units" / f"winner__{u}.npz") for u in ["full"] + [f"inner{k}" for k in range(K)]}
    full = U["full"]
    assert np.array_equal(full["te"], tgt)
    cal = np.concatenate([U[f"inner{k}"]["cal"] for k in range(K)])
    k_cal = np.concatenate([np.full(len(U[f"inner{k}"]["cal"]), k) for k in range(K)])
    assert np.array_equal(np.sort(cal), np.sort(src)), "inner folds must cover the source plots"
    w_cal, w_te = w[cal], w[tgt]
    P = np.stack([full[f"{t}__raw_te"] for t in TARGETS], 1)
    rows = point_rows(Y, src, tgt, P)
    draws = []
    rng = np.random.default_rng(DRAW_SEED)
    draw_sets = {n: [rng.choice(len(tgt), n, replace=False) for _ in range(args.n_draws)] for n in NS}
    for j, t in enumerate(TARGETS):
        z_te = C.to_target(Y[tgt, j], t)
        mu_k = np.stack([U[f"inner{k}"][f"{t}__mu_te"] for k in range(K)])
        sd_k = np.stack([U[f"inner{k}"][f"{t}__sd_te"] for k in range(K)])
        mu_cal = np.concatenate([U[f"inner{k}"][f"{t}__mu_cal"] for k in range(K)])
        sd_cal = np.concatenate([U[f"inner{k}"][f"{t}__sd_cal"] for k in range(K)])
        R = np.abs(C.to_target(Y[cal, j], t) - mu_cal)
        beta = 0.1 * float(np.median(sd_cal))
        Rn, scale_k = R / (sd_cal + beta), sd_k + beta
        mu_f, sd_f = full[f"{t}__mu_te"], full[f"{t}__sd_te"]
        for a in C.ALPHAS:
            iv = {"cvplus": C.cvplus_interval(mu_k, k_cal, R, a),
                  "cvplus_norm": C.cvplus_interval(mu_k, k_cal, Rn, a, scale_k)}
            for meth, (lo, hi) in iv.items():
                rows.append(interval_row(meth, t, a, lo, hi, z_te, dict(beta=beta)))
            for meth in ("wcvplus", "wcvplus_norm"):  # PREREGISTRATION.md A1.9: not computed
                rows.append(dict(kind="interval", method=meth, element=t, alpha=a, nominal=1 - a, n=len(tgt),
                                 status=WEIGHTED_NA))
            # local recalibration on n target plots
            for n in NS:
                kq = C.k_upper(n, a)
                for d, pick in enumerate(draw_sets[n]):
                    rest = np.setdiff1d(np.arange(len(tgt)), pick)
                    r_plain = np.abs(z_te[pick] - mu_f[pick])
                    beta_n = 0.1 * float(np.median(sd_f[pick]))
                    r_norm = r_plain / (sd_f[pick] + beta_n)
                    for meth, q, scale in (("local_split", C._kth_smallest(r_plain, kq), 1.0),
                                           ("local_split_norm", C._kth_smallest(r_norm, kq), sd_f[rest] + beta_n)):
                        lo, hi = mu_f[rest] - q * scale, mu_f[rest] + q * scale
                        cov = (lo <= z_te[rest]) & (z_te[rest] <= hi)
                        wd = C.from_target(hi, t) - C.from_target(lo, t)
                        draws.append(dict(method=meth, element=t, alpha=a, n_cal=n, draw=d, n_eval=len(rest),
                                          coverage=float(cov.mean()), width_mgkg_median=float(np.median(wd)),
                                          q=float(q), beta=beta_n if meth.endswith("norm") else np.nan))
    D = pd.DataFrame(draws)
    loc = (D.groupby(["method", "element", "alpha", "n_cal"])
           .agg(coverage_mean=("coverage", "mean"), coverage_p05=("coverage", lambda v: np.percentile(v, 5)),
                coverage_p95=("coverage", lambda v: np.percentile(v, 95)),
                width_mgkg_median=("width_mgkg_median", "median"), n_draws=("draw", "count"),
                n_inf_draws=("q", lambda v: int((~np.isfinite(v)).sum()))).reset_index())
    for r in loc.to_dict("records"):
        rows.append(dict(kind="local", nominal=1 - r["alpha"], **r))
    M = pd.DataFrame(rows)
    M.to_csv(out / "metrics.csv", index=False)
    D.to_csv(out / "draws.csv", index=False)
    figure(loc, out / "fig_site_shift_local.png")
    return M, loc


def figure(loc, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    slots = {"local_split": "#2a78d6", "local_split_norm": "#eb6834"}  # dataviz reference slots 1-2, fixed order
    surface, ink, muted = "#fcfcfb", "#0b0b0b", "#52514e"
    lab = {"local_split": "plain scores", "local_split_norm": "normalised scores"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True, facecolor=surface)
    for ax, t in zip(axes, FOCUS):
        ax.set_facecolor(surface)
        for a, ls, mk in ((0.2, "-", "o"), (0.1, "--", "s")):
            ax.axhline(1 - a, color=muted, lw=0.8, ls=":")
            for meth, col in slots.items():
                d = loc[(loc.method == meth) & (loc.element == t) & np.isclose(loc.alpha, a)].sort_values("n_cal")
                x = d.n_cal.values * (0.97 if meth == "local_split" else 1.03)  # small dodge
                ax.errorbar(x, d.coverage_mean, yerr=[d.coverage_mean - d.coverage_p05, d.coverage_p95 - d.coverage_mean],
                            color=col, ls=ls, marker=mk, ms=5, lw=2, capsize=2, elinewidth=1,
                            label=f"{lab[meth]}, nominal {1 - a:.0%}")
        ax.set_xscale("log")
        ax.set_xticks(NS, [str(n) for n in NS])
        ax.set_title(f"{t}: local recalibration on target plots", fontsize=10, color=ink)
        ax.set_xlabel("target plots used for calibration (n)", color=muted)
        ax.grid(alpha=0.2, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=muted)
    axes[0].set_ylabel("coverage on the other 374 − n plots\n(mean, 5th–95th pct over 200 draws)", color=ink)
    axes[-1].legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.02, 1), labelcolor=ink)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def table_md(M, loc, clf, shared, git, n_src, n_tgt, chk):
    L = ["# Site-shift test (PREREGISTRATION.md item 10)", "",
         f"hv2bench {__version__}, git {git['git_hash']}. Source: {n_src} S2 full-mask plots (train + calibrate); "
         f"target: {n_tgt} S2 one-pixel plots (test). One split. Winner = hypespectral_infold (seeded PCA). "
         f"CV groups shared by source and target: {len(shared)}.", "",
         "## Point accuracy on the target plots (mg/kg)", "",
         "| Element | nMSE vs source mean | nMSE vs target mean | RMSE | R² |", "|---|---|---|---|---|"]
    for t in TARGETS:
        r = M[(M.kind == "point") & (M.element == t)].iloc[0]
        L.append(f"| {t} | {r.nmse_vs_source_mean:.3f} | {r.nmse_vs_target_mean:.3f} | {r.rmse:.3f} | {r.r2:.3f} |")
    L += ["", "## Shift classifier and weighted CV+", "",
          f"Logistic regression on {clf['n_features']} winner PCA features; C = {clf['C']:g} (5-fold stratified grouped CV, "
          f"log loss). Out-of-fold AUC {clf['auc_oof_bestC']:.3f} (in-sample {clf['auc_insample']:.3f}). "
          f"Effective sample size of the {clf['n_calibration']} calibration plots: {clf['ess_calibration']:.1f}. "
          f"Weights w = p/(1-p): source median {clf['w_src_quantiles']['50%']:.2e}, target median "
          f"{clf['w_tgt_quantiles']['50%']:.2e}.", "",
          f"**Weighted CV+: {WEIGHTED_NA}** (PREREGISTRATION.md A1.9). Not computed.", "",
          "Descriptive check (shift_check.json, fig_site_shift_spectra.png). Out-of-fold AUC per feature block "
          "(C chosen the same way):", "", "| Feature block | C | Out-of-fold AUC |", "|---|---|---|"]
    for name, v in chk["blocks"].items():
        L.append(f"| {name} | {v['C']:g} | {v['auc_oof']:.3f} |")
    L += ["", "Largest standardised coefficients of the 52-feature classifier (positive = towards target): "
          + "; ".join(f"{c['feature']} {c['coef']:+.2f}" for c in chk["top_coefficients"]) + ".", "",
          "## Global intervals on the target plots (CV+ calibrated on the source plots)", "",
          "| Element | Method | 80%: coverage [95% CI] | 80%: width mg/kg | 90%: coverage [95% CI] | 90%: width mg/kg |",
          "|---|---|---|---|---|---|"]
    I = M[M.kind == "interval"]
    for t in FOCUS:
        for meth in ("cvplus", "cvplus_norm"):
            cells = []
            for a in (0.2, 0.1):
                q = I[(I.element == t) & (I.method == meth) & np.isclose(I.alpha, a)].iloc[0]
                cells += [f"{q.coverage:.3f} [{q.cov_ci_lo:.3f}, {q.cov_ci_hi:.3f}]", f"{q.width_mgkg_median:.2f}"]
            L.append(f"| {t} | {meth} | " + " | ".join(cells) + " |")
    L += ["", "## Local recalibration (n target plots, 200 draws; evaluated on the other 374 − n)", "",
          "| Element | Scores | n | 80%: mean coverage [5th, 95th pct] | 80%: median width | 90%: mean coverage [5th, 95th pct] | 90%: median width |",
          "|---|---|---|---|---|---|---|"]
    for t in FOCUS:
        for meth in ("local_split", "local_split_norm"):
            for n in NS:
                cells = []
                for a in (0.2, 0.1):
                    q = loc[(loc.element == t) & (loc.method == meth) & (loc.n_cal == n) & np.isclose(loc.alpha, a)].iloc[0]
                    cells += [f"{q.coverage_mean:.3f} [{q.coverage_p05:.3f}, {q.coverage_p95:.3f}]",
                              f"{q.width_mgkg_median:.2f}"]
                L.append(f"| {t} | {'plain' if meth == 'local_split' else 'normalised'} | {n} | " + " | ".join(cells) + " |")
    L += ["", "Other elements: metrics.csv. Widths are medians over plots (and over draws for local recalibration).", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["classifier", "fit", "assemble"], required=True)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--cache-dir", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--claim", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--inner-k", type=int, default=5)
    ap.add_argument("--n-draws", type=int, default=200)
    ap.add_argument("--hs-trees", type=int, default=5000)
    ap.add_argument("--hs-rfe-trees", type=int, default=1000)
    ap.add_argument("--n-jobs", type=int, default=-1)
    ap.add_argument("--backend", choices=["loky", "threading"], default="threading")
    args = ap.parse_args()
    out = Path(args.out)
    (out / "units").mkdir(parents=True, exist_ok=True)
    git = git_info(Path(__file__).resolve().parents[2])
    t0 = time.time()
    b, Y, groups, src, tgt, k_of, shared = setup(args)
    cfg = vars(args) | {"hv2bench_version": __version__, **git, "n_source": int(len(src)), "n_target": int(len(tgt)),
                        "shared_groups": len(shared), "inner_seed": INNER_SEED, "draw_seed": DRAW_SEED,
                        "clf_seed": CLF_SEED, "ns": NS, "alphas": C.ALPHAS, "c_grid": C_GRID.tolist(),
                        "inner_fold_sizes": np.bincount(k_of).tolist()}
    (out / f"config_{args.stage}_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(json.dumps(cfg, indent=2))
    env = {"python": sys.version, "platform": platform.platform(), "cpu_count": os.cpu_count()}
    for lib in ("numpy", "sklearn", "scipy", "pandas"):
        env[lib] = __import__(lib).__version__
    (out / "env.json").write_text(json.dumps(env, indent=2))
    print(f"source {len(src)}, target {len(tgt)}, shared groups {len(shared)}; git {git}", flush=True)

    if args.stage == "classifier":
        w, info, _ = shift_classifier(pca_features(b, src), src, tgt, groups)
        (out / "classifier.json").write_text(json.dumps(info, indent=2))
        np.save(out / "weights.npy", w)
        stop = info["ess_calibration"] < 30
        msg = (f"classifier C={info['C']:g}, OOF AUC {info['auc_oof_bestC']:.3f}, ESS {info['ess_calibration']:.1f}"
               + ("  STOP RULE (d): ESS < 30" if stop else ""))
        (out / "run_summary.txt").write_text(msg, encoding="utf-8")
        print(msg)
    elif args.stage == "fit":
        for u in ["full"] + [f"inner{k}" for k in range(args.inner_k)]:
            path = out / "units" / f"winner__{u}.npz"
            if path.exists() or (args.claim and not claim(path)):
                continue
            try:
                if path.exists():
                    continue
                t_fit = run_unit(args, b, Y, groups, u, src, tgt, k_of, path, git)
            finally:
                if args.claim:
                    release(path)
            print(f"winner {u:7s} fit {t_fit:7.1f}s (elapsed {(time.time() - t0) / 3600:.2f} h)", flush=True)
    else:
        info = json.loads((out / "classifier.json").read_text())
        w = np.load(out / "weights.npy")
        full = load_unit(out / "units" / "winner__full.npz")
        F_check = pca_features(b, src)
        dmax = float(np.max(np.abs(full["pca_features"] - F_check)))
        info["pca_features_max_abs_diff_vs_full_fit"] = dmax
        if dmax > 1e-8:
            raise AssertionError(f"classifier PCA features differ from the winner's full fit (max {dmax})")
        M, loc = assemble(args, out, Y, src, tgt, k_of, w, info)
        chk = descriptive_check(b, F_check, src, tgt, groups, w, out)
        (out / "classifier.json").write_text(json.dumps(info, indent=2))
        (out / "table_site_shift.md").write_text(table_md(M, loc, info, shared, git, len(src), len(tgt), chk),
                                                 encoding="utf-8")
        I = M[(M.kind == "interval") & np.isclose(M.alpha, 0.1)]
        pt = M[M.kind == "point"].set_index("element")
        s = "; ".join(f"{t}: nMSE(src mean) {pt.loc[t, 'nmse_vs_source_mean']:.3f}, 90% cov CV+ "
                      f"{I[(I.element == t) & (I.method == 'cvplus')].coverage.iloc[0]:.3f}, wCV+ n/a (AUC 1.0)"
                      for t in FOCUS)
        (out / "run_summary.txt").write_text(s, encoding="utf-8")
        print((out / "table_site_shift.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
