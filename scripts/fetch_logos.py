#!/usr/bin/env python3
"""Download fallback icons for banks in bancos.json without a logo (stdlib only).

For each `marca` with no file in logos/, tries in order:
  1. the apple-touch-icon / largest PNG icon declared on the bank's home page
  2. Google's favicon service for the bank's domain
Only PNG images at least MIN_SIZE px wide are kept, as logos/<marca>.png.
Check the result by eye: sites of merged banks redirect to the acquirer.

Usage: python3 scripts/fetch_logos.py
"""
import json
import re
import struct
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIN_SIZE = 32
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
                    "(KHTML, like Gecko) Version/17.0 Safari/605.1.15"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read(5_000_000), r.geturl()


def png_width(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n" or len(data) < 24:
        return 0
    return struct.unpack(">I", data[16:20])[0]


def site_icons(domain):
    """Icon URLs declared in the home page, best candidates first."""
    html, base = get(f"https://{domain}/")
    html = html.decode("utf-8", "ignore")
    found = []
    for tag in re.findall(r"<link\b[^>]*>", html, re.I):
        rel = re.search(r'rel=["\']?([^"\'>]+)', tag, re.I)
        href = re.search(r'href=["\']?([^"\'\s>]+)', tag, re.I)
        if not rel or not href or "icon" not in rel.group(1).lower():
            continue
        size = re.search(r'sizes=["\']?(\d+)', tag, re.I)
        score = int(size.group(1)) if size else 0
        if "apple" in rel.group(1).lower():
            score += 1000
        found.append((score, urllib.parse.urljoin(base, href.group(1).replace("&amp;", "&"))))
    return [u for _, u in sorted(found, reverse=True)]


def fetch(domain):
    candidates = []
    hosts = [domain] if domain.startswith("www.") else [domain, "www." + domain]
    for host in hosts:
        try:
            candidates += site_icons(host)
            break
        except Exception:
            pass
    for host in hosts:
        candidates.append(
            "https://t3.gstatic.com/faviconV2?client=SOCIAL&type=FAVICON"
            f"&fallback_opts=TYPE,SIZE,URL&url=https://{host}&size=256"
        )
    candidates.append(f"https://icons.duckduckgo.com/ip3/{domain}.ico")
    for url in candidates:
        try:
            data, _ = get(url)
        except Exception:
            continue
        if png_width(data) >= MIN_SIZE:
            return data
    return None


def main():
    banks = json.loads((ROOT / "bancos.json").read_text(encoding="utf-8"))
    todo = {}
    for b in banks:
        if not list((ROOT / "logos").glob(b["marca"] + ".*")):
            todo.setdefault(f"logos/{b['marca']}.png", b["web"])
    (ROOT / "logos").mkdir(exist_ok=True)

    def work(item):
        logo, domain = item
        data = fetch(domain)
        if data:
            (ROOT / logo).write_bytes(data)
        return logo, domain, bool(data)

    failed = []
    with ThreadPoolExecutor(12) as pool:
        for logo, domain, ok in pool.map(work, todo.items()):
            print(("ok   " if ok else "FAIL ") + f"{logo}  ({domain})")
            if not ok:
                failed.append(logo)
    print(f"\n{len(todo) - len(failed)} downloaded, {len(failed)} failed")
    from fetch_wikimedia import relink
    relink()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
