"""v0.4.1 (FIXES.md K5): the Hype-Spectral PCAs must give identical components on repeated fits.

    python hv2bench/tests/test_pca_determinism.py      (exit code 0 = pass)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench.models_classical import HypeSpectral  # noqa: E402


def main():
    rng = np.random.default_rng(0)
    hsi = rng.random((1500, 230)) @ rng.random((230, 230)) / 230  # same shape as the real training fold
    msi = rng.random((1500, 12))
    outs = []
    for _ in range(3):
        m = HypeSpectral()
        m.fit_transformers(hsi, msi)
        outs.append(np.hstack([m.pca_hsi.transform(hsi), m.pca_hsi_f.transform(hsi[:, m.keep]),
                               m.pca_msi.transform(m.msi_scaler.transform(msi))]))
    assert all(np.array_equal(outs[0], o) for o in outs[1:]), "PCA features differ between fits"
    assert m.pca_hsi._fit_svd_solver == "full" and m.pca_hsi_f._fit_svd_solver == "full"
    print("test_pca_determinism: PASS (3 fits bit-identical)")


if __name__ == "__main__":
    main()
