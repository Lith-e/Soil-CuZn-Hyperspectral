"""Resumable, verified HYPERVIEW2 downloader (CLAUDE.md rules 4 and 7).

    .venv\\Scripts\\python.exe scripts\\download_hyperview2.py [--workers 4] [--verify-only]

Why not just `eotdl datasets get`? The official client (eotdl/datasets/stage.py) refuses to run if
the folder exists, re-downloads everything with --force, stops the whole job on one failed file,
and writes files in place (a crash can leave a half-written file).

This script:
- reads the file list, SHA-1 checksums and sizes from data/HYPERVIEW2/catalog.v2.parquet
- skips files that are already present with the right size and SHA-1 (so it resumes)
- downloads the rest with a small worker pool (default 4), retries with exponential backoff,
  and writes to a temp file first, then renames it, so no half-written files are left behind
- reuses the EOTDL login (eotdl.auth.auth) and the same API call as the official client
  (FilesAPIRepo.stage_file_url: one API request for a presigned URL, then one storage request)
- logs progress to runs/<timestamp>_download_hyperview2/ via runlog.Run
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import Run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data" / "HYPERVIEW2"
CATALOG = DEST / "catalog.v2.parquet"


def sha1(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()


def is_ok(path: Path, size: int, checksum: str) -> bool:
    return path.exists() and path.stat().st_size == size and sha1(path) == checksum


def fetch(href: str, target: Path, size: int, checksum: str, user, retries: int = 5) -> str:
    from eotdl.repos import FilesAPIRepo
    repo = FilesAPIRepo()
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(target.suffix + ".part")
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(href, headers=repo.generate_headers(user), timeout=60)
            if r.status_code == 429:  # rate limited: honour Retry-After
                time.sleep(float(r.headers.get("Retry-After", 30)))
                continue
            data, error = repo.format_response(r)
            if error:
                raise RuntimeError(error)
            blob = requests.get(data["presigned_url"], timeout=120)
            blob.raise_for_status()
            tmp.write_bytes(blob.content)
            if tmp.stat().st_size != size or sha1(tmp) != checksum:
                raise RuntimeError("size/checksum mismatch")
            os.replace(tmp, target)  # atomic rename
            return "ok"
        except Exception as e:  # noqa: BLE001
            if attempt == retries:
                tmp.unlink(missing_ok=True)
                return f"FAILED after {retries} tries: {e!r}"
            time.sleep(min(60, 2 ** attempt))
    return "FAILED"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--verify-only", action="store_true")
    a = ap.parse_args()

    with Run("download_hyperview2", config=vars(a), purpose="Verify / resume HYPERVIEW2 download") as run:
        cat = pd.read_parquet(CATALOG)
        files = [(row.id, row.assets["asset"]) for row in cat.itertuples()]
        print(f"catalog: {len(files)} files, {sum(f[1]['size'] for f in files) / 1e6:.1f} MB")

        missing = []
        for i, (fid, asset) in enumerate(files, 1):
            if not is_ok(DEST / fid, asset["size"], asset["checksum"]):
                missing.append((fid, asset))
            if i % 2000 == 0:
                print(f"  verified {i}/{len(files)}", flush=True)
        print(f"present and verified: {len(files) - len(missing)}  missing or corrupt: {len(missing)}")
        run.save_json("missing_before.json", [m[0] for m in missing])
        if a.verify_only or not missing:
            run.summary = f"{len(files) - len(missing)}/{len(files)} files verified"
            return

        from eotdl.auth import auth
        user = auth()
        failed, t0 = [], time.time()
        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            futs = {ex.submit(fetch, asset["href"], DEST / fid, asset["size"], asset["checksum"], user): fid
                    for fid, asset in missing}
            for k, fut in enumerate(as_completed(futs), 1):
                res = fut.result()
                if res != "ok":
                    failed.append((futs[fut], res))
                    print(f"  {futs[fut]}: {res}", flush=True)
                if k % 100 == 0 or k == len(futs):
                    rate = k / (time.time() - t0)
                    print(f"  {k}/{len(futs)} done, {rate:.2f} files/s, "
                          f"~{(len(futs) - k) / rate / 60:.0f} min left", flush=True)
        run.save_json("failed.json", failed)
        run.summary = f"downloaded {len(missing) - len(failed)}, failed {len(failed)}"
        print(run.summary + ("  -> re-run this script to retry" if failed else ""))


if __name__ == "__main__":
    main()
