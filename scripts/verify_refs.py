"""Check citation DOIs against Crossref and arXiv IDs against arxiv.org (CLAUDE.md rules 1-4).

    .venv\\Scripts\\python.exe scripts\\verify_refs.py

Gentle: batches of <= 5 requests, 2.5 s between requests, 4 s between batches, cache in
reports/web_cache/refs/, never re-fetches a cached item, honours Retry-After and backs off on errors.
Prints: id | status | first author, year | title.
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "reports" / "web_cache" / "refs"
UA = "hv2bench-ref-check/0.1 (research; low-rate)"

DOIS = [
    "10.1214/20-AOS1965",                 # Barber et al. 2021, jackknife+ / CV+
    "10.1023/A:1024068626366",            # Nadeau & Bengio 2003
    "10.2134/agronj2001.931125x",         # Daughtry 2001, CAI
    "10.2136/sssaj2002.7220",             # Lobell & Asner 2002, moisture
    "10.1080/01621459.2017.1307116",      # Lei et al. 2018, split conformal / normalised scores
    "10.1093/biomet/26.4.404",            # Clopper & Pearson 1934
    "10.1080/01621459.1972.10481224",     # Winkler 1972, interval score
    "10.1021/ac60214a047",                # Savitzky & Golay 1964
    "10.1366/0003702894202201",           # Barnes et al. 1989, SNV
    "10.1029/JB089iB07p06329",            # Clark & Roush 1984, continuum removal / band depth
    "10.1007/978-3-030-01234-2_40",       # Ilg et al. 2018, AUSE
    "10.1007/s10994-013-5355-6",          # Vovk 2013, Mondrian / conditional validity
    "10.1111/j.2517-6161.1982.tb01195.x",  # Aitchison 1982, log-ratio
]
ARXIV = ["1905.03222",   # Romano et al. 2019, CQR
         "1904.06019"]   # Tibshirani et al. 2019, weighted conformal under covariate shift


def _get(url: str, tries: int = 4) -> tuple[int, bytes]:
    wait = 5.0
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 404, b""
            ra = e.headers.get("Retry-After")
            time.sleep(float(ra) if ra and ra.isdigit() else wait)
            wait *= 2
        except (urllib.error.URLError, TimeoutError):
            time.sleep(wait)
            wait *= 2
    return -1, b""


def fetch(kind: str, ident: str) -> tuple[dict, bool]:
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (re.sub(r"[^A-Za-z0-9]+", "_", f"{kind}_{ident}") + ".json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8")), False
    if kind == "doi":
        st, body = _get(f"https://api.crossref.org/works/{ident}")
        rec = {"status": st}
        if st == 200:
            m = json.loads(body)["message"]
            a = (m.get("author") or [{}])[0]
            yr = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
            rec |= {"title": (m.get("title") or [""])[0], "first_author": a.get("family", ""), "year": yr,
                    "venue": (m.get("container-title") or [""])[0]}
    else:
        st, body = _get(f"https://export.arxiv.org/abs/{ident}")
        rec = {"status": st}
        if st == 200:
            t = re.search(r'<meta name="citation_title" content="([^"]+)"', body.decode("utf-8", "replace"))
            a = re.search(r'<meta name="citation_author" content="([^"]+)"', body.decode("utf-8", "replace"))
            d = re.search(r'<meta name="citation_date" content="([^"]+)"', body.decode("utf-8", "replace"))
            rec |= {"title": t.group(1) if t else "", "first_author": a.group(1) if a else "",
                    "year": d.group(1)[:4] if d else None, "venue": "arXiv"}
    if rec["status"] in (200, 404):  # cache definite answers only
        f.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    return rec, True


def main():
    items = [("doi", d) for d in DOIS] + [("arxiv", a) for a in ARXIV]
    n_net = 0
    for kind, ident in items:
        rec, net = fetch(kind, ident)
        if net:
            n_net += 1
            time.sleep(4.0 if n_net % 5 == 0 else 2.5)
        print(f"{ident} | {rec['status']} | {rec.get('first_author', '')}, {rec.get('year')} | "
              f"{rec.get('title', '')} | {rec.get('venue', '')}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
