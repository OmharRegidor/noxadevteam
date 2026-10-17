#!/usr/bin/env python3
"""fonts: find free fonts for a project, and embed the real fonts in a page.

Subcommands
  catalog   list candidate fonts from Google Fonts and Fontshare, filtered and ranked.
            Both catalogs are free for commercial use (Google: OFL or Apache; Fontshare:
            ITF Free Font License). Downloaded once a day into the cache folder.
  embed     download fonts as woff2 and write @font-face CSS with the files inlined as
            base64, so a page shows the real font with no network calls.

Examples
  python3 fonts.py catalog --category sans --subset latin-ext --min-weights 4 --skip-top 20
  python3 fonts.py embed --google "Inter:400,700" --fontshare "satoshi:500,700" --out fonts.css

Standard library only. Cache: ~/.cache/noxadevteam/font-and-palette (NOXA_FONT_HOME).
"""
import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HOME = Path(os.environ.get("NOXA_FONT_HOME", Path.home() / ".cache/noxadevteam/font-and-palette"))
GOOGLE_META = "https://fonts.google.com/metadata/fonts"
FONTSHARE_LIST = "https://api.fontshare.com/v2/fonts?limit=200"
# Google serves woff2 only to browsers it recognises.
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
DAY = 24 * 3600


def fetch(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return data if binary else data.decode("utf-8")


def cached(name, url):
    HOME.mkdir(parents=True, exist_ok=True)
    path = HOME / name
    if not path.exists() or time.time() - path.stat().st_mtime > DAY:
        path.write_text(fetch(url))
    return path.read_text()


def google_fonts():
    text = cached("google.json", GOOGLE_META)
    data = json.loads(text[text.index("{"):])  # the file starts with an anti-JSON prefix
    out = []
    for f in data["familyMetadataList"]:
        if not f.get("isOpenSource", True):
            continue
        weights = sorted({int(k.rstrip("i")) for k in f["fonts"] if not k.endswith("i")})
        out.append({
            "name": f["family"],
            "source": "google",
            "category": f["category"].lower(),
            "weights": weights,
            "italic": any(k.endswith("i") for k in f["fonts"]),
            "variable": any(a["tag"] == "wght" for a in f.get("axes", [])),
            "subsets": [s for s in f.get("subsets", []) if s != "menu"],
            "popularity_rank": f.get("popularity"),
            "trending_rank": f.get("trending"),
            "added": f.get("dateAdded"),
            "license": "OFL or Apache 2.0 (free for commercial use)",
            "url": "https://fonts.google.com/specimen/" + f["family"].replace(" ", "+"),
        })
    return out


def fontshare_fonts():
    data = json.loads(cached("fontshare.json", FONTSHARE_LIST))
    out = []
    for f in data["fonts"]:
        if f.get("license_type") != "itf_ffl":
            continue
        weights = set()
        for s in f.get("styles", []):
            w = s.get("weight")
            w = w.get("weight") if isinstance(w, dict) else w
            if isinstance(w, int) and w > 0 and not s.get("is_italic"):
                weights.add(w)
        out.append({
            "name": f["name"],
            "slug": f["slug"],
            "source": "fontshare",
            "category": (f.get("category") or "").lower(),
            "weights": sorted(weights),
            "italic": any(s.get("is_italic") for s in f.get("styles", [])),
            "variable": any(s.get("is_variable") for s in f.get("styles", [])),
            "subsets": [f.get("script") or "latin"],
            "views_recent": f.get("views_recent"),
            "added": (f.get("inserted_at") or "")[:10],
            "license": "ITF Free Font License (free for commercial use)",
            "url": "https://www.fontshare.com/fonts/" + f["slug"],
        })
    return out


def cmd_catalog(a):
    fonts = []
    if a.source in ("all", "google"):
        fonts += google_fonts()
    if a.source in ("all", "fontshare"):
        fonts += fontshare_fonts()
    cat = {"sans": "sans", "serif": "serif", "display": "display", "mono": "mono",
           "handwriting": "handwriting"}.get(a.category)
    keep = []
    for f in fonts:
        if cat:
            c = f["category"]
            if cat == "serif" and "sans" in c:
                continue
            if cat not in c:
                continue
        if a.subset and f["source"] == "google" and a.subset not in f["subsets"]:
            continue
        if len(f["weights"]) < a.min_weights:
            continue
        if a.variable and not f["variable"]:
            continue
        if a.name and a.name.lower() not in f["name"].lower():
            continue
        keep.append(f)
    google = [f for f in keep if f["source"] == "google"]
    key = "trending_rank" if a.sort == "trending" else "popularity_rank"
    if a.sort == "new":
        google.sort(key=lambda f: f["added"] or "", reverse=True)
    else:
        google.sort(key=lambda f: f[key] or 10 ** 6)
        if a.sort == "popularity" and a.skip_top:
            google = google[a.skip_top:]
    share = sorted((f for f in keep if f["source"] == "fontshare"),
                   key=lambda f: -(f["views_recent"] or 0))
    for f in (google[:a.limit] + share[:a.limit]):
        print(json.dumps(f, ensure_ascii=False))
    print(f"# {len(google)} Google and {len(share)} Fontshare fonts matched; showing up to {a.limit} each",
          file=sys.stderr)


FACE = re.compile(r"(/\*\s*([\w-]+)\s*\*/\s*)?(@font-face\s*\{[^}]*\})", re.S)


def inline(block, family):
    url = re.search(r"url\(['\"]?([^'\")]+\.woff2)['\"]?\)", block)
    if not url:
        return None, 0
    src = url.group(1)
    if src.startswith("//"):
        src = "https:" + src
    data = fetch(src, binary=True)
    b64 = base64.b64encode(data).decode("ascii")
    weight = re.search(r"font-weight:\s*([\d ]+);", block).group(1).strip()
    style = (re.search(r"font-style:\s*(\w+);", block) or [None, "normal"])[1]
    rng = re.search(r"unicode-range:\s*([^;]+);", block)
    css = ("@font-face {\n  font-family: '%s';\n  font-style: %s;\n  font-weight: %s;\n"
           "  font-display: swap;\n  src: url(data:font/woff2;base64,%s) format('woff2');\n%s}\n"
           % (family, style, weight, b64, f"  unicode-range: {rng.group(1)};\n" if rng else ""))
    return css, len(data)


def parse_spec(spec):
    name, _, weights = spec.partition(":")
    weights = [w.strip() for w in (weights or "400,700").split(",") if w.strip()]
    return name.strip(), weights


def cmd_embed(a):
    subsets = set(a.subsets.split(","))
    parts, report = [], []
    for spec in a.google or []:
        name, weights = parse_spec(spec)
        q = urllib.parse.quote(name) + ":wght@" + ";".join(weights)
        css = fetch(f"https://fonts.googleapis.com/css2?family={q}&display=swap")
        size = 0
        for m in FACE.finditer(css):
            if m.group(2) and m.group(2) not in subsets:
                continue
            block, n = inline(m.group(3), name)
            if block:
                parts.append(block)
                size += n
        report.append({"family": name, "source": "google", "weights": weights, "bytes": size})
    for spec in a.fontshare or []:
        slug, weights = parse_spec(spec)
        q = "&".join("f[]=" + urllib.parse.quote(f"{slug}@{w}") for w in weights)
        css = fetch(f"https://api.fontshare.com/v2/css?{q}&display=swap")
        size, family = 0, slug
        for m in FACE.finditer(css):
            fam = re.search(r"font-family:\s*'([^']+)'", m.group(3))
            family = fam.group(1) if fam else slug
            block, n = inline(m.group(3), family)
            if block:
                parts.append(block)
                size += n
        report.append({"family": family, "source": "fontshare", "weights": weights, "bytes": size})
    for r in report:
        if not r["bytes"]:
            sys.exit(f"No woff2 found for {r['family']} ({r['source']}). Check the name and weights.")
    Path(a.out).write_text("".join(parts))
    print(json.dumps({"out": a.out, "fonts": report,
                      "total_kb": round(sum(r["bytes"] for r in report) / 1024)}, indent=2))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("catalog", help="list candidate fonts")
    c.add_argument("--source", choices=["all", "google", "fontshare"], default="all")
    c.add_argument("--category", choices=["sans", "serif", "display", "mono", "handwriting"])
    c.add_argument("--subset", help="Google subset the font must cover, e.g. latin-ext, vietnamese")
    c.add_argument("--min-weights", type=int, default=1, help="at least this many upright weights")
    c.add_argument("--variable", action="store_true", help="only variable fonts")
    c.add_argument("--name", help="part of the family name")
    c.add_argument("--sort", choices=["popularity", "trending", "new"], default="popularity")
    c.add_argument("--skip-top", type=int, default=0,
                   help="skip the N most popular Google fonts, to find less overused ones")
    c.add_argument("--limit", type=int, default=30)
    e = sub.add_parser("embed", help="write @font-face CSS with the fonts inlined")
    e.add_argument("--google", action="append", help='"Family Name:400,700" (repeatable)')
    e.add_argument("--fontshare", action="append", help='"slug:400,700" (repeatable)')
    e.add_argument("--subsets", default="latin", help="Google subsets to keep, e.g. latin,latin-ext")
    e.add_argument("--out", required=True)
    a = p.parse_args()
    {"catalog": cmd_catalog, "embed": cmd_embed}[a.cmd](a)


if __name__ == "__main__":
    main()
