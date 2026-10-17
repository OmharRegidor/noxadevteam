#!/usr/bin/env python3
"""palette_check: prove a colour palette is readable and safe for colour-blind users.

Input: a JSON file with one or more palettes, each with a "light" and/or "dark" mode:

  [{"name": "Harbor",
    "light": {"bg": "#ffffff", "surface": "#f4f6f8", "text": "#0f172a", "muted": "#475569",
              "primary": "#0e7490", "on-primary": "#ffffff", "border": "#94a3b8",
              "success": "#15803d", "warning": "#b45309", "error": "#b91c1c"},
    "dark":  {...same roles...}}]

Checks (WCAG 2.2 contrast ratios):
  text, muted on bg and surface          4.5   body text (1.4.3)
  on-primary on primary                  4.5   button label
  primary, border on bg                  3.0   buttons, input edges, focus (1.4.11)
  success, warning, error on bg          3.0   icons and badges; 4.5 when used as text (shown)
Colour blindness: simulates protanopia, deuteranopia and tritanopia (Machado 2009) and warns
when success, error and primary become hard to tell apart (CIE76 delta E below 12).

Usage: python3 palette_check.py palettes.json   (exit 1 when any palette fails a check)
Standard library only.
"""
import json
import sys

CHECKS = [
    ("text", "bg", 4.5), ("text", "surface", 4.5),
    ("muted", "bg", 4.5), ("muted", "surface", 4.5),
    ("on-primary", "primary", 4.5),
    ("primary", "bg", 3.0), ("border", "bg", 3.0),
    ("success", "bg", 3.0), ("warning", "bg", 3.0), ("error", "bg", 3.0),
]
REQUIRED = {"bg", "surface", "text", "muted", "primary", "on-primary"}
# Machado, Oliveira & Fernandes (2009), severity 1.0, applied in linear RGB.
CVD = {
    "protanopia": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216],
                   [-0.003882, -0.048116, 1.051998]],
    "deuteranopia": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413],
                     [-0.011820, 0.042940, 0.968881]],
    "tritanopia": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602],
                   [0.004733, 0.691367, 0.303900]],
}
PAIRS = [("success", "error"), ("primary", "error"), ("warning", "error")]


def rgb(hex_):
    h = hex_.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_):
    r, g, b = (lin(c) for c in rgb(hex_))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def lab(lin_rgb):
    r, g, b = (min(max(c, 0.0), 1.0) for c in lin_rgb)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = [t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in (x, y, z)]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def delta_e(a, b, matrix=None):
    va, vb = [lin(c) for c in rgb(a)], [lin(c) for c in rgb(b)]
    if matrix:
        va = [sum(m * v for m, v in zip(row, va)) for row in matrix]
        vb = [sum(m * v for m, v in zip(row, vb)) for row in matrix]
    la, lb = lab(va), lab(vb)
    return sum((p - q) ** 2 for p, q in zip(la, lb)) ** 0.5


def check_mode(name, mode, colors):
    rows, ok = [], True
    missing = REQUIRED - colors.keys()
    if missing:
        rows.append(f"  FAIL missing roles: {', '.join(sorted(missing))}")
        ok = False
    for fg, bg, need in CHECKS:
        if fg not in colors or bg not in colors:
            continue
        r = contrast(colors[fg], colors[bg])
        passed = r >= need
        ok &= passed
        extra = "  (as text: %s)" % ("ok" if r >= 4.5 else "too low, use icon + label") \
            if fg in ("success", "warning", "error") else ""
        rows.append(f"  {'pass' if passed else 'FAIL'} {fg} on {bg}: {r:.2f} (needs {need}){extra}")
    for a, b in PAIRS:
        if a not in colors or b not in colors:
            continue
        worst = min((delta_e(colors[a], colors[b], m), k) for k, m in CVD.items())
        if worst[0] < 12:
            rows.append(f"  warn {a} vs {b} look alike with {worst[1]} "
                        f"(delta E {worst[0]:.1f}); never rely on colour alone")
    print(f"{name} / {mode}: {'PASS' if ok else 'FAIL'}")
    print("\n".join(rows))
    return ok


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    palettes = json.load(open(sys.argv[1]))
    if isinstance(palettes, dict):
        palettes = [palettes]
    all_ok = True
    for p in palettes:
        for mode in ("light", "dark"):
            if mode in p:
                all_ok &= check_mode(p.get("name", "palette"), mode, p[mode])
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
