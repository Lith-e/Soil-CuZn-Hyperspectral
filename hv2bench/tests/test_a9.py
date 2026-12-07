#!/usr/bin/env python
"""A9 (tag prereg-v1-a9): unit tests of the v0.15 code. Nothing is fitted; no A9 coverage, drift or width is computed.

    python hv2bench/tests/test_a9.py --out <folder>     (needs data/HYPERVIEW2, data/Lobell_2002, data/Hick_2026,
                                                         the S2 response file and B's saved A3 outputs)

 (a) Lobell regression: lob_setup(b) (default path) and lob_setup(b, data=lob_data()) give the saved Lobell factors
     (results/v0.8/a3/analysis/lobfit/20261113_173046/transfer_factors.npz) and the saved signature
     (results/v0.8/a3/lob_units); the 16 Lobell copies of the as-observed inputs (transfer_bundle) equal the copies made
     from the saved factors; the saved inner model B__r0f0__inner0 predicts the 16 copies of its 375 test plots as
     the saved lob_units (raw, mu, sd). All <= 1e-12.
 (b) parser: soil_of and the new lv() reproduce every saved Lobell soil / level label (lob_units level lists,
     transfer_factors.csv); "s12v5" -> 12, "s28v23" -> 28.
 (c) zero moisture: for every Lobell and Hick soil the factor at theta = 0 is exactly 1 at every file wavelength, and
     the theta = 0 copy (transfer_bundle) leaves the as-observed PRISMA and S2 inputs unchanged (<= 1e-12).
 (d) as-observed predictions: the saved models B__r0f0__inner0 and B__r0f0__full re-predict their test plots as saved
     (raw, mu, sd present in the unit; <= 1e-12).
 (e) extra (not in the brief): Hick loader (six SHA-256 checks pass, a wrong hash stops it, 214 x 2151, one theta = 0
     spectrum per soil = lob_setup's dry reference); analysis_v15_a9 pure functions on synthetic input.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))
import analysis_v08_a3b as AB  # noqa: E402
import analysis_v15_a9 as X  # noqa: E402
import hick_v15 as H  # noqa: E402
import run_v15_a9 as R  # noqa: E402
from analysis_v10_a7 import soil_of  # noqa: E402
from hv2bench import ossl as O  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from run_conformal import load_unit  # noqa: E402

TOL = 1e-12
A3 = ROOT / "results/v0.8/a3"
LOBFIT = A3 / "analysis/lobfit/20261113_173046"
ROWS = []


def rec(test, check, value, tol=TOL, ok=None):
    ok = bool(value <= tol) if ok is None else bool(ok)
    ROWS.append(dict(test=test, check=check, value=value, tol=tol if tol is not None else "", passed=ok))
    print(f"  [{'pass' if ok else 'FAIL'}] {test}: {check} = {value}")
    return ok


def maxdiff(x, y):
    return float(np.abs(np.asarray(x, float) - np.asarray(y, float)).max())


def bundle_diff(b1, b2):
    return max(maxdiff(s1[k], s2[k]) for s1, s2 in ((b1.masked, b2.masked), (b1.patch, b2.patch)) for k in ("prisma", "s2"))


def test_a(ctx):
    b = ctx["b"]
    L0, L1 = AB.lob_setup(b), AB.lob_setup(b, data=AB.lob_data())
    ctx["Lob"] = L1
    sv = np.load(LOBFIT / "transfer_factors.npz")
    LU = load_unit(A3 / "lob_units/B__r0f0__inner0.npz")
    rec("a", "default path = data passed in: signature equal", 0.0 if L0["signature"] == L1["signature"] else 1.0, 0)
    rec("a", "signature = saved lob_units signature", 0.0 if L1["signature"] == str(LU["signature"]) else 1.0, 0)
    rec("a", "levels = saved (16)", 0.0 if list(L1["factors"]) == json.loads(str(LU["levels"])) and len(L1["factors"]) == 16 else 1.0, 0)
    d = max(max(maxdiff(Fp, sv[f"{k}__prisma"]), maxdiff(Fs, sv[f"{k}__s2"])) for k, (Fp, Fs) in L1["factors"].items())
    rec("a", "16 factors vs saved transfer_factors.npz, max |diff|", d)
    d = max(bundle_diff(AB.transfer_bundle(b, *L1["factors"][k]), AB.transfer_bundle(b, sv[f"{k}__prisma"], sv[f"{k}__s2"]))
            for k in L1["factors"])
    rec("a", "16 copies of the as-observed inputs vs copies from saved factors, max |diff|", d)
    t0 = time.time()
    te = np.where(ctx["folds"][0] == 0)[0]
    assert np.array_equal(LU["te"], te)
    worst = 0.0
    for k, (Fp, Fs) in L1["factors"].items():
        o = R.outputs(ctx["model_inner"], AB.transfer_bundle(b, Fp, Fs), te, "threading")
        worst = max(worst, max(maxdiff(o[t][q], LU[f"{t}__{q}_te@lob@{k}"]) for t in R.EL for q in R.KEYS))
    rec("a", f"predictions of B__r0f0__inner0 on the 16 copies ({len(te)} test plots) vs saved lob_units, max |diff|", worst)
    print(f"  ({time.time() - t0:.0f}s)")


def test_b(ctx):
    labels = set()
    for p in sorted((A3 / "lob_units").glob("*.npz")):
        labels |= set(json.loads(str(np.load(p)["levels"])))
    fx = pd.read_csv(LOBFIT / "transfer_factors.csv")
    bad = sum(soil_of(r.Level) != r.Soil or AB.lv(r.Level) != (r.Soil, r._3) for r in fx.itertuples())
    bad += sum(AB.lv(k) != (int(k[1]), int(k.split("v")[1])) for k in labels)          # = the old one-digit parser
    rec("b", f"saved Lobell labels ({len(labels)} in lob_units, {len(fx)} in transfer_factors.csv) parsed differently",
        float(bad), 0)
    rec("b", "soil_of('s12v5') = 12, soil_of('s28v23') = 28, lv('s28v23') = (28, 23)",
        0.0 if (soil_of("s12v5"), soil_of("s28v23"), AB.lv("s28v23")) == (12, 28, (28, 23)) else 1.0, 0)


def test_c(ctx):
    b = ctx["b"]
    Lh = ctx["Hick"] = H.hick_setup(b)
    for name, Lb in (("Lobell", ctx["Lob"]), ("Hick", Lh)):
        F0 = {s: f["a"] + (1 - f["a"]) * np.exp(-f["c"] * 0.0) for s, f in Lb["fit"].items()}
        rec("c", f"{name}: factor at theta = 0 at every file wavelength, max |F - 1| ({len(F0)} soils)",
            max(maxdiff(F, 1.0) for F in F0.values()))     # a + (1 - a) * 1 may be 1 ulp off 1: tolerance 1e-12
        wp = b.wl["prisma"]
        Wp = O.gaussian_srf(Lb["wl"], wp, O.local_spacing(wp))
        g, W = AB.s2_response("S2A")
        Ws = W[:, np.searchsorted(g, Lb["wl"])]
        Ws = Ws / Ws.sum(1, keepdims=True)
        d = max(bundle_diff(AB.transfer_bundle(b, Wp @ F, Ws @ F), b) for F in F0.values())
        rec("c", f"{name}: theta = 0 copy vs as-observed inputs (PRISMA, S2; masked and patch), max |diff|", d)


def test_d(ctx):
    te = np.where(ctx["folds"][0] == 0)[0]
    for name, model in (("B__r0f0__inner0", ctx["model_inner"]), ("B__r0f0__full", ctx["model_full"])):
        U = load_unit(A3 / "units" / f"{name}.npz")
        o = R.outputs(model, ctx["b"], te, "threading")
        keys = [(t, q) for t in R.EL for q in R.KEYS if f"{t}__{q}_te" in U]
        rec("d", f"{name}: as-observed predictions vs saved ({', '.join(f'{t} {q}' for t, q in keys)}), max |diff|",
            max(maxdiff(o[t][q], U[f"{t}__{q}_te"]) for t, q in keys))


def test_e(ctx):
    res = H.check_hashes()
    rec("e", "Hick loader: six SHA-256 = inventory", float(sum(not ok for ok, _ in res.values())), 0)
    try:
        H.check_hashes(expected={**H.HICK_SHA, "LICENSE": "0" * 64})
        stopped = False
    except SystemExit:
        stopped = True
    rec("e", "Hick loader stops on a wrong hash", 0.0 if stopped else 1.0, 0)
    Lh = ctx["Hick"]
    m = Lh["meta"]
    rec("e", "Hick spectra 214 x 2151, 350-2500 nm",
        0.0 if Lh["R"].shape == (214, 2151) and Lh["wl"][0] == 350 and Lh["wl"][-1] == 2500 else 1.0, 0)
    rec("e", "dry reference = the theta = 0 spectrum of each of the 28 soils",
        float(sum(m.smc[Lh["dry"][s]] != 0 for s in Lh["dry"]) + (len(Lh["dry"]) != 28)), 0)
    ok = (X.cell_label(0.7, 0.89) == "below" and X.cell_label(0.91, 0.99) == "above" and X.cell_label(0.85, 0.95) == "contains 0.90"
          and X.cell_label(0.80, 0.90) == "contains 0.90")
    allb = {(t, v): "below" for t in ("Cu", "Zn") for v in (5, 9, 16, 23)}
    ok &= X.summary_rule(allb) == "replicated"
    ok &= X.summary_rule({**allb, ("Cu", 16): "contains 0.90", ("Cu", 23): "above"}) == "replicated"
    ok &= X.summary_rule({**allb, ("Zn", 23): "contains 0.90"}) == "partly replicated"
    ok &= X.summary_rule({k: "contains 0.90" for k in allb}) == "not replicated"
    ok &= X.summary_rule({**{k: "contains 0.90" for k in allb}, ("Cu", 16): "below"}) == "not replicated"
    ok &= [X.theta_bin(v) for v in (0, 0.01, 10, 10.5, 30, 45, 45.1)] == ["0 (reference)", "(0,10]", "(0,10]", "(10,20]",
                                                                          "(20,30]", "(30,45]", ">45"]
    v = np.linspace(0.7, 1.0, 28)
    ok &= X.boot_median(v) == X.boot_median(v) and X.boot_median(np.full(5, 0.8)) == (0.8, 0.8, 0.8)
    rho, lo, hi, dropped = X.boot_spearman(np.arange(28.0), np.arange(28.0) ** 2)
    ok &= abs(rho - 1) <= TOL and abs(lo - 1) <= TOL and abs(hi - 1) <= TOL and dropped == 0   # scipy: 1 - 2e-16
    rec("e", "analysis_v15_a9 pure functions (labels, summary rule, theta bins, bootstraps) on synthetic input",
        0.0 if ok else 1.0, 0)


if __name__ == "__main__":
    import joblib
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    b = load_bundle(ROOT / "data/HYPERVIEW2", "train", cache_dir=ROOT / "data/features/hv2bench")
    from hv2bench.cv import make_groups, repeated_folds
    ctx = dict(b=b, folds=repeated_folds(make_groups(b.y, b.patch["prisma"]), 5, 3, 0),
               model_inner=joblib.load(A3 / "models/B__r0f0__inner0.joblib"),
               model_full=joblib.load(A3 / "models/B__r0f0__full.joblib"))
    for fn in (test_a, test_b, test_c, test_d, test_e):
        print(fn.__name__, flush=True)
        fn(ctx)
    T = pd.DataFrame(ROWS)
    T.to_csv(out / "unit_tests.csv", index=False)
    n_ok = int(T.passed.sum())
    s = f"A9 unit tests: {n_ok}/{len(T)} checks passed ((a)-(d) as briefed, (e) extra); {time.time() - t0:.0f}s"
    (out / "run_summary.txt").write_text(s + "\n", encoding="utf-8")
    print(s)
    if n_ok != len(T):
        raise SystemExit(1)
