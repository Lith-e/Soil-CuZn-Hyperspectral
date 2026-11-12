"""A3.5 / A2.9: download the official Sentinel-2 spectral response functions (one file), gently and resumably.

    .venv\\Scripts\\python.exe -I scripts\\download_s2_srf.py

File: "COPE-GSEG-EOPG-TN-15-0007 - Sentinel-2 Spectral Response Functions 2024 - 4.0.xlsx" (ESA; version 4.0), listed
on SentiWiki "S2 Documents", https://sentiwiki.copernicus.eu/web/s2-documents (listing cached 2026-11-11 in
reports/web_cache/sentiwiki_copernicus_eu_web_s2_documents.txt). Use: only to bring laboratory spectra to the S2
bands (PREREGISTRATION.md A3.2 V3, A3.5, A3.6). SentiWiki terms as read on 2026-11-11: non-commercial use, download
and copy allowed, no redistribution -> the file stays in data/Sentinel2_SRF/raw/ (git-ignored) and is never committed.

The page needs JavaScript, so the link is read once with Playwright/Chromium and saved to
reports/web_cache/sentiwiki_copernicus_eu_web_s2_documents_links.txt (not fetched again if that file exists). The
file itself is fetched with one plain request; a complete file on disk is not fetched again. The script does not
open the workbook: it records its name, size and SHA-256 (data/Sentinel2_SRF/MANIFEST.json and runs/RUNS.md).
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import ROOT, Run  # noqa: E402

PAGE = "https://sentiwiki.copernicus.eu/web/s2-documents"
NAME = "COPE-GSEG-EOPG-TN-15-0007 - Sentinel-2 Spectral Response Functions 2024 - 4.0.xlsx"
VERSION = "4.0 (COPE-GSEG-EOPG-TN-15-0007, 2024)"
LINKS = ROOT / "reports" / "web_cache" / "sentiwiki_copernicus_eu_web_s2_documents_links.txt"
BASE = ROOT / "data" / "Sentinel2_SRF"
OUT = BASE / "raw"
UA = "Mozilla/5.0 (research audit; low-rate)"


def page_links():
    if not LINKS.exists():
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(user_agent=UA)
            resp = page.goto(PAGE, wait_until="networkidle", timeout=60000)
            hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.innerText.trim() + ' | ' + e.href)")
            browser.close()
        LINKS.write_text(f"URL: {PAGE}\nSTATUS: {resp.status if resp else None}\n"
                         f"FETCHED: {datetime.now().isoformat(timespec='seconds')}\n\n" + "\n".join(sorted(set(hrefs))),
                         encoding="utf-8")
        time.sleep(3.0)
    return [ln.split(" | ", 1) for ln in LINKS.read_text(encoding="utf-8").splitlines() if " | " in ln]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with Run("download_s2_srf", config={"page": PAGE, "name": NAME, "version": VERSION, "out": str(OUT)},
             purpose="A3.5 / A2.9: official Sentinel-2 spectral response functions (ESA, COPE-GSEG-EOPG-TN-15-0007 "
                     "v4.0) for the S2-like resampling of laboratory spectra; not committed or redistributed") as run:
        want = urllib.parse.quote(NAME)
        cands = [(t, h) for t, h in page_links()
                 if NAME in t or want in h or NAME.replace(" ", "%20") in h or NAME.replace(" ", "+") in h]
        if not cands:
            near = [f"{t} | {h}" for t, h in page_links() if "pectral" in t or "pectral" in h]
            raise RuntimeError("link not found on the page; spectral-response links seen:\n" + "\n".join(near))
        url = cands[0][1]
        print(f"link: {cands[0][0]} | {url}", flush=True)
        dest = OUT / NAME
        if dest.exists() and dest.stat().st_size > 0:
            print(f"already on disk ({dest.stat().st_size} bytes), not fetched again")
        else:
            part = dest.with_suffix(dest.suffix + ".part")
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=180) as r, open(part, "wb") as f:
                n, ctype = r.headers.get("Content-Length"), r.headers.get("Content-Type")
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            if n and part.stat().st_size != int(n):
                raise RuntimeError(f"{part.stat().st_size} of {n} bytes")
            with open(part, "rb") as f:
                magic = f.read(4)
            if magic != b"PK\x03\x04":   # an .xlsx is a zip container; anything else is an error page
                raise RuntimeError(f"not an xlsx file (Content-Type {ctype}, first bytes {magic!r}); left as {part}")
            part.replace(dest)
        h = hashlib.sha256(dest.read_bytes()).hexdigest()
        rec = {"name": NAME, "version": VERSION, "page": PAGE, "url": url, "bytes": dest.stat().st_size, "sha256": h,
               "downloaded": datetime.now().isoformat(timespec="seconds"),
               "terms": "SentiWiki terms as read on 2026-11-11: non-commercial use, no redistribution"}
        (BASE / "MANIFEST.json").write_text(json.dumps(rec, indent=1))
        run.save_json("metrics.json", rec)
        run.summary = (f"{NAME}: version {VERSION}, {rec['bytes'] / 1e6:.2f} MB, SHA-256 {h}; source {url}; downloaded "
                       f"{datetime.now():%Y-%m-%d}; kept in data/Sentinel2_SRF/raw (git-ignored), not redistributed")
        print(run.summary)


if __name__ == "__main__":
    main()
