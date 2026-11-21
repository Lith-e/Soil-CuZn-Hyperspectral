"""Incremental backup against an earlier SHA-256 manifest (copies only; never deletes or edits a source or an old backup).

Scope, as scripts/backup_outputs.py: every file under results/ and runs/, PREREGISTRATION.md; plus docs/HANDOFF.md.
Fitted models (.joblib, .pkl) are included only with --models.

A source file is copied to <dest>/<relative path> when its SHA-256 differs from the base manifest or it is not listed
there. Comparison is by content hash, not size, because backup_outputs.py would miss a same-size edit and would overwrite
the old copy of a changed file. The base backup folder is only read.

Resume: source hashes are cached in <dest>/.source_hashes.tsv (keyed on path, size, mtime) and each finished copy is
appended to <dest>/MANIFEST.sha256.partial. A file at <dest> that the partial manifest does not list stops the run.

Outputs in <dest>: MANIFEST.sha256 (files copied by this run) and MANIFEST_combined.sha256 (every file in scope now, the
state of the project at this backup). With --verify every copy is re-read and compared.

    python scripts/backup_incremental.py --base D:/Backup_Path/hv2bench_20261118/MANIFEST.sha256 \
        --dest D:/Backup_Path/hv2bench_20261121_incr --models --verify --out <run folder>/results
"""
import argparse
import hashlib
import json
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_EXT = {".joblib", ".pkl"}
EXTRA_FILES = ("PREREGISTRATION.md", "docs/HANDOFF.md")
CHUNK = 8 << 20


def sha_of(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(CHUNK):
            h.update(b)
    return h.hexdigest()


def read_manifest(p):
    out = {}
    for line in Path(p).read_text(encoding="utf-8").splitlines():
        h, rel = line.split("  ", 1)
        out[rel] = h
    return out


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
    ap.add_argument("--base", required=True, help="manifest of the previous backup (read only)")
    ap.add_argument("--dest", required=True)
    ap.add_argument("--models", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    dest, out = Path(a.dest), Path(a.out)
    if dest.resolve() == Path(a.base).resolve().parent:
        raise SystemExit("STOP: --dest is the base backup folder; the old backup must stay unchanged")
    dest.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    base = read_manifest(a.base)

    own = out.resolve().parent  # this run's own folder is still being written: not copied
    files, n_models_skipped = [ROOT / r for r in EXTRA_FILES], 0
    for top in ("results", "runs"):
        for p in sorted((ROOT / top).rglob("*")):
            if not p.is_file() or own in p.resolve().parents:
                continue
            if p.suffix.lower() in MODEL_EXT and not a.models:
                n_models_skipped += 1
                continue
            files.append(p)

    cache_path = dest / ".source_hashes.tsv"
    cache = {}
    if cache_path.exists():
        for line in cache_path.read_text(encoding="utf-8").splitlines():
            rel, size, mtime, h = line.split("\t")
            cache[(rel, int(size), int(mtime))] = h
    part = dest / "MANIFEST.sha256.partial"
    done = read_manifest(part) if part.exists() else {}

    t0, current, copied_bytes, n_new, n_changed = time.time(), {}, 0, 0, 0
    with open(cache_path, "a", encoding="utf-8", newline="\n") as cf, open(part, "a", encoding="utf-8", newline="\n") as man:
        for i, src in enumerate(files):
            rel = src.relative_to(ROOT).as_posix()
            st = src.stat()
            key = (rel, st.st_size, st.st_mtime_ns)
            h = cache.get(key)
            if h is None:
                h = sha_of(src)
                cf.write(f"{rel}\t{st.st_size}\t{st.st_mtime_ns}\t{h}\n")
                cf.flush()
            current[rel] = h
            if (i + 1) % 1000 == 0:
                print(f"checked {i + 1}/{len(files)} ({(time.time() - t0) / 60:.1f} min)", flush=True)
            if base.get(rel) == h:
                continue
            dst = dest / rel
            if done.get(rel) == h and dst.exists() and dst.stat().st_size == st.st_size:
                continue
            if dst.exists():
                raise SystemExit(f"STOP: {dst} exists with other content; not overwritten")
            got = copy_hash(src, dst)
            if got != h:
                dst.unlink()
                raise SystemExit(f"STOP: {rel} changed while being copied ({h} then {got})")
            man.write(f"{h}  {rel}\n")
            man.flush()
            done[rel] = h
            copied_bytes += st.st_size
            n_changed += rel in base
            n_new += rel not in base

    to_keep = {r: h for r, h in current.items() if base.get(r) != h}
    (dest / "MANIFEST.sha256").write_text("".join(f"{to_keep[r]}  {r}\n" for r in sorted(to_keep)), encoding="utf-8",
                                          newline="\n")
    (dest / "MANIFEST_combined.sha256").write_text("".join(f"{current[r]}  {r}\n" for r in sorted(current)),
                                                   encoding="utf-8", newline="\n")
    bad = []
    if a.verify:
        for r in sorted(to_keep):
            if not (dest / r).exists() or sha_of(dest / r) != to_keep[r]:
                bad.append(r)
    missing_from_source = sorted(set(base) - set(current) - ({r for r in base if Path(r).suffix.lower() in MODEL_EXT}
                                                             if not a.models else set()))
    total = sum((dest / r).stat().st_size for r in to_keep)
    models_in_incr = [r for r in to_keep if Path(r).suffix.lower() in MODEL_EXT]
    summ = dict(base=str(a.base), dest=str(dest), manifest=str(dest / "MANIFEST.sha256"),
                manifest_combined=str(dest / "MANIFEST_combined.sha256"), files_in_scope=len(current),
                files_in_increment=len(to_keep), bytes_in_increment=total, gb_in_increment=round(total / 1e9, 3),
                copied_this_run=n_new + n_changed, new_files=sum(r not in base for r in to_keep),
                changed_files=sorted(r for r in to_keep if r in base), models_copied=bool(a.models),
                model_files_in_increment=len(models_in_incr), model_files_skipped=n_models_skipped,
                verified=bool(a.verify), verify_mismatches=bad, in_base_but_not_in_source=missing_from_source,
                minutes=round((time.time() - t0) / 60, 1))
    (out / "backup_summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    msg = (f"incremental backup: {len(to_keep)} files, {total / 1e9:.2f} GB to {dest} ({len(summ['changed_files'])} changed, "
           f"{summ['new_files']} new, {len(models_in_incr)} models); {len(current)} files in scope; "
           f"verify {'mismatches ' + str(len(bad)) if a.verify else 'not run'}; "
           f"in base but gone from source {len(missing_from_source)}")
    (out / "run_summary.txt").write_text(msg, encoding="utf-8")
    print(msg, flush=True)
    if bad:
        raise SystemExit(f"STOP: {len(bad)} copies differ from the manifest")


if __name__ == "__main__":
    main()
