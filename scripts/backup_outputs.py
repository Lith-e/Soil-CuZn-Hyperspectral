"""Resumable backup of the project's outputs with a SHA-256 manifest (copies only; never deletes or edits a source).

Copies, keeping relative paths, into <dest>/:
  - every file under results/ and runs/ except fitted models (.joblib, .pkl): predictions (.npz, .npy, .parquet),
    tables (.csv, .json, .md, .txt), figures, logs; this includes runs/RUNS.md
  - PREREGISTRATION.md
  - with --models: the fitted models (.joblib, .pkl) under results/ and runs/, copied last
Each file is hashed while it is read (one pass over the source) and its line "sha256  relative/path" is appended to
<dest>/MANIFEST.sha256.partial at once, so an interrupted backup resumes: a file already listed there whose copy has
the recorded size is skipped. At the end the manifest is written sorted to <dest>/MANIFEST.sha256 (sha256sum format)
and, with --verify, every copy is re-read and its hash compared with the manifest. Existing files at <dest> that are
not in the partial manifest are never overwritten: the script stops.

    python scripts/backup_outputs.py --dest D:/Backup_Path/hv2bench_20261118 --models --verify --out <run folder>
"""
import argparse
import hashlib
import json
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_EXT = {".joblib", ".pkl"}
CHUNK = 8 << 20


def sha_of(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(CHUNK):
            h.update(b)
    return h.hexdigest()


def copy_hash(src, dst):
    h = hashlib.sha256()
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    with open(src, "rb") as fi, open(tmp, "wb") as fo:
        while b := fi.read(CHUNK):
            h.update(b)
            fo.write(b)
    os.replace(tmp, dst)
    st = src.stat()
    os.utime(dst, ns=(st.st_atime_ns, st.st_mtime_ns))
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", required=True)
    ap.add_argument("--models", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    dest, out = Path(a.dest), Path(a.out)
    dest.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    files = [ROOT / "PREREGISTRATION.md"]
    models = []
    own = out.resolve().parent  # this backup's own run folder (still being written): not copied
    for top in ("results", "runs"):
        for p in sorted((ROOT / top).rglob("*")):
            if p.is_file() and own not in p.resolve().parents:
                (models if p.suffix.lower() in MODEL_EXT else files).append(p)
    todo = files + (models if a.models else [])
    part = dest / "MANIFEST.sha256.partial"
    done = {}
    if part.exists():
        for line in part.read_text(encoding="utf-8").splitlines():
            h, rel = line.split("  ", 1)
            done[rel] = h
    t0, n_new, b_new = time.time(), 0, 0
    with open(part, "a", encoding="utf-8", newline="\n") as man:
        for i, src in enumerate(todo):
            rel = src.relative_to(ROOT).as_posix()
            dst = dest / rel
            size = src.stat().st_size
            if rel in done and dst.exists() and dst.stat().st_size == size:
                continue
            if dst.exists() and rel not in done:
                raise SystemExit(f"STOP: {dst} exists but is not in the partial manifest; not overwritten")
            h = copy_hash(src, dst)
            man.write(f"{h}  {rel}\n")
            man.flush()
            done[rel] = h
            n_new += 1
            b_new += size
            if n_new % 200 == 0 or size > 1e9:
                print(f"{i + 1}/{len(todo)} copied {n_new} new ({b_new / 1e9:.1f} GB, {(time.time() - t0) / 60:.1f} min): {rel}",
                      flush=True)
    rels = [p.relative_to(ROOT).as_posix() for p in todo]
    man_path = dest / "MANIFEST.sha256"
    man_path.write_text("".join(f"{done[r]}  {r}\n" for r in sorted(rels)), encoding="utf-8", newline="\n")
    bad = []
    if a.verify:
        for j, r in enumerate(sorted(rels)):
            if sha_of(dest / r) != done[r]:
                bad.append(r)
            if (j + 1) % 1000 == 0:
                print(f"verified {j + 1}/{len(rels)}", flush=True)
    tot = sum((dest / r).stat().st_size for r in rels)
    summ = dict(dest=str(dest), manifest=str(man_path), files=len(rels), bytes=tot, gb=round(tot / 1e9, 2),
                model_files=len(models) if a.models else 0, models_copied=bool(a.models),
                model_gb=round(sum(m.stat().st_size for m in models) / 1e9, 2) if a.models else 0,
                new_this_run=n_new, verified=bool(a.verify), verify_mismatches=bad,
                minutes=round((time.time() - t0) / 60, 1))
    (out / "backup_summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    msg = (f"backup: {len(rels)} files, {tot / 1e9:.1f} GB to {dest}; models copied {a.models}; "
           f"verify {'mismatches ' + str(len(bad)) if a.verify else 'not run'}; manifest {man_path}")
    (out / "run_summary.txt").write_text(msg, encoding="utf-8")
    print(msg)
    if bad:
        raise SystemExit(f"STOP: {len(bad)} copies differ from the manifest")


if __name__ == "__main__":
    main()
