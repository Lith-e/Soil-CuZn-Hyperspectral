"""v0.4 Task 4: download OSSL v1.2 VisNIR spectra and the harmonised soil-lab table (resumable).

    .venv\\Scripts\\python.exe scripts\\download_ossl.py

URLs are the ones listed on the official OSSL manual page https://docs.soilspectroscopy.org/db-access.html
(fetched 2026-11-04, cached in reports/web_cache/docs_soilspectroscopy_org_db_access_html.txt).
Files go to data/OSSL/raw/. A finished file (size equal to Content-Length) is never fetched again; a
partial file resumes with an HTTP Range request. One file at a time, 3 s between requests, back-off on errors.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import ROOT, Run  # noqa: E402

BASE = "https://storage.googleapis.com/soilspec4gg-public/"
FILES = ["ossl_soillab_L1_v1.2.csv.gz", "ossl_visnir_L0_v1.2.csv.gz"]
OUT = ROOT / "data" / "OSSL" / "raw"
UA = {"User-Agent": "hv2bench-ossl-download/0.1 (research; low-rate)"}


def remote_size(url):
    with urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers=UA), timeout=60) as r:
        return int(r.headers["Content-Length"])


def fetch(url, dest: Path, size: int, tries=6):
    part = dest.with_suffix(dest.suffix + ".part")
    wait = 5.0
    for _ in range(tries):
        have = part.stat().st_size if part.exists() else 0
        if have >= size:
            break
        req = urllib.request.Request(url, headers=UA | ({"Range": f"bytes={have}-"} if have else {}))
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(part, "ab" if have else "wb") as f:
                if have and r.status != 206:
                    raise RuntimeError(f"server ignored Range (status {r.status})")
                while chunk := r.read(1 << 20):
                    f.write(chunk)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            ra = getattr(e, "headers", None) and e.headers.get("Retry-After")
            print(f"  error {e!r}; retry in {ra or wait} s", flush=True)
            time.sleep(float(ra) if ra and str(ra).isdigit() else wait)
            wait *= 2
    if part.stat().st_size != size:
        raise RuntimeError(f"{dest.name}: {part.stat().st_size} of {size} bytes after {tries} tries")
    part.replace(dest)


def sha256(p: Path):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--files", nargs="+", default=FILES,
                    help="file names from the official list (default: the two v0.4 files)")
    ap.add_argument("--purpose", default="v0.4 Task 4: OSSL v1.2 VisNIR L0 spectra + soil-lab L1 table")
    a = ap.parse_args()
    files = a.files
    OUT.mkdir(parents=True, exist_ok=True)
    with Run("download_ossl", config={"files": files, "base": BASE, "out": str(OUT),
                                      "source_page": "https://docs.soilspectroscopy.org/db-access.html"},
             purpose=a.purpose) as run:
        man = OUT / "MANIFEST.json"
        rec = json.loads(man.read_text()) if man.exists() else {}  # keep entries of files not fetched now
        for i, name in enumerate(files):
            if i:
                time.sleep(3)
            url, dest = BASE + name, OUT / name
            size = remote_size(url)
            if dest.exists() and dest.stat().st_size == size:
                print(f"{name}: already complete ({size} bytes), skipped")
            else:
                t0 = time.time()
                fetch(url, dest, size)
                print(f"{name}: {size / 1e6:.1f} MB in {time.time() - t0:.0f} s")
            rec[name] = {"url": url, "bytes": size, "sha256": sha256(dest)}
        (OUT / "MANIFEST.json").write_text(json.dumps(rec, indent=1))
        run.save_json("metrics.json", rec)
        run.summary = ", ".join(f"{k} {rec[k]['bytes'] / 1e6:.1f} MB" for k in files)


if __name__ == "__main__":
    main()
