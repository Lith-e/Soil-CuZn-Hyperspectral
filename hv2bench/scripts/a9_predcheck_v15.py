#!/usr/bin/env python
"""v0.15-a9run step 1: checks of the full A9 prediction run (run_v15_a9.py --out results/v0.15/a9). Reads file names,
keys, shapes, finiteness and the stored check / timing fields; no prediction value is summarised.

    python a9_predcheck_v15.py --pred results/v0.15/a9 --out <folder>

Checks: 80 unit files (75 inner + 5 full) and 80 __check.json, no STOP file, no lock or temp file left; every
as-observed check passed with worst max |difference| <= 1e-12; every file carries the fits signature; inner files
hold 107 levels x 6 keys (te@lob, shape (n_te,)) and 6 lab keys (214,); full files 6 lab keys and no level; no
non-finite value in any prediction array; worker logs without "Traceback" / "Error"; wall time from the driver's
progress log and the worker logs.
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--pred", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
pred, out = Path(a.pred), Path(a.out)
out.mkdir(parents=True, exist_ok=True)
hu = pred / "hick_units"
fits = json.loads((pred / "fits/fits.json").read_text(encoding="utf-8"))
levels = [l for l in pd.read_csv(pred / "fits/pairs.csv").query("converged").level]
inner = [f"B__r{r}f{f}__inner{k}" for r in range(3) for f in range(5) for k in range(5)]
full = [f"B__r0f{f}__full" for f in range(5)]
rows, C = [], []


def chk(name, ok, detail=""):
    C.append(dict(check=name, passed=bool(ok), detail=str(detail)))
    print(f"[{'pass' if ok else 'FAIL'}] {name} {detail}")


npz = sorted(p.stem for p in hu.glob("*.npz"))
chk("80 unit files (75 inner + 5 full), exactly the expected names", npz == sorted(inner + full), f"{len(npz)} files")
chk("80 __check.json", all((hu / f"{n}__check.json").exists() for n in inner + full))
chk("no STOP file", not (pred / "STOP").exists())
left = [p.name for d in (hu / ".locks", hu / ".tmp") if d.exists() for p in d.iterdir()]
chk("no lock or temp file left", not left, left[:3])
worst, nonfin, badkeys, sig_bad = 0.0, 0, [], []
for n in inner + full:
    c = json.loads((hu / f"{n}__check.json").read_text(encoding="utf-8"))
    worst = max(worst, c["worst"])
    with np.load(hu / f"{n}.npz") as z:
        if str(z["signature"]) != fits["signature"]:
            sig_bad.append(n)
        te_keys = [k for k in z.files if "@lob@" in k]
        lab_keys = [k for k in z.files if k.endswith("_lab") and k != "seconds_lab"]
        lv = sorted({k.split("@lob@")[1] for k in te_keys})
        n_te = len(z["te"])
        exp_lv = sorted(levels) if "inner" in n else []
        ok = (lv == exp_lv and len(te_keys) == 6 * len(exp_lv) and len(lab_keys) == 6
              and all(z[k].shape == (n_te,) for k in te_keys) and all(z[k].shape == (214,) for k in lab_keys)
              and json.loads(str(z["levels"])) == (levels if "inner" in n else []))
        if not ok:
            badkeys.append(n)
        nf = sum(int((~np.isfinite(z[k])).sum()) for k in te_keys + lab_keys)
        nonfin += nf
        rows.append(dict(unit=n, n_te=n_te, levels=len(lv), te_arrays=len(te_keys), lab_arrays=len(lab_keys),
                         nonfinite=nf, check_worst=c["worst"], check_passed=c["passed"], load_s=c["load_s"],
                         seconds=c["seconds"]))
U = pd.DataFrame(rows)
U.to_csv(out / "units.csv", index=False)
chk("as-observed reproduction: every unit passed, worst max |diff| <= 1e-12", worst <= 1e-12 and U.check_passed.all(),
    f"worst {worst:.3e}")
chk("fits signature in every file", not sig_bad, sig_bad[:3])
chk(f"keys and shapes ({len(levels)} levels x 6 keys te, 6 lab keys)", not badkeys, badkeys[:3])
chk("no non-finite value in any prediction array", nonfin == 0, f"{nonfin} non-finite")
logs = sorted((pred / "logs").glob("*.txt"))
bad_log = [p.name for p in logs if re.search(r"Traceback|Error", p.read_text(encoding="utf-8", errors="replace"))]
chk("worker / driver logs without Traceback or Error", not bad_log, bad_log)
summ = (pred / "logs/run_summary.txt").read_text(encoding="utf-8") if (pred / "logs/run_summary.txt").exists() else ""
m = re.search(r"; ([0-9.]+) h$", summ.strip())
wall_h = float(m.group(1)) if m else float("nan")
chk("driver run_summary present", bool(summ), summ)
T = pd.DataFrame(C)
T.to_csv(out / "checks.csv", index=False)
s = (f"A9 prediction-run check: {int(T.passed.sum())}/{len(T)} checks passed; {len(npz)} unit files; as-observed worst "
     f"{worst:.2e}; non-finite {nonfin}; wall {wall_h:.2f} h (driver); sum of unit seconds {U.seconds.sum() / 3600:.2f} h")
(out / "run_summary.txt").write_text(s + "\n", encoding="utf-8")
print(s)
if not T.passed.all():
    raise SystemExit(1)
