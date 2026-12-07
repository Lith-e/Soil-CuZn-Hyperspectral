"""v0.15-a9run backup: copy results/v0.15/a9/ (predictions, fits, logs, smoke, analysis, report), results/v0.15/a9run/,
the v15_a9 run folders of this block (from 20261207_145806 on), docs/a9/, PREREGISTRATION.md, docs/HANDOFF.md and
runs/RUNS.md to a NEW backup folder, with a SHA-256 manifest and read-back
verification. Never overwrites: stops if the destination exists. (Adapted from scripts/backup_a9reg_v15.py.)

    python scripts/backup_a9run_v15.py --dest D:/Backup_Path/hv2bench_20261207_a9run \
        --base-manifest D:/Backup_Path/hv2bench_20261207_a9reg/MANIFEST_combined.sha256 --out <run results folder>

MANIFEST.sha256 = the files copied here. MANIFEST_combined.sha256 = the base combined manifest (earlier backup on the same disk,
left untouched) with these files added or replaced, so the combined manifest is updated without editing an old file.
Read-back: every copied file is hashed again from the destination; the written manifests are re-read and compared.
"""
import argparse
import hashlib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--dest", required=True)
ap.add_argument("--base-manifest", required=True)
ap.add_argument("--block", default="results/v0.15/a9")
ap.add_argument("--out", required=True)
a = ap.parse_args()
dest = Path(a.dest)
if dest.exists():
    raise SystemExit(f"STOP: {dest} exists; never overwritten")
base = Path(a.base_manifest)
if not base.exists():
    raise SystemExit(f"STOP: base manifest {base} not found")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


files = sorted(x for x in (ROOT / a.block).rglob("*") if x.is_file())
for rd in sorted(d for d in (ROOT / "runs").glob("*_v15_a9_*") if d.name >= "20261207_145806"):
    files += sorted(x for x in rd.rglob("*") if x.is_file())
files += sorted(x for x in (ROOT / "results/v0.15/a9run").rglob("*") if x.is_file())
files += sorted(x for x in (ROOT / "docs/a9").rglob("*") if x.is_file())
files += [ROOT / "PREREGISTRATION.md", ROOT / "docs/HANDOFF.md", ROOT / "runs/RUNS.md"]
new, bad = {}, 0
for p in files:
    r = p.relative_to(ROOT).as_posix()
    q = dest / r
    q.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, q)
    h = sha(p)
    new[r] = h
for r, h in new.items():                      # read-back from the destination
    bad += sha(dest / r) != h
man = "".join(f"{h}  {r}\n" for r, h in new.items())
(dest / "MANIFEST.sha256").write_text(man, encoding="utf-8", newline="\n")
comb = {}
for ln in base.read_text(encoding="utf-8").splitlines():
    if ln.strip():
        h, r = ln.split("  ", 1)
        comb[r] = h
n_base = len(comb)
replaced = sum(r in comb for r in new)
comb.update(new)
(dest / "MANIFEST_combined.sha256").write_text("".join(f"{h}  {r}\n" for r, h in comb.items()), encoding="utf-8",
                                               newline="\n")
# re-read both manifests from disk
m1 = (dest / "MANIFEST.sha256").read_text(encoding="utf-8") == man
m2 = dict(ln.split("  ", 1)[::-1] for ln in (dest / "MANIFEST_combined.sha256").read_text(encoding="utf-8").splitlines())
m2_ok = len(m2) == len(comb) and all(m2.get(r) == h for r, h in new.items())
size = sum((dest / r).stat().st_size for r in new)
Path(a.out).mkdir(parents=True, exist_ok=True)
summary = (f"a9run backup: {len(new)} files, {size / 1e6:.1f} MB to {dest}; read-back mismatches {bad}; MANIFEST ok {m1}; "
           f"MANIFEST_combined {len(comb)} entries (base {n_base} from {base}, {len(new) - replaced} added, {replaced} replaced), "
           f"re-read ok {m2_ok}")
(Path(a.out) / "run_summary.txt").write_text(summary + "\n", encoding="utf-8")
print(summary)
if bad or not m1 or not m2_ok:
    raise SystemExit(1)
