#!/usr/bin/env python3
"""scan: list every comment that has no external URL.

Usage: python3 scan.py <file-or-folder> [...]
Prints one line per comment:  path:line  text
Exit code: 0 = none, 1 = some found. Report only; it never edits a file.
"""
import io
import os
import re
import sys
import tokenize

SLASH = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".go", ".rs", ".java",
         ".kt", ".swift", ".c", ".h", ".cpp", ".cs", ".php", ".dart", ".scss", ".prisma"}
HASH = {".sh", ".bash", ".zsh", ".yml", ".yaml", ".toml", ".rb", ".tf"}
MARKUP = {".html", ".md", ".mdx", ".vue", ".svelte", ".astro", ".xml", ".svg"}
EXTS = SLASH | HASH | MARKUP | {".py", ".css", ".sql"}
SKIP_DIRS = {"node_modules", "dist", "build", "out", "coverage", "vendor", "graphify-out"}

URL = re.compile(r"https?://(?!localhost|127\.|0\.0\.0\.0|\[::1\]|[\w.-]+\.(?:local|localhost|test)\b)[\w-]+(?:\.[\w-]+)+", re.I)
TOOL = re.compile(
    r"^\s*#!|coding[:=]|eslint|prettier-ignore|biome-ignore|stylelint|deno-lint|oxlint|@ts-|"
    r"noqa|type:\s*ignore|pylint:|ruff:|mypy:|pyright:|fmt:\s*(?:off|on)|pragma|istanbul|c8 ignore|v8 ignore|"
    r"webpack\w*:|@vite-ignore|turbopackIgnore|[#@]__\w+__|sourceMappingURL|@jsx|<reference|"
    r"shellcheck|hadolint|syntax=|yaml-language-server|nosemgrep|nosec|NOSONAR|swiftlint|nolint|go:\w+|\+build|"
    r"@vitest-environment|@jest-environment|ai-tell-ok|noxa-memory|"
    r"@license|@preserve|SPDX|copyright|licen[sc]ed under|do not edit|@generated|"
    r"@type\b|@typedef\b", re.I)

SLASH_TOKENS = re.compile(
    r"(?P<string>\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)"
    r"|(?P<comment>/\*.*?\*/|(?<![:\\/\w])//[^\n]*)"
    r"|(?P<regex>(?<=[=(,:\[!&|?{};])\s*/(?![*/])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/)", re.S)
CSS_TOKENS = re.compile(r"(?P<string>\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*')|(?P<comment>/\*.*?\*/)", re.S)
SQL_TOKENS = re.compile(r"(?P<string>'(?:''|[^'])*')|(?P<comment>/\*.*?\*/|--[^\n]*)", re.S)
HASH_TOKENS = re.compile(r"(?P<string>\"(?:\\.|[^\"\\])*\"|'[^'\n]*')|(?P<comment>(?:(?<=\s)|^)#[^\n]*)", re.M)
MARKUP_TOKENS = re.compile(r"(?P<string>^(`{3,}|~{3,}).*?^\2|`[^`\n]*`)|(?P<comment><!--.*?-->)", re.S | re.M)


def python_comments(text):
    starts = [0]
    for line in text.splitlines(True):
        starts.append(starts[-1] + len(line))
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type == tokenize.COMMENT:
                yield starts[token.start[0] - 1] + token.start[1], starts[token.end[0] - 1] + token.end[1]
    except (tokenize.TokenError, SyntaxError):
        return


def spans(text, ext):
    if ext == ".py":
        return list(python_comments(text))
    tokens = (SLASH_TOKENS if ext in SLASH else HASH_TOKENS if ext in HASH
              else CSS_TOKENS if ext == ".css" else SQL_TOKENS if ext == ".sql" else MARKUP_TOKENS)
    return [m.span("comment") for m in tokens.finditer(text) if m.group("comment")]


def blocks(text, ext):
    grouped = []
    for start, end in spans(text, ext):
        own_line = not text[text.rfind("\n", 0, start) + 1:start].strip()
        if grouped and own_line and grouped[-1][2] and re.fullmatch(r"[ \t]*\r?\n[ \t]*", text[grouped[-1][1]:start]):
            grouped[-1][1] = end
        else:
            grouped.append([start, end, own_line])
    return [(start, end) for start, end, _ in grouped]


def violations(text, ext):
    return [(start, end) for start, end in blocks(text, ext)
            if not URL.search(text[start:end]) and not TOOL.search(text[start:end])]


def files(paths):
    for path in paths:
        if os.path.isfile(path):
            yield path
            continue
        for root, dirs, names in os.walk(path):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for name in sorted(names):
                if ".min." not in name:
                    yield os.path.join(root, name)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    found = 0
    for path in files(sys.argv[1:]):
        ext = os.path.splitext(path)[1].lower()
        if ext not in EXTS:
            continue
        with open(path, encoding="utf-8", errors="ignore") as handle:
            text = handle.read()
        for start, end in violations(text, ext):
            found += 1
            print(f"{path}:{text.count(chr(10), 0, start) + 1}  {' '.join(text[start:end].split())[:90]}")
    print(f"# {found} comment(s) without an external URL", file=sys.stderr)
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
