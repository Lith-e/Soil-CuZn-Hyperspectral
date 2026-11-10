"""v0.6 inventory 4b: download the USGS Data Series 801 tables (public domain), gently and resumably.

    .venv\\Scripts\\python.exe -I scripts\\download_ds801.py [--files NAME ...]

Source: Smith et al. (2013), U.S. Geological Survey Data Series 801, https://doi.org/10.3133/ds801; file list
from the downloads directory https://pubs.usgs.gov/ds/801/downloads/ (fetched 2026-11-10, cached in
reports/web_cache/pubs_usgs_gov_ds_801_downloads.txt).
Files go to data/USGS_DS801/raw/ (raw data, never edited). A complete file (size equal to Content-Length) is
never fetched again; a partial file resumes with an HTTP Range request. One file at a time, 3 s between
requests, back-off on errors and Retry-After. The SHA-256 of every file goes to MANIFEST.json; where the server
publishes an .md5 file, it is fetched and checked.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import ROOT, Run  # noqa: E402

BASE = "https://pubs.usgs.gov/ds/801/downloads/"
# 0-5 cm table (tab-delimited text version) and the field metadata; the .xls copy holds the same table.
FILES = ["Appendix_2b_Top5_18Sept2013.txt", "Appendix_5_Metadata.pdf", "Appendix_5_Metadata_FAQ.pdf"]
MD5 = {"Appendix_5_Metadata.pdf", "Appendix_5_Metadata_FAQ.pdf"}  # .md5 files listed in the directory
OUT = ROOT / "data" / "USGS_DS801" / "raw"
UA = {"User-Agent": "hv2bench-ds801-download/0.1 (research; low-rate)", "Accept-Encoding": "identity"}
PAUSE = 3.0


def _open(req, timeout):
    wait = 5.0
    for attempt in range(6):
        try:
            return urllib.request.urlopen(req, timeout=timeout)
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


def url_of(name):
    return BASE + urllib.parse.quote(name)


def remote_size(name):
    """Content-Length from HEAD, or None if the server does not send it (then the file is fetched whole)."""
    with _open(urllib.request.Request(url_of(name), method="HEAD", headers=UA), 60) as r:
        n = r.headers.get("Content-Length")
        return int(n) if n else None


def fetch(name, dest: Path, size: int | None):
    part = dest.with_suffix(dest.suffix + ".part")
    have = part.stat().st_size if (part.exists() and size) else 0  # no resume without a known size
    if size is None:
        with _open(urllib.request.Request(url_of(name), headers=UA), 120) as r, open(part, "wb") as f:
            n = r.headers.get("Content-Length")
            while chunk := r.read(1 << 20):
                f.write(chunk)
        if n and part.stat().st_size != int(n):
            raise RuntimeError(f"{name}: {part.stat().st_size} of {n} bytes")
        part.replace(dest)
        return part.stat().st_size if part.exists() else dest.stat().st_size
    if have < size:
        req = urllib.request.Request(url_of(name), headers=UA | ({"Range": f"bytes={have}-"} if have else {}))
        with _open(req, 120) as r, open(part, "ab" if have else "wb") as f:
            if have and r.status != 206:
                raise RuntimeError(f"server ignored Range (status {r.status}); delete {part} to restart")
            while chunk := r.read(1 << 20):
                f.write(chunk)
    if part.stat().st_size != size:
        raise RuntimeError(f"{name}: {part.stat().st_size} of {size} bytes")
    part.replace(dest)
    return size


def digest(p: Path, algo):
    h = hashlib.new(algo)
    with open(p, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--files", nargs="+", default=FILES)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with Run("download_ds801", config={"files": a.files, "base": BASE, "out": str(OUT), "pause_s": PAUSE,
                                       "doi": "https://doi.org/10.3133/ds801"},
             purpose="v0.6 inventory 4b: USGS DS 801 0-5 cm table + field metadata (public domain)") as run:
        man = OUT / "MANIFEST.json"
        rec = json.loads(man.read_text()) if man.exists() else {}
        first = True
        for name in a.files:
            dest = OUT / name
            if not first:
                time.sleep(PAUSE)
            first = False
            size = remote_size(name)
            if dest.exists() and (size is None or dest.stat().st_size == size):
                print(f"{name}: already complete ({size} bytes), skipped")
            else:
                time.sleep(PAUSE)
                t0 = time.time()
                size = fetch(name, dest, size)
                print(f"{name}: {size / 1e6:.2f} MB in {time.time() - t0:.0f} s", flush=True)
            r = {"url": url_of(name), "bytes": dest.stat().st_size, "sha256": digest(dest, "sha256")}
            if name in MD5:
                md5_dest = OUT / (name + ".md5")
                if not md5_dest.exists():
                    time.sleep(PAUSE)
                    with _open(urllib.request.Request(url_of(name + ".md5"), headers=UA), 60) as resp:
                        md5_dest.write_bytes(resp.read())
                txt = md5_dest.read_text(errors="replace").strip()
                r["md5_published"] = txt
                r["md5_match"] = digest(dest, "md5") in txt.lower()
            rec[name] = r
            man.write_text(json.dumps(rec, indent=1))  # written after each file (resumable record)
        run.save_json("metrics.json", rec)
        run.summary = "; ".join(f"{k} {rec[k]['bytes'] / 1e6:.2f} MB" + (f" md5 {'ok' if rec[k]['md5_match'] else 'MISMATCH'}"
                                                                         if "md5_match" in rec[k] else "")
                                for k in a.files)


if __name__ == "__main__":
    main()
