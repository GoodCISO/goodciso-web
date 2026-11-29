#!/usr/bin/env python3
"""Overlay the commissioned wordmark on the original and score the fit.

Both are aligned by BASELINE, not by ink box: the original's crop
includes the shield's tail below the wordmark, so aligning by box
offsets one against the other by a few pixels and makes the comparison
meaningless.

Produces an overlay image - cyan where the original has ink, magenta
where the commissioned vector does, dark where they agree - and the
intersection-over-union score.
"""
import os
from pathlib import Path

import numpy as np
from PIL import Image
import sys

# The repo root. This script lives in scripts/, so the root is its
# parent - and it has to be on sys.path, because sys.path[0] is now
# scripts/ and the root modules it imports live one level up.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

ART = Path(os.environ.get("GOODCISO_ORIGINAL_ART", "/Users/alfie/projects/good-ciso-logo/good-ciso-logo.png"))
NEW = Path(os.environ.get("GOODCISO_ARTIFACTS", "/Users/alfie/.hermes/profiles/designer/artifacts")) / "wordmark-commissioned.png"
OUT = Path(os.environ.get("GOODCISO_ARTIFACTS", "/Users/alfie/.hermes/profiles/designer/artifacts")) / "wordmark-overlay.png"

# The wordmark occupies rows 533-591 of the original artwork. The crop
# starts at 528 so the row indices below are relative to that.
CROP_TOP = 528
WORDMARK_ROWS = slice(5, 64)


def ink_box(img: Image.Image, arr=None) -> tuple[int, int, int, int]:
    a = np.asarray(img) if arr is None else arr
    ys, xs = np.nonzero(a < 128)
    return int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())


def main() -> None:
    im = Image.open(ART).convert("L")
    region = im.crop((280, CROP_TOP, 710, 597))
    ra = np.asarray(region)
    # The wordmark's own ink, excluding the shield's tail above it. The
    # crop starts at row 528 and the wordmark starts at 533.
    band = ra[WORDMARK_ROWS, :]
    rows = np.nonzero(band.any(axis=1))[0]
    xs = np.nonzero(band.any(axis=0))[0]
    top = int(rows.min()) + WORDMARK_ROWS.start
    bottom = int(rows.max()) + WORDMARK_ROWS.start
    o = region.crop((int(xs.min()), top, int(xs.max()) + 1, bottom + 1))

    n = Image.open(NEW).convert("L")
    na = np.asarray(n)
    nx0, nx1, ny0, ny1 = ink_box(n, na)
    n = n.crop((nx0, ny0, nx1 + 1, ny1 + 1))

    W = 1000
    o2 = o.resize((W, int(o.size[1] * W / o.size[0])), Image.LANCZOS)
    n2 = n.resize((W, int(n.size[1] * W / n.size[0])), Image.LANCZOS)
    # A midpoint threshold on greyscale, for both. The JPEG's edges run
    # about two soft pixels; the vector's run one. Comparing at a
    # midpoint is fair to both.
    A = np.asarray(o2) < 128
    B = np.asarray(n2) < 128

    # Baseline-align: neither word has a descender, so the bottom of the
    # ink is the baseline for both.
    H = max(A.shape[0], B.shape[0]) + 10
    pa = np.zeros((H, W), dtype=bool)
    pb = np.zeros((H, W), dtype=bool)
    pa[H - A.shape[0] - 2 : H - 2, :] = A
    pb[H - B.shape[0] - 2 : H - 2, :] = B

    canvas = np.full((H, W, 3), 255, dtype=np.uint8)
    canvas[:, :, 0] = np.where(pa, 170, 255)
    canvas[:, :, 1] = np.where(pb, 170, 255)
    Image.fromarray(canvas).save(OUT)

    inter = int((pa & pb).sum())
    union = int((pa | pb).sum())
    print(f"   original ink     {int(pa.sum())}")
    print(f"   commissioned ink {int(pb.sum())}")
    print(f"   IoU (as aligned) {inter / union:.3f}")

    # The shift-optimised IoU separates SHAPE agreement from ALIGNMENT
    # error. Thin strokes are very sensitive to sub-pixel offsets, so an
    # unaligned IoU understates the typeface match.
    best = (0.0, 0, 0)
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            shifted = np.zeros_like(pb)
            ys0 = max(0, dy)
            ys1 = min(H, H + dy)
            xs0 = max(0, dx)
            xs1 = min(W, W + dx)
            shifted[ys0:ys1, xs0:xs1] = pb[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            u = int((pa | shifted).sum())
            if u:
                i = int((pa & shifted).sum())
                v = i / u
                if v > best[0]:
                    best = (v, dx, dy)
    print(f"   IoU (best shift) {best[0]:.3f}  at dx {best[1]}, dy {best[2]}")
    print(f"   heights: original {A.shape[0]}, commissioned {B.shape[0]}")
    print(f"   overlay -> {OUT}")


if __name__ == "__main__":
    main()
