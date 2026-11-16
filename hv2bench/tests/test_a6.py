#!/usr/bin/env python
"""A6 (tag prereg-v1-a6): unit tests of the features, the model option and the analysis helpers. No model is fitted
to a label here.

    python hv2bench/tests/test_a6.py     (needs data/HYPERVIEW2, the A6 cache from prep_a6.py and B's saved A3 outputs)

 1. s2_within_plot on synthetic cubes: one soil pixel (SD 0, percentiles = the pixel value), several pixels (numpy
    ddof 0 SD and linear percentiles), no masked pixel (G2 mean = soil mean), soil fraction; guards (no soil pixel,
    mask that differs between bands).
 2. the cache (train): shapes, names, no NaN/inf, signature; 200 plots recomputed from the raw files (all one-pixel
    plots among them) equal the cache; the soil mean equals B's cached masked S2 mean.
 3. model option: design width = B's + 36 (G1) / + 13 (G2) with the new columns last and equal to the cache; with the
    new columns removed (s2_extra_cols = ()) the design matrix and the S2 transformers equal B's exactly; guards; a
    saved B model (pickled before the option existed) still predicts its stored values (<= 1e-9 mg/kg).
 4. rule logic of analysis_v09_a6 on constructed fold differences (success via Cu, via Zn, blocked by the other
    element, too small an improvement, Holm).
 5. the analysis code reproduces B's A3.0 (f) fold nMSE.
(A6.4 proper, a real 5,000-tree fit of G1 and G2 with the new columns removed against B's saved predictions on one
 fold, is run by run_v09_a6.py --stage test / --stage check, not here.)
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))
from hv2bench.data import (PRISMA_DROP_AUDIT, load_bundle, load_s2_within, s2_within_names,  # noqa: E402
                           s2_within_plot)
from hv2bench.models_classical import HS_ORDER, HypeSpectralInFold  # noqa: E402

import analysis_v08_a3 as A  # noqa: E402
import analysis_v09_a6 as X  # noqa: E402

CACHE = ROOT / "data/features/hv2bench"
B = load_bundle(ROOT / "data/HYPERVIEW2", "train", cache_dir=CACHE)
W = load_s2_within(CACHE, "train")
B.meta["s2_within"] = {"G1": W["G1"], "G2": W["G2"]}


def test_synthetic():
    rng = np.random.default_rng(0)
    d = rng.random((12, 3, 3))
    m = np.ones((12, 3, 3), bool)
    m[:, 1, 2] = False                                       # one soil pixel
    g1, g2, ns, nn, sm = s2_within_plot(d, m)
    v = d[:, 1, 2]
    assert ns == 1 and nn == 8 and (g1[:12] == 0).all() and (g1[12:24] == v).all() and (g1[24:] == v).all()
    assert np.allclose(g2[:12], d[:, m[0]].mean(1)) and g2[12] == 1 / 9 and (sm == v).all()
    m2 = m.copy()
    m2[:, 0, :] = False                                      # four soil pixels
    g1, g2, ns, nn, sm = s2_within_plot(d, m2)
    S = d[:, ~m2[0]]
    assert ns == 4 and np.allclose(g1[:12], S.std(1)) and np.allclose(g1[12:24], np.percentile(S, 25, axis=1))
    assert np.allclose(g1[24:], np.percentile(S, 75, axis=1)) and abs(g2[12] - 4 / 9) < 1e-15
    g1, g2, ns, nn, sm = s2_within_plot(d, np.zeros((12, 3, 3), bool))   # no masked pixel
    assert nn == 0 and np.array_equal(g2[:12], sm) and g2[12] == 1.0
    for bad in (np.ones((12, 3, 3), bool), np.concatenate([m[:1], m2[1:]])):
        try:
            s2_within_plot(d, bad)
        except ValueError:
            continue
        raise AssertionError("guard missing")
    print("  synthetic: one pixel, four pixels, no masked pixel, guards")


def test_cache():
    n1, n2 = s2_within_names()
    assert W["G1"].shape == (B.n, 36) and W["G2"].shape == (B.n, 13) and W["G1_names"] == n1 and W["G2_names"] == n2
    assert np.isfinite(W["G1"]).all() and np.isfinite(W["G2"]).all()
    import prep_a6
    assert prep_a6.signature(W["G1"], W["G2"]) == W["signature"]
    ns = B.n_soil["s2"]
    rng = np.random.default_rng(1)
    pick = np.unique(np.concatenate([np.where(ns == 1)[0], rng.choice(B.n, 200 - int((ns == 1).sum()), replace=False)]))
    for i in pick:
        with np.load(ROOT / f"data/HYPERVIEW2/train/msi_satellite/{i:04d}.npz") as z:
            g1, g2, _, _, sm = s2_within_plot(z["data"].astype(np.float64), z["mask"].astype(bool))
        assert np.array_equal(g1, W["G1"][i]) and np.array_equal(g2, W["G2"][i]), i
        assert np.abs(sm - B.masked["s2"][i]).max() <= 1e-12, i
    one = ns == 1
    assert (W["G1"][one, :12] == 0).all() and np.array_equal(W["G1"][one, 12:24], B.masked["s2"][one])
    print(f"  cache: {len(pick)} plots recomputed from the raw files (incl. all {int(one.sum())} one-pixel plots) equal")


def model(cand=None, cols=None):
    kw = dict(drop_bands=PRISMA_DROP_AUDIT, elements=("Cu", "Zn"), n_jobs=1)
    if cand:
        kw |= dict(s2_extra=cand, s2_extra_cols=cols)
    return HypeSpectralInFold(**kw)


def test_option():
    idx = np.arange(300)
    base = model()
    hb, mb = base._raw(B, idx)
    base.fit_transformers(hb, mb)
    for cand, n in (("G1", 36), ("G2", 13)):
        for cols, extra in ((None, n), ((), 0)):
            m = model(cand, cols)
            h, ms = m._raw(B, idx)
            assert ms.shape == (300, 12 + extra) and np.array_equal(h, hb)
            m.fit_transformers(h, ms)
            assert np.array_equal(m.msi_scaler.mean_, base.msi_scaler.mean_)
            assert np.array_equal(m.pca_msi.components_, base.pca_msi.components_)
            for t in ("Cu", "Zn"):
                wi = HS_ORDER.index(t)
                m.bands = base.bands = {wi: [10, 40, 191]}
                Xm, Xb = m.design(h, ms, wi), base.design(hb, mb, wi)
                assert Xm.shape[1] == Xb.shape[1] + extra and np.array_equal(Xm[:, :Xb.shape[1]], Xb)
                if extra:
                    assert np.array_equal(Xm[:, Xb.shape[1]:], W[cand][idx])
    bad = [dict(s2_extra="G3"), dict(s2_extra_cols=())]
    for kw in bad:
        try:
            HypeSpectralInFold(**kw)
        except ValueError:
            continue
        raise AssertionError(f"no error for {kw}")
    import joblib
    t0 = time.time()
    mb_ = joblib.load(ROOT / "results/v0.8/a3/models/B__r0f0__full.joblib")
    assert not hasattr(mb_, "s2_extra")
    u = A.load_unit(ROOT / "results/v0.8/a3/units/B__r0f0__full.npz")
    P = mb_.predict(B, u["te"])
    dd = max(float(np.abs(P[:, A.JJ[j]] - u[f"{t}__raw_te"]).max()) for j, t in enumerate(A.EL))
    assert dd <= 1e-9, dd
    print(f"  option: G1 +36 / G2 +13 columns last, equal to the cache; removed -> B's design exactly; guards; "
          f"pre-A6 B pickle max |diff| {dd:.1e} mg/kg ({time.time() - t0:.0f} s)")


def rule_case(dcu, dzn, seed=0, J=15):
    """Fold nMSE frame with B = 0.5 and candidate differences of the given means (small noise)."""
    rng = np.random.default_rng(seed)
    rows = []
    for k in range(J):
        for t, dd in (("Cu", dcu), ("Zn", dzn)):
            rows.append(dict(model="B", repeat=k // 5, fold=k % 5, element=t, subset="all", nmse=0.5))
            for c, sh in (("G1", dd[0]), ("G2", dd[1])):
                rows.append(dict(model=c, repeat=k // 5, fold=k % 5, element=t, subset="all",
                                 nmse=0.5 + sh + rng.normal(0, 0.002)))
    return X.verdicts(X.rule_table(pd.DataFrame(rows)))


def test_rule():
    assert rule_case((-0.03, 0.0), (0.0, 0.0)) == {"G1": "SUCCESS", "G2": "not met"}
    assert rule_case((0.0, 0.0), (-0.03, -0.03)) == {"G1": "SUCCESS", "G2": "SUCCESS"}
    assert rule_case((-0.03, -0.03), (0.02, 0.0)) == {"G1": "not met", "G2": "SUCCESS"}   # other element worse
    assert rule_case((-0.015, 0.0), (0.0, 0.0)) == {"G1": "not met", "G2": "not met"}     # improvement < 0.02
    rows = [dict(model=m, repeat=0, fold=0, element=t, subset="all", nmse=0.5) for m in X.MODELS for t in ("Cu", "Zn")]
    assert X.verdicts(X.rule_table(pd.DataFrame(rows))) == {"G1": "not evaluable", "G2": "not evaluable"}
    print("  rule: success via Cu / via Zn, blocked by the other element, too small, J = 1 not evaluable")


def test_reproduces_b():
    class Ar:
        smoke = False
        data_dir, cache_dir, units_dir = ROOT / "data/HYPERVIEW2", CACHE, ROOT / "results/v0.9/a6"
    ctx = X.setup(Ar)
    old = X.MODELS
    X.MODELS = ("B",)
    try:
        N, _ = X.fold_table(ctx, Ar)
    finally:
        X.MODELS = old
    c = X.X5.check_b_accuracy(N[N.subset == "all"].rename(columns={"nmse": "obs"}))
    assert len(N) == 15 * 2 * 3
    print(f"  analysis code reproduces B's A3.0 (f) fold nMSE: max |diff| {list(c.values())[0]:.1e}")


if __name__ == "__main__":
    tests = [test_synthetic, test_cache, test_option, test_rule, test_reproduces_b]
    for fn in tests:
        print(fn.__name__)
        fn()
    print(f"all {len(tests)} tests passed")
