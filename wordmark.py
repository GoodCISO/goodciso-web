#!/usr/bin/env python3
"""Render the commissioned GoodCISO wordmark at any size and colour.

The wordmark exists once, as `assets/brand/goodciso-wordmark-vector.svg`.
Every raster surface - the social card, the LinkedIn avatar and cover, the
favicon tile - composites THAT, rather than re-drawing the text in a
font. Re-drawing it is how the LinkedIn cover came to carry the wordmark
in Inter 700 while the website carried it in Poppins Bold.

The SVG's paths are the source of truth. The fill colour is a parameter,
because the colour belongs to the surface: the website and the favicon
tile use the brand navy, and the social card and the LinkedIn cover set
the wordmark in white on a dark ground.

The renderer uses sharp, which is already a dependency of the AWARE
repository's toolchain and is used by every other asset generator here.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
BRAND = ROOT / "assets" / "brand"
WORDMARK_SVG = BRAND / "goodciso-wordmark-vector.svg"

# Node is on the PATH on the CI runner; on this machine it is installed
# under Homebrew. Prefer the PATH.
NODE = shutil.which("node") or "/opt/homebrew/bin/node"

# sharp is not a dependency of this repository. The render worked
# because of a GLOBAL npm install, and the path that was assumed - the
# AWARE checkout's node_modules - does not have it at all.
#
# So the candidates are DISCOVERED: the global npm root first, then the
# local node_modules, then the global npm prefix. An explicit
# SHARP_ROOT overrides all of them.
def _npm_global_root() -> str:
    """The global node_modules directory, as npm itself reports it.

    Deriving it from the npm binary's path is a guess: the prefix
    differs between a Homebrew install, a system install and a
    setup-node install. `npm root -g` is the authoritative answer.
    """
    npm = shutil.which("npm")
    if not npm:
        return ""
    try:
        r = subprocess.run(
            [npm, "root", "-g"], capture_output=True, text=True, timeout=60
        )
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except Exception:
        pass
    return ""


def _sharp_candidates() -> list[str]:
    """The directories that might hold sharp, most likely first."""
    out: list[str] = []
    env = os.environ.get("SHARP_ROOT")
    if env:
        out.append(env)
    global_root = _npm_global_root()
    if global_root:
        # `npm root -g` IS the node_modules directory, and sharp sits
        # inside it. The working directory for require("sharp") is this
        # directory's PARENT, because require() walks up.
        out.append(str(Path(global_root).parent))
        out.append(global_root)
    out.append(str(ROOT / "node_modules"))
    for extra in (
        "/Users/alfie/.npm-global/lib/node_modules",
        "/Users/alfie/.npm-global/node_modules",
        "/opt/homebrew/lib/node_modules",
        "/usr/local/lib/node_modules",
        "/usr/lib/node_modules",
    ):
        out.append(extra)
    return out


def sharp_root() -> str:
    """A working directory from which Node can require("sharp").

    Node's module resolution walks UP from the working directory,
    looking for a node_modules directory. So the working directory must
    be the PARENT of the directory that holds sharp:

        /usr/local/lib/node_modules/sharp  ->  cwd /usr/local/lib

    Returning the directory that holds sharp itself would not work:
    Node would look for .../node_modules/node_modules/sharp.
    """
    seen = []
    for cand in _sharp_candidates():
        if cand in seen:
            continue
        seen.append(cand)
        p = Path(cand)
        # sharp sits directly in this directory.
        if (p / "sharp").exists():
            return str(p)
        # sharp sits in this directory's node_modules.
        if (p / "node_modules" / "sharp").exists():
            return str(p)
        # sharp sits in a node_modules ONE level down, and this
        # directory is its parent - which is exactly the global case.
        nm = p / "node_modules"
        if nm.is_dir():
            for child in nm.iterdir():
                if child.name == "sharp" and child.is_dir():
                    return str(p)
    raise RuntimeError(
        "sharp is not available. It is not a dependency of this "
        "repository, so the renderer borrows it from wherever it is "
        "installed. Looked in: " + ", ".join(seen) + ". Install it with "
        "'npm install -g sharp', or set SHARP_ROOT to a directory that "
        "has it."
    )

# The wordmark's own geometry, from the SVG's viewBox.
WORDMARK_VIEWBOX = (381.13, 55.35)


class Wordmark:
    """The commissioned wordmark, renderable at any size and colour."""

    def __init__(self, colour: str = "#030712"):
        if not WORDMARK_SVG.exists():
            raise FileNotFoundError(
                f"{WORDMARK_SVG} is missing - run commission_wordmark.py"
            )
        self.colour = colour
        self._svg = WORDMARK_SVG.read_text(encoding="utf-8")

    def svg(self, colour: str | None = None) -> str:
        """The wordmark as an SVG string, in the requested colour."""
        c = colour or self.colour
        return self._svg.replace("__GC_WORDMARK_FILL__", c)

    def render(self, height: int, colour: str | None = None) -> Image.Image:
        """The wordmark as a transparent RGBA image, `height` pixels tall."""
        out = Path("/tmp/_wordmark_render.png")
        svg = self.svg(colour)
        tmp_svg = Path("/tmp/_wordmark.svg")
        tmp_svg.write_text(svg, encoding="utf-8")
        script = (
            "const sharp=require('sharp');"
            "sharp(process.argv[1],{density:600})"
            ".resize({height:Number(process.argv[3]),fit:'inside'})"
            ".png().toFile(process.argv[2])"
            ".then(i=>console.log(i.width+'x'+i.height))"
            ".catch(e=>{console.error('ERR',e.message);process.exit(1);});"
        )
        r = subprocess.run(
            [NODE, "-e", script, str(tmp_svg), str(out), str(height)],
            cwd=sharp_root(),
            capture_output=True,
            text=True,
            timeout=120,
        )
        if r.returncode != 0 or not out.exists():
            raise RuntimeError(f"wordmark render failed: {r.stderr[:300]}")
        return Image.open(out).convert("RGBA")

    def paste_onto(
        self,
        canvas: Image.Image,
        x: int,
        y: int,
        height: int,
        colour: str | None = None,
    ) -> int:
        """Composite the wordmark onto a canvas. Returns its width."""
        art = self.render(height, colour)
        canvas.paste(art, (int(x), int(y)), art)
        return art.size[0]


if __name__ == "__main__":
    w = Wordmark()
    img = w.render(120)
    print(f"rendered {img.size[0]}x{img.size[1]}")
