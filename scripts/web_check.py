"""Fetch web pages with Playwright/Chromium, gently, with a cache (CLAUDE.md rules 3, 4, 7).

    .venv\\Scripts\\python.exe scripts\\web_check.py URL [URL ...] [--delay 3] [--refresh]

- Pages are fetched one at a time, with a pause between requests (default 3 s).
- Rendered text is saved to reports/web_cache/<slug>.txt along with the final URL and fetch time;
  cached pages are not fetched again unless --refresh is given.
"""
from __future__ import annotations

import argparse
import re
import time
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright

CACHE = Path(__file__).resolve().parents[1] / "reports" / "web_cache"


def slug(url: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", url.split("://", 1)[-1]).strip("_")[:150]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--delay", type=float, default=3.0)
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--links", action="store_true", help="also save the page's links")
    a = ap.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    todo = [u for u in a.urls if a.refresh or not (CACHE / f"{slug(u)}.txt").exists()]
    for u in set(a.urls) - set(todo):
        print(f"cached: {u} -> {CACHE / (slug(u) + '.txt')}")
    if not todo:
        return
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(user_agent="Mozilla/5.0 (research audit; low-rate)")
        for i, u in enumerate(todo):
            if i:
                time.sleep(a.delay)
            try:
                resp = page.goto(u, wait_until="networkidle", timeout=45000)
                text = page.inner_text("body")
                status = resp.status if resp else None
                links = ""
                if a.links:
                    hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.innerText.trim() + ' | ' + e.href)")
                    links = "\n\n=== LINKS ===\n" + "\n".join(sorted(set(hrefs)))
            except Exception as e:  # keep going; record the failure
                text, status, links = f"FETCH ERROR: {e!r}", None, ""
            out = CACHE / f"{slug(u)}.txt"
            out.write_text(f"URL: {u}\nFINAL_URL: {page.url}\nSTATUS: {status}\n"
                           f"FETCHED: {datetime.now().isoformat(timespec='seconds')}\n\n{text}{links}",
                           encoding="utf-8")
            print(f"[{status}] {u} -> {out} ({len(text)} chars)")
        browser.close()


if __name__ == "__main__":
    main()
