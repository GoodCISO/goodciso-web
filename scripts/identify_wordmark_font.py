#!/usr/bin/env python3
"""Identify the typeface of the original GoodCISO wordmark.

The original artwork is a 1024x1024 JPEG. Its wordmark is a short line
of lettering in a geometric sans, with "Good" in a heavier weight than
"CISO" and a tight word gap.

Rather than guess, this renders candidate faces at the same size and
compares the resulting ink profile - per-letter widths and the word
gap - against the original. The closest match wins.

The candidate set is geometric sans faces that are either installed on
the machine or available under an open licence from Google Fonts, so the
wordmark can be re-set without a licensing question.
"""
from __future__ import annotations

import io
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

from PIL import Image
import numpy as np

# The repo root. This script lives in scripts/, so the root is its
# parent - and it has to be on sys.path, because sys.path[0] is now
# scripts/ and the root modules it imports live one level up.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

ART = Path(os.environ.get("GOODCISO_ORIGINAL_ART", "/Users/alfie/projects/good-ciso-logo/good-ciso-logo.png"))
WORK = Path("/tmp/wmf")
WORK.mkdir(parents=True, exist_ok=True)

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"

# The wordmark band in the original artwork, measured from the ink.
ORIG_BOX = (280, 520, 710, 600)


def ink_profile(img: Image.Image) -> tuple[list[int], int, int]:
    """Per-letter widths, the word gap, and the total width of the ink."""
    a = np.asarray(img.convert("RGB")).astype(int)
    ink = a.sum(axis=2) < 620
    cols = ink.sum(axis=0)
    runs = []
    cur = None
    for i, v in enumerate(cols):
        if v > 0 and cur is None:
            cur = i
        elif v == 0 and cur is not None:
            runs.append((cur, i - 1))
            cur = None
    if cur is not None:
        runs.append((cur, len(cols) - 1))
    # Merge runs separated by a hair, which is letter spacing within a word.
    merged = []
    for s, e in runs:
        if merged and s - merged[-1][1] <= 3:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    widths = [e - s + 1 for s, e in merged]
    gap = merged[4][0] - merged[3][1] if len(merged) >= 5 else 0
    return widths, gap, merged[-1][1] - merged[0][0]


def normalise(widths: list[int]) -> list[float]:
    t = sum(widths)
    return [w / t for w in widths]


def score(candidate: list[int], reference: list[int], gap: int, ref_gap: int) -> float:
    """Lower is better. Compares letter proportions and the word gap."""
    if len(candidate) != len(reference):
        return 99.0
    c = normalise(candidate)
    r = normalise(reference)
    width_diff = sum(abs(a - b) for a, b in zip(c, r)) / len(c)
    gap_ratio = abs(gap - ref_gap) / max(ref_gap, 1)
    return width_diff + gap_ratio * 0.10


def render_with_font(text: str, font_path: str, size: int) -> Image.Image | None:
    """Render text with a specific font file, using FreeType via PIL."""
    from PIL import ImageDraw, ImageFont

    # A TTC holds several faces. Try each until one loads.
    font = None
    for index in range(8):
        try:
            font = ImageFont.truetype(font_path, size, index=index)
            break
        except Exception:
            continue
    if font is None:
        return None

    # Measure, then draw onto a white canvas with room for ascenders.
    try:
        box = font.getbbox(text)
    except Exception:
        return None
    w = max(8, box[2] - box[0] + 8)
    h = max(8, box[3] - box[1] + 8)
    img = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(img)
    d.text((2 - box[0], 2 - box[1]), text, font=font, fill="black")
    return img


def main() -> None:
    orig = Image.open(ART).convert("RGB").crop(ORIG_BOX)
    ref_widths, ref_gap, _ = ink_profile(orig)
    print(f"REFERENCE (original artwork): {len(ref_widths)} letters, gap {ref_gap}px")
    print(f"   widths {ref_widths}")
    print(f"   normalised {[round(x,3) for x in normalise(ref_widths)]}")
    print()

    candidates = collect_candidates()
    print(f"=== {len(candidates)} candidates ===")
    results = []
    for label, path in candidates:
        img = render_with_font("Good CISO", path, 100)
        if img is None:
            continue
        a = np.asarray(img).astype(int)
        ink = a.sum(axis=2) < 620
        ys, xs = np.nonzero(ink)
        if len(xs) == 0:
            continue
        crop = img.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
        w, gap, _ = ink_profile(crop)
        s = score(w, ref_widths, gap, ref_gap)
        results.append((s, label, w, gap))
        print(f"   {s:7.4f}  {label:34} gap {gap:3}px  widths {w}")

    print()
    if results:
        results.sort()
        print("=== ranking ===")
        for s, label, w, gap in results[:8]:
            print(f"   {s:7.4f}  {label}")


def collect_candidates() -> list[tuple[str, str]]:
    """Geometric sans faces, installed or open-licence, as (label, path)."""
    out: list[tuple[str, str]] = []

    system = {
        "Futura (macOS)": "/System/Library/Fonts/Supplemental/Futura.ttc",
        "Avenir (macOS)": "/System/Library/Fonts/Avenir.ttc",
        "Avenir Next (macOS)": "/System/Library/Fonts/Avenir Next.ttc",
        "Gill Sans (macOS)": "/System/Library/Fonts/Supplemental/GillSans.ttc",
        "Helvetica Neue (macOS)": "/System/Library/Fonts/HelveticaNeue.ttc",
        "Optima (macOS)": "/System/Library/Fonts/Supplemental/Optima.ttc",
        "Inter (repo)": str(REPO_ROOT / "assets" / "brand" / "Inter.ttf"),
    }
    for label, path in system.items():
        if Path(path).exists():
            out.append((label, path))

    # Google Fonts, open licence: the geometric sans candidates.
    # (label, directory in google/fonts, file stem, weights to try)
    google = [
        ("Poppins", "poppins", "Poppins", ["Regular", "Bold", "Medium", "SemiBold"]),
        ("Montserrat", "montserrat", "Montserrat", ["Regular", "Bold", "Medium", "SemiBold"]),
        ("Jost", "jost", "Jost", ["Regular", "Bold", "Medium"]),
        ("Outfit", "outfit", "Outfit", ["Regular", "Bold", "Medium"]),
        ("Urbanist", "urbanist", "Urbanist", ["Regular", "Bold", "Medium"]),
        ("Manrope", "manrope", "Manrope", ["Regular", "Bold", "Medium"]),
        ("Figtree", "figtree", "Figtree", ["Regular", "Bold", "Medium"]),
        ("Sora", "sora", "Sora", ["Regular", "Bold", "Medium"]),
        ("Questrial", "questrial", "Questrial", ["Regular", "Bold"]),
        ("Rubik", "rubik", "Rubik", ["Regular", "Bold", "Medium"]),
        ("Nunito Sans", "nunitosans", "NunitoSans", ["Regular", "Bold", "SemiBold"]),
        ("Work Sans", "worksans", "WorkSans", ["Regular", "Bold", "Medium"]),
        ("DM Sans", "dmsans", "DMSans", ["Regular", "Bold", "Medium"]),
        ("Plus Jakarta Sans", "plusjakartasans", "PlusJakartaSans", ["Regular", "Bold", "Medium"]),
        ("Lexend", "lexend", "Lexend", ["Regular", "Bold", "Medium"]),
    ]
    for label, dirname, stem, weights in google:
        for w in weights:
            path = fetch_google_font(dirname, f"{stem}-{w}.ttf")
            if path:
                out.append((f"{label} {w}", path))
    return out


# The css2 API serves a woff2 "kit" url with no file extension, which
# cannot be told from a TTF by name and cannot be read by FreeType.
#
# The google/fonts repository holds the actual TTFs, per family and per
# weight - which is what a wordmark needs, because "Good" and "CISO" are
# set at two different weights. It is also the authoritative source for
# the licence file.
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl"


def fetch_google_font(dirname: str, filename: str) -> str | None:
    """Download a TTF from the google/fonts repository, and verify it loads."""
    out = WORK / filename
    if not out.exists():
        url = f"{GF}/{dirname}/{filename}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                out.write_bytes(r.read())
        except Exception:
            return None
    if not out.exists() or out.stat().st_size < 5000:
        return None
    from PIL import ImageFont
    try:
        ImageFont.truetype(str(out), 40)
    except Exception:
        return None
    return str(out)


if __name__ == "__main__":
    main()
