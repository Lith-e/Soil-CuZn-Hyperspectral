"""v0.5 Task 6: constrained concept bottleneck (PREREGISTRATION.md item 7, A1.3).

    y_hat = f(c) + lambda * g(x)      (target space: log mg/kg for Cu and Zn)

f(c): HistGradientBoostingRegressor on the validated concepts (monotonic constraint per A1.3) plus NDVI_P, CAI and
      NDVI_S2 as unconstrained nuisance inputs; hyperparameters by inner grouped 3-fold random search (12 settings,
      the benchmark's hgb search space, models_classical.SPECS["hgb"]).
g(x): the winner's feature construction and selection (HypeSpectralInFold: in-fold band picks, RFE ranking, k by
      inner CV, ExtraTrees grid search) fitted to the residual r = y - f_oof, for Cu and Zn only.
      `HypeSpectralInFoldResidual.fit` repeats the per-element body of HypeSpectralInFold.fit for the requested
      elements and a given target vector; nothing in the winner's logic is changed (FIXES.md).
"""
from __future__ import annotations

import numpy as np
from sklearn.base import clone
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.feature_selection import RFE
from sklearn.model_selection import GridSearchCV, GroupKFold, RandomizedSearchCV

from . import proxies as PX
from .data import Bundle
from .models_classical import (HS_DOMAIN_BAND, HS_GRID, HS_K_GRID, HS_NO_FILTER, HS_ORDER, SPECS,
                               HypeSpectralInFold, pick_bands)

NUISANCE = ["NDVI_P", "CAI", "NDVI_S2"]


def concept_matrix(b: Bundle, idx, concepts):
    """Concepts (validated proxies) + nuisance inputs for rows idx: whole-patch PRISMA, soil-masked S2."""
    P = PX.prisma_proxies(b.patch["prisma"][idx], b.wl["prisma"]) | PX.s2_proxies(b.masked["s2"][idx], b.wl["s2"])
    return np.column_stack([P[k] for k in list(concepts) + NUISANCE])


def fit_f(C, z, groups, cst, seed, n_iter=12, n_jobs=-1, params=None):
    """HGB on concept matrix C, target z (log). cst: monotonic constraint per column. Returns (model, params)."""
    base = SPECS["hgb"]["make"](seed, n_jobs).set_params(monotonic_cst=list(map(int, cst)))
    if params is not None:  # refit with given hyperparameters (permutation check)
        return clone(base).set_params(**params).fit(C, z), params
    cv = list(GroupKFold(n_splits=3).split(C, groups=groups))
    rs = RandomizedSearchCV(base, SPECS["hgb"]["space"](C), n_iter=n_iter, cv=cv, scoring="neg_mean_squared_error",
                            random_state=seed, n_jobs=n_jobs).fit(C, z)
    return rs.best_estimator_, {k: (float(v) if isinstance(v, (float, np.floating)) else int(v))
                                for k, v in rs.best_params_.items()}


class HypeSpectralInFoldResidual(HypeSpectralInFold):
    """Winner pipeline fitted to arbitrary per-element targets (residuals), for a subset of elements."""

    def fit_targets(self, b: Bundle, idx, targets: dict, groups):
        hsi, msi = self._raw(b, idx)
        cv = list(GroupKFold(n_splits=self.inner_folds).split(hsi, groups=groups))
        self.fit_transformers(hsi, msi)
        self.bands, self.sel, self.models, self.info = {}, {}, {}, {}
        for wi, t in enumerate(HS_ORDER):
            if t not in targets:
                continue
            y = np.asarray(targets[t], float)
            # ---- per-element body identical to HypeSpectralInFold.fit (models_classical.py)
            cand = np.arange(hsi.shape[1]) if wi in HS_NO_FILTER else np.where(self.keep)[0]
            picks = pick_bands(hsi[:, cand], y, cand, 7, self.min_gap)
            self.bands[wi] = picks + ([HS_DOMAIN_BAND] if HS_DOMAIN_BAND not in picks else [])
            X = self.design(hsi, msi, wi)
            est = ExtraTreesRegressor(n_estimators=self.rfe_trees, random_state=1, n_jobs=self.n_jobs, max_features=0.8)
            order = np.argsort(RFE(est, n_features_to_select=1, step=1).fit(X, y).ranking_, kind="stable")
            k_mse = {}
            for k in HS_K_GRID:
                cols, err = order[:min(k, X.shape[1])], []
                for itr, iva in cv:
                    et = ExtraTreesRegressor(n_estimators=self.k_trees, random_state=1, n_jobs=self.n_jobs)
                    p = et.fit(X[itr][:, cols], y[itr]).predict(X[iva][:, cols])
                    err.append(((p - y[iva]) ** 2).mean())
                k_mse[k] = float(np.mean(err))
            k = min(k_mse, key=k_mse.get)
            self.sel[wi] = np.sort(order[:min(k, X.shape[1])])
            gs = GridSearchCV(ExtraTreesRegressor(n_estimators=self.grid_trees, bootstrap=False, random_state=1, n_jobs=1),
                              HS_GRID, cv=cv, scoring="neg_mean_squared_error", n_jobs=self.n_jobs).fit(X[:, self.sel[wi]], y)
            et = ExtraTreesRegressor(n_estimators=self.n_estimators, bootstrap=False, min_samples_split=2, ccp_alpha=0.0,
                                     random_state=1, n_jobs=self.n_jobs, **gs.best_params_)
            self.models[wi] = et.fit(X[:, self.sel[wi]], y)
            self.info[t] = {"bands": [int(v) for v in self.bands[wi]], "k": int(k), "k_cv_mse": k_mse,
                            "params": {kk: (None if v is None else v) for kk, v in gs.best_params_.items()}}
        return self

    def predict_targets(self, b: Bundle, idx) -> dict:
        hsi, msi = self._raw(b, idx)
        out = {}
        for wi, t in enumerate(HS_ORDER):
            if wi in self.models:
                X = self.design(hsi, msi, wi)
                out[t] = self.models[wi].predict(X[:, self.sel[wi]])
        return out


def choose_lambda(f_oof, g_oof, kappa, step=0.01):
    """Largest lambda in [0, 1] (grid step) with Cov(lambda g, y_hat) / Var(y_hat) <= kappa on the out-of-fold
    training predictions, y_hat = f + lambda g. kappa = 1 means lambda = 1."""
    if kappa >= 1:
        return 1.0
    best = 0.0
    for lam in np.round(np.arange(0, 1 + 1e-9, step), 2):
        yh = f_oof + lam * g_oof
        v = np.var(yh)
        share = np.cov(lam * g_oof, yh, bias=True)[0, 1] / v if v > 0 else 0.0
        if share <= kappa + 1e-12:
            best = float(lam)
    return best


def share(part, total):
    v = np.var(total)
    return float(np.cov(part, total, bias=True)[0, 1] / v) if v > 0 else np.nan
