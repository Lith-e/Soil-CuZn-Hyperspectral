"""Read-only completeness check of the A7 pre-step outputs (run_v10_a7.py). No prediction value is summarised beyond
NaN counts; no label, no interval, no coverage.

Checks for all 75 inner models: P0 json present and passed; P1 npz with cal = the inner unit's cal and the 96 keys
{Cu,Zn}__{raw,mu,sd}_cal@lob@<16 levels> of shape (n_cal,), no NaN; P2 npz with te = the full outer test fold,
inputs (21) and copies (19) as registered, {Cu,Zn}__{raw,mu,sd} of shape (21, 19, n_te), no NaN, L/eps (3, n_te),
seed 150000 + 100 r + f; no STOP file; no leftover .tmp file; worker logs without Traceback / STOP / Error lines;
worst P0 and P2 differences; wall time from the run's status.json.

    python hv2bench/scripts/check_a7_prestep.py --pre results/v0.10/a7 --run runs/<prestep run> --out <folder>
"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import load_unit  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
A3 = ROOT / "results/v0.8/a3"
EL, KEYS = ("Cu", "Zn"), ("raw", "mu", "sd")
LEVELS = [f"s{s}v{v}" for s in (1, 2, 3, 4) for v in (5, 9, 16, 23)]
INPUTS = ["obs"] + LEVELS + ["k1", "k2", "k3", "k4"]
COPIES = ["mc0", "mc1", "mc2"] + LEVELS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pre", default="results/v0.10/a7")
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pre, run, out = Path(a.pre), Path(a.run), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    problems, p0w, p2w, rows = [], 0.0, 0.0, 0
    for r in range(3):
        for f in range(5):
            for k in range(5):
                u = f"B__r{r}f{f}__inner{k}"
                U = load_unit(A3 / "units" / f"{u}.npz")
                cal, te = U["cal"], U["te"]
                p0 = pre / "p0_checks" / f"{u}__p0.json"
                if not p0.exists():
                    problems.append(f"{u}: P0 missing")
                else:
                    j = json.loads(p0.read_text(encoding="utf-8"))
                    p0w = max(p0w, j["worst"])
                    if not j["passed"] or j["n_cal"] != len(cal):
                        problems.append(f"{u}: P0 not passed or wrong n_cal")
                p1 = pre / "lob_cal_units" / f"{u}__lobcal.npz"
                if not p1.exists():
                    problems.append(f"{u}: P1 missing")
                else:
                    z = load_unit(p1)
                    ks = [f"{t}__{q}_cal@lob@{l}" for t in EL for q in KEYS for l in LEVELS]
                    if not np.array_equal(z["cal"], cal) or json.loads(str(z["levels"])) != LEVELS:
                        problems.append(f"{u}: P1 cal or levels differ")
                    if not all(k_ in z and z[k_].shape == (len(cal),) and np.isfinite(z[k_]).all() for k_ in ks):
                        problems.append(f"{u}: P1 keys, shapes or NaN")
                p2 = pre / "test_copy_units" / f"{u}__compound.npz"
                if not p2.exists():
                    problems.append(f"{u}: P2 missing")
                else:
                    z = load_unit(p2)
                    p2w = max(p2w, float(z["lob_check_max_abs_diff"]))
                    rows += len(z["te"])
                    ok = (np.array_equal(z["te"], te) and json.loads(str(z["inputs"])) == INPUTS
                          and json.loads(str(z["copies"])) == COPIES and z["L"].shape == (3, len(te))
                          and z["eps"].shape == (3, len(te)) and int(z["test_seed"]) == 150000 + 100 * r + f
                          and all(z[f"{t}__{q}"].shape == (21, 19, len(te)) and np.isfinite(z[f"{t}__{q}"]).all()
                                  for t in EL for q in KEYS))
                    if not ok:
                        problems.append(f"{u}: P2 te, lists, shapes, seed or NaN")
                    if float(z["lob_check_max_abs_diff"]) > 1e-12:
                        problems.append(f"{u}: P2 Lobell check above 1e-12")
    if (pre / "STOP").exists():
        problems.append("STOP file present")
    tmp = [p.name for d in ("lob_cal_units", "test_copy_units", "p0_checks") for p in (pre / d / ".tmp").glob("*")
           if (pre / d / ".tmp").exists()]
    if tmp:
        problems.append(f"leftover temp files {tmp[:3]}")
    locks = [p.name for d in ("lob_cal_units", "test_copy_units", "p0_checks") if (pre / d / ".locks").exists()
             for p in (pre / d / ".locks").glob("*")]
    bad = []
    for log in sorted((run / "results").glob("*_worker*.txt")):
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            if re.search(r"Traceback|STOP|Error|Exception", line):
                bad.append(f"{log.name}: {line[:120]}")
    if bad:
        problems.append(f"{len(bad)} error lines in worker logs")
    st = json.loads((run / "status.json").read_text(encoding="utf-8"))
    res = dict(units=75, p2_test_rows=rows, worst_p0=p0w, worst_p2_lob_check=p2w, stale_locks=locks, worker_log_errors=bad,
               status=st["status"], started=st["started"], ended=st["ended"], wall_hours=st["seconds"] / 3600,
               problems=problems, complete=not problems)
    (out / "check.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    msg = (f"A7 pre-step check: {'COMPLETE' if not problems else 'PROBLEMS ' + str(len(problems))}; worst P0 {p0w:.1e}, "
           f"worst P2 {p2w:.1e}; P2 rows {rows} (= 5 x 5,628); wall {res['wall_hours']:.2f} h; stale locks {len(locks)}")
    (out / "run_summary.txt").write_text(msg, encoding="utf-8")
    print(json.dumps(res, indent=1))
    print(msg)


if __name__ == "__main__":
    main()
