#!/usr/bin/env python3
"""scan: find common AI-generated design, copy and code tells in source files.

Usage: python3 scan.py <file-or-folder> [...]
Scans .tsx .jsx .ts .js .css .scss .html .vue .svelte .astro .md .mdx files, skipping
node_modules, build output and lockfiles. Prints one line per hit:
    path:line  RULE-ID  message  |  matched text
Exit code: 0 = no hits, 1 = hits found.

A hit is accepted on purpose with a comment on the same line:  ai-tell-ok: <RULE-ID> <reason>
Patterns find candidates, not taste. Standard library only.
"""
import os
import re
import sys

EXTS = {".tsx", ".jsx", ".ts", ".js", ".mjs", ".css", ".scss", ".html", ".vue", ".svelte",
        ".astro", ".md", ".mdx"}
SKIP_DIRS = {"node_modules", ".git", ".next", "dist", "build", "out", ".turbo", ".vercel",
             "coverage", ".noxa", "vendor", ".expo"}
CODE = {".tsx", ".jsx", ".ts", ".js", ".mjs", ".vue", ".svelte", ".astro"}
STYLE = {".css", ".scss"} | CODE | {".html"}
TEXT = {".md", ".mdx", ".html"} | CODE

RULES = [
    # id, extensions, regex, message
    ("C1", STYLE, r"(from|via|to)-(indigo|violet|purple|fuchsia)-\d{3}|linear-gradient\([^)]*(#6366f1|#8b5cf6|#a855f7|#7c3aed|indigo|violet|purple)",
     "purple/indigo gradient"),
    ("C2", STYLE, r"bg-clip-text[^\"'\n]*text-transparent|text-transparent[^\"'\n]*bg-clip-text|-webkit-background-clip:\s*text",
     "gradient-filled headline text"),
    ("C3", STYLE, r"\b(bg|text|border|ring)-indigo-(500|600)\b",
     "Tailwind default indigo as a main colour"),
    ("C4", STYLE, r"shadow-\[0_0_[^\]]*(indigo|violet|purple|#6366f1|#8b5cf6|#a855f7)",
     "purple glow"),
    ("T1", STYLE, r"font-family:[^;]*\bInter\b|['\"]Inter['\"]|next/font/google['\"].*\bInter\b|\bInter\(\{",
     "Inter as the font"),
    ("T2", STYLE, r"\b(Geist|Space[ _]Grotesk|Instrument[ _]Serif|Fraunces)\b",
     "second-wave AI default font (needs a written reason)"),
    ("L1", CODE | {".html"}, r"rounded-full[^\"'\n]*(px-3|px-4)[^\"'\n]*(text-xs|text-sm)[^\"'\n]*[\"']?\s*>[^<]{0,40}(New|Introducing|Now|Beta|✨)",
     "pill badge above a hero headline"),
    ("K1", CODE | {".html"}, r"rounded-2xl[^\"'\n]*shadow-(lg|xl|2xl)[^\"'\n]*backdrop-blur|backdrop-blur[^\"'\n]*rounded-2xl[^\"'\n]*shadow-(lg|xl|2xl)",
     "rounded-2xl + big shadow + backdrop-blur card"),
    ("I1", CODE, r"\bSparkles?\b.*from ['\"]lucide-react['\"]|<Sparkles?\b|✨",
     "sparkle icon or emoji"),
    ("W1", TEXT, r"\b(Get [Ss]tarted|Learn [Mm]ore)\b",
     "generic CTA label"),
    ("W2", TEXT, r"\b([Ee]levate|[Uu]nlock|[Uu]nleash|[Ss]upercharge|[Rr]evolutioni[sz]e|[Ss]eamless(ly)?|[Ee]mpower|[Gg]ame[- ][Cc]hanger|[Cc]utting[- ][Ee]dge|[Nn]ext[- ][Ll]evel|[Tt]ransformative)\b",
     "AI marketing word"),
    ("W3", TEXT, r"\b([Dd]elve|[Tt]apestry|[Tt]estament to|[Pp]ivotal|[Uu]nderscores?|[Nn]estled|[Rr]ealm|[Ff]ast-paced world|[Ee]ver-evolving|[Ss]ynergy|[Hh]olistic)\b",
     "AI writing word"),
    ("W4", TEXT, r"\bIt'?s not (just )?[^.,;]{1,40}, it'?s\b|\bNot only\b[^.]{1,80}\bbut also\b",
     "'it's not X, it's Y' / 'not only... but also'"),
    ("W5", TEXT, r"—",
     "em dash in text"),
    ("W6", {".md", ".mdx"}, r"^#{1,6}\s*[\U0001F300-\U0001FAFF☀-➿]",
     "emoji in a heading"),
    ("W7", TEXT, r"\b(John Doe|Jane Doe|Lorem ipsum|Acme (Inc|Corp))\b",
     "placeholder content"),
    ("D1", CODE, r"//\s*(increment|decrement|return(s)? the|set the|get the|loop (through|over)|initiali[sz]e the|call the|import)\b",
     "comment that restates the code"),
    ("D2", CODE, r"\bas any\b|:\s*any\b|as unknown as|@ts-ignore",
     "type escape (any / ts-ignore)"),
    ("D3", CODE, r"catch\s*\(\s*\w*\s*\)\s*\{\s*(console\.(log|error)\([^)]*\);?\s*)?\}",
     "catch that swallows the error"),
    ("D4", CODE, r"//\s*TODO:?\s*(implement|add logic|replace)",
     "TODO placeholder left in code"),
]

COMPILED = [(rid, exts, re.compile(rx, re.M), msg) for rid, exts, rx, msg in RULES]
OK = re.compile(r"ai-tell-ok:\s*([A-Z]\d)")


def files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, names in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for n in names:
                if os.path.splitext(n)[1] in EXTS and not n.endswith((".min.js", ".lock")):
                    yield os.path.join(root, n)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    hits = 0
    for path in files(sys.argv[1:]):
        ext = os.path.splitext(path)[1]
        try:
            lines = open(path, encoding="utf-8", errors="ignore").read().splitlines()
        except OSError:
            continue
        for i, line in enumerate(lines, 1):
            accepted = set(OK.findall(line))
            for rid, exts, rx, msg in COMPILED:
                if ext not in exts or rid in accepted:
                    continue
                m = rx.search(line)
                if m:
                    hits += 1
                    print(f"{path}:{i}  {rid}  {msg}  |  {m.group(0)[:60]}")
    print(f"# {hits} hit(s)", file=sys.stderr)
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
