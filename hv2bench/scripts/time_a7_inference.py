"""Timing only (no analysis, no label, nothing saved but the timings): cost of the A7 pre-step (PREREGISTRATION.md,
Amendment A7, A7.1; tag prereg-v1-a7).

Loads one saved inner model of B (default r0 f0 inner0), predicts N calibration plots (default 100) with the full
output of the pre-step (prediction, target-space value and per-tree SD: conformal.base_outputs) on one Lobell
transfer copy (s1v5), repeated --reps times, and reports seconds per prediction. Also a P0-style reload check on the
same N as-observed plots (max |difference| to the saved raw_cal <= 1e-12 mg/kg; reported, not a stop here).
Projection of P0 + P1 + P2 for 4 workers from the prediction counts of A7.1:
  P0 = sum over the 15 outer folds of the training-fold size (each plot once per outer fold)
  P1 = 16 × P0 (4 soils × 4 levels)
  P2 = 5 inner models × (sum over the 15 outer folds of the test-fold size) × 21 inputs × 19 copies
plus one model load per inner model and stage (75 × 3).

    python hv2bench/scripts/time_a7_inference.py --out <folder> [--n 100 --reps 3 --workers 4]
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
import analysis_v08_a3b as AB  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from run_conformal import load_unit  # noqa: E402

ROOT = A.ROOT


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--unit", default="B__r0f0__inner0")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--backend", default="threading")
    a = ap.parse_args()
    import joblib
    from joblib import parallel_config
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    b = load_bundle(ROOT / "data/HYPERVIEW2", "train", cache_dir=ROOT / "data/features/hv2bench")
    folds = repeated_folds(make_groups(b.y, b.patch["prisma"]), 5, 3, 0)
    U = load_unit(ROOT / "results/v0.8/a3/units" / f"{a.unit}.npz")
    idx = U["cal"][:a.n]
    t = time.perf_counter()
    model = joblib.load(ROOT / "results/v0.8/a3/models" / f"{a.unit}.joblib")
    t_load = time.perf_counter() - t
    Lb = AB.lob_setup(b)
    nb = AB.transfer_bundle(b, *Lb["factors"]["s1v5"])
    with parallel_config(backend=a.backend):
        o = C.base_outputs(model, b, idx)                       # warm-up and P0-style check
        d0 = max(float(np.abs(o[t_]["raw"] - U[f"{t_}__raw_cal"][:a.n]).max()) for t_ in A.EL)
        times = []
        for _ in range(a.reps):
            t = time.perf_counter()
            C.base_outputs(model, nb, idx)
            times.append(time.perf_counter() - t)
    per = float(np.median(times)) / a.n
    n_train = sum(int((folds[r] != f).sum()) for r in range(3) for f in range(5))
    n_test = sum(int((folds[r] == f).sum()) for r in range(3) for f in range(5))
    counts = {"P0": n_train, "P1": 16 * n_train, "P2": A.INNER_K * n_test * 21 * 19}
    total_pred = sum(counts.values())
    loads = 75 * 3
    serial_s = total_pred * per + loads * t_load
    res = dict(unit=a.unit, n=a.n, reps=a.reps, batch_seconds=times, seconds_per_prediction=per,
               model_load_seconds=t_load, model_n_jobs=int(getattr(model, "n_jobs", -1) or -1), backend=a.backend,
               p0_check_max_abs_diff_mgkg=d0, p0_check_le_1e12=bool(d0 <= 1e-12), counts=counts,
               total_predictions=total_pred, model_loads=loads, serial_hours=serial_s / 3600, workers=a.workers,
               projected_wall_hours=serial_s / a.workers / 3600,
               projected_wall_hours_by_stage={k: (v * per + 75 * t_load) / a.workers / 3600 for k, v in counts.items()},
               caveat="per-prediction time from batches of n rows on one process; the real units predict ~300-375 rows "
                      "per call, and 4 workers share 24 cores, so the wall time is an estimate")
    (out / "timing.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    msg = (f"A7 timing: {per:.4f} s per prediction (batch {a.n}, median of {a.reps}), model load {t_load:.1f} s; "
           f"P0 {counts['P0']:,}, P1 {counts['P1']:,}, P2 {counts['P2']:,} predictions; projected wall "
           f"{res['projected_wall_hours']:.1f} h with {a.workers} workers (P2 {res['projected_wall_hours_by_stage']['P2']:.1f} h); "
           f"P0 check on {a.n} plots {d0:.1e} mg/kg")
    (out / "run_summary.txt").write_text(msg, encoding="utf-8")
    print(json.dumps(res, indent=1))
    print(msg)


if __name__ == "__main__":
    main()
