"""v0.2 A1 unit test: TargetTransform clips predictions to the training-fold min-max of each element.

    python hv2bench/tests/test_clip.py      (exit code 0 = pass)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS  # noqa: E402
from hv2bench.models_classical import LOG_TARGETS, TargetTransform  # noqa: E402


def main():
    rng = np.random.default_rng(0)
    Y = np.exp(rng.normal(1.0, 0.5, (200, len(TARGETS))))
    for log_targets, std in ((LOG_TARGETS, True), ((), False)):
        tt = TargetTransform(log_targets, standardize=std).fit(Y)
        assert np.allclose(tt.lo, Y.min(0)) and np.allclose(tt.hi, Y.max(0)), "range not stored"
        # 1) inside the range: inverse(transform(Y)) is unchanged
        assert np.allclose(tt.inverse(tt.transform(Y)), Y), "round trip changed in-range values"
        # 2) far outside the range (including values whose exp overflows): clipped to [lo, hi]
        Z = np.vstack([np.full(len(TARGETS), 50.0), np.full(len(TARGETS), -50.0), np.full(len(TARGETS), 1e4)])
        with np.errstate(over="ignore"):
            P = tt.inverse(Z)
        assert np.all(np.isfinite(P)), "non-finite prediction after clipping"
        assert np.all(P >= tt.lo - 1e-12) and np.all(P <= tt.hi + 1e-12), "prediction outside training range"
        assert np.allclose(P[0], tt.hi) and np.allclose(P[1], tt.lo), "extremes not clipped to the bounds"
    print("test_clip: PASS")


if __name__ == "__main__":
    main()
