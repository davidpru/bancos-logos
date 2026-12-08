#!/usr/bin/env python3
"""Download official logos from Wikimedia Commons (stdlib only).

scripts/wikimedia.json maps a `marca` value from bancos.json to a
Commons file name. Each file is saved as logos/<name>.<original extension>,
any older logos/<name>.* is removed and bancos.json is updated to point at it.

Wikimedia throttles anonymous downloads hard (HTTP 429). The script stops at
the first 429; run it again later and it resumes where it left off.

Usage: python3 scripts/fetch_wikimedia.py
"""
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "bancos-logo-fetcher/1.0"}


def commons_url(name):
    name = name.replace(" ", "_")
    name = name[0].upper() + name[1:]
    h = hashlib.md5(name.encode()).hexdigest()
    return f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{urllib.parse.quote(name)}"


def relink():
    """Point every bank at the logo file that actually exists (or null)."""
    path = ROOT / "bancos.json"
    banks = json.loads(path.read_text(encoding="utf-8"))
    for b in banks:
        found = sorted((ROOT / "logos").glob(b["marca"] + ".*"), key=lambda p: p.suffix != ".svg")
        b["logo"] = f"logos/{found[0].name}" if found else None
    path.write_text(json.dumps(banks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    mapping = json.loads((ROOT / "scripts" / "wikimedia.json").read_text(encoding="utf-8"))
    logos = ROOT / "logos"
    logos.mkdir(exist_ok=True)
    pending = 0
    for stem, commons_name in sorted(mapping.items()):
        dest = logos / f"{stem}.{commons_name.rsplit('.', 1)[1].lower()}"
        if dest.exists():
            continue
        try:
            req = urllib.request.Request(commons_url(commons_name), headers=UA)
            data = urllib.request.urlopen(req, timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code == 429:
                pending = sum(1 for s, n in mapping.items()
                              if not (logos / f"{s}.{n.rsplit('.', 1)[1].lower()}").exists())
                print(f"Rate limited by Wikimedia (retry after {e.headers.get('Retry-After', '?')}s). "
                      f"{pending} logos pending; run again later.")
                break
            print(f"FAIL {stem}: HTTP {e.code}")
            continue
        if data.lstrip()[:15].lower().startswith((b"<!doctype html", b"<html")):
            print(f"FAIL {stem}: got an HTML error page instead of the file")
            continue
        for old in logos.glob(stem + ".*"):
            old.unlink()
        dest.write_bytes(data)
        print(f"ok   {dest.name}")
        time.sleep(20)
    relink()
    return 1 if pending else 0


if __name__ == "__main__":
    sys.exit(main())
