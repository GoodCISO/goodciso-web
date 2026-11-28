#!/usr/bin/env python3
"""Verify every raster brand surface carries the COMMISSIONED wordmark.

The wordmark exists once, as outlined paths in
`assets/brand/goodciso-wordmark-vector.svg`. Every raster surface must
composite that, because a re-drawing of the text in a font is a different
lockup - and that is not hypothetical: the LinkedIn cover and the social
card each drew "Good CISO" in the brand's UI font while the website
carried the commissioned Poppins Bold/Regular pair.

The check compares each surface's wordmark ink profile against the
commissioned vector's, letter by letter. A surface that re-draws the
text produces different per-letter widths, and that is what fails.

The surfaces are compared on the letter WIDTHS and the word GAP, because
those are what distinguish one typeface from another. Stroke weight is
not compared: the surfaces sit on different grounds and at different
sizes, and the anti-aliasing differs.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wordmark import Wordmark  # noqa: E402

ROOT = Path(__file__).resolve().parent
BRAND = ROOT / "assets" / "brand"
GENERATED = BRAND / "generated"

# The tolerance on the normalised per-letter width. Two renderings of the
# same outlines at different sizes differ by the rasteriser's rounding,
# which is well under a percent.
TOLERANCE = 0.02


def ink_segments(img: Image.Image, region: tuple[int, int, int, int]) -> list[tuple[int, int]]:
    """The column runs of the wordmark within a region.

    The surfaces draw the wordmark in WHITE on a DARK ground, so the
    letters are the BRIGHT pixels. Thresholding the luminance at 128
    would find the background, which is one continuous run.
    """
    x0, y0, x1, y1 = region
    a = np.asarray(img.convert("L")).astype(int)
    band = a[y0:y1, x0:x1]
    ink = band > 128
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
    merged = []
    for s, e in segs:
        if merged and s - merged[-1][1] <= 2:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    return merged


def profile(segs: list[tuple[int, int]]) -> tuple[list[float], float]:
    """Normalised letter widths and the word gap, as a share of the total."""
    widths = [e - s + 1 for s, e in segs]
    total = sum(widths)
    norm = [w / total for w in widths]
    gap = 0.0
    if len(segs) >= 5:
        gap = (segs[4][0] - segs[3][1]) / total
    return norm, gap


def reference() -> tuple[list[float], float]:
    """The commissioned wordmark's own profile, rendered at 120px.

    The render is white on a TRANSPARENT ground, so the ink is the alpha
    channel. Thresholding the luminance would measure white everywhere.
    """
    art = Wordmark("#ffffff").render(120)
    alpha = np.asarray(art.getchannel("A")).astype(int)
    ink = alpha > 128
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
    merged = []
    for s, e in segs:
        if merged and s - merged[-1][1] <= 2:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    segs = merged
    if len(segs) < 8:
        raise SystemExit(
            f"the commissioned wordmark rendered {len(segs)} letters, expected 8"
        )
    return profile(segs)


def check_surface(
    name: str, path: Path, region: tuple[int, int, int, int]
) -> tuple[bool, str]:
    ref_norm, ref_gap = REFERENCE
    img = Image.open(path).convert("L")
    segs = ink_segments(img, region)
    if len(segs) < 8:
        return False, f"found {len(segs)} letters in the wordmark region, expected 8"
    norm, gap = profile(segs)
    diffs = [abs(a - b) for a, b in zip(norm, ref_norm)]
    worst = max(diffs)
    gap_diff = abs(gap - ref_gap)
    if worst > TOLERANCE or gap_diff > TOLERANCE:
        return False, (
            f"the wordmark differs from the commissioned vector: "
            f"worst letter width {worst * 100:.1f}% (tolerance "
            f"{TOLERANCE * 100:.0f}%), word gap {gap_diff * 100:.1f}% "
            f"off. The surface is re-drawing the text rather than "
            f"compositing the commissioned outlines."
        )
    return True, (
        f"letterforms match the commissioned vector (worst "
        f"{worst * 100:.2f}%, gap {gap_diff * 100:.2f}%)"
    )


REFERENCE: tuple[list[float], float] = ((), 0.0)


def main() -> int:
    global REFERENCE
    REFERENCE = reference()
    ref_norm, ref_gap = REFERENCE
    print("=== the commissioned wordmark ===")
    print(f"   letter widths {[round(x, 4) for x in ref_norm]}")
    print(f"   word gap       {ref_gap:.4f} of the total width")
    print()

    # The regions are where each surface actually draws the wordmark,
    # measured from the rendered assets rather than assumed:
    #
    #   og-corporate.png    the wordmark is x 88-643, y 256-337. The
    #                       shield badge is ABOVE it, at x 84-192.
    #   linkedin-cover      the wordmark is x 240-640, y 132-187. The
    #                       shield is to its LEFT, at x 96-228.
    #
    # The regions are deliberately tight, so the mark and the tagline
    # cannot be mistaken for letters.
    surfaces = [
        (
            "social card (og-corporate.png)",
            GENERATED / "og-corporate.png",
            (86, 254, 646, 340),
        ),
        (
            "LinkedIn cover",
            GENERATED / "linkedin-cover-goodciso.png",
            (238, 130, 644, 190),
        ),
    ]

    failures = []
    print("=== the raster surfaces ===")
    for name, path, region in surfaces:
        if not path.exists():
            print(f"  SKIP  {name} - {path.name} does not exist")
            continue
        ok, detail = check_surface(name, path, region)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
        print(f"          -> {detail}")
        if not ok:
            failures.append(name)

    print()
    if failures:
        print(f"THE WORDMARK DRIFTED on: {failures}")
        return 1
    print("Every raster surface carries the commissioned wordmark.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
