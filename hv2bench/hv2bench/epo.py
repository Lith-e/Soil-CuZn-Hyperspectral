"""v0.6 (draft amendment prereg-v1-a2, item 4): MARMIT-EPO, MARMIT augmentation and the EPO winner pipeline.

EPO, external parameter orthogonalisation (Roger, Chauchard & Bellon-Maurel 2003,
doi:10.1016/S0169-7439(03)00051-0): the rows of D are spectral differences caused only by an external
parameter (here soil moisture). The top k right singular vectors V_k of D span the moisture subspace; every
spectrum x is replaced by x P, P = I - V_k V_k^T. Used for soil moisture with D = wet - dry laboratory pairs
by Minasny et al. 2011 (doi:10.1016/j.geoderma.2011.09.008). Here D comes from simulated MARMIT wet copies
of the TRAINING plots (simulate.marmit, PREREGISTRATION.md A1.5), never from test plots.

    wet copies   C copies per training plot; copy c of every plot gets its own (L, eps), drawn uniformly over
                 the m0-m4 range (mode "box": L ~ U(0, 0.052 mm), eps ~ U(0, 1), independent; mode "path":
                 t ~ U(0, 4) along the piecewise-linear m0-m1-m2-m3-m4 path). The same (L, eps) is applied to
                 the plot's PRISMA patch mean and its S2 masked mean. Draws are copy-major, so copy c of plot i
                 is the same whatever C is.
    EPO          D = wet - dry per sensor, uncentred SVD, separate V_k for PRISMA (projected bands only) and S2.
    augmentation the first K_aug copies of every training plot are added to the training set with the plot's
                 label and group (so they stay in its outer fold and in its inner-CV fold).
    regressor    the in-fold winner (models_classical.HypeSpectralInFold.fit_infold) on the projected,
                 augmented training set; test plots are projected only.
    k            fixed, or chosen in-fold over k_grid x k_grid (PRISMA x S2) by inner grouped CV (select_k).

With use_epo=False and K_aug=0 (or k_p = k_s = 0 and K_aug = 0) the model IS the in-fold winner with the
same drop_bands / filter_all (tests/test_epo.py checks bit-identical predictions).
"""
from __future__ import annotations

import numpy as np
from sklearn.decomposition import PCA
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

from . import TARGETS
from . import simulate as S
from .data import PRISMA_DROP_WINNER, Bundle
from .models_classical import HypeSpectralInFold

# PRISMA bands with an exact 0 in some pixel (results/v0.5.2/checks/C4_prisma_zeros/20261109_103027/table.md)
ZERO_BANDS = tuple(range(100, 104)) + tuple(range(149, 157)) + tuple(range(227, 230))
TRAIN_LEVELS = S.MOISTURE_LEVELS[:5]  # m0-m4: the training range of the wet copies
K_GRID = (1, 2, 3, 5)


def draw_moisture(n, rng, mode="box"):
    """(L in mm, eps) for n copies, uniformly over the m0-m4 range."""
    Ls = np.array([L for _, L, _ in TRAIN_LEVELS])
    Es = np.array([e for _, _, e in TRAIN_LEVELS])
    if mode == "box":
        return rng.uniform(0.0, Ls.max(), n), rng.uniform(0.0, Es.max(), n)
    if mode == "path":
        t = rng.uniform(0.0, len(Ls) - 1, n)
        x = np.arange(len(Ls))
        return np.interp(t, x, Ls), np.interp(t, x, Es)
    raise KeyError(mode)


def wet_copies(hsi, msi, wl_p, wl_s, C, rng, mode="box"):
    """C MARMIT copies of every row. Returns wet PRISMA, wet S2, the dry rows they come from (clipped at 0),
    src (row index of the source plot), cid (copy number), L, eps. Copy-major order."""
    n = len(hsi)
    L = np.empty(n * C)
    E = np.empty(n * C)
    for c in range(C):  # copy-major draws: copy c is independent of C
        L[c * n:(c + 1) * n], E[c * n:(c + 1) * n] = draw_moisture(n, rng, mode)
    src = np.tile(np.arange(n), C)
    cid = np.repeat(np.arange(C), n)
    Hd, Md = np.clip(hsi[src], 0, None), np.clip(msi[src], 0, None)
    Hw = S.marmit(Hd, wl_p, L[:, None], E[:, None])
    Mw = S.marmit(Md, wl_s, L[:, None], E[:, None])
    return dict(Hw=Hw, Mw=Mw, Hd=Hd, Md=Md, src=src, cid=cid, L=L, eps=E)


class EPO:
    """x -> x (I - V_k V_k^T), V_k = top k right singular vectors of D (uncentred). k = 0: identity."""

    def __init__(self, k):
        self.k = int(k)

    def fit(self, D):
        D = np.asarray(D, float)
        if self.k == 0:
            self.V, self.energy = np.zeros((D.shape[1], 0)), 0.0
            return self
        if self.k > min(D.shape):
            raise ValueError(f"k = {self.k} > rank bound {min(D.shape)}")
        _, s, Vt = np.linalg.svd(D, full_matrices=False)
        V = Vt[:self.k].T.copy()
        V *= np.sign(V[np.argmax(np.abs(V), 0), np.arange(self.k)])  # deterministic sign
        self.V, self.sv = V, s
        self.energy = float((s[:self.k] ** 2).sum() / (s ** 2).sum())  # share of ||D||^2 removed
        return self

    def transform(self, X):
        if self.k == 0:
            return X
        return X - (X @ self.V) @ self.V.T


class MarmitEPO:
    """Separate EPO projections for PRISMA (columns cols_p only; other columns untouched) and S2."""

    def __init__(self, cols_p, k_p, k_s):
        self.cols_p, self.k_p, self.k_s = np.asarray(cols_p, int), int(k_p), int(k_s)

    def fit(self, w):
        """w: wet_copies() output restricted to the copies used for D."""
        self.epo_p = EPO(self.k_p).fit((w["Hw"] - w["Hd"])[:, self.cols_p])
        self.epo_s = EPO(self.k_s).fit(w["Mw"] - w["Md"])
        return self

    def transform(self, hsi, msi):
        if self.k_p == 0:
            Hp = hsi
        else:
            Hp = hsi.copy()
            Hp[:, self.cols_p] = self.epo_p.transform(hsi[:, self.cols_p])
        return Hp, self.epo_s.transform(msi)


def subset(w, m):
    return {k: v[m] for k, v in w.items()}


class HypeSpectralInFoldEPO(HypeSpectralInFold):
    """In-fold winner on MARMIT-EPO-projected, MARMIT-augmented inputs (module docstring).

    use_epo=False -> no projection (k = 0); k_p / k_s = None -> chosen in-fold by select_k; K_aug = number of wet
    copies added per training plot; n_copies = number of copies per plot used to build D. wet_seed must differ
    per (repeat, fold) and is set by the runner. Defaults follow the draft amendment (item 4): zero bands and the
    winner water-band set removed from every PRISMA input (drop_bands=ZERO_BANDS, filter_all=True).
    """

    def __init__(self, use_epo=True, k_p=None, k_s=None, k_grid=K_GRID, K_aug=3, n_copies=3, mode="box",
                 wet_seed=0, select_trees=300, select_folds=3, select_objective="clean+wet",
                 drop_bands=ZERO_BANDS, filter_all=True, **winner_kw):
        super().__init__(drop_bands=drop_bands, filter_all=filter_all, **winner_kw)
        self.use_epo, self.k_p, self.k_s, self.k_grid = use_epo, k_p, k_s, tuple(k_grid)
        self.K_aug, self.n_copies, self.mode, self.wet_seed = int(K_aug), int(n_copies), mode, int(wet_seed)
        self.select_trees, self.select_folds, self.select_objective = select_trees, select_folds, select_objective

    # ------------------------------------------------------------------ helpers
    def input_cols(self, n_bands):
        """PRISMA bands any element can use (= the bands the EPO projection acts on)."""
        keep = np.ones(n_bands, bool)
        keep[list(self.drop_bands)] = False
        if self.filter_all:
            keep[PRISMA_DROP_WINNER] = False
        return np.where(keep)[0]

    def _augment(self, hsi, msi, Y, groups, w):
        a = w["cid"] < self.K_aug
        if not a.any():
            return hsi, msi, Y, groups, np.arange(len(hsi))
        src = w["src"][a]
        return (np.vstack([hsi, w["Hw"][a]]), np.vstack([msi, w["Mw"][a]]), np.vstack([Y, Y[src]]),
                np.concatenate([groups, groups[src]]), np.concatenate([np.arange(len(hsi)), src]))

    # ------------------------------------------------------------------ in-fold choice of k
    def select_k(self, hsi, msi, Y, groups, w, cols):
        """Inner grouped CV over k_grid x k_grid. Cheap model per element (Cu, Zn): ExtraTrees (select_trees,
        the winner's own k-selection size) on [PCA20(projected PRISMA cols), PCA12(scaled projected S2)].
        Per inner split: EPO from the inner-training plots' copies only; inner-training set augmented with its
        first K_aug copies; scored on the inner-validation plots, clean and (objective "clean+wet") their wet
        copies used for D. Score = mean over Cu, Zn of nMSE (vs the inner-training mean); lowest wins, ties to
        the smaller (k_p, k_s)."""
        foc = [TARGETS.index(t) for t in ("Cu", "Zn")]
        cv = list(GroupKFold(n_splits=self.select_folds).split(hsi, groups=groups))
        e = w["cid"] < self.n_copies
        res = {}
        for k_p in self.k_grid:
            for k_s in self.k_grid:
                sc = []
                for itr, iva in cv:
                    in_tr = np.zeros(len(hsi), bool)
                    in_tr[itr] = True
                    fm = MarmitEPO(cols, k_p, k_s).fit(subset(w, e & in_tr[w["src"]]))
                    a = (w["cid"] < self.K_aug) & in_tr[w["src"]]
                    Htr = np.vstack([hsi[itr], w["Hw"][a]])
                    Mtr = np.vstack([msi[itr], w["Mw"][a]])
                    Ytr = np.vstack([Y[itr], Y[w["src"][a]]])
                    vw = e & ~in_tr[w["src"]]
                    sets = [(hsi[iva], msi[iva], Y[iva])]
                    if self.select_objective == "clean+wet":
                        sets.append((w["Hw"][vw], w["Mw"][vw], Y[w["src"][vw]]))
                    Hp, Mp = fm.transform(Htr, Mtr)
                    pca_h = PCA(n_components=20, svd_solver="full").fit(Hp[:, cols])
                    scl = StandardScaler().fit(Mp)
                    pca_m = PCA(n_components=min(12, Mp.shape[1]), svd_solver="full").fit(scl.transform(Mp))
                    feat = lambda H, M: np.hstack([pca_h.transform(H[:, cols]),  # noqa: E731
                                                    pca_m.transform(scl.transform(M))])
                    Xtr = feat(Hp, Mp)
                    Xv = [feat(*fm.transform(h, m)) for h, m, _ in sets]
                    mu = Y[itr].mean(0)
                    for j in foc:
                        et = ExtraTreesRegressor(n_estimators=self.select_trees, random_state=1, n_jobs=self.n_jobs)
                        et.fit(Xtr, Ytr[:, j])
                        sc.append(np.mean([((et.predict(X) - yv[:, j]) ** 2).mean() / ((yv[:, j] - mu[j]) ** 2).mean()
                                           for X, (_, _, yv) in zip(Xv, sets)]))
                res[(k_p, k_s)] = float(np.mean(sc))
        best = min(res, key=lambda kk: (round(res[kk], 12), kk))
        self.select_info = {f"{a},{b}": v for (a, b), v in res.items()}
        return best

    # ------------------------------------------------------------------ fit / predict
    def fit(self, b: Bundle, idx, Y, groups=None):
        if groups is None:
            raise ValueError("needs training-fold groups")
        hsi, msi = self._raw(b, idx)
        cols = self.input_cols(hsi.shape[1])
        C = max(self.K_aug, self.n_copies if self.use_epo else 0)
        rng = np.random.default_rng(self.wet_seed)
        w = wet_copies(hsi, msi, b.wl["prisma"], b.wl["s2"], C, rng, self.mode) if C else \
            dict(cid=np.zeros(0, int), src=np.zeros(0, int))
        if not self.use_epo:
            k_p = k_s = 0
        elif self.k_p is None or self.k_s is None:
            k_p, k_s = self.select_k(hsi, msi, Y, groups, w, cols)
        else:
            k_p, k_s = self.k_p, self.k_s
        self.k_used = (int(k_p), int(k_s))
        self.fmap = MarmitEPO(cols, k_p, k_s)
        if k_p or k_s:
            self.fmap.fit(subset(w, w["cid"] < self.n_copies))
        else:
            self.fmap.epo_p, self.fmap.epo_s = EPO(0).fit(np.zeros((1, len(cols)))), EPO(0).fit(np.zeros((1, msi.shape[1])))
        H, M, Ya, ga, self.aug_src_ = self._augment(hsi, msi, Y, groups, w)
        self.aug_groups_ = ga
        Hp, Mp = self.fmap.transform(H, M)
        self.fit_infold(Hp, Mp, Ya, ga)
        self.info["epo"] = {"k_p": self.k_used[0], "k_s": self.k_used[1], "K_aug": self.K_aug, "n_copies": self.n_copies,
                            "mode": self.mode, "wet_seed": self.wet_seed, "n_train_rows": int(len(Ya)),
                            "energy_p": self.fmap.epo_p.energy, "energy_s": self.fmap.epo_s.energy,
                            "select": getattr(self, "select_info", None)}
        return self

    def predict(self, b: Bundle, idx):
        return self.predict_arrays(*self.fmap.transform(*self._raw(b, idx)))
