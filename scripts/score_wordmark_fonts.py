#!/usr/bin/env python3
"""Score candidate typefaces against the original GoodCISO wordmark.

The original artwork is a 1024x1024 JPEG whose wordmark is "Good" in a
heavy weight and "CISO" in a lighter one, set in a geometric sans with
a tight word gap.

This scores every candidate as a two-weight lockup - a heavy weight for
"Good" and a lighter one for "CISO" - against three independent
measurements taken from the original:

  1. the per-letter width profile, normalised to the total
  2. the vertical stem thickness of each letter
  3. the cap height and the word gap

A candidate only wins if it agrees on all three. Proportional width
alone is not enough: several faces produce a similar rhythm while
having visibly different letterforms.
"""
from __future__ import annotations

import urllib.request
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import sys

# The repo root. This script lives in scripts/, so the root is its
# parent - and it has to be on sys.path, because sys.path[0] is now
# scripts/ and the root modules it imports live one level up.

# The repo root. This script lives in scripts/, so the root is its
# parent - and it has to be on sys.path, because sys.path[0] is now
# scripts/ and the root modules it imports live one level up.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
ART = Path(os.environ.get("GOODCISO_ORIGINAL_ART", "/Users/alfie/projects/good-ciso-logo/good-ciso-logo.png"))
WORK = Path("/tmp/wmf")
WORK.mkdir(parents=True, exist_ok=True)

# The wordmark band in the original, measured from the ink.
ORIG_BOX = (280, 520, 710, 600)

GF = "https://raw.githubusercontent.com/google/fonts/main/ofl"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"

# Families that plausibly match a geometric sans, with the weights worth
# trying for the heavy half and the light half.
FAMILIES = {
    "Poppins": ("poppins", "Poppins", ["Bold", "SemiBold", "Medium"], ["Regular", "Medium", "Light"]),
    "Questrial": ("questrial", "Questrial", ["Bold"], ["Regular"]),
    "Jost": ("jost", "Jost", ["Bold", "SemiBold"], ["Regular", "Medium"]),
    "Urbanist": ("urbanist", "Urbanist", ["Bold", "SemiBold"], ["Regular", "Medium"]),
    "Montserrat": ("montserrat", "Montserrat", ["Bold", "SemiBold"], ["Regular", "Medium"]),
    "Outfit": ("outfit", "Outfit", ["Bold", "SemiBold"], ["Regular", "Medium"]),
    "Manrope": ("manrope", "Manrope", ["Bold", "SemiBold"], ["Regular", "Medium"]),
    "Figtree": ("figtree", "Figtree", ["Bold", "SemiBold"], ["Regular", "Medium"]),
    "NunitoSans": ("nunitosans", "NunitoSans", ["Bold", "ExtraBold"], ["Regular", "SemiBold"]),
    "WorkSans": ("worksans", "WorkSans", ["Bold", "SemiBold"], ["Regular", "Medium"]),
    "DMSans": ("dmsans", "DMSans", ["Bold", "Medium"], ["Regular", "Light"]),
    "PlusJakartaSans": ("plusjakartasans", "PlusJakartaSans", ["Bold", "SemiBold"], ["Regular", "Medium"]),
    "Lexend": ("lexend", "Lexend", ["Bold", "SemiBold"], ["Regular", "Medium"]),
    "Sora": ("sora", "Sora", ["Bold", "SemiBold"], ["Regular", "Medium"]),
    "Rubik": ("rubik", "Rubik", ["Bold", "SemiBold"], ["Regular", "Medium"]),
}


def fetch(dirname: str, filename: str) -> str | None:
    out = WORK / filename
    if not out.exists():
        try:
            req = urllib.request.Request(
                f"{GF}/{dirname}/{filename}", headers={"User-Agent": UA}
            )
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


def segments(ink: np.ndarray) -> list[tuple[int, int]]:
    cols = ink.any(axis=0)
    segs = []
    cur = None
    for i, v in enumerate(cols):
        if v and cur is None:
            cur = i
        elif not v and cur is not None:
            segs.append((cur, i - 1))
            cur = None
    if cur is not None:
        segs.append((cur, len(cols) - 1))
    return segs


def measure_image(img: Image.Image) -> dict | None:
    """Widths, stem thicknesses, cap height and word gap of an ink image."""
    a = np.asarray(img.convert("RGB")).astype(int)
    ink = a.sum(axis=2) < 700
    ys, xs = np.nonzero(ink)
    if len(xs) == 0:
        return None
    reg = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    segs = segments(reg)
    if len(segs) < 8:
        return None
    segs = segs[:8]
    widths, stems = [], []
    for s, e in segs:
        r = reg[:, s:e + 1]
        widths.append(e - s + 1)
        col_stems = []
        for x in range(r.shape[1]):
            run = 0
            best = 0
            for y in range(r.shape[0]):
                if r[y, x]:
                    run += 1
                    best = max(best, run)
                else:
                    run = 0
            col_stems.append(best)
        col_stems = [v for v in col_stems if v > 3]
        stems.append(int(np.median(col_stems)) if col_stems else 0)
    gap = segs[4][0] - segs[3][1]
    return {
        "widths": widths,
        "stems": stems,
        "cap": int(reg.shape[0]),
        "gap": int(gap),
        "total": int(sum(widths)),
    }


def render_lockup(bold: str, light: str, size: int, gap: int) -> Image.Image:
    """Render 'Good' in the heavy weight and 'CISO' in the light one."""
    fb = ImageFont.truetype(bold, size)
    fl = ImageFont.truetype(light, size)
    img = Image.new("RGB", (1600, 340), "white")
    d = ImageDraw.Draw(img)
    base = 240
    bb = d.textbbox((0, 0), "Good", font=fb)
    bl = d.textbbox((0, 0), "CISO", font=fl)
    d.text((30, base - bb[3]), "Good", font=fb, fill="black")
    d.text((30 + bb[2] + gap, base - bl[3]), "CISO", font=fl, fill="black")
    return img


def score(cand: dict, ref: dict) -> float:
    """Lower is better. Three independent agreements, weighted."""
    cw = [w / cand["total"] for w in cand["widths"]]
    rw = [w / ref["total"] for w in ref["widths"]]
    width_diff = sum(abs(a - b) for a, b in zip(cw, rw)) / len(rw)

    # Stems, compared against the cap height so the two are scale-free.
    cs = [s / cand["cap"] for s in cand["stems"]]
    rs = [s / ref["cap"] for s in ref["stems"]]
    stem_diff = sum(abs(a - b) for a, b in zip(cs, rs)) / len(rs)

    cap_diff = abs(cand["cap"] - ref["cap"]) / ref["cap"]
    gap_diff = abs(cand["gap"] - ref["gap"]) / max(ref["gap"], 1)

    return width_diff * 0.5 + stem_diff * 1.2 + cap_diff * 0.4 + gap_diff * 0.5


def main() -> None:
    orig = Image.open(ART).convert("RGB").crop(ORIG_BOX)
    ref = measure_image(orig)
    print("=== THE ORIGINAL ===")
    print(f"   widths {ref['widths']}")
    print(f"   stems  {ref['stems']}")
    print(f"   cap {ref['cap']}  gap {ref['gap']}  total {ref['total']}")
    print()

    results = []
    for fam, (dirname, stem, heavies, lights) in FAMILIES.items():
        heavy_paths = {w: fetch(dirname, f"{stem}-{w}.ttf") for w in heavies}
        light_paths = {w: fetch(dirname, f"{stem}-{w}.ttf") for w in lights}
        for hw, hp in heavy_paths.items():
            if not hp:
                continue
            for lw, lp in light_paths.items():
                if not lp:
                    continue
                best = None
                for size in range(60, 90, 2):
                    for gap in (6, 8, 10, 12, 14, 16, 18):
                        img = render_lockup(hp, lp, size, gap)
                        m = measure_image(img)
                        if not m:
                            continue
                        s = score(m, ref)
                        if best is None or s < best[0]:
                            best = (s, size, gap, m)
                if best:
                    results.append((best[0], fam, hw, lw, best[1], best[2], best[3]))

    results.sort(key=lambda r: r[0])
    print(f"=== {len(results)} lockups scored ===")
    print(f"{'score':>7}  {'family':16} {'Good':10} {'CISO':10} {'size':>5} {'gap':>4}  cap  widths")
    for s, fam, hw, lw, size, gap, m in results[:12]:
        print(
            f"{s:7.4f}  {fam:16} {hw:10} {lw:10} {size:5} {gap:4}  {m['cap']:3}  {m['widths']}"
        )
    print()
    print("=== the original, for comparison ===")
    print(f"   cap {ref['cap']}  gap {ref['gap']}  widths {ref['widths']}")


if __name__ == "__main__":
    main()
