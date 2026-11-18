#!/usr/bin/env python
"""A7 (tag prereg-v1-a7): unit tests of the A7 interval functions and the pre-step copies. Nothing is fitted.

    python hv2bench/tests/test_a7.py     (needs data/HYPERVIEW2, the Lobell and S2 response files, B's saved A3 outputs)

 1. A7a with zero copies (only the as-observed state) gives exactly the reference interval; also with copies equal to
    the as-observed state.
 2. A7b with s_wet = 0 (calibration and test) gives exactly the reference interval; s_wet of zero copies is 0.
 3. Copies of the held-out soil never enter a calibration score or an s_wet of that fold: copy_set excludes them for
    every soil; with the held-out soil's copies set to NaN (calibration and P2 test copies) every A7a score, A7a/A7b
    interval and s_wet stays finite and equal to the result with any other values there; the MARMIT-only set has no
    Lobell copy.
 4. P2 (run_v10_a7 copy code, saved inner model r0f0 inner0, first 20 test plots): the 16 Lobell copies of the
    as-observed input reproduce the saved results/v0.8/a3/lob_units predictions to <= 1e-12 (raw, mu, sd); the MARMIT
    copy mc0 of the as-observed input equals epo.wet_copies with default_rng(150000) exactly.
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))
from hv2bench import conformal as C  # noqa: E402

import analysis_v10_a7 as X  # noqa: E402
import run_v10_a7 as R  # noqa: E402
from run_conformal import load_unit  # noqa: E402

LEVELS = [f"s{s}v{v}" for s in (1, 2, 3, 4) for v in (5, 9, 16, 23)]
COPIES = [f"mc{c}" for c in range(3)] + LEVELS


def synthetic(seed=0, n=600, m=150, K=5):
    rng = np.random.default_rng(seed)
    z = rng.normal(1.0, 0.5, n)
    mu0 = z + rng.normal(0, 0.3, n)
    sd0 = rng.uniform(0.0, 0.3, n)
    sd0[:5] = 0.0
    k_of = rng.integers(0, K, n)
    g_cal = np.where(rng.random(n) < 0.2, "s2_1px", "s2_full")
    g_te = np.where(rng.random(m) < 0.2, "s2_1px", "s2_full")
    mp = C.merge_groups(g_cal, X.S2_ORDER)
    cg, tg = np.array([mp[x] for x in g_cal]), np.array([mp[x] for x in g_te])
    mu_k = rng.normal(1.0, 0.5, (K, m))
    sd_k = rng.uniform(0.0, 0.3, (K, m))
    return dict(z=z, mu0=mu0, sd0=sd0, k_of=k_of, cg=cg, tg=tg, mu_k=mu_k, sd_k=sd_k, rng=rng, n=n, m=m, K=K)


def same(a, b):
    return all(np.array_equal(x, y) for x, y in zip(a, b))


def test_a7a_reduces():
    for seed in range(3):
        d = synthetic(seed)
        ref = X.ref_interval(d["z"], d["mu0"], d["sd0"], d["k_of"], d["cg"], d["tg"], d["mu_k"], d["sd_k"])
        a = X.a7a_interval(d["z"], d["mu0"][None], d["sd0"][None], d["k_of"], d["cg"], d["tg"], d["mu_k"], d["sd_k"])
        assert same(a, ref), "A7a with zero copies != reference"
        rep = X.a7a_interval(d["z"], np.stack([d["mu0"]] * 4), np.stack([d["sd0"]] * 4), d["k_of"], d["cg"], d["tg"],
                             d["mu_k"], d["sd_k"])
        assert same(rep, ref), "A7a with copies equal to the as-observed state != reference"
    print("  A7a with zero copies (and with copies = as observed) equals the reference exactly (3 seeds)")


def test_a7b_reduces():
    for seed in range(3):
        d = synthetic(seed)
        ref = X.ref_interval(d["z"], d["mu0"], d["sd0"], d["k_of"], d["cg"], d["tg"], d["mu_k"], d["sd_k"])
        b = X.a7b_interval(d["z"], d["mu0"], d["sd0"], np.zeros(d["n"]), d["k_of"], d["cg"], d["tg"], d["mu_k"],
                           d["sd_k"], np.zeros((d["K"], d["m"])))
        assert same(b, ref), "A7b with s_wet = 0 != reference"
        sw0 = X.s_wet(np.empty((0, d["n"])))
        assert sw0.shape == (d["n"],) and not sw0.any()
        b0 = X.a7b_interval(d["z"], d["mu0"], d["sd0"], sw0, d["k_of"], d["cg"], d["tg"], d["mu_k"], d["sd_k"],
                            X.s_wet(np.empty((d["K"], 0, d["m"])), axis=1))
        assert same(b0, ref)
    assert np.isclose(X.s_wet(np.array([[1.0], [3.0]]))[0], 1.0)          # ddof 0: SD of (1, 3) = 1
    print("  A7b with s_wet = 0 equals the reference exactly (3 seeds); s_wet of no copy = 0; ddof 0")


def test_heldout_excluded():
    for s in (1, 2, 3, 4):
        W = X.copy_set(COPIES, s)
        names = [COPIES[i] for i in W]
        assert len(W) == 15 and names[:3] == ["mc0", "mc1", "mc2"]
        assert not any(c.startswith(f"s{s}v") for c in names), s
        assert sum(c.startswith("s") for c in names) == 12
    assert [COPIES[i] for i in X.copy_set(COPIES, None)] == ["mc0", "mc1", "mc2"]
    d = synthetic(7)
    rng, n, m, K = d["rng"], d["n"], d["m"], d["K"]
    muC = d["mu0"][None] + rng.normal(0, 0.2, (len(COPIES), n))
    sdC = rng.uniform(0, 0.3, (len(COPIES), n))
    P2 = d["mu_k"][:, None, :] + rng.normal(0, 0.2, (K, len(COPIES), m))      # one test input: (K, copies, m)
    for s in (1, 2, 3, 4):
        held = [i for i, c in enumerate(COPIES) if c.startswith(f"s{s}v")]
        res = []
        for fill in (np.nan, 1e6):
            mC, sC, p2 = muC.copy(), sdC.copy(), P2.copy()
            mC[held], sC[held], p2[:, held] = fill, fill, fill
            W = X.copy_set(COPIES, s)
            sa = X.a7a_scores(d["z"], np.concatenate([[d["mu0"]], mC[W]]), np.concatenate([[d["sd0"]], sC[W]]),
                              X.ref_beta(d["sd0"]))
            swc, swt = X.s_wet(mC[W]), X.s_wet(p2[:, W], axis=1)
            ia = X.a7a_interval(d["z"], np.concatenate([[d["mu0"]], mC[W]]), np.concatenate([[d["sd0"]], sC[W]]),
                                d["k_of"], d["cg"], d["tg"], d["mu_k"], d["sd_k"])
            ib = X.a7b_interval(d["z"], d["mu0"], d["sd0"], swc, d["k_of"], d["cg"], d["tg"], d["mu_k"], d["sd_k"], swt)
            out = [sa, swc, swt, *ia, *ib]
            assert all(np.isfinite(v).all() for v in out), s
            res.append(out)
        assert same(res[0], res[1]), s
    print("  held-out soil: never in W_s (4 folds, 15 copies each, 12 Lobell); NaN or 1e6 in its copies changes "
          "nothing (scores, s_wet calibration and test, A7a and A7b intervals)")


def test_p2_lobell():
    t0 = time.time()
    import joblib
    ctx = R.setup()
    u = (0, 0, 0)
    te_all = np.where(ctx["folds"][0] == 0)[0]
    L, E, w = R.test_draws(ctx, 0, 0, te_all)
    te = te_all[:20]
    model = joblib.load(R.A3 / "models" / f"{R.uname(*u)}.joblib")
    LU = load_unit(R.A3 / "lob_units" / f"{R.uname(*u)}.npz")
    nb_in = R.input_bundle(ctx, "obs")
    worst = 0.0
    for lvl in ctx["levels"]:
        o = R.outputs(model, R.copy_bundle(ctx, nb_in, lvl, te, L[:, :20], E[:, :20]), te, "threading")
        for t in R.EL:
            for k in R.KEYS:
                worst = max(worst, float(np.abs(o[t][k] - LU[f"{t}__{k}_te@lob@{lvl}"][:20]).max()))
    assert worst <= R.TOL, worst
    nb = R.copy_bundle(ctx, nb_in, "mc0", te, L[:, :20], E[:, :20])
    n = len(te_all)
    assert np.array_equal(nb.patch["prisma"][te], w["Hw"][:20]) and np.array_equal(nb.masked["s2"][te], w["Mw"][:20])
    assert np.array_equal(nb.patch["prisma"][te_all[20:]], ctx["b"].patch["prisma"][te_all[20:]])
    assert L.shape == (3, n) and np.array_equal(L[1], w["L"][n:2 * n])
    print(f"  P2 copy code: 16 Lobell copies of the as-observed input = saved lob_units, max |diff| {worst:.1e} "
          f"(<= 1e-12); MARMIT mc0 = epo.wet_copies(rng 150000) exactly; {time.time() - t0:.0f}s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fast", action="store_true", help="skip test 4 (needs the saved model)")
    a = ap.parse_args()
    tests = [test_a7a_reduces, test_a7b_reduces, test_heldout_excluded] + ([] if a.fast else [test_p2_lobell])
    for fn in tests:
        print(fn.__name__)
        fn()
    print(f"all {len(tests)} tests passed")
