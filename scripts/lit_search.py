"""Gentle literature search on arXiv + Crossref + DBLP, with a cache (CLAUDE.md rules 1, 3, 4, 7).

    .venv\\Scripts\\python.exe scripts\\lit_search.py queries.txt [--per-query 8]

Sources
- arXiv API     : preprints (cs.LG / eess.IV / cs.CV)
- Crossref API  : journal + proceedings papers with DOIs (IEEE, Elsevier, MDPI, Springer ...)
- DBLP API      : computer-science / AI conference and journal index (AAAI, IJCAI, NeurIPS, ECAI ...)
History: Semantic Scholar's keyless API returned HTTP 429 on nearly every call, and OpenAlex answered
with Retry-After ≈ 14 h (daily quota), both on 2026-10-21, so they are not used.

Politeness
- One request at a time; >=3.5 s between calls, batches of 5 with a 10 s pause in between.
- 429/5xx: honour Retry-After up to MAX_WAIT; if a source asks for longer, it is skipped for the
  rest of the run instead of being hammered.
- Every successful response is cached in reports/lit_cache/<source>_<slug>.json and never refetched.
Output: reports/lit_cache/_results.md and a logged run folder via runlog.Run.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import Run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "reports" / "lit_cache"
UA = {"User-Agent": "TEEP-research-literature-check/1.0 (low-rate academic use)"}
DELAY, BATCH, BATCH_PAUSE, MAX_WAIT = 3.5, 5, 10.0, 300
_calls = 0
_blocked: set[str] = set()


class SourceBlocked(Exception):
    pass


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:120]


def polite_get(source: str, url: str, params: dict) -> requests.Response:
    global _calls
    if source in _blocked:
        raise SourceBlocked(source)
    if _calls:
        time.sleep(BATCH_PAUSE if _calls % BATCH == 0 else DELAY)
    _calls += 1
    for attempt in range(5):
        r = requests.get(url, params=params, headers=UA, timeout=60)
        if r.status_code in (429, 500, 502, 503, 504):
            wait = float(r.headers.get("Retry-After", 0) or 0) or min(120, 5 * 2 ** attempt)
            if wait > MAX_WAIT:
                _blocked.add(source)
                print(f"    {source}: {r.status_code}, asks to wait {wait:.0f}s -> skipping source this run", flush=True)
                raise SourceBlocked(source)
            print(f"    {source}: {r.status_code} -> waiting {wait:.0f}s", flush=True)
            time.sleep(wait)
            continue
        return r
    _blocked.add(source)
    raise SourceBlocked(source)


def arxiv(q: str, n: int) -> list[dict]:
    terms = " AND ".join(f'all:"{w.strip()}"' for w in q.split("|"))
    r = polite_get("arxiv", "https://export.arxiv.org/api/query",
                   {"search_query": terms, "start": 0, "max_results": n, "sortBy": "relevance"})
    ns = {"a": "http://www.w3.org/2005/Atom"}
    out = []
    for e in ET.fromstring(r.text).findall("a:entry", ns):
        out.append({"title": " ".join(e.findtext("a:title", "", ns).split()),
                    "year": e.findtext("a:published", "", ns)[:4], "venue": "arXiv",
                    "url": e.findtext("a:id", "", ns),
                    "authors": ", ".join(a.findtext("a:name", "", ns) for a in e.findall("a:author", ns)[:3])})
    return out


def crossref(q: str, n: int) -> list[dict]:
    r = polite_get("crossref", "https://api.crossref.org/works",
                   {"query.bibliographic": q.replace("|", " "), "rows": n,
                    "select": "DOI,title,issued,container-title,author,is-referenced-by-count,type"})
    if r.status_code != 200:
        return [{"error": f"HTTP {r.status_code}: {r.text[:200]}"}]
    out = []
    for p in r.json()["message"]["items"]:
        yr = (p.get("issued", {}).get("date-parts") or [[None]])[0][0]
        out.append({"title": (p.get("title") or [""])[0], "year": yr,
                    "venue": (p.get("container-title") or [""])[0], "cites": p.get("is-referenced-by-count"),
                    "doi": p.get("DOI"),
                    "authors": ", ".join(f"{a.get('given', '')} {a.get('family', '')}".strip()
                                         for a in (p.get("author") or [])[:3])})
    return out


def dblp(q: str, n: int) -> list[dict]:
    r = polite_get("dblp", "https://dblp.org/search/publ/api",
                   {"q": q.replace("|", " "), "h": n, "format": "json"})
    if r.status_code != 200:
        return [{"error": f"HTTP {r.status_code}: {r.text[:200]}"}]
    hits = r.json().get("result", {}).get("hits", {}).get("hit", []) or []
    out = []
    for h in hits:
        i = h.get("info", {})
        au = (i.get("authors") or {}).get("author", [])
        au = au if isinstance(au, list) else [au]
        out.append({"title": i.get("title"), "year": i.get("year"), "venue": i.get("venue"),
                    "doi": i.get("doi"), "url": i.get("ee"),
                    "authors": ", ".join(a.get("text", "") for a in au[:3])})
    return out


# DBLP's API now answers with a JavaScript bot check (HTTP 202, run 20261021_180702), so it is off by
# default; check DBLP manually in a browser (or with scripts/web_check.py) when needed.
SOURCES = [("arxiv", arxiv), ("crossref", crossref)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("queries")
    ap.add_argument("--per-query", type=int, default=8)
    a = ap.parse_args()
    queries = [l.strip() for l in Path(a.queries).read_text(encoding="utf-8").splitlines()
               if l.strip() and not l.startswith("#")]
    CACHE.mkdir(parents=True, exist_ok=True)
    with Run("lit_search", config={**vars(a), "n_queries": len(queries)}, purpose="Novelty check: prior work") as run:
        results = {}
        for q in queries:
            results[q] = {}
            for name, fn in SOURCES:
                path = CACHE / f"{name}_{slug(q)}.json"
                if path.exists():
                    hits = json.loads(path.read_text(encoding="utf-8"))
                else:
                    try:
                        hits = fn(q, a.per_query)
                    except SourceBlocked:
                        hits = [{"error": "source skipped (rate limit)"}]
                    except Exception as e:  # noqa: BLE001
                        hits = [{"error": repr(e)}]
                    if not (hits and "error" in hits[0]):
                        path.write_text(json.dumps(hits, indent=1), encoding="utf-8")
                results[q][name] = hits
                print(f"[{name}] {q}: {len(hits)} hits", flush=True)
        lines = ["# Literature search results", "", f"Run: {run.dir.name}", ""]
        for q, src in results.items():
            lines.append(f"## {q}")
            for name, hits in src.items():
                for h in hits:
                    if "error" in h:
                        lines.append(f"- ({name}) ERROR {h['error']}")
                        continue
                    ref = (h.get("doi") and f"doi:{h['doi']}") or h.get("url") or ""
                    cites = f", cites {h['cites']}" if h.get("cites") is not None else ""
                    lines.append(f"- ({name}) **{h['title']}**, {h.get('authors', '')} "
                                 f"({h.get('year')}, {h.get('venue', '')}{cites}) {ref}")
            lines.append("")
        (CACHE / "_results.md").write_text("\n".join(lines), encoding="utf-8")
        run.save_json("results.json", results)
        run.summary = f"{len(queries)} queries, {_calls} HTTP calls, blocked: {sorted(_blocked) or 'none'}"


if __name__ == "__main__":
    main()
