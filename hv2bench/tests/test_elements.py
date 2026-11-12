"""v0.8 (PREREGISTRATION.md A3.0 g): the `elements` option of the in-fold winner. Synthetic data only.

    python hv2bench/tests/test_elements.py      (exit code 0 = all pass; also runs under pytest)

1. Fitting only Cu and Zn gives exactly the Cu and Zn predictions of the six-element fit (in-fold winner with
   dropped bands, augmentation only, winner + CLR); the other elements are NaN; the default path is unchanged.
2. conformal.base_outputs works on a Cu-and-Zn-only model (prediction, target-space prediction, per-tree SD).
3. A fitted model survives a joblib save / load round trip with identical predictions (all three model types).
"""
import sys
import tempfile
import time
from pathlib import Path

import joblib
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hv2bench import TARGETS  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench import epo as E  # noqa: E402
from hv2bench.cv import repeated_folds  # noqa: E402
from hv2bench.data import PRISMA_DROP_AUDIT  # noqa: E402
from hv2bench.features_invariant import Transformed  # noqa: E402
from hv2bench.models_classical import HypeSpectralInFold  # noqa: E402
from test_epo import TINY, synth  # noqa: E402

EL = ("Cu", "Zn")
J = [TARGETS.index(t) for t in EL]
REST = [j for j in range(len(TARGETS)) if j not in J]


def makers():
    return {
        "winner, audit bands dropped": lambda **k: HypeSpectralInFold(drop_bands=PRISMA_DROP_AUDIT, **TINY, **k),
        "winner, zero bands dropped": lambda **k: HypeSpectralInFold(drop_bands=E.ZERO_BANDS, **TINY, **k),
        "augmentation only": lambda **k: E.HypeSpectralInFoldEPO(use_epo=False, K_aug=3, wet_seed=7,
                                                                 drop_bands=PRISMA_DROP_AUDIT, **TINY, **k),
        "winner + CLR": lambda **k: Transformed(HypeSpectralInFold(**TINY, **k), "clr"),
        "winner + SG derivative": lambda **k: Transformed(HypeSpectralInFold(**TINY, **k), "sgd1"),
    }


def split():
    b, groups = synth()
    folds = repeated_folds(groups, 5, 1, 0)[0]
    return b, groups, np.where(folds != 1)[0], np.where(folds == 1)[0]


def test_elements_identical():
    b, groups, tr, te = split()
    for name, make in makers().items():
        full = make().fit(b, tr, b.y[tr], groups[tr]).predict(b, te)
        part = make(elements=EL).fit(b, tr, b.y[tr], groups[tr]).predict(b, te)
        assert np.isfinite(full).all(), name
        assert np.array_equal(full[:, J], part[:, J]), f"{name}: Cu/Zn differ"
        assert np.isnan(part[:, REST]).all(), f"{name}: unfitted elements must be NaN"
    same = HypeSpectralInFold(**TINY).fit(b, tr, b.y[tr], groups[tr]).predict(b, te)
    none = HypeSpectralInFold(elements=None, **TINY).fit(b, tr, b.y[tr], groups[tr]).predict(b, te)
    assert np.array_equal(same, none)
    print(f"  1 ok ({len(makers())} model types: Cu and Zn bit-identical, other elements NaN)")


def test_base_outputs():
    b, groups, tr, te = split()
    m = HypeSpectralInFold(drop_bands=PRISMA_DROP_AUDIT, elements=EL, **TINY).fit(b, tr, b.y[tr], groups[tr])
    o = C.base_outputs(m, b, te, tree_q=(0.05, 0.95))
    assert sorted(o) == sorted(EL)
    P = m.predict(b, te)
    for t in EL:
        assert np.array_equal(o[t]["raw"], P[:, TARGETS.index(t)])
        assert np.isfinite(o[t]["mu"]).all() and np.isfinite(o[t]["sd"]).all() and (o[t]["sd"] >= 0).all()
        assert o[t]["q"].shape == (2, len(te))
    assert not set(m.bands[1]) & set(PRISMA_DROP_AUDIT)   # Zn picks avoid every dropped band
    print("  2 ok")


def test_joblib_round_trip():
    b, groups, tr, te = split()
    with tempfile.TemporaryDirectory() as d:
        for i, (name, make) in enumerate(makers().items()):
            m = make(elements=EL).fit(b, tr, b.y[tr], groups[tr])
            p = Path(d) / f"m{i}.joblib"
            joblib.dump(m, p, compress=3)
            assert np.array_equal(m.predict(b, te), joblib.load(p).predict(b, te), equal_nan=True), name
    print("  3 ok")


def main():
    t0 = time.time()
    test_elements_identical()
    test_base_outputs()
    test_joblib_round_trip()
    print(f"test_elements: PASS ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
