"""Classical baselines: PLSR, ridge, SVR, RF, ExtraTrees, gradient boosting, Hype-Spectral.

Every model has the same interface:
    fit(bundle, idx, Y, groups)   Y: (len(idx), 6) in TARGETS order
    predict(bundle, idx) -> (len(idx), 6)
All preprocessing is fitted inside fit(), i.e. inside the training fold.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import loguniform, randint, uniform
from sklearn.base import clone
from sklearn.cross_decomposition import PLSRegression
from sklearn.decomposition import PCA
from sklearn.ensemble import (ExtraTreesRegressor, HistGradientBoostingRegressor,
                              RandomForestRegressor)
from sklearn.feature_selection import RFE
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import GridSearchCV, GroupKFold, RandomizedSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

from . import TARGETS
from .data import Bundle, PRISMA_DROP_WINNER
from .features import matrix

LOG_TARGETS = ("Cu", "Zn", "Fe", "S")  # right-skewed elements (dataset guide, section 5)


class TargetTransform:
    """log for skewed elements, then z-score. Fitted on the training fold only."""

    def __init__(self, log_targets=LOG_TARGETS, standardize=True):
        self.log_mask = np.array([t in log_targets for t in TARGETS])
        self.standardize = standardize

    def fit(self, Y):
        Z = self._log(Y)
        self.mu, self.sd = (Z.mean(0), Z.std(0) + 1e-12) if self.standardize else (0.0, 1.0)
        self.lo, self.hi = Y.min(0).astype(float), Y.max(0).astype(float)  # v0.2: training-fold range
        return self

    def _log(self, Y):
        Z = Y.astype(float).copy()
        Z[:, self.log_mask] = np.log(Z[:, self.log_mask])
        return Z

    def transform(self, Y):
        return (self._log(Y) - self.mu) / self.sd

    def inverse(self, Z):
        Y = Z * self.sd + self.mu
        Y[:, self.log_mask] = np.exp(Y[:, self.log_mask])
        return np.clip(Y, self.lo, self.hi)  # v0.2 (A1): never predict outside the training-fold range


def _inner_cv(groups, n=3):
    return list(GroupKFold(n_splits=n).split(np.zeros(len(groups)), groups=groups))


class SkModel:
    """Generic sklearn model on concatenated mean spectra."""

    def __init__(self, name, inputs="prisma+s2", tune=0, n_jobs=-1, seed=0, drop="audit",
                 log_targets=None, per_target=None):
        self.name, self.inputs, self.tune, self.n_jobs, self.seed, self.drop = \
            name, inputs, tune, n_jobs, seed, drop
        spec = SPECS[name]
        self.per_target = spec["per_target"] if per_target is None else per_target
        lt = spec["log"] if log_targets is None else log_targets
        self.tt = TargetTransform(LOG_TARGETS if lt else (), standardize=spec["standardize_y"])

    def _X(self, b, idx):
        return matrix(b, idx, self.inputs, self.drop)

    def _search(self, est, X, y, groups):
        spec = SPECS[self.name]
        cv = _inner_cv(groups)
        if spec.get("grid") is not None and self.tune == 0:  # cheap mandatory grid (e.g. PLS comps)
            return GridSearchCV(est, spec["grid"](X), cv=cv, scoring="neg_mean_squared_error",
                                n_jobs=self.n_jobs).fit(X, y).best_estimator_
        if self.tune > 0 and spec.get("space"):
            return RandomizedSearchCV(est, spec["space"](X), n_iter=self.tune, cv=cv,
                                      scoring="neg_mean_squared_error", random_state=self.seed,
                                      n_jobs=self.n_jobs).fit(X, y).best_estimator_
        return est.fit(X, y)

    def fit(self, b: Bundle, idx, Y, groups):
        X = self._X(b, idx)
        Z = self.tt.fit(Y).transform(Y)
        base = SPECS[self.name]["make"](self.seed, self.n_jobs)
        if self.per_target:
            self.models = [self._search(clone(base), X, Z[:, j], groups) for j in range(Z.shape[1])]
        else:
            self.models = [self._search(clone(base), X, Z, groups)]
        return self

    def predict(self, b: Bundle, idx):
        X = self._X(b, idx)
        if self.per_target:
            Z = np.stack([m.predict(X).ravel() for m in self.models], 1)
        else:
            Z = self.models[0].predict(X).reshape(len(idx), -1)
        return self.tt.inverse(Z)


def _pls_grid(X):
    hi = min(40, X.shape[1], X.shape[0] // 3)
    comps = sorted(set([c for c in (2, 4, 6, 8, 10, 12, 15, 20, 25, 30, 40) if c <= hi]))
    return {"plsregression__n_components": comps}


SPECS = {
    "plsr": dict(make=lambda s, j: make_pipeline(StandardScaler(), PLSRegression(scale=False)),
                 per_target=False, log=True, standardize_y=True, grid=_pls_grid),
    "ridge": dict(make=lambda s, j: make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-4, 4, 33))),
                  per_target=False, log=True, standardize_y=True),
    "svr": dict(make=lambda s, j: make_pipeline(StandardScaler(), SVR(kernel="rbf", C=3.0, epsilon=0.1)),
                per_target=True, log=True, standardize_y=True,
                space=lambda X: {"svr__C": loguniform(0.1, 300), "svr__gamma": loguniform(1e-4 / X.shape[1] * 100, 10.0 / X.shape[1]),
                                 "svr__epsilon": uniform(0.01, 0.4)}),
    "rf": dict(make=lambda s, j: RandomForestRegressor(n_estimators=500, max_features=0.33, min_samples_leaf=2,
                                                       random_state=s, n_jobs=j),
               per_target=True, log=False, standardize_y=False,
               space=lambda X: {"max_features": uniform(0.1, 0.8), "min_samples_leaf": randint(1, 8),
                                "max_depth": [None, 15, 25]}),
    "et": dict(make=lambda s, j: ExtraTreesRegressor(n_estimators=1000, max_features=0.8, min_samples_leaf=1,
                                                     bootstrap=False, random_state=s, n_jobs=j),
               per_target=True, log=False, standardize_y=False,
               space=lambda X: {"max_features": uniform(0.3, 0.7), "min_samples_leaf": randint(1, 6),
                                "max_depth": [None, 25, 30]}),
    "hgb": dict(make=lambda s, j: HistGradientBoostingRegressor(learning_rate=0.05, max_iter=600, max_leaf_nodes=15,
                                                                min_samples_leaf=20, l2_regularization=1.0,
                                                                early_stopping=True, validation_fraction=0.15,
                                                                n_iter_no_change=30, random_state=s),
                per_target=True, log=False, standardize_y=False,
                space=lambda X: {"learning_rate": loguniform(0.01, 0.2), "max_leaf_nodes": randint(7, 63),
                                 "min_samples_leaf": randint(5, 60), "l2_regularization": loguniform(1e-3, 10)}),
}

try:  # optional boosters, used only if installed
    from xgboost import XGBRegressor
    SPECS["xgb"] = dict(make=lambda s, j: XGBRegressor(n_estimators=800, learning_rate=0.03, max_depth=5, subsample=0.8,
                                                       colsample_bytree=0.5, random_state=s, n_jobs=j),
                        per_target=True, log=False, standardize_y=False,
                        space=lambda X: {"max_depth": randint(3, 9), "learning_rate": loguniform(0.01, 0.2),
                                         "colsample_bytree": uniform(0.2, 0.7), "min_child_weight": loguniform(0.5, 20)})
except ImportError:
    pass
try:
    from lightgbm import LGBMRegressor
    SPECS["lgbm"] = dict(make=lambda s, j: LGBMRegressor(n_estimators=800, learning_rate=0.03, num_leaves=31,
                                                         subsample=0.8, subsample_freq=1, colsample_bytree=0.5,
                                                         random_state=s, n_jobs=j, verbose=-1),
                         per_target=True, log=False, standardize_y=False,
                         space=lambda X: {"num_leaves": randint(7, 63), "learning_rate": loguniform(0.01, 0.2),
                                          "colsample_bytree": uniform(0.2, 0.7), "min_child_samples": randint(5, 60)})
except ImportError:
    pass


# --------------------------------------------------------------------------------------------
# Hype-Spectral (HYPERVIEW2 overall winner), transcribed from
# github.com/a-banze/hyperview2_hype-spectral, HypeSpectral_method_training.ipynb
# --------------------------------------------------------------------------------------------
HS_ORDER = ["Fe", "Zn", "B", "Cu", "S", "Mn"]  # winner's internal target order
HS_RAW_BANDS = {  # PRISMA band indices (full 230-band numbering) with high target correlation
    0: [176, 219, 206, 46, 57, 0, 11, 191],
    1: [2, 218, 143, 217, 161, 150, 191],
    2: [0, 11, 98, 39, 78, 57, 143, 191],
    3: [62, 76, 3, 14, 29, 40, 51, 191],
    4: [2, 218, 143, 217, 161, 150, 191],
    5: [0, 100, 111, 146, 161, 172, 228, 191],
}
HS_N_SELECT = [33, 32, 30, 32, 32, 28]
HS_BEST = {  # best params found by the winner's GridSearchCV (printed in the notebook)
    0: dict(max_depth=25, max_features=None, min_samples_leaf=1),
    1: dict(max_depth=30, max_features=None, min_samples_leaf=1),
    2: dict(max_depth=30, max_features=None, min_samples_leaf=2),
    3: dict(max_depth=25, max_features=0.75, min_samples_leaf=1),
    4: dict(max_depth=25, max_features=0.75, min_samples_leaf=4),
    5: dict(max_depth=25, max_features=0.6, min_samples_leaf=1),
}
HS_NO_FILTER = (2, 5)  # B and Mn keep all PRISMA bands


def _hs_transform_list(lst):
    """Notebook version (note <= on both bounds: bands 115 and 170 are dropped too)."""
    out = []
    for num in lst:
        if num < 97:
            out.append(num)
        elif 97 <= num <= 115 or 144 <= num <= 170:
            continue
        elif 115 < num < 144:
            out.append(num - 18)
        else:
            out.append(num - 44)
    return out


class HypeSpectral:
    """Per-element ExtraTrees on [PCA20(PRISMA), PCA12(scaled S2), raw PRISMA bands] + RFE.

    PRISMA features use the patch mean over ALL pixels (the winner ignores the PRISMA mask,
    utils.load_data_one_modality uses arr.data); S2 uses the masked mean.
    """

    def __init__(self, n_estimators=5000, rfe_trees=1000, seed=1, n_jobs=-1, use_rfe=True):
        self.n_estimators, self.rfe_trees, self.seed, self.n_jobs, self.use_rfe = \
            n_estimators, rfe_trees, seed, n_jobs, use_rfe

    @staticmethod
    def _raw(b: Bundle, idx):
        return b.patch["prisma"][idx], b.masked["s2"][idx]

    def fit_transformers(self, hsi, msi):
        keep = np.ones(hsi.shape[1], bool)
        keep[PRISMA_DROP_WINNER] = False
        self.keep = keep
        self.msi_scaler = StandardScaler().fit(msi)
        self.pca_msi = PCA(n_components=min(12, msi.shape[1])).fit(self.msi_scaler.transform(msi))
        # v0.4.1 (K5): exact solver. With the default "auto", scikit-learn picks the randomized solver for
        # these shapes (1,500 x 230) with no seed, so every run gave different components.
        self.pca_hsi = PCA(n_components=20, svd_solver="full").fit(hsi)
        self.pca_hsi_f = PCA(n_components=20, svd_solver="full").fit(hsi[:, keep])

    def design(self, hsi, msi, wi):
        m = self.pca_msi.transform(self.msi_scaler.transform(msi))
        if wi in HS_NO_FILTER:
            h, raw = self.pca_hsi.transform(hsi), hsi[:, HS_RAW_BANDS[wi]]
        else:
            hf = hsi[:, self.keep]
            h, raw = self.pca_hsi_f.transform(hf), hf[:, _hs_transform_list(HS_RAW_BANDS[wi])]
        return np.hstack([h, m, raw])

    def fit_arrays(self, hsi, msi, Y, selected=None):
        """Y columns in TARGETS order. `selected` lets the leaky protocol pass pre-chosen features."""
        self.fit_transformers(hsi, msi)
        self.sel, self.models = {}, {}
        for wi, t in enumerate(HS_ORDER):
            j = TARGETS.index(t)
            X = self.design(hsi, msi, wi)
            if selected is not None:
                self.sel[wi] = selected[wi]
            elif self.use_rfe:
                est = ExtraTreesRegressor(n_estimators=self.rfe_trees, random_state=1, n_jobs=self.n_jobs,
                                          max_features=0.8)
                self.sel[wi] = np.where(RFE(est, n_features_to_select=HS_N_SELECT[wi], step=1)
                                        .fit(X, Y[:, j]).support_)[0]
            else:
                self.sel[wi] = np.arange(X.shape[1])
            et = ExtraTreesRegressor(n_estimators=self.n_estimators, bootstrap=False, min_samples_split=2,
                                     ccp_alpha=0.0, random_state=1, n_jobs=self.n_jobs, **HS_BEST[wi])
            self.models[wi] = et.fit(X[:, self.sel[wi]], Y[:, j])
        return self

    def predict_arrays(self, hsi, msi):
        # v0.8 (A3.0 g): elements that were not fitted (HypeSpectralInFold(elements=...)) are returned as NaN
        P = np.zeros((len(hsi), len(TARGETS))) if len(self.models) == len(HS_ORDER) else \
            np.full((len(hsi), len(TARGETS)), np.nan)
        for wi, t in enumerate(HS_ORDER):
            if wi not in self.models:
                continue
            X = self.design(hsi, msi, wi)
            P[:, TARGETS.index(t)] = self.models[wi].predict(X[:, self.sel[wi]])
        return P

    def fit(self, b: Bundle, idx, Y, groups=None):
        return self.fit_arrays(*self._raw(b, idx), Y)

    def predict(self, b: Bundle, idx):
        return self.predict_arrays(*self._raw(b, idx))


# --------------------------------------------------------------------------------------------
# v0.2 (A2): Hype-Spectral with EVERY choice made inside the training fold
# --------------------------------------------------------------------------------------------
HS_DOMAIN_BAND = 191          # 2214 nm; chosen by the winner from domain knowledge, always added
HS_K_GRID = (24, 28, 32, 36)  # candidate numbers of RFE-selected features
HS_GRID = {"max_depth": [None, 25, 30], "min_samples_leaf": [1, 2, 4], "max_features": [0.6, 0.75, None]}


def pick_bands(X, y, cand_full_idx, n_pick=7, min_gap=6):
    """Rank candidate bands by |Pearson r| with y; greedily keep the top n_pick whose FULL 230-band
    indices are at least min_gap apart (i.e. >= 5 bands between picks). Our reading of the winner's
    correlation-based band choice. Returns full-numbering band indices."""
    Xc, yc = X - X.mean(0), y - y.mean()
    with np.errstate(invalid="ignore", divide="ignore"):
        r = (Xc * yc[:, None]).sum(0) / np.sqrt((Xc ** 2).sum(0) * (yc ** 2).sum())
    r = np.nan_to_num(np.abs(r), nan=0.0)
    chosen = []
    for j in np.argsort(-r, kind="stable"):
        f = int(cand_full_idx[j])
        if all(abs(f - c) >= min_gap for c in chosen):
            chosen.append(f)
        if len(chosen) == n_pick:
            break
    return chosen


class HypeSpectralInFold(HypeSpectral):
    """Identical to HypeSpectral, but the raw bands, the number of RFE features k and the ExtraTrees
    hyperparameters are all chosen on the training fold (inner grouped 3-fold CV where a choice is tuned).

    v0.6 options (defaults = the v0.4.1 winner, same code path):
      drop_bands   PRISMA band indices (full 230-band numbering) removed from EVERY PRISMA input: both PCA
                   blocks and the raw-band candidates (e.g. epo.ZERO_BANDS for the zero-band sensitivity run).
      filter_all   True: B and Mn also use the winner water-band set (one 183-band PRISMA input for all
                   elements, as in the MARMIT-EPO model); False: B and Mn keep all (non-dropped) bands.
    v0.8 option (PREREGISTRATION.md A3.0 g):
      elements     None = all six (default, same code path as before); or a tuple of element names, e.g.
                   ("Cu", "Zn"): only these per-element models are fitted. The transformers use the inputs only
                   and every element has its own picks, RFE, grid search and ExtraTrees (all with fixed seeds),
                   so the fitted elements do not depend on the others; predict() returns NaN for the rest.
    v0.9 option (PREREGISTRATION.md Amendment A5, candidate F2 "block PCA"; tag prereg-v1-a5):
      block_bands       PRISMA band indices (full numbering) of the block, e.g. the 32 SWIR-1 bands of B's input.
                        Empty (default) = the single 20-component PCA, same code path as before.
      block_components  (components of the block, components of all other bands), e.g. (3, 17). The filtered
                        PRISMA PCA (pca_hsi_f, the PCA of Cu, Zn, Fe and S) is replaced by two PCAs fitted in-fold:
                        one on the block bands of the filtered input, one on the remaining bands of that input. Their
                        components are stacked in that order (block first) in place of the 20 PCA columns.
                        The raw-band candidates are unchanged. The all-band PCA of B and Mn is not split, so the
                        option refuses a fit that includes B or Mn. Every block band must be in the filtered input.
      (Candidate F1 "no SWIR-1" needs no new option: drop_bands = B's drop list + the SWIR-1 bands.)
    v0.9 option (PREREGISTRATION.md Amendment A6, candidates G1 and G2; tag prereg-v1-a6):
      s2_extra          None (default) = B's code path. "G1" or "G2": per-plot S2 within-plot columns read from
                        b.meta["s2_within"][name] (hv2bench.data.load_s2_within; attach them to the bundle before fit
                        and predict). They travel with the S2 input (columns 13.. of msi), take no part in the S2
                        scaler and PCA, and are appended unscaled after B's design columns [PRISMA PCA, S2 PCA, raw
                        bands], i.e. they enter the design matrix before RFE. Everything else is unchanged.
      s2_extra_cols     None = every column of the set; else the column indices used (A6.4 test: () = none, which
                        must reproduce B).
    """
    N_S2 = 12  # S2 bands in the masked S2 mean (B's S2 input)

    def __init__(self, n_estimators=5000, rfe_trees=1000, seed=1, n_jobs=-1, k_trees=300, grid_trees=500,
                 inner_folds=3, min_gap=6, drop_bands=(), filter_all=False, elements=None, block_bands=(),
                 block_components=None, s2_extra=None, s2_extra_cols=None):
        super().__init__(n_estimators=n_estimators, rfe_trees=rfe_trees, seed=seed, n_jobs=n_jobs)
        self.k_trees, self.grid_trees, self.inner_folds, self.min_gap = k_trees, grid_trees, inner_folds, min_gap
        self.drop_bands, self.filter_all = tuple(int(v) for v in drop_bands), bool(filter_all)
        self.elements = None if elements is None else tuple(elements)
        if self.elements is not None and not set(self.elements) <= set(HS_ORDER):
            raise ValueError(f"unknown elements {self.elements}")
        self.block_bands = tuple(int(v) for v in block_bands)
        self.block_components = None if block_components is None else tuple(int(v) for v in block_components)
        if self.block_bands:
            if self.block_components is None or len(self.block_components) != 2 or min(self.block_components) < 1:
                raise ValueError("block_bands needs block_components = (block, rest), both >= 1")
            if self.elements is None or {HS_ORDER[w] for w in HS_NO_FILTER} & set(self.elements):
                raise ValueError("block PCA splits the filtered PCA only: elements must exclude B and Mn")
        elif self.block_components is not None:
            raise ValueError("block_components given without block_bands")
        self.keep_all = None  # None = all PRISMA bands for B and Mn (v0.4.1)
        if s2_extra not in (None, "G1", "G2"):
            raise ValueError(f"unknown s2_extra {s2_extra!r}")
        if s2_extra is None and s2_extra_cols is not None:
            raise ValueError("s2_extra_cols given without s2_extra")
        self.s2_extra = s2_extra
        self.s2_extra_cols = None if s2_extra_cols is None else tuple(int(v) for v in s2_extra_cols)

    def _raw(self, b, idx):
        hsi, msi = super()._raw(b, idx)
        if getattr(self, "s2_extra", None) is None:   # models pickled before v0.9 (A6) have no attribute
            return hsi, msi
        if msi.shape[1] != self.N_S2:
            raise ValueError(f"S2 input has {msi.shape[1]} bands, expected {self.N_S2}")
        E = np.asarray(b.meta["s2_within"][self.s2_extra])
        E = E[idx] if self.s2_extra_cols is None else E[idx][:, list(self.s2_extra_cols)]
        return hsi, np.hstack([msi, E])

    def _s2_split(self, msi):
        if getattr(self, "s2_extra", None) is None:
            return msi, None
        return msi[:, :self.N_S2], msi[:, self.N_S2:]

    def fit_transformers(self, hsi, msi):
        msi = self._s2_split(msi)[0]               # v0.9 (A6): the extra columns take no part in the S2 scaler / PCA
        if not self.drop_bands and not self.filter_all:
            self.keep_all = None
            super().fit_transformers(hsi, msi)  # v0.4.1 path, unchanged
        else:
            keep_all = np.ones(hsi.shape[1], bool)
            keep_all[list(self.drop_bands)] = False
            keep = keep_all.copy()
            keep[PRISMA_DROP_WINNER] = False
            self.keep, self.keep_all = keep, (keep.copy() if self.filter_all else keep_all)
            self.msi_scaler = StandardScaler().fit(msi)
            self.pca_msi = PCA(n_components=min(12, msi.shape[1])).fit(self.msi_scaler.transform(msi))
            self.pca_hsi = PCA(n_components=20, svd_solver="full").fit(hsi[:, self.keep_all])
            self.pca_hsi_f = PCA(n_components=20, svd_solver="full").fit(hsi[:, keep])
        if getattr(self, "block_bands", ()):      # v0.9 (A5, F2)
            inb = np.zeros(hsi.shape[1], bool)
            inb[list(self.block_bands)] = True
            if (inb & ~self.keep).any():
                raise ValueError(f"block bands outside the filtered input: {np.where(inb & ~self.keep)[0].tolist()}")
            self.blk_in, self.blk_out = self.keep & inb, self.keep & ~inb
            na, nb = self.block_components
            self.pca_blk = (PCA(n_components=na, svd_solver="full").fit(hsi[:, self.blk_in]),
                            PCA(n_components=nb, svd_solver="full").fit(hsi[:, self.blk_out]))
            self.pca_hsi_f = None                  # replaced by the two block PCAs

    def _all(self, hsi):
        return hsi if self.keep_all is None else hsi[:, self.keep_all]

    def _filtered_pca(self, hsi):
        if getattr(self, "block_bands", ()):      # v0.9 (A5, F2); models pickled before v0.9 have no attribute
            return np.hstack([self.pca_blk[0].transform(hsi[:, self.blk_in]), self.pca_blk[1].transform(hsi[:, self.blk_out])])
        return self.pca_hsi_f.transform(hsi[:, self.keep])

    def design(self, hsi, msi, wi):
        msi, extra = self._s2_split(msi)
        m = self.pca_msi.transform(self.msi_scaler.transform(msi))
        h = self.pca_hsi.transform(self._all(hsi)) if wi in HS_NO_FILTER else self._filtered_pca(hsi)
        X = np.hstack([h, m, hsi[:, self.bands[wi]]])  # raw bands by FULL index (same values as winner's)
        return X if extra is None else np.hstack([X, extra])  # v0.9 (A6): new columns last, before RFE

    def fit(self, b: Bundle, idx, Y, groups=None):
        hsi, msi = self._raw(b, idx)
        if groups is None:
            raise ValueError("hypespectral_infold needs training-fold groups for its inner CV")
        return self.fit_infold(hsi, msi, Y, groups)

    def fit_infold(self, hsi, msi, Y, groups):
        """The in-fold winner on arrays (PRISMA patch mean, S2 masked mean); Y in TARGETS order."""
        cv = list(GroupKFold(n_splits=self.inner_folds).split(hsi, groups=groups))
        self.fit_transformers(hsi, msi)
        self.bands, self.sel, self.models, self.info = {}, {}, {}, {}
        for wi, t in enumerate(HS_ORDER):
            if self.elements is not None and t not in self.elements:
                continue
            y = Y[:, TARGETS.index(t)]
            if wi in HS_NO_FILTER:
                cand = np.arange(hsi.shape[1]) if self.keep_all is None else np.where(self.keep_all)[0]
            else:
                cand = np.where(self.keep)[0]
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
