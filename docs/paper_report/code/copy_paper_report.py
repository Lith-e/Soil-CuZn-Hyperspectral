"""Copy docs/paper_report/ (outside the scope of scripts/backup_incremental.py) to D:/Backup_Path with a SHA-256 manifest and
read-back verification. Never overwrites: stops if the destination folder already exists."""
import argparse
import hashlib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
ap = argparse.ArgumentParser()
ap.add_argument("--dest", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
src, dest = ROOT / "docs/paper_report", Path(a.dest)
if dest.exists():
    raise SystemExit(f"STOP: {dest} exists")
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rows, bad = [], 0
for p in sorted(x for x in src.rglob("*") if x.is_file()):
    r = p.relative_to(ROOT).as_posix()
    q = dest / r
    q.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, q)
    h, h2 = sha(p), sha(q)
    bad += h != h2
    rows.append(f"{h}  {r}")
(dest / "MANIFEST.sha256").write_text("\n".join(rows) + "\n", encoding="utf-8")
Path(a.out).mkdir(parents=True, exist_ok=True)
summary = f"paper_report copy: {len(rows)} files to {dest}; read-back mismatches {bad}"
(Path(a.out) / "run_summary.txt").write_text(summary + "\n", encoding="utf-8")
print(summary)
if bad:
    raise SystemExit(1)
