#!/usr/bin/env python
"""hv2bench v0.6 preparation. Nothing here fits a regression model on the real training labels.

    python scripts/prep_v06.py --check A1 --out results/v0.6/prep/A1_group_mean_baseline/<timestamp>
    python scripts/prep_v06.py --check summary

A1, A2, A3  the v0.5.3 Part A computations (scripts/checks_v053.py, unchanged; saved predictions and
            training-fold means only), rerun into results/v0.6/prep and compared with the v0.5.3 outputs.
TESTS       runs hv2bench/tests/test_epo.py (synthetic data) and the existing test files.
TIMING      on the real inputs, WITHOUT labels (train_gt.csv is never opened; a guard on open() checks it):
            cached plot means (data/features/hv2bench/train_features.npz), wavelengths.json and the saved
            benchmark folds (runs/20261029_194006_hv2v2_B1_tuned/results/folds.csv; equal to the benchmark folds,
            checked in v0.5.3 A2). Times the MARMIT-EPO feature construction for one fold (repeat 0, fold 0), and
            ExtraTrees fit-time scaling with 3 augmented copies on SYNTHETIC data. Run-time estimates combine
            these with the saved fit times of the in-fold winner (v0.4 conformal and v0.5 Task 7 units).
Every run writes to a NEW folder (an existing non-empty --out is refused).
"""
from __future__ import annotations

import argparse
import builtins
import io
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hv2bench import __version__  # noqa: E402
import checks_v053 as V053  # noqa: E402
from diagnostics_v051 import md_table  # noqa: E402

PREP = ROOT / "results/v0.6/prep"
V053_ROOT = ROOT / "results/v0.5.3"
CHECKS = {"A1": "A1_group_mean_baseline", "A2": "A2_between_within", "A3": "A3_cuzn_error_bars",
          "TESTS": "C_tests", "TIMING": "C_timing", "PILOT": "C_pilot_estimate",
          "KM": "C_km_levels"}
COMPARE = {"A1": ["a1_folds.csv"], "A2": ["a2_folds.csv"], "A3": ["a3_folds.csv", "robustness_cuzn.csv"]}
TESTS = ["test_epo.py", "test_km.py", "test_pca_determinism.py", "test_simulate.py", "test_clip.py", "test_conformal.py",
         "test_proxies.py", "test_site_shift.py"]  # test_scan_equivalence.py is a deep-model run (needs --out)


def newest(folder: Path):
    runs = sorted(p for p in folder.glob("*") if (p / "meta.json").exists())
    return runs[-1] if runs else None


def compare_v053(check, out):
    """Max |difference| of every numeric column vs the newest v0.5.3 run of the same check."""
    old = newest(V053_ROOT / CHECKS[check])
    res = {}
    for f in COMPARE[check]:
        a, b = pd.read_csv(out / f), pd.read_csv(old / f)
        assert list(a.columns) == list(b.columns) and len(a) == len(b), f
        num = a.select_dtypes("number").columns
        assert (a.drop(columns=num).astype(str).values == b.drop(columns=num).astype(str).values).all(), f
        res[f] = float(np.nanmax(np.abs(a[num].to_numpy(float) - b[num].to_numpy(float))))
    return {"v053_run": str(old.relative_to(ROOT).as_posix()), "max_abs_diff": res}


def check_a(check):
    def run(args, out):
        res = {"A1": V053.check_a1, "A2": V053.check_a2, "A3": V053.check_a3}[check](args, out)
        cmp = compare_v053(check, out)
        with open(out / "table.md", "a", encoding="utf-8") as fh:
            fh.write(f"Same computation as v0.5.3 ({cmp['v053_run']}); max |difference| vs that run: "
                     + ", ".join(f"{k} {v:.1e}" for k, v in cmp["max_abs_diff"].items()) + ".\n")
        return {**(res or {}), "compare_v053": cmp}
    return run


# ============================================================================ TESTS
def check_tests(args, out):
    rows = []
    for t in TESTS:
        t0 = time.time()
        p = subprocess.run([sys.executable, str(ROOT / "hv2bench/tests" / t)], cwd=ROOT, capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        txt = (p.stdout + p.stderr).strip()
        print(f"--- {t} (exit {p.returncode})\n{txt}", flush=True)
        rows.append(dict(test=t, exit=p.returncode, result="PASS" if p.returncode == 0 else "FAIL",
                         seconds=round(time.time() - t0, 1), last_line=txt.splitlines()[-1] if txt else ""))
    R = pd.DataFrame(rows)
    R.to_csv(out / "tests.csv", index=False)
    L = ["## C. Tests (synthetic data)", "",
         "hv2bench/tests/test_epo.py: (1) EPO removes a planted moisture direction; (2) augmented copies never "
         "cross folds; (3) the projection and the in-fold k are fitted on training rows only (test rows set to NaN "
         "change nothing); (4) with k = 0 and K = 0 the pipeline reproduces the in-fold winner bit for bit, and the "
         "default winner equals the v0.4.1 code at commit f838606. The other files are the existing tests "
         "(regression check after the winner change).", "", md_table(R), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    if (R.exit != 0).any():
        raise SystemExit("some tests failed")
    return {"passed": int((R.exit == 0).sum()), "of": len(R)}


# ============================================================================ TIMING
class LabelGuard:
    """Fails if any file whose name contains 'train_gt' is opened while active."""

    def __enter__(self):
        self._open, self._io_open, self.seen = builtins.open, io.open, []

        def guarded(file, *a, **k):
            if "train_gt" in str(file):
                self.seen.append(str(file))
                raise RuntimeError(f"label file opened: {file}")
            return self._open(file, *a, **k)
        builtins.open = io.open = guarded
        return self

    def __exit__(self, *exc):
        builtins.open, io.open = self._open, self._io_open
        return False


def med_time(fn, reps):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    return float(np.median(ts))


def saved_fit_times():
    rows = []
    for p in sorted((ROOT / "results/v0.4/conformal/units").glob("winner__*.npz")):
        with np.load(p) as z:
            rows.append(dict(source="v0.4 conformal (in-fold winner)", unit=p.stem.split("__")[-1].rstrip("0123456789"),
                             t_fit=float(z["t_fit"])))
    for p in sorted((ROOT / "results/v0.5/robustness/units").glob("winner_*.npz")):
        with np.load(p) as z:
            rows.append(dict(source="v0.5 Task 7", unit=p.stem.split("__")[0], t_fit=float(z["t_fit"])))
    return pd.DataFrame(rows)


def check_timing(args, out):
    from joblib import parallel_config
    from sklearn.ensemble import ExtraTreesRegressor
    from hv2bench import epo as E
    from hv2bench.data import load_wavelengths
    reps = args.reps
    with LabelGuard() as guard:
        with np.load(ROOT / "data/features/hv2bench/train_features.npz") as z:
            hsi_all, msi_all = z["patch_prisma"].astype(float), z["masked_s2"].astype(float)
        wl = load_wavelengths(ROOT / "data/HYPERVIEW2")
        fd = pd.read_csv(V053.ET_RUN / "folds.csv").sort_values("sample_index")
        assert np.array_equal(fd.sample_index.to_numpy(), np.arange(len(hsi_all)))
        tr = np.where(fd.fold_r0.to_numpy() != 0)[0]
        groups = fd.group.to_numpy()[tr]
        hsi, msi = hsi_all[tr], msi_all[tr]
        n = len(tr)
        m = E.HypeSpectralInFoldEPO(n_jobs=args.n_jobs)
        cols = m.input_cols(hsi.shape[1])
        rng = lambda: np.random.default_rng(60_000)  # noqa: E731
        w = E.wet_copies(hsi, msi, wl["prisma"], wl["s2"], 3, rng(), "box")
        T = {}
        T["MARMIT wet copies (3 per plot, PRISMA 230 + S2 12 bands)"] = med_time(
            lambda: E.wet_copies(hsi, msi, wl["prisma"], wl["s2"], 3, rng(), "box"), reps)
        T["EPO fits, k in {1,2,3,5}, PRISMA and S2 (8 SVDs)"] = med_time(
            lambda: [E.MarmitEPO(cols, k, k).fit(w) for k in E.K_GRID], reps)
        fm = E.MarmitEPO(cols, 3, 3).fit(w)

        def project_aug():
            H = np.vstack([hsi, w["Hw"]])
            M = np.vstack([msi, w["Mw"]])
            return fm.transform(H, M)
        T["augment (3 copies) + project training set (k = 3, 3)"] = med_time(project_aug, reps)
        Hp, Mp = project_aug()

        def winner_unsupervised():
            mm = E.HypeSpectralInFoldEPO(n_jobs=args.n_jobs)
            mm.fit_transformers(Hp, Mp)
        T["winner scaler + PCA blocks on the augmented set (unsupervised part)"] = med_time(winner_unsupervised, reps)

        def zero_band_inputs():
            from hv2bench.models_classical import HypeSpectralInFold
            HypeSpectralInFold(drop_bands=E.ZERO_BANDS).fit_transformers(hsi, msi)
        T["zero-band ablation inputs (scaler + PCA blocks, no augmentation)"] = med_time(zero_band_inputs, reps)

        from sklearn.decomposition import PCA
        from sklearn.model_selection import GroupKFold
        from sklearn.preprocessing import StandardScaler
        cv = list(GroupKFold(n_splits=3).split(hsi, groups=groups))

        def selection_features():  # the feature side of select_k: 16 (k_p, k_s) x 3 inner splits
            for kp in E.K_GRID:
                for ks in E.K_GRID:
                    for itr, iva in cv:
                        in_tr = np.zeros(n, bool)
                        in_tr[itr] = True
                        f = E.MarmitEPO(cols, kp, ks).fit(E.subset(w, in_tr[w["src"]]))
                        a = in_tr[w["src"]]
                        H, M = f.transform(np.vstack([hsi[itr], w["Hw"][a]]), np.vstack([msi[itr], w["Mw"][a]]))
                        PCA(20, svd_solver="full").fit(H[:, cols])
                        PCA(12, svd_solver="full").fit(StandardScaler().fit_transform(M))
        T["in-fold k selection, feature side (16 k pairs x 3 inner splits)"] = med_time(selection_features, 1)
        energy = {s: {k: getattr(E.MarmitEPO(cols, k, k).fit(w), f"epo_{s}").energy for k in E.K_GRID} for s in ("p", "s")}
    assert not guard.seen

    # ---- ExtraTrees scaling on SYNTHETIC data of the fold's shapes (no real labels, no real inputs)
    srng = np.random.default_rng(0)
    p = 40  # winner design: 20 PCA + 12 S2 PCA + 8 raw bands
    X = srng.normal(size=(n, p))
    y = srng.normal(size=n)
    Xa = np.vstack([X] + [X + 0.05 * srng.normal(size=X.shape) for _ in range(3)])
    ya = np.tile(y, 4)

    def et_time(XX, yy, trees, mf):
        with parallel_config(backend="threading"):
            return med_time(lambda: ExtraTreesRegressor(n_estimators=trees, max_features=mf, random_state=1,
                                                        n_jobs=args.n_jobs).fit(XX, yy), 3)
    t_base = et_time(X, y, 300, None)
    t_aug = et_time(Xa, ya, 300, None)
    r_aug = t_aug / t_base
    ni = int(round(n * 2 / 3))
    t_sel_fit = et_time(Xa[:ni * 4, :32], ya[:ni * 4], 300, 1.0)
    T_sel = 16 * 3 * 2 * t_sel_fit + T["in-fold k selection, feature side (16 k pairs x 3 inner splits)"]

    # ---- estimates
    F = saved_fit_times()
    F.to_csv(out / "saved_fit_times.csv", index=False)
    t_w = float(F[F.source.str.startswith("v0.4") & (F.unit != "split")].t_fit.mean())  # full + inner fits
    workers = args.workers
    feat = sum(v for k, v in T.items() if "selection" not in k and "zero-band" not in k)
    c_epo_aug = r_aug * t_w + T_sel + feat
    c_epo = t_w + T_sel + feat
    c_aug = r_aug * t_w + feat
    plan = [
        ("Zero-band ablation", "in-fold winner without the 15 zero bands, grouped 5x3 (15 fits)", 15 * t_w),
        ("Pilot (repeat 0, 5 folds)", "winner without zero bands (5; 0 if the ablation units also store "
         "repeat-0 predictions under the robustness perturbations)", 5 * t_w),
        ("Pilot (repeat 0, 5 folds)", "EPO + augmentation, in-fold k (5)", 5 * c_epo_aug),
        ("Pilot (repeat 0, 5 folds)", "EPO only (5)", 5 * c_epo),
        ("Pilot (repeat 0, 5 folds)", "augmentation only (5)", 5 * c_aug),
        ("Pilot (repeat 0, 5 folds), optional", "baselines refitted for the Lobell & Asner test: winner with zero "
         "bands, + clr, + sgd1 (15)", 15 * t_w),
        ("Full run", "chosen model, grouped 5x3 with CV+ (15 outer x [1 full + 5 inner] = 90)", 90 * c_epo_aug),
        ("Full run", "winner without zero bands with CV+ (90)", 90 * t_w),
        ("Full run", "ablations on 5x3, accuracy only: EPO only, augmentation only (30)", 15 * c_epo + 15 * c_aug),
        ("Full run", "baselines: winner with zero bands, + clr, + sgd1 on 5x3 (0: v0.4 conformal and Task 3 "
         "predictions exist; robustness predictions come from the pilot refits)", 0.0),
        ("Full run", "SRF resampling EnMAP, S2, Landsat-9: chosen model + winner, repeat 0 (3 x 5 x 2 = 30)",
         15 * c_epo_aug + 15 * t_w),
        ("Full run", "S2-coverage subpopulation-shift test: chosen model + winner, 1 full + 5 inner each (12)",
         6 * c_epo_aug + 6 * t_w),
        ("Full run", "robustness, local recalibration, budget curve, statistics (predictions only)", 0.0),
    ]
    P = pd.DataFrame(plan, columns=["block", "work", "fit_seconds"])
    P["single_stream_h"] = P.fit_seconds / 3600
    P[f"wall_h_{workers}_workers"] = P.single_stream_h / workers
    tot = P.assign(stage=P.block.str.replace(", optional", "").str.split(" \\(").str[0]).groupby("stage", sort=False)[
        ["single_stream_h", f"wall_h_{workers}_workers"]].sum()
    P.to_csv(out / "estimates.csv", index=False)
    Tt = pd.DataFrame([{"step (one fold, repeat 0 fold 0, %d training plots)" % n: k, "seconds": round(v, 3)}
                       for k, v in T.items()])
    Tt.to_csv(out / "timing.csv", index=False)
    En = pd.DataFrame([{"k": str(k), "PRISMA: share of ‖D‖² removed": f"{energy['p'][k]:.4f}",
                        "S2: share of ‖D‖² removed": f"{energy['s'][k]:.4f}"} for k in E.K_GRID])
    fmt = P.copy()
    for c in ("single_stream_h", f"wall_h_{workers}_workers"):
        fmt[c] = fmt[c].map(lambda v: f"{v:.1f}")
    fmt = fmt.drop(columns="fit_seconds")
    L = ["## C. Timing on the real inputs (no labels) and run-time estimates", "",
         f"Inputs: cached PRISMA patch means and S2 masked means of the {n} training plots of repeat 0, fold 0 "
         "(saved benchmark folds); train_gt.csv never opened (guard on open()). Median of "
         f"{reps} repetitions, n_jobs {args.n_jobs}, no other job running. PRISMA input for EPO: {len(cols)} bands "
         "(winner water-band set and the 15 zero bands removed).", "", md_table(Tt), "",
         f"Feature construction for one fold (wet copies, EPO, augmentation, projection, PCA blocks): "
         f"{feat:.2f} s; in-fold k selection: {T_sel:.0f} s (feature side "
         f"{T['in-fold k selection, feature side (16 k pairs x 3 inner splits)']:.1f} s + 96 cheap ExtraTrees fits of "
         f"{t_sel_fit:.2f} s each, timed on synthetic data of the inner-fold shape).", "",
         "Label-free description of the simulated moisture differences D (fold 0, 3 copies per plot, k = k_p = k_s):",
         "", md_table(En), "",
         f"ExtraTrees fit-time ratio, 4x rows (3 augmented copies with repeated labels) vs 1x, synthetic data of "
         f"the fold's shape ({n} x {p}, 300 trees, max_features None): {r_aug:.2f}.", "",
         f"In-fold winner fit time from saved units (v0.4 conformal full and inner fits, 3 workers x n_jobs 6): "
         f"mean {t_w:.0f} s, range {F[F.source.str.startswith('v0.4') & (F.unit != 'split')].t_fit.min():.0f}–"
         f"{F[F.source.str.startswith('v0.4') & (F.unit != 'split')].t_fit.max():.0f} s (saved_fit_times.csv). "
         f"Assumed per model fit: winner {t_w:.0f} s; EPO + augmentation {c_epo_aug:.0f} s; EPO only {c_epo:.0f} s; "
         f"augmentation only {c_aug:.0f} s. Wall clock assumes {workers} claiming workers at n_jobs 6, as in v0.4 / "
         "v0.5 (fit times above were measured under that load).", "", md_table(fmt), "",
         "Totals (hours):", "", md_table(tot.round(1).reset_index()), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"feature_seconds": feat, "select_seconds": T_sel, "r_aug": r_aug, "t_winner": t_w,
            "energy": energy, "totals_h": tot.round(2).to_dict()}


# ============================================================================ PILOT (re-estimate, no new timing)
def check_pilot(args, out):
    """Pilot time from the numbers measured by the newest TIMING run (no new timing). --pilot-plan v1: candidate +
    comparator + 3 baseline refits (run 20261109_161842); v2 (default, selection rule of draft A2.5): the three
    E4 variant-2 fits (EPO + augmentation, EPO only, augmentation only) + comparator + 3 baseline refits."""
    run = newest(PREP / CHECKS["TIMING"])
    r = json.loads((run / "meta.json").read_text(encoding="utf-8"))["result"]
    t_w, r_aug = r["t_winner"], r["r_aug"]
    c_cand = r_aug * t_w + r["select_seconds"] + r["feature_seconds"]
    c_epo = t_w + r["select_seconds"] + r["feature_seconds"]
    c_aug = r_aug * t_w + r["feature_seconds"]
    variants = [("EPO + augmentation, in-fold k (candidate)", 5, c_cand, "required")]
    if args.pilot_plan == "v2":
        variants = [("variant: EPO + augmentation, in-fold k", 5, c_cand, "required"),
                    ("variant: EPO only, in-fold k", 5, c_epo, "required"),
                    ("variant: augmentation only", 5, c_aug, "required")]
    rows = variants + [
            ("winner without zero bands (comparator)", 5, t_w, "required; 0 if reused from the zero-band ablation"),
            ("winner + CLR (refit; held-out moisture predictions; claim wording)", 5, t_w, "required"),
            ("winner + SG first derivative (refit)", 5, t_w, "required"),
            ("winner with zero bands (refit)", 5, t_w, "required")]
    P = pd.DataFrame(rows, columns=["model", "fits", "seconds_per_fit", "status"])
    P["single_stream_h"] = P.fits * P.seconds_per_fit / 3600
    P[f"wall_h_{args.workers}_workers"] = P.single_stream_h / args.workers
    P.to_csv(out / "pilot_estimate.csv", index=False)
    tot = P[["single_stream_h", f"wall_h_{args.workers}_workers"]].sum()
    reuse = P[P.model.str.contains("comparator")].iloc[0][["single_stream_h", f"wall_h_{args.workers}_workers"]]
    fmt = P.copy()
    fmt["seconds_per_fit"] = fmt.seconds_per_fit.round(0).astype(int)
    for c in ("single_stream_h", f"wall_h_{args.workers}_workers"):
        fmt[c] = fmt[c].map(lambda v: f"{v:.1f}")
    L = [f"## C. Pilot time (plan {args.pilot_plan}), with the required baseline refits", "",
         f"From the TIMING run {run.relative_to(ROOT).as_posix()} (no new timing): in-fold winner fit {t_w:.0f} s; "
         f"augmentation ratio {r_aug:.2f}; in-fold k selection {r['select_seconds']:.0f} s; feature construction "
         f"{r['feature_seconds']:.1f} s. Repeat 0, 5 folds" + ("; ablations run in the full run" if args.pilot_plan == "v1"
         else "; all three E4 variant-2 fits") + f". Wall "
         f"clock assumes {args.workers} claiming workers at n_jobs 6. Predictions under the moisture test models add "
         "seconds per unit (not counted).", "", md_table(fmt), "",
         f"Total: {tot.iloc[0]:.1f} h single stream, {tot.iloc[1]:.1f} h wall clock; after the zero-band ablation "
         f"(comparator reused): {tot.iloc[0] - reuse.iloc[0]:.1f} h / {tot.iloc[1] - reuse.iloc[1]:.1f} h.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"plan": args.pilot_plan, "total_h": float(tot.iloc[0]), "wall_h": float(tot.iloc[1]),
            "wall_h_after_ablation": float(tot.iloc[1] - reuse.iloc[1]), "timing_run": run.name}


# ============================================================================ KM (held-out moisture test (b) levels)
def check_km(args, out):
    """Sadeghi et al. 2015 Kubelka-Munk model (simulate.km_wet): four w levels such that the median relative drop
    at the PRISMA band nearest 2200 nm over the training plots equals MARMIT m1-m4 (same code path as Task 7 / C3).
    Inputs only (cached plot means; train_gt.csv never opened)."""
    from hv2bench import simulate as S
    from hv2bench.data import load_wavelengths
    with LabelGuard() as guard:
        with np.load(ROOT / "data/features/hv2bench/train_features.npz") as z:
            P, M = z["patch_prisma"].astype(float), z["masked_s2"].astype(float)
        wl = load_wavelengths(ROOT / "data/HYPERVIEW2")
    assert not guard.seen
    wp, ws = wl["prisma"], wl["s2"]
    Pc, Mc = np.clip(P, 0, None), np.clip(M, 0, None)
    near = lambda w, x: int(np.argmin(np.abs(w - x)))  # noqa: E731
    bp = {x: near(wp, x) for x in (550, 1650, 2200)}
    bs = {x: near(ws, x) for x in (560, 1610, 2190)}
    ref = bp[2200]
    ok = Pc[:, ref] > 0
    drop = lambda W, D, j, m: float(np.median(1 - W[m, j] / D[m, j]))  # noqa: E731
    rows, levels = [], {}
    for name, L, e in S.MOISTURE_LEVELS[1:5]:
        Wm_p, Wm_s = S.marmit(Pc, wp, L, e), S.marmit(Mc, ws, L, e)
        target = drop(Wm_p, Pc, ref, ok)
        w = S.km_solve_w(Pc[ok], wp, ref, target)
        Wk_p, Wk_s = S.km_wet(Pc, wp, w), S.km_wet(Mc, ws, w)
        levels[name] = w
        rec = {"level": name, "MARMIT (L mm, ε)": f"({L}, {e})", "w (cm)": f"{w:.6f}"}
        for x, j in bp.items():
            rec[f"PRISMA {wp[j]:.1f} nm: KM"] = f"{100 * drop(Wk_p, Pc, j, Pc[:, j] > 0):.1f} %"
            rec[f"PRISMA {wp[j]:.1f} nm: MARMIT"] = f"{100 * drop(Wm_p, Pc, j, Pc[:, j] > 0):.1f} %"
        for x, j in bs.items():
            rec[f"S2 {ws[j]:.0f} nm: KM"] = f"{100 * drop(Wk_s, Mc, j, Mc[:, j] > 0):.1f} %"
            rec[f"S2 {ws[j]:.0f} nm: MARMIT"] = f"{100 * drop(Wm_s, Mc, j, Mc[:, j] > 0):.1f} %"
        rec["check |KM − target| at 2200"] = f"{abs(drop(Wk_p, Pc, ref, ok) - target):.1e}"
        rows.append(rec)
    T = pd.DataFrame(rows)
    T.to_csv(out / "km_levels.csv", index=False)
    (out / "km_levels.json").write_text(json.dumps({"w_cm": levels, "ref_band": ref, "ref_nm": float(wp[ref]),
                                                    "n_plots": int(ok.sum())}, indent=2), encoding="utf-8")
    L_ = ["## C. Held-out moisture test (b): Kubelka–Munk levels", "",
          f"Sadeghi et al. (2015) Kubelka–Munk model, σ ≈ 1 form (simulate.km_wet): r_wet = r_d + α_w(λ)·w. w chosen "
          f"so that the median relative drop 1 − R_wet/R_dry at PRISMA {wp[ref]:.1f} nm over the {int(ok.sum())} "
          "training plots (whole-patch PRISMA mean) equals MARMIT m1–m4 through the Task 7 code path. MARMIT sets "
          "only this severity; the spectral shape comes from the Kubelka–Munk model and α_w. Inputs only "
          "(cached plot means; train_gt.csv never opened). Medians over plots; S2 = soil-pixel mean.", "",
          md_table(T, floatfmt=".5f"), ""]
    (out / "table.md").write_text("\n".join(L_), encoding="utf-8")
    return {"w_cm": levels}


# ============================================================================ summary
def summary(args):
    order = ["A1", "A2", "A3", "TESTS", "TIMING", "PILOT", "KM"]
    git = V053.git_info()
    L = ["# hv2bench v0.6 preparation: results", "",
         f"hv2bench {__version__}, git {git['git_hash']}. No regression model was fitted on the real training "
         "labels: Part A uses saved predictions and training-fold means; Part C uses synthetic data and, for timing, "
         "the real inputs without labels. Each check folder holds one sub-folder per run; the newest is used.", "",
         "Part B (draft amendment prereg-v1-a2): reports/prereg-v1-a2_DRAFT_v0.6.md (not committed, not tagged).", ""]
    for c in order:
        run = newest(PREP / CHECKS[c])
        if run is None:
            L += [f"## {c}: no run found", ""]
            continue
        L += [(run / "table.md").read_text(encoding="utf-8").rstrip(), "",
              f"Output: {CHECKS[c]}/{run.name}/.", ""]
    (PREP / "prep_summary.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {PREP / 'prep_summary.md'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", choices=list(CHECKS) + ["summary"], required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--n-jobs", type=int, default=6)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--pilot-plan", choices=["v1", "v2"], default="v2")
    args = ap.parse_args()
    if args.check == "summary":
        return summary(args)
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} exists and is not empty: every run needs a new folder")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    git = V053.git_info()
    fn = {"A1": check_a("A1"), "A2": check_a("A2"), "A3": check_a("A3"), "TESTS": check_tests,
          "TIMING": check_timing, "PILOT": check_pilot, "KM": check_km}[args.check]
    res = fn(args, out)
    (out / "meta.json").write_text(json.dumps({"args": vars(args), "version": __version__, **git,
                                               "seconds": round(time.time() - t0, 1), "result": res}, indent=2,
                                              default=str), encoding="utf-8")
    (out / "run_summary.txt").write_text(f"{args.check}: " + json.dumps(res, default=str)[:400], encoding="utf-8")
    print((out / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
