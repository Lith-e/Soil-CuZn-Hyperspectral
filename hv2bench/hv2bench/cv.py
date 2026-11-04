"""Grouped, repeated cross-validation splits.

Groups join plots that must never be split across train/test:
  * identical 6-element label vectors (likely the same lab sample; 9 pairs in HYPERVIEW2),
  * identical PRISMA patch spectra (plots sharing one 30 m pixel).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


class _UF:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, a):
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


def _union_identical(uf, rows: np.ndarray, decimals: int):
    keys = {}
    for i, r in enumerate(np.round(rows, decimals)):
        k = r.tobytes()
        if k in keys:
            uf.union(i, keys[k])
        else:
            keys[k] = i


def make_groups(y: np.ndarray, prisma_patch: np.ndarray) -> np.ndarray:
    n = len(y)
    uf = _UF(n)
    _union_identical(uf, y, 6)
    _union_identical(uf, prisma_patch, 7)
    roots = np.array([uf.find(i) for i in range(n)])
    _, g = np.unique(roots, return_inverse=True)
    return g


def _balanced_assign(groups: np.ndarray, n_splits: int, rng: np.random.Generator) -> np.ndarray:
    ug, sizes = np.unique(groups, return_counts=True)
    order = rng.permutation(len(ug))
    # largest groups first (stable on the random order), then greedy fill of smallest fold
    order = order[np.argsort(-sizes[order], kind="stable")]
    load = np.zeros(n_splits)
    gfold = np.empty(len(ug), int)
    for gi in order:
        f = int(np.argmin(load + rng.random(n_splits) * 1e-9))
        gfold[gi] = f
        load[f] += sizes[gi]
    return gfold[np.searchsorted(ug, groups)]


def repeated_folds(groups: np.ndarray, n_splits=5, n_repeats=3, seed=0, grouped=True) -> np.ndarray:
    """Returns (n_repeats, N) array of fold ids."""
    out = []
    for r in range(n_repeats):
        rng = np.random.default_rng(seed + 1000 * r)
        g = groups if grouped else np.arange(len(groups))
        out.append(_balanced_assign(g, n_splits, rng))
    return np.stack(out)


def inner_split(groups_tr: np.ndarray, frac: float, seed: int):
    """Grouped holdout inside a training fold (for early stopping)."""
    rng = np.random.default_rng(seed)
    ug = np.unique(groups_tr)
    rng.shuffle(ug)
    n_val = max(1, int(round(frac * len(ug))))
    val_g = set(ug[:n_val].tolist())
    is_val = np.array([g in val_g for g in groups_tr])
    return np.where(~is_val)[0], np.where(is_val)[0]


def folds_frame(folds: np.ndarray, groups: np.ndarray) -> pd.DataFrame:
    df = pd.DataFrame({"sample_index": np.arange(folds.shape[1]), "group": groups})
    for r in range(folds.shape[0]):
        df[f"fold_r{r}"] = folds[r]
    return df
