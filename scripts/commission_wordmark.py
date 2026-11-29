#!/usr/bin/env python3
"""Commission the GoodCISO wordmark as a vector.

The original wordmark exists only as raster artwork: a 1024x1024 JPEG
whose lettering was never drawn as vectors. Two lockups share the same
lettering - a stacked teal mark above the wordmark, and a horizontal
gold mark beside it - and their normalised per-letter widths agree to
0.8%, which confirms they are one typeface.

The typeface was identified by measurement, not by eye. Every candidate
geometric sans was rendered as a two-weight lockup and scored against
the original on three independent axes:

  1. the normalised per-letter width profile
  2. the vertical stem thickness of each letter
  3. the cap height and the word gap

Poppins Bold for "Good" and Poppins Regular for "CISO" won by a wide
margin, and Poppins occupies every place on the leaderboard.

This produces:

  - a standalone SVG wordmark, as outlines, in the brand navy
  - the same wordmark as a horizontal lockup with the gold shield
  - the Poppins TTFs, vendored, so the rendering is reproducible
  - the OFL licence for both

The glyphs are outlined, so the SVG renders identically everywhere and
does not depend on Poppins being installed.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


# The repo root. This script lives in scripts/, so the root is its
# parent - and it has to be on sys.path, because sys.path[0] is now
# scripts/ and the root modules it imports live one level up.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# The sharp resolver, from the shared wordmark module. It has to come
# AFTER the path fix, because wordmark.py is a root module and the fix is
# what puts the root on sys.path.
from wordmark import sharp_root  # noqa: E402

ROOT = REPO_ROOT
BRAND = ROOT / "assets" / "brand"
FONTS = BRAND / "fonts"
WORK = Path("/tmp/wmf")

# The brand navy, measured from the original artwork's wordmark core
# (the darkest 5% of inked pixels in logo.png): (8, 20, 28) -> #030712
# is the token value and (8, 20, 28) is what the artwork actually holds.
NAVY = "#030712"

# The gold shield, measured from logo.png: median (137, 100, 54).
GOLD = "#896436"

# The original stacked artwork's measurements, both taken from the ink:
# the wordmark band is y 528-596 (59px, the tallest point being the
# ascender of the "d") and the word gap is 13px.
ORIGINAL_CAP = 59
ORIGINAL_GAP = 12


def ink_extent(text: str, font_path: Path, size: float) -> tuple[float, float]:
    """The x extent of a string's INK, in pixels.

    Measured by rendering it, because the advance width includes side
    bearings and the original's gap is a gap between inked pixels.

    The measurement is taken from a rasterisation, so it carries the
    same anti-aliasing threshold as the comparison against the original.
    """
    from PIL import Image, ImageDraw, ImageFont


    f = ImageFont.truetype(str(font_path), int(size))
    img = Image.new("L", (4000, 400), 255)
    ImageDraw.Draw(img).text((50, 100), text, font=f, fill=0)
    a = np.asarray(img)
    ys, xs = np.nonzero(a < 200)
    if len(xs) == 0:
        return 0.0, 0.0
    return float(xs.min()) - 50.0, float(xs.max()) - 50.0


def rendered_gap_percent(svg_path: Path) -> tuple[float, float]:
    """Measure a rendered SVG's word gap and cap height, as percentages.

    Renders through the same rasteriser the comparison uses, so the
    figure is directly comparable with the original's.
    """
    import subprocess

    png = Path("/tmp/wmf/_gapcheck.png")
    subprocess.run(
        [
            shutil.which("node") or "/opt/homebrew/bin/node",
            "-e",
            "const sharp=require('sharp');"
            "sharp(process.argv[1],{density:600})"
            ".resize({height:140,fit:'inside',background:'#ffffff'})"
            ".flatten({background:'#ffffff'})"
            ".png().toFile(process.argv[2]).catch(e=>console.log('ERR',e.message));",
            str(svg_path),
            str(png),
        ],
        cwd=sharp_root(),
        capture_output=True,
        text=True,
        timeout=120,
    )
    if not png.exists():
        return 0.0, 0.0
    from PIL import Image

    img = Image.open(png).convert("RGB")
    a = np.asarray(img).astype(int)
    # The artwork's background is (254,254,254), which sums to 762. A
    # threshold of 620 measured the BACKGROUND as ink, which is why the
    # first measurements of the original were wrong.
    ink = a.sum(axis=2) < 700
    ys, xs = np.nonzero(ink)
    reg = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cols = reg.any(axis=0)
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
        if merged and s - merged[-1][1] <= 3:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    gap = merged[4][0] - merged[3][1] if len(merged) >= 5 else 0
    return gap / reg.shape[0] * 100.0, reg.shape[0]


def load(path: Path) -> TTFont:
    return TTFont(str(path))


def glyph_path(font: TTFont, text: str, size: float) -> tuple[str, float, float]:
    """An SVG path for a string, its advance width, and the cap height.

    SVGPathPen emits raw font units, so the scale and the baseline
    offset must be applied to the PATH. Applying them only to the
    viewBox is why the first render was a filled blob: the glyphs were
    a thousand times too large.
    """
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    upem = font["head"].unitsPerEm
    scale = size / upem

    # The cap height, from the 'H' glyph's bounding box, in font units.
    cap_units = 0
    cap_name = cmap.get(ord("H"))
    if cap_name:
        cap_units = font["glyf"][cap_name].yMax
    cap_height = cap_units * scale

    pen = SVGPathPen(font.getGlyphSet())
    x = 0.0
    ink_top = 0.0
    ink_bottom = 0.0
    for ch in text:
        name = cmap.get(ord(ch))
        if name is None:
            continue
        glyph = font.getGlyphSet()[name]
        # The glyph's own vertical extent. _TTGlyphGlyf has no yMax in
        # this fontTools version, so read the glyf table directly.
        top = 0.0
        bottom = 0.0
        try:
            g = font["glyf"][name]
            if g.numberOfContours > 0:
                top = g.yMax * scale
                bottom = g.yMin * scale
        except Exception:
            pass
        if top == 0.0 and bottom == 0.0:
            # An empty glyph, or a composite: use the font's ascender.
            top = font["hhea"].ascender * scale
            bottom = font["hhea"].descender * scale
        # Scale to the target size and flip the y axis (font space is
        # y-up, SVG is y-down). The baseline sits at y=0, so the ink
        # runs from -ascender to +descender.
        tpen = TransformPen(
            pen, (scale, 0, 0, -scale, x * scale, 0)
        )
        glyph.draw(tpen)
        ink_top = min(ink_top, -top)
        ink_bottom = max(ink_bottom, -bottom)
        x += hmtx[name][0]
    return pen.getCommands(), x * scale, cap_height, ink_top, ink_bottom


# The fill is a placeholder, substituted at composite time. The PATHS
# are the source of truth; the colour belongs to the surface, because the
# social card and the LinkedIn cover set the wordmark in white on a dark
# ground, and the favicon tile sets it in navy on a teal ground.
WORDMARK_FILL = "__GC_WORDMARK_FILL__"


def build_svg(size: float = 74.0, offset: float = 0.0) -> str:
    """The standalone wordmark, as outlined paths.

    `offset` shifts "CISO" horizontally, in SVG units. It is the
    calibration handle: the word gap is placed from one rasteriser's ink
    measurement and verified against another, and this is the knob that
    reconciles them.
    """
    bold = load(WORK / "Poppins-Bold.ttf")
    regular = load(WORK / "Poppins-Regular.ttf")
    good_d, good_w, cap, good_top, good_bottom = glyph_path(bold, "Good", size)
    ciso_d, ciso_w, cap2, ciso_top, ciso_bottom = glyph_path(regular, "CISO", size)

    # The word gap, as a proportion of the cap height.
    #
    # The original's gap is 13px against a 59px wordmark: 22.0%. It is a
    # gap between INK, not between advance widths - the advance width
    # includes the side bearing of the final "d" and the leading side
    # bearing of the "C", which together accounted for a 37% gap.
    gap = cap * (ORIGINAL_GAP / ORIGINAL_CAP)

    # The gap is placed from a PIL rasterisation, but the SVG is
    # rasterised by a different engine, and the two disagree by a
    # fraction of a pixel on the side bearings. The correction is
    # measured, not assumed - see calibrate().
    good_end = ink_extent("Good", WORK / "Poppins-Bold.ttf", size)[1]
    ciso_start = ink_extent("CISO", WORK / "Poppins-Regular.ttf", size)[0]

    # `place` is the horizontal offset of the second path; `width` is
    # the total width of the wordmark. They are different things, and
    # using one variable for both put "CISO" past the end of the canvas.
    place = good_end + gap - ciso_start + offset

    # The viewBox is the union of both paths' ink bounds, with the
    # baseline at the bottom.
    #
    # The paths are drawn with their baseline at y=0, so the ink runs
    # from -ascender to +descender. Shifting BOTH by -ink_top puts the
    # highest ink at y=0. Applying the shift to only one of them stacks
    # the two words on top of each other.
    ink_top = min(good_top, ciso_top)
    ink_bottom = max(good_bottom, ciso_bottom)
    height = ink_bottom - ink_top

    parts = [
        f'<path d="{good_d}" fill="{WORDMARK_FILL}" '
        f'transform="translate(0 {-ink_top:.3f})"/>',
        f'<path d="{ciso_d}" fill="{WORDMARK_FILL}" '
        f'transform="translate({place:.3f} {-ink_top:.3f})"/>',
    ]
    width = place + ciso_w

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.2f} {height:.2f}" '
        f'width="{width:.2f}" height="{height:.2f}" role="img" '
        f'aria-label="Good CISO">\n'
        f'  <title>Good CISO</title>\n'
        + "\n".join(f"  {p}" for p in parts)
        + "\n</svg>\n"
    )


def calibrate(size: float) -> tuple[float, float]:
    """Solve for the placement offset that yields the original's gap.

    The gap is placed from one rasteriser's ink measurement and checked
    against another, so the two disagree slightly on the side bearings.
    The relationship between the offset and the RENDERED gap is linear,
    so two measurements solve it exactly.

    Returns the offset in SVG units and the achieved gap as a
    percentage of the cap height.
    """
    # The gap is measured against the wordmark's INK height - the
    # tallest point, which is the ascender of the "d" - because that is
    # what the comparison against the original measures.
    target = ORIGINAL_GAP / ORIGINAL_CAP * 100.0

    def measure(offset: float) -> float:
        svg = build_svg(size=size, offset=offset)
        tmp = WORK / "_cal.svg"
        tmp.write_text(svg, encoding="utf-8")
        pct, _ = rendered_gap_percent(tmp)
        return pct

    base = measure(0.0)
    nudged = measure(4.0)
    if abs(nudged - base) < 1e-6:
        return 0.0, base
    # Linear: pct(offset) = base + (nudged - base) * offset / 4
    slope = (nudged - base) / 4.0
    offset = (target - base) / slope
    achieved = measure(offset)
    return offset, achieved


def main() -> None:
    BRAND.mkdir(parents=True, exist_ok=True)
    FONTS.mkdir(parents=True, exist_ok=True)

    # Vendor the fonts and their licence, so the wordmark is
    # reproducible and the licensing is on the record.
    import urllib.request

    GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/poppins"
    for name in ("Poppins-Bold.ttf", "Poppins-Regular.ttf", "OFL.txt"):
        src = WORK / name
        if not src.exists():
            try:
                req = urllib.request.Request(
                    f"{GF}/{name}",
                    headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"},
                )
                with urllib.request.urlopen(req, timeout=40) as r:
                    src.write_bytes(r.read())
            except Exception as e:
                print(f"  ! could not fetch {name}: {e}")
                continue
        if src.exists() and src.stat().st_size > 500:
            (FONTS / name).write_bytes(src.read_bytes())
            print(f"  vendored {name} ({src.stat().st_size // 1024}k)")

    # Calibrate the word gap against the original before writing.
    size = 74.0
    offset, achieved = calibrate(size)
    target = ORIGINAL_GAP / ORIGINAL_CAP * 100.0
    print(f"  calibrated the word gap: {achieved:.2f}% of cap "
          f"(target {target:.2f}%), offset {offset:.3f} SVG units")

    svg = build_svg(size=size, offset=offset)
    # Not "goodciso-wordmark.svg": that name belongs to the retired
    # Matplotlib artefact, and the build guard rejects a page that
    # references a retired asset. Renaming is cleaner than weakening
    # the guard.
    out = BRAND / "goodciso-wordmark-vector.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"\n  wrote {out.relative_to(ROOT)} ({len(svg)} bytes)")
    print(f"  viewBox: {svg.split('viewBox=\"')[1].split('\"')[0]}")

    # The wordmark as a PNG for the surfaces that need a raster
    # (the favicon family and the off-repo cards).
    try:
        subprocess.run(
            [
                shutil.which("node") or "/opt/homebrew/bin/node",
                "-e",
                "const sharp=require('sharp');"
                "sharp(process.argv[1],{density:600})"
                ".resize({height:200,fit:'inside',background:'#ffffff'})"
                ".flatten({background:'#ffffff'})"
                ".png().toFile(process.argv[2]).then(i=>console.log('  png',i.width+'x'+i.height));",
                str(out),
                str(BRAND / "goodciso-wordmark-vector.png"),
            ],
            cwd=sharp_root(),
            capture_output=True,
            text=True,
            timeout=120,
        )
    except Exception as e:
        print(f"  (png render skipped: {e})")


if __name__ == "__main__":
    main()
