#!/usr/bin/env python
"""A5 (tag prereg-v1-a5): unit tests of the candidate options and the analysis helpers. No model is fitted to a label.

    python hv2bench/tests/test_a5.py            all tests below (needs data/HYPERVIEW2 and the saved A3 B outputs)

A5.6 tests:
 1. F1 "no SWIR-1": 148 PRISMA bands in the Cu and Zn input (PCA input and raw-band candidates); the 32 SWIR-1 bands
    are exactly the A4 "SWIR-1" group and lie inside B's 180 bands.
 2. F2 "block PCA": 3 + 17 PRISMA components (blocks of 32 and 148 bands of B's 180); 20 PCA columns in the design.
 (3. With an empty SWIR-1 set, F1 reproduces B's saved predictions on one fold: a real 5,000-tree fit, run by
     run_v09_a5.py --stage test / --stage check, not here.)
Other checks:
 4. option guards (block PCA refuses B / Mn, components without bands, bands outside the input).
 5. a saved B model (pickled before the v0.9 option existed) still predicts its stored values (<= 1e-9 mg/kg).
 6. nb_stats equals analysis_v08_a3.nb_ci; one-sided bound and p-value by hand; Holm on known values.
 7. the analysis code reproduces B's published numbers: A3.0 (f) fold nMSE and the A3 lobboot E_Lob bootstrap table.
"""
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))
from hv2bench.data import PRISMA_DROP_AUDIT, PRISMA_DROP_WINNER, load_bundle  # noqa: E402
from hv2bench.models_classical import HS_ORDER, HypeSpectralInFold  # noqa: E402

import analysis_v08_a3 as A  # noqa: E402
import analysis_v09_a5 as X  # noqa: E402
import run_v09_a5 as F  # noqa: E402

B = load_bundle(ROOT / "data/HYPERVIEW2", "train", cache_dir=ROOT / "data/features/hv2bench")
SW = F.swir1_bands(B)


class Args:
    hs_trees, hs_rfe_trees, n_jobs = 10, 10, 1


def b_keep():
    keep = np.ones(230, bool)
    keep[PRISMA_DROP_AUDIT] = False
    keep[PRISMA_DROP_WINNER] = False
    return keep


def transformers(cand):
    m = F.make_model(cand, Args, SW)
    hsi, msi = m._raw(B, np.arange(len(B.y)))
    m.fit_transformers(hsi, msi)
    return m, hsi, msi


def test_swir1_set():
    wl = B.wl["prisma"][SW]
    assert len(SW) == 32 and len(set(SW)) == 32
    assert b_keep()[SW].all(), "SWIR-1 bands must be inside B's 180 bands"
    assert 1273 <= wl.min() and wl.max() <= 1808, (wl.min(), wl.max())
    print(f"  SWIR-1: 32 bands, {wl.min():.1f}-{wl.max():.1f} nm, indices {SW[0]}..{SW[-1]}")


def test_f1_148_bands():
    m, hsi, msi = transformers("F1")
    assert m.keep.sum() == 148
    assert np.array_equal(m.keep, b_keep() & ~np.isin(np.arange(230), SW))
    assert m.pca_hsi_f.n_features_in_ == 148 and m.pca_hsi_f.n_components_ == 20
    cand = np.where(m.keep)[0]                       # raw-band candidates of Cu and Zn (fit_infold)
    assert len(cand) == 148 and not np.isin(cand, SW).any()
    e, _, _ = transformers("F1empty")
    assert e.keep.sum() == 180 and np.array_equal(e.keep, b_keep())
    print("  F1: 148 PRISMA bands (PCA and raw candidates); F1 with empty set: 180 = B")


def test_f2_3_plus_17():
    m, hsi, msi = transformers("F2")
    assert m.keep.sum() == 180 and np.array_equal(m.keep, b_keep())
    assert m.blk_in.sum() == 32 and m.blk_out.sum() == 148 and not (m.blk_in & m.blk_out).any()
    a, b = m.pca_blk
    assert (a.n_components_, a.n_features_in_, b.n_components_, b.n_features_in_) == (3, 32, 17, 148)
    assert m.pca_hsi_f is None
    for t in ("Cu", "Zn"):
        wi = HS_ORDER.index(t)
        m.bands = {wi: [10, 191]}
        X_ = m.design(hsi[:5], msi[:5], wi)
        assert X_.shape == (5, 20 + 12 + 2)
        assert np.allclose(X_[:, :3], a.transform(hsi[:5][:, m.blk_in]))
        assert np.allclose(X_[:, 3:20], b.transform(hsi[:5][:, m.blk_out]))
    print("  F2: 3 components on 32 SWIR-1 bands + 17 on 148 other bands = 20 PCA columns")


def test_guards():
    bad = [dict(block_bands=SW, block_components=(3, 17)),                                  # elements = all six
           dict(block_bands=SW, block_components=(3, 17), elements=("Cu", "B")),
           dict(block_bands=SW, elements=("Cu",)),
           dict(block_components=(3, 17), elements=("Cu",)),
           dict(block_bands=SW, block_components=(0, 20), elements=("Cu",))]
    for kw in bad:
        try:
            HypeSpectralInFold(**kw)
        except ValueError:
            continue
        raise AssertionError(f"no error for {kw}")
    m = HypeSpectralInFold(drop_bands=PRISMA_DROP_AUDIT, block_bands=[100] + SW, block_components=(3, 17), elements=("Cu",))
    hsi, msi = m._raw(B, np.arange(50))
    try:
        m.fit_transformers(hsi, msi)
    except ValueError:
        print("  guards: 6 invalid settings refused")
        return
    raise AssertionError("band 100 (outside the input) accepted")


def test_old_pickle():
    import joblib
    t0 = time.time()
    m = joblib.load(ROOT / "results/v0.8/a3/models/B__r0f0__full.joblib")
    assert not hasattr(m, "block_bands")
    u = A.load_unit(ROOT / "results/v0.8/a3/units/B__r0f0__full.npz")
    P = m.predict(B, u["te"])
    d = max(float(np.abs(P[:, A.JJ[j]] - u[f"{t}__raw_te"]).max()) for j, t in enumerate(A.EL))
    assert d <= 1e-9, d
    print(f"  saved B model (pre-v0.9 pickle) reproduces its stored predictions: max |diff| {d:.1e} mg/kg "
          f"({time.time() - t0:.0f} s)")


def test_stats():
    rng = np.random.default_rng(3)
    d = rng.normal(0.01, 0.02, 15)
    s, ref = X.nb_stats(d), A.nb_ci(d)
    assert all(abs(s[k] - ref[k]) < 1e-15 for k in ("mean", "lo", "hi"))
    from scipy import stats
    se = np.sqrt((1 / 15 + 0.25) * d.var(ddof=1))
    assert abs(s["upper1"] - (d.mean() + stats.t.ppf(0.95, 14) * se)) < 1e-15
    assert abs(s["p"] - 2 * stats.t.sf(abs(d.mean() / se), 14)) < 1e-15
    assert np.allclose(X.holm([0.01, 0.04]), [0.02, 0.04])
    assert np.allclose(X.holm([0.04, 0.01]), [0.04, 0.02])
    assert np.allclose(X.holm([0.03, 0.02]), [0.04, 0.04])           # monotone step-down
    assert np.isnan(X.nb_stats([0.1])["lo"])
    print("  nb_stats = nb_ci; one-sided bound, p-value and Holm as by hand")


def test_reproduces_b():
    class Ar:
        smoke = False
        data_dir, cache_dir, units_dir = ROOT / "data/HYPERVIEW2", ROOT / "data/features/hv2bench", ROOT / "results/v0.9/a5"
    t0 = time.time()
    ctx = X.setup(Ar)
    old = X.MODELS
    X.MODELS = ("B",)                              # B only: no candidate unit exists yet
    try:
        D = X.damages(X.fold_nmse(ctx, Ar))
        c1 = X.check_b_accuracy(D)
        conds = [("obs", "-")] + [("lob", lv) for lv in X.lob_levels()]
        R = X.boot_cells(X.ref_frames(ctx, Ar, "B", conds), ctx["g_s2"], len(ctx["Y"]))
        c2 = X.check_b_lobboot(R)
    finally:
        X.MODELS = old
    print(f"  analysis code reproduces B: A3.0 (f) {list(c1.values())[0]:.1e}; lobboot {list(c2.values())[0]} "
          f"({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    tests = [test_swir1_set, test_f1_148_bands, test_f2_3_plus_17, test_guards, test_old_pickle, test_stats,
             test_reproduces_b]
    for fn in tests:
        print(fn.__name__)
        fn()
    print(f"all {len(tests)} tests passed")
