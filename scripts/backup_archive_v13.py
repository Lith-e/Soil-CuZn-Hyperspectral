"""Write two tar.gz archives without fitted models: FULL (private USB only) and CLOUD-SAFE (FULL minus Lobell-derived files).

File selection is that of scripts/backup_archive.py: .csv .tsv .md .json .tex .npz .npy .parquet, .txt up to MAX_TXT, under
results/ and runs/, plus PREREGISTRATION.md and docs/HANDOFF.md. Sources are only read; an existing archive is never
overwritten; each archive is written to <name>.part and renamed after its read-back check.

Why not the old list: backup_archive.py lists Lobell-derived files by file name only and misses other outputs of Lobell
copies (docs/HANDOFF.md, section 6 item 20). Here a file is treated as Lobell-derived, deliberately over-inclusively, if
  1. it is on the earlier 192-file list (--legacy-list), or
  2. its path matches TOKENS, or
  3. its content matches TOKENS: text files in full; .npz array names and string arrays; .parquet column names and string
     values. An .npz that cannot be read without pickle counts as a hit, or
  4. it shares an output unit with a hit: the same run folder under runs/, or the same directory under results/, or
  5. it is a text file that cites an excluded file or output unit (for example as a source in meta.json), or shares an
     output unit with such a file; applied repeatedly until nothing changes.
The three shared records (PREREGISTRATION.md, docs/HANDOFF.md, runs/RUNS.md) are judged alone, and they do mention Lobell.

The CLOUD-SAFE archive is re-read from disk and every member is classified again from its archived bytes; any hit stops
the run and leaves only the .part file. Excluded paths and the reason for each go to <cloud name>.excluded.txt.

    python scripts/backup_archive_v13.py --full F.tar.gz --cloud C.tar.gz --legacy-list L.txt --out <dir> [--dry-run]
"""
import argparse
import hashlib
import io
import json
import os
import re
import tarfile
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
KEEP_EXT = {".csv", ".tsv", ".md", ".json", ".tex", ".npz", ".npy", ".parquet"}
TEXT_EXT = {".csv", ".tsv", ".md", ".json", ".tex", ".txt"}
MAX_TXT = 5_000_000
EXTRA_FILES = ("PREREGISTRATION.md", "docs/HANDOFF.md")
SINGLE_UNITS = {"PREREGISTRATION.md", "docs/HANDOFF.md", "runs/RUNS.md"}
# "lob" not preceded by a letter (so not "global"); held-out soil folds, E_Lob level names such as s3v25, copy units.
TOKENS = re.compile(r"(?<![a-z])lob|held[-_ ]?out|(?<![a-z0-9])s[1-4]v\d|test_copy_units|v3_ind|transfer_factor|a_fit_per"
                    r"|spectra_plot", re.I)
PATH_CITED = re.compile(r"(?:results|runs)[/\\]+[\w.\-/\\]+")
CHUNK = 8 << 20


def cited_paths(text):
    return {re.sub(r"[/\\]+", "/", m).rstrip("./") for m in PATH_CITED.findall(text)}


def propagate_citations(rels, reason):
    """Rule 5: a kept text file that cites an excluded file or output unit is excluded too; repeated to a fixed point."""
    texts = {r: cited_paths((ROOT / r).read_text(encoding="utf-8", errors="replace")) for r in rels
             if Path(r).suffix.lower() in TEXT_EXT and r not in SINGLE_UNITS}
    while True:
        units = {unit_of(r) for r in reason if r not in SINGLE_UNITS}
        new = {}
        for r, cited in texts.items():
            if r in reason:
                continue
            for c in cited:
                if c in reason or c in units or (Path(c).suffix and Path(c).parent.as_posix() in units):
                    new[r] = f"cites an excluded output ({c})"
                    break
        if not new:
            return
        reason.update(new)
        for r in rels:  # the rest of a newly hit output unit goes with it
            if r not in reason and r not in SINGLE_UNITS and unit_of(r) in {unit_of(x) for x in new}:
                reason[r] = f"same output unit as a hit ({unit_of(r)})"


def hit_in_arrow(table):
    if TOKENS.search(" ".join(table.column_names)):
        return "parquet column name"
    for name, col in zip(table.column_names, table.columns):
        t = col.type
        if pa.types.is_dictionary(t):
            col, t = col.cast(t.value_type), t.value_type
        if pa.types.is_string(t) or pa.types.is_large_string(t):
            for v in pc.unique(col).to_pylist():
                if v is not None and TOKENS.search(v):
                    return f"parquet value in column {name}"
    return None


def content_hit(name, data):
    """Reason string if the bytes of this file carry a Lobell token, else None."""
    e = Path(name).suffix.lower()
    if e in TEXT_EXT:
        return "text content" if TOKENS.search(data.decode("utf-8", errors="replace")) else None
    if e == ".parquet":
        return hit_in_arrow(pq.read_table(io.BytesIO(data)))
    if e == ".npz":
        try:
            with np.load(io.BytesIO(data), allow_pickle=False) as z:
                if TOKENS.search(" ".join(z.files)):
                    return "npz array name"
                for k in z.files:
                    a = z[k]
                    if a.dtype.kind in "US" and TOKENS.search(" ".join(map(str, np.unique(a)))):
                        return f"npz string array {k}"
        except ValueError:
            return "npz needs pickle (unreadable, counted as a hit)"
    return None


def unit_of(rel):
    if rel in SINGLE_UNITS:
        return rel
    parts = rel.split("/")
    return "/".join(parts[:2]) if parts[0] == "runs" and len(parts) > 2 else str(Path(rel).parent.as_posix())


def select(own):
    files, skipped = [ROOT / r for r in EXTRA_FILES], []
    for top in ("results", "runs"):
        for p in sorted((ROOT / top).rglob("*")):
            if not p.is_file() or own in p.resolve().parents:
                continue
            e = p.suffix.lower()
            if e == ".txt":
                (files if p.stat().st_size <= MAX_TXT else skipped).append(p)
            elif e in KEEP_EXT:
                files.append(p)
    return files, [p.relative_to(ROOT).as_posix() for p in skipped]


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


def write_archive(dest, rels, check_clean):
    tmp = dest.with_name(dest.name + ".part")
    hashes = {}
    with tarfile.open(tmp, "w:gz", compresslevel=6) as tar:
        for rel in rels:
            p = ROOT / rel
            info = tar.gettarinfo(str(p), arcname=rel)
            with open(p, "rb") as f:
                r = HashingReader(f)
                tar.addfile(info, r)
            hashes[rel] = r.h.hexdigest()
    bad, seen, dirty = [], set(), []
    with tarfile.open(tmp, "r:gz") as tar:
        for m in tar:
            if not m.isfile():
                continue
            data = tar.extractfile(m).read()
            seen.add(m.name)
            if hashes.get(m.name) != hashlib.sha256(data).hexdigest():
                bad.append(m.name)
            if check_clean and (TOKENS.search(m.name) or content_hit(m.name, data)):
                dirty.append(m.name)
    missing = sorted(set(hashes) - seen)
    if bad or missing or dirty:
        raise SystemExit(f"STOP: {dest.name}: {len(bad)} differ, {len(missing)} missing, {len(dirty)} Lobell hits "
                         f"{dirty[:5]}; left at {tmp}")
    os.replace(tmp, dest)
    digest = sha_of(dest)
    Path(str(dest) + ".sha256").write_text(f"{digest}  {dest.name}\n", encoding="utf-8", newline="\n")
    return dict(archive=str(dest), bytes=dest.stat().st_size, gb=round(dest.stat().st_size / 1e9, 3), sha256=digest,
                members=len(hashes), members_checked=len(seen), mismatches=0), hashes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--full", required=True)
    ap.add_argument("--cloud", required=True)
    ap.add_argument("--legacy-list", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true", help="classify and write the lists only; no archive")
    a = ap.parse_args()
    full, cloud, out = Path(a.full), Path(a.cloud), Path(a.out)
    for d in (full, cloud):
        if d.exists():
            raise SystemExit(f"STOP: {d} exists; not overwritten")
        d.parent.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    files, skipped = select(out.resolve().parent)
    rels = [p.relative_to(ROOT).as_posix() for p in files]
    legacy = [l.strip() for l in Path(a.legacy_list).read_text(encoding="utf-8").splitlines()[1:] if l.strip()]
    reason = {r: "earlier 192-file list" for r in legacy if r in set(rels)}
    legacy_gone = sorted(set(legacy) - set(rels))
    for r, p in zip(rels, files):
        if r in reason:
            continue
        if TOKENS.search(r):
            reason[r] = "path"
            continue
        why = content_hit(r, p.read_bytes())
        if why:
            reason[r] = why
    hit_units = {unit_of(r) for r in reason if r not in SINGLE_UNITS}
    for r in rels:
        if r not in reason and r not in SINGLE_UNITS and unit_of(r) in hit_units:
            reason[r] = f"same output unit as a hit ({unit_of(r)})"
    propagate_citations(rels, reason)
    keep = [r for r in rels if r not in reason]
    listing = out / "cloud_excluded.txt"
    text = ("Paths left out of the cloud-safe archive as Lobell-derived or possibly Lobell-derived (over-inclusive rule, see "
            "scripts/backup_archive_v13.py). Format: path<TAB>reason\n" + "".join(f"{r}\t{reason[r]}\n" for r in sorted(reason)))
    listing.write_text(text, encoding="utf-8", newline="\n")
    kinds = {}
    for v in reason.values():
        k = v.split(" (")[0]
        kinds[k] = kinds.get(k, 0) + 1
    summ = dict(dry_run=a.dry_run, members_full=len(rels), members_cloud=len(keep), excluded=len(reason), reasons=kinds,
                legacy_listed=len(legacy), legacy_no_longer_in_scope=legacy_gone, excluded_large_txt=skipped,
                bytes_full_uncompressed=sum((ROOT / r).stat().st_size for r in rels),
                bytes_cloud_uncompressed=sum((ROOT / r).stat().st_size for r in keep))
    if not a.dry_run:
        summ["full"], hf = write_archive(full, rels, False)
        summ["cloud"], _ = write_archive(cloud, keep, True)
        Path(str(cloud) + ".excluded.txt").write_text(text, encoding="utf-8", newline="\n")
        (out / "archive_contents_full.sha256").write_text("".join(f"{hf[r]}  {r}\n" for r in sorted(hf)), encoding="utf-8",
                                                          newline="\n")
    summ["minutes"] = round((time.time() - t0) / 60, 1)
    (out / "archive_summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    msg = (f"{'DRY RUN: ' if a.dry_run else ''}full {len(rels)} files, cloud-safe {len(keep)}, excluded {len(reason)} {kinds}")
    if not a.dry_run:
        msg += f"; full {summ['full']['gb']} GB {summ['full']['sha256']}; cloud {summ['cloud']['gb']} GB {summ['cloud']['sha256']}"
    (out / "run_summary.txt").write_text(msg, encoding="utf-8")
    print(msg, flush=True)


if __name__ == "__main__":
    main()
