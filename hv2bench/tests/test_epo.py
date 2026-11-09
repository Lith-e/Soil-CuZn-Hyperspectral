"""v0.6 Part C: MARMIT-EPO, augmentation and the EPO winner pipeline (hv2bench/epo.py). Synthetic data only.

    python hv2bench/tests/test_epo.py      (exit code 0 = all pass; also runs under pytest)

1. EPO removes a planted moisture direction (and MARMIT differences shrink as k grows).
2. Augmented copies never cross folds (outer fold, and the winner's inner grouped CV).
3. The projection (and the in-fold choice of k) is fitted on training data only.
4. With k = 0 and K = 0 the pipeline reproduces the in-fold winner exactly; the default winner equals the
   v0.4.1 code at commit f838606 (before the v0.6 options were added).
"""
import importlib.util
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from sklearn.model_selection import GroupKFold

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import epo as E  # noqa: E402
from hv2bench.cv import repeated_folds  # noqa: E402
from hv2bench.data import PRISMA_DROP_WINNER, Bundle  # noqa: E402
from hv2bench.models_classical import HypeSpectralInFold  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LEGACY_COMMIT = "f838606"  # last commit with the v0.4.1 winner code only
WL_P = np.linspace(402.0, 2490.0, 230)
WL_S = np.array([443, 490, 560, 665, 705, 740, 783, 842, 865, 945, 1610, 2190], float)
TINY = dict(n_estimators=20, rfe_trees=8, k_trees=8, grid_trees=8, n_jobs=1)


def g(wl, c, w):
    return np.exp(-((wl - c) / w) ** 2)


def soil(wl, om, clay, fe):
    x = (wl - 400) / 2100
    r = 0.08 + 0.25 * x[None, :] ** 0.6 * (1 - 0.6 * om[:, None])
    r -= 0.04 * clay[:, None] * g(wl, 2205, 25)[None, :] + 0.03 * fe[:, None] * g(wl, 880, 80)[None, :]
    return np.clip(r, 0.01, None)


def synth(n=160, seed=0):
    """Synthetic soils; labels depend on the latent constituents. Pairs of plots share a group."""
    rng = np.random.default_rng(seed)
    om, clay, fe = rng.uniform(0, 1, (3, n))
    hsi = soil(WL_P, om, clay, fe) * (1 + 0.01 * rng.normal(size=(n, 1))) + 0.002 * rng.normal(size=(n, len(WL_P)))
    msi = soil(WL_S, om, clay, fe) + 0.002 * rng.normal(size=(n, len(WL_S)))
    Y = np.stack([1 + om, np.exp(1 + clay + 0.3 * rng.normal(size=n)), np.exp(2 + fe), 1000 + 500 * fe,
                  np.exp(om + 0.2 * rng.normal(size=n)), 300 + 100 * clay], 1)
    ns = np.full(n, 5)
    b = Bundle(masked={"prisma": hsi.copy(), "s2": msi.copy()}, patch={"prisma": hsi.copy(), "s2": msi.copy()},
               n_soil={"prisma": ns, "s2": ns}, wl={"prisma": WL_P, "s2": WL_S}, y=Y)
    return b, np.arange(n) // 2


# ----------------------------------------------------------------------------------------------- 1
def test_epo_removes_planted_direction():
    rng = np.random.default_rng(1)
    n, p = 300, 60
    X = rng.normal(size=(n, p)) @ rng.normal(size=(p, p)) / p
    m = rng.normal(size=p)
    m /= np.linalg.norm(m)
    W = X + rng.uniform(0.5, 2.0, n)[:, None] * m[None, :]
    epo = E.EPO(1).fit(W - X)
    assert abs(abs(float(epo.V[:, 0] @ m)) - 1) < 1e-12
    Xp, Wp = epo.transform(X), epo.transform(W)
    assert np.abs(Wp - Xp).max() < 1e-12                       # wet and dry identical after projection
    assert np.abs(Xp @ m).max() < 1e-12                        # nothing left along m
    assert np.allclose(Xp, X - np.outer(X @ m, m))             # the rest of x is untouched
    # two planted directions + noise: k = 2 recovers the plane
    m2 = rng.normal(size=p)
    m2 -= (m2 @ m) * m
    m2 /= np.linalg.norm(m2)
    W2 = X + rng.uniform(0.5, 2, n)[:, None] * m + rng.uniform(-1, 1, n)[:, None] * m2 + 1e-4 * rng.normal(size=(n, p))
    e2 = E.EPO(2).fit(W2 - X)
    Q = np.stack([m, m2], 1)
    assert np.allclose(np.abs(np.linalg.svd(e2.V.T @ Q)[1]), 1, atol=1e-6)  # same subspace
    # MARMIT copies of synthetic soils: the remaining moisture difference shrinks as k grows
    b, _ = synth(200, 2)
    w = E.wet_copies(b.patch["prisma"], b.masked["s2"], WL_P, WL_S, 3, np.random.default_rng(0))
    cols = np.where(~np.isin(np.arange(230), PRISMA_DROP_WINNER))[0]
    D = (w["Hw"] - w["Hd"])[:, cols]
    ratio = [np.linalg.norm(E.EPO(k).fit(D).transform(D)) / np.linalg.norm(D) for k in (0, 1, 2, 3, 5)]
    assert ratio[0] == 1 and all(a > c for a, c in zip(ratio, ratio[1:])), ratio
    # copy-major draws: copy c is the same whatever the number of copies
    w5 = E.wet_copies(b.patch["prisma"], b.masked["s2"], WL_P, WL_S, 5, np.random.default_rng(0))
    k3 = w5["cid"] < 3
    assert np.array_equal(w5["Hw"][k3], w["Hw"]) and np.array_equal(w5["L"][k3], w["L"])
    assert w["L"].min() >= 0 and w["L"].max() <= 0.052 and w["eps"].max() <= 1.0
    print(f"  1 ok (MARMIT ||PD||/||D|| for k=0,1,2,3,5: {', '.join(f'{r:.3f}' for r in ratio)})")


# ----------------------------------------------------------------------------------------------- 2
def test_copies_never_cross_folds():
    b, groups = synth()
    folds = repeated_folds(groups, 5, 1, 0)[0]
    for f in (0, 1):
        tr = np.where(folds != f)[0]
        m = E.HypeSpectralInFoldEPO(k_p=1, k_s=1, K_aug=3, wet_seed=10 + f, **TINY).fit(b, tr, b.y[tr], groups[tr])
        src = m.aug_src_
        rows = tr[src]                                          # training plot behind every training row
        assert len(src) == 4 * len(tr) and np.array_equal(src[:len(tr)], np.arange(len(tr)))
        assert np.all(folds[rows] != f)                         # no row comes from the test fold
        assert np.array_equal(m.aug_groups_, groups[rows])      # copies carry their plot's group
        for itr, iva in GroupKFold(n_splits=3).split(np.zeros(len(src)), groups=m.aug_groups_):  # the winner's inner CV
            assert set(src[itr]).isdisjoint(src[iva])           # a plot and its copies on one side only
        assert not set(m.bands[0]) & set(E.ZERO_BANDS) and all(not set(v) & set(E.ZERO_BANDS) for v in m.bands.values())
        assert all(not set(v) & set(PRISMA_DROP_WINNER) for v in m.bands.values())  # filter_all: no water band
    print("  2 ok")


# ----------------------------------------------------------------------------------------------- 3
def test_projection_uses_training_rows_only():
    b, groups = synth()
    folds = repeated_folds(groups, 5, 1, 0)[0]
    tr, te = np.where(folds != 0)[0], np.where(folds == 0)[0]
    kw = dict(k_p=None, k_s=None, k_grid=(1, 2), select_trees=5, K_aug=3, wet_seed=3, **TINY)
    m1 = E.HypeSpectralInFoldEPO(**kw).fit(b, tr, b.y[tr], groups[tr])
    bad = b.copy_with()
    for store in (bad.masked, bad.patch):
        for s in store:
            store[s][te] = np.nan                               # any use of a test row would propagate NaN
    m2 = E.HypeSpectralInFoldEPO(**kw).fit(bad, tr, b.y[tr], groups[tr])
    assert m1.k_used == m2.k_used and m1.select_info == m2.select_info
    for a in ("epo_p", "epo_s"):
        V1, V2 = getattr(m1.fmap, a).V, getattr(m2.fmap, a).V
        assert np.isfinite(V2).all() and np.array_equal(V1, V2)
    assert np.array_equal(m1.predict(b, te), m2.predict(b, te))
    # not vacuous: another training set gives another projection
    tr3 = np.where(folds != 1)[0]
    m3 = E.HypeSpectralInFoldEPO(**{**kw, "k_p": m1.k_used[0], "k_s": m1.k_used[1]}).fit(b, tr3, b.y[tr3], groups[tr3])
    assert not np.allclose(m1.fmap.epo_p.V, m3.fmap.epo_p.V)
    print(f"  3 ok (in-fold k = {m1.k_used})")


# ----------------------------------------------------------------------------------------------- 4
def legacy_winner():
    """HypeSpectralInFold from commit f838606 (v0.4.1 code), loaded as a module of the hv2bench package."""
    src = subprocess.run(["git", "show", f"{LEGACY_COMMIT}:hv2bench/hv2bench/models_classical.py"], cwd=ROOT,
                         capture_output=True, text=True, encoding="utf-8")
    if src.returncode != 0:
        return None
    spec = importlib.util.spec_from_loader("hv2bench._legacy_models_classical", loader=None)
    mod = importlib.util.module_from_spec(spec)
    mod.__package__ = "hv2bench"
    exec(compile(src.stdout, "legacy_models_classical.py", "exec"), mod.__dict__)
    return mod.HypeSpectralInFold


def test_k0_K0_reproduces_winner():
    b, groups = synth()
    folds = repeated_folds(groups, 5, 1, 0)[0]
    tr, te = np.where(folds != 2)[0], np.where(folds == 2)[0]
    fit = lambda m: m.fit(b, tr, b.y[tr], groups[tr]).predict(b, te)  # noqa: E731
    w0 = fit(HypeSpectralInFold(**TINY))
    for kw in (dict(use_epo=False, K_aug=0), dict(use_epo=True, k_p=0, k_s=0, K_aug=0)):
        assert np.array_equal(w0, fit(E.HypeSpectralInFoldEPO(drop_bands=(), filter_all=False, **kw, **TINY))), kw
    z0 = fit(HypeSpectralInFold(drop_bands=E.ZERO_BANDS, **TINY))
    z1 = fit(E.HypeSpectralInFoldEPO(drop_bands=E.ZERO_BANDS, filter_all=False, use_epo=False, K_aug=0, **TINY))
    assert np.array_equal(z0, z1) and not np.array_equal(z0, w0)
    Legacy = legacy_winner()
    if Legacy is None:
        print("  4 ok (legacy comparison SKIPPED: git not available)")
        return
    assert np.array_equal(w0, fit(Legacy(**TINY))), "default winner differs from the v0.4.1 code"
    print(f"  4 ok (bit-identical to HypeSpectralInFold and to the {LEGACY_COMMIT} winner code)")


def main():
    t0 = time.time()
    test_epo_removes_planted_direction()
    test_copies_never_cross_folds()
    test_projection_uses_training_rows_only()
    test_k0_K0_reproduces_winner()
    print(f"test_epo: PASS ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
