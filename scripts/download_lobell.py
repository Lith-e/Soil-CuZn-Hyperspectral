"""A3.5: download the Lobell_2002 soil-spectra database from the official MARMIT repository, gently and resumably.

    .venv\\Scripts\\python.exe -I scripts\\download_lobell.py

Source: https://pss-gitlab.math.univ-paris-diderot.fr/marmit/marmit (GitLab project 99), folder
marmit/databases/Lobell_2002, at the commit that `master` points to when the script first runs (the commit id is
stored and reused on restart). Permission: personal communication, S. Jacquemoud, 10 Nov 2026 (PREREGISTRATION.md
A3.5); non-commercial research use; cite Bablet et al. 2018, Dupiau et al. 2022 and Lobell & Asner 2002; the data
are NOT committed or redistributed (data/ is git-ignored).

Files go to data/Lobell_2002/raw/ (never edited). The script only copies bytes: it does not parse any file. One
request at a time, 1 s between requests and 3 s more after every 5; back-off on errors and Retry-After. A file
already on disk whose git blob id matches the repository tree is not fetched again. Every file is checked against
its git blob id; SHA-256 of every file goes to data/Lobell_2002/MANIFEST.json.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import ROOT, Run  # noqa: E402

WEB = "https://pss-gitlab.math.univ-paris-diderot.fr/marmit/marmit"
API = "https://pss-gitlab.math.univ-paris-diderot.fr/api/v4/projects/99"
FOLDER = "marmit/databases/Lobell_2002"
REF = "master"
BASE = ROOT / "data" / "Lobell_2002"
OUT = BASE / "raw"
UA = {"User-Agent": "research-data-download/0.1 (low-rate)", "Accept-Encoding": "identity"}
N_REQ = 0


def _get(url, timeout=120):
    """One GET with pacing (<= 5 requests per batch, pauses between), back-off and Retry-After."""
    global N_REQ
    if N_REQ:
        time.sleep(1.0 + (3.0 if N_REQ % 5 == 0 else 0.0))
    N_REQ += 1
    wait = 5.0
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read(), dict(r.headers)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 5:
                raise
            ra = e.headers.get("Retry-After")
            w = float(ra) if ra and ra.isdigit() else wait
            print(f"  HTTP {e.code}; retry in {w:.0f} s", flush=True)
            time.sleep(w)
            wait *= 2
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt == 5:
                raise
            print(f"  error {e!r}; retry in {wait:.0f} s", flush=True)
            time.sleep(wait)
            wait *= 2


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with Run("download_lobell", config={"web": WEB, "api": API, "folder": FOLDER, "ref": REF, "out": str(OUT)},
             purpose="A3.5: Lobell_2002 soil spectra from the MARMIT repository (permission: pers. comm. S. Jacquemoud, "
                     "10 Nov 2026); bytes only, nothing parsed, not committed or redistributed") as run:
        pin = BASE / "source_commit.json"
        if pin.exists():
            commit = json.loads(pin.read_text())
        else:
            body, _ = _get(f"{API}/repository/commits/{REF}")
            c = json.loads(body)
            commit = {"id": c["id"], "committed_date": c.get("committed_date"), "title": c.get("title")}
            pin.write_text(json.dumps(commit, indent=1))
        print(f"repository commit {commit['id']} ({commit.get('committed_date')})", flush=True)
        tree_file = BASE / "tree.json"
        if tree_file.exists():
            tree = json.loads(tree_file.read_text())
        else:
            tree, page = [], "1"
            while page:
                q = urllib.parse.urlencode({"path": FOLDER, "recursive": "true", "per_page": 100, "page": page,
                                            "ref": commit["id"]})
                body, hdr = _get(f"{API}/repository/tree?{q}")
                tree += json.loads(body)
                page = {k.lower(): v for k, v in hdr.items()}.get("x-next-page", "")
            tree_file.write_text(json.dumps(tree, indent=1))
        blobs = [t for t in tree if t["type"] == "blob"]
        print(f"{len(blobs)} files in {FOLDER}", flush=True)
        man = BASE / "MANIFEST.json"
        rec = json.loads(man.read_text()) if man.exists() else {"files": {}}
        rec |= {"source": WEB, "folder": FOLDER, "commit": commit, "downloaded": datetime.now().isoformat(timespec="seconds")}
        fetched = skipped = 0
        for t in blobs:
            rel = t["path"][len(FOLDER) + 1:]
            dest = OUT / rel
            url = f"{API}/repository/files/{urllib.parse.quote(t['path'], safe='')}/raw?ref={commit['id']}"
            if dest.exists() and blob_id(dest.read_bytes()) == t["id"]:
                skipped += 1
            else:
                data, _ = _get(url)
                if blob_id(data) != t["id"]:
                    raise RuntimeError(f"{rel}: git blob id mismatch (got {blob_id(data)}, tree says {t['id']})")
                dest.parent.mkdir(parents=True, exist_ok=True)
                part = dest.with_suffix(dest.suffix + ".part")
                part.write_bytes(data)
                part.replace(dest)
                fetched += 1
                print(f"{rel}: {len(data)} bytes", flush=True)
            data = dest.read_bytes()
            rec["files"][rel] = {"url": url, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                                 "git_blob_id": t["id"]}
            man.write_text(json.dumps(rec, indent=1))  # written after each file (resumable record)
        lines = "".join(f"{v['sha256']}  {k}\n" for k, v in sorted(rec["files"].items()))
        rec["sha256_of_file_list"] = hashlib.sha256(lines.encode()).hexdigest()
        man.write_text(json.dumps(rec, indent=1))
        total = sum(v["bytes"] for v in rec["files"].values())
        top = {k: v["sha256"] for k, v in rec["files"].items() if "/" not in k}
        run.save_json("metrics.json", rec | {"fetched": fetched, "skipped": skipped, "requests": N_REQ})
        run.summary = (f"{len(rec['files'])} files, {total / 1e6:.2f} MB ({fetched} fetched, {skipped} already on disk); "
                       f"source {WEB} folder {FOLDER}, commit {commit['id'][:12]} ({str(commit.get('committed_date'))[:10]}); "
                       f"downloaded {datetime.now():%Y-%m-%d}; every file matches its git blob id; SHA-256 "
                       + "; ".join(f"{k} {v}" for k, v in top.items())
                       + f"; SHA-256 of the sorted per-file list {rec['sha256_of_file_list']} (data/Lobell_2002/MANIFEST.json)")
        print(run.summary)


if __name__ == "__main__":
    main()
