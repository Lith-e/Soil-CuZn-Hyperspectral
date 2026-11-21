"""Write one tar.gz of the tables and predictions under results/ and runs/ (no fitted models), for an off-machine copy.

Included: .csv .tsv .md .json .tex (tables, records), .npz .npy .parquet (predictions), and .txt files up to MAX_TXT bytes
(run logs and summaries). Excluded: fitted models (.joblib, .pkl), figures, larger .txt files; every excluded .txt is
listed. PREREGISTRATION.md and docs/HANDOFF.md are added. Sources are only read; an existing archive is never overwritten.

The archive is written to <name>.part and renamed when complete. Check: the archive is re-read from disk and each
member's SHA-256 is compared with the hash of the source taken while it was added.

Files derived from the Lobell_2002 database (used with permission: non-commercial research, do not redistribute) are
listed in <name>.lobell_derived.txt so the owner can decide where the archive may be stored.

    python scripts/backup_archive.py --dest D:/Backup_Path/offsite/hv2bench_20261121_tables_predictions.tar.gz --out <dir>
"""
import argparse
import hashlib
import json
import os
import tarfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEEP_EXT = {".csv", ".tsv", ".md", ".json", ".tex", ".npz", ".npy", ".parquet"}
MAX_TXT = 5_000_000
EXTRA_FILES = ("PREREGISTRATION.md", "docs/HANDOFF.md")
LOBELL_NAME_PARTS = ("transfer_factors", "v3_index_values", "a_fit_per_spectrum", "spectra_plot")
LOBELL_DIR_PARTS = ("lob_units", "lob_cal_units")
CHUNK = 8 << 20


class HashingReader:
    def __init__(self, f):
        self.f, self.h = f, hashlib.sha256()

    def read(self, n=-1):
        b = self.f.read(n)
        self.h.update(b)
        return b


def sha_of(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(CHUNK):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    dest, out = Path(a.dest), Path(a.out)
    if dest.exists():
        raise SystemExit(f"STOP: {dest} exists; not overwritten")
    dest.parent.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    own = out.resolve().parent
    files, skipped_txt = [ROOT / r for r in EXTRA_FILES], []
    for top in ("results", "runs"):
        for p in sorted((ROOT / top).rglob("*")):
            if not p.is_file() or own in p.resolve().parents:
                continue
            e = p.suffix.lower()
            if e == ".txt":
                if p.stat().st_size <= MAX_TXT:
                    files.append(p)
                else:
                    skipped_txt.append(p.relative_to(ROOT).as_posix())
            elif e in KEEP_EXT:
                files.append(p)

    t0, hashes = time.time(), {}
    tmp = dest.with_name(dest.name + ".part")
    with tarfile.open(tmp, "w:gz", compresslevel=6) as tar:
        for i, p in enumerate(files):
            rel = p.relative_to(ROOT).as_posix()
            info = tar.gettarinfo(str(p), arcname=rel)
            with open(p, "rb") as f:
                r = HashingReader(f)
                tar.addfile(info, r)
            hashes[rel] = r.h.hexdigest()
            if (i + 1) % 1000 == 0:
                print(f"added {i + 1}/{len(files)} ({(time.time() - t0) / 60:.1f} min)", flush=True)

    bad, seen = [], set()
    with tarfile.open(tmp, "r:gz") as tar:
        for m in tar:
            if not m.isfile():
                continue
            h = hashlib.sha256()
            fo = tar.extractfile(m)
            while b := fo.read(CHUNK):
                h.update(b)
            seen.add(m.name)
            if hashes.get(m.name) != h.hexdigest():
                bad.append(m.name)
    missing = sorted(set(hashes) - seen)
    if bad or missing:
        raise SystemExit(f"STOP: archive check failed: {len(bad)} differ, {len(missing)} missing; left at {tmp}")
    os.replace(tmp, dest)
    digest = sha_of(dest)
    Path(str(dest) + ".sha256").write_text(f"{digest}  {dest.name}\n", encoding="utf-8", newline="\n")
    (out / "archive_contents.sha256").write_text("".join(f"{hashes[r]}  {r}\n" for r in sorted(hashes)), encoding="utf-8",
                                                 newline="\n")
    lob = sorted(r for r in hashes if any(s in Path(r).name for s in LOBELL_NAME_PARTS)
                 or any(s in Path(r).parts for s in LOBELL_DIR_PARTS))
    Path(str(dest) + ".lobell_derived.txt").write_text(
        "Files in this archive derived from the Lobell_2002 database (permission: non-commercial research, do not "
        "redistribute):\n" + "".join(r + "\n" for r in lob), encoding="utf-8", newline="\n")
    summ = dict(archive=str(dest), bytes=dest.stat().st_size, gb=round(dest.stat().st_size / 1e9, 3), sha256=digest,
                members=len(hashes), members_checked=len(seen), mismatches=0, lobell_derived_members=len(lob),
                excluded_large_txt=skipped_txt, minutes=round((time.time() - t0) / 60, 1))
    (out / "archive_summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    msg = (f"archive: {len(hashes)} files, {summ['gb']} GB, sha256 {digest}; read-back mismatches 0; "
           f"{len(lob)} Lobell-derived files listed; {len(skipped_txt)} large .txt excluded; {dest}")
    (out / "run_summary.txt").write_text(msg, encoding="utf-8")
    print(msg, flush=True)


if __name__ == "__main__":
    main()
