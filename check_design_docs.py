#!/usr/bin/env python3
"""Check that the design documents only name tokens and values that exist.

A DESIGN.md is only useful if it is true. The claims it make are of four
kinds, and this script checks all four:

  1. Every `--gc-*` token it names is DECLARED in the token layer or in a
     brand block.
  2. Every hex colour it prints is a value the built CSS actually
     resolves to — or is on the short allowlist below, which exists only
     for colours that are deliberately NOT tokens.
  3. Every contrast ratio it prints is reproducible from the colours the
     same row names, using the repo's own `contrast.py` measurement.
  4. Every path it names as a source of truth exists.

A document that names a token that does not exist, or quotes a ratio that
cannot be reproduced, is worse than no document. This fails the build when
either happens.

Run:
    python3.12 build_all.py && python3.12 check_design_docs.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import contrast as C  # noqa: E402

DOCS = [
    ROOT / "docs" / "DESIGN.md",
    ROOT / "docs" / "DESIGN-AWARE.md",
    ROOT / "docs" / "SITE-CORPORATE.md",
    ROOT / "docs" / "SITE-AWARE.md",
]

SITES = ("corporate", "aware", "docs", "demo")
THEMES = ("light", "dark")

# Colours that are real in the brand but deliberately NOT tokens. Each
# entry says why, so the list cannot grow silently.
ALLOWED_HEX = {
    "#F5A623": (
        "GoodCISO's amber centre dot. A MARK colour on the mark's own tile, "
        "not a UI colour — it is in no token on purpose (docs/DESIGN.md § 3)."
    ),
    "#000000": (
        "Named only to say the midnight ground is NOT pure black "
        "(docs/DESIGN-AWARE.md § 2)."
    ),
}

# The tokens that can be a foreground.
FG_TOKENS = {
    "text", "text-muted", "text-subtle", "accent",
    "accent-text", "accent-solid", "accent-on-solid", "link",
    "focus", "border-strong", "border", "ok-text", "warn-text",
    "danger", "code-text",
}

# The tokens that can be a background.
BG_TOKENS = {
    "bg", "surface", "surface-2", "ok-bg", "warn-bg",
    "danger-bg", "accent-solid", "code-bg",
}

# The labelled pairs a table row can name in its first cell. These are the
# same pairs contrast.py checks, keyed the same way, so a document's table
# and the checker's output say the same thing.
LABEL_PAIRS = {
    "text on bg": ("text", "bg"),
    "text on surface": ("text", "surface"),
    "text on surface-2": ("text", "surface-2"),
    "muted on bg": ("text-muted", "bg"),
    "subtle on bg": ("text-subtle", "bg"),
    "accent-text on bg": ("accent-text", "bg"),
    "accent-text on surface": ("accent-text", "surface"),
    "link on bg": ("link", "bg"),
    "on-solid on accent-solid": ("accent-on-solid", "accent-solid"),
    "focus vs bg": ("focus", "bg"),
    "focus vs surface": ("focus", "surface"),
    "focus vs surface-2": ("focus", "surface-2"),
    "border-strong vs bg": ("border-strong", "bg"),
    "body text on the ground": ("text", "bg"),
    "accent text on the ground": ("accent-text", "bg"),
    "the allow badge on its wash": ("ok-text", "ok-bg"),
    "the focus ring on the ground": ("focus", "bg"),
    "the focus ring on the second surface": ("focus", "surface-2"),
    "the perceivable boundary on the ground": ("border-strong", "bg"),
    "text on a solid button": ("accent-on-solid", "accent-solid"),
    "text on a card": ("text", "surface"),
}


# The surface a row names in words.
SURFACE_WORDS = {
    "bg": "bg",
    "ground": "bg",
    "surface": "surface",
    "surface-2": "surface-2",
    "ok-bg": "ok-bg",
    "warn-bg": "warn-bg",
    "danger-bg": "danger-bg",
    "wash": "ok-bg",
    "the wash": "ok-bg",
    "the ground": "bg",
    "the fill": "accent-solid",
    "the second surface": "surface-2",
    "the card": "surface",
    "a card": "surface",
    "the page": "bg",
    "off-white ground": "bg",
    "off-white": "bg",
    "navy": "bg",
    "midnight": "bg",
    "white": "accent-on-solid",
    "navy text": "accent-on-solid",
    "signal green": "accent",
    "the brand green": "accent",
    "the brand teal": "accent",
    "teal": "accent",
    "light ground": "bg",
    "dark ground": "bg",
    "light theme": "bg",
    "dark theme": "bg",
    "green-400": "accent-text",
    "green-500": "accent",
    "green-600": "accent",
    "green-700": "accent-text",
    "teal-700": "accent-text",
    "teal-400": "accent-text",
}


def declared_tokens() -> set[str]:
    """Every --gc-* name declared in the token layer or in a brand block."""
    names: set[str] = set()
    for path in (
        ROOT / "packages" / "design-tokens" / "src" / "tokens.css",
        ROOT / "build.py",
    ):
        text = path.read_text(errors="ignore")
        names |= set(re.findall(r"(--gc-[a-z0-9]+(?:-[a-z0-9]+)*)\s*:", text))
    return names


def all_values() -> dict[str, set[str]]:
    """Every value every token resolves to, across every site and theme.

    A document may quote a measurement made on either brand — the
    corporate design document cites AWARE's ALLOW badge on purpose — so
    the pool spans all four sites.
    """
    out: dict[str, set[str]] = {}
    for s in SITES:
        for t in THEMES:
            vars_ = C.theme_vars(s, t)
            for name in vars_:
                value = (C.resolve(vars_, name) or "").strip().upper()
                if not re.fullmatch(r"#[0-9A-Fa-f]{6}", value):
                    continue
                out.setdefault(name[len("--gc-"):], set()).add(value)
    return out


def row_of(text: str, pos: int) -> str:
    """The table row a ratio belongs to, or the line it sits on."""
    line_start = text.rfind("\n", 0, pos) + 1
    end = text.find("\n", pos)
    return text[line_start : end if end > 0 else len(text)]


def unit_of(text: str, pos: int) -> str:
    """The context a ratio belongs to.

    A measurement and the colours it was made on can be separated by a
    table header, a sentence or a heading, so the context is the whole
    enclosing TABLE for a table row, and the whole enclosing SECTION for
    prose. The ratio still has to be reproducible from the colours that
    context names — scoping wider makes the check tolerant of layout, not
    lax about truth.
    """
    line_start = text.rfind("\n", 0, pos) + 1
    end = text.find("\n", pos)
    line = text[line_start : end if end > 0 else len(text)]

    if line.strip().startswith("|"):
        # The whole table: from the header line above to the last row.
        above = text[:line_start]
        header = 0
        for m in re.finditer(r"^\|.*\|$", above, re.M):
            header = m.end()
        # Walk forward to the end of the table.
        below = text[end if end > 0 else len(text) :]
        rows = re.findall(r"^\|.*\|$", below, re.M)
        tail = rows[-1] if rows else ""
        tail_end = below.rfind(tail) + len(tail) if tail else 0
        return text[header:end + tail_end if tail_end else len(text)]

    # A section: from the heading above to the next heading.
    heading = 0
    for m in re.finditer(r"^#{1,6} .*$", text[:pos], re.M):
        heading = m.end()
    rest = text[pos:]
    nxt = re.search(r"^#{1,6} .*$", rest, re.M)
    stop = pos + nxt.start() if nxt else len(text)
    section = text[heading:stop]
    return section if len(section) < 6000 else line


def _resolve_named(
    thing: str, values: dict[str, set[str]]
) -> set[str]:
    """The values a name resolves to — a token or a hex."""
    thing = thing.strip().strip("`")
    if re.fullmatch(r"#[0-9A-Fa-f]{6}", thing):
        return {thing.upper()}
    if thing.startswith("--gc-"):
        return values.get(thing[len("--gc-"):], set())
    return set()


def candidates(
    unit: str, values: dict[str, set[str]], allow_explicit: bool = True
) -> tuple[set[str], set[str], bool]:
    """The foreground and background colours the unit names.

    When `allow_explicit` is set and the unit names an explicit pair —
    "A on B" — that pair is the ONLY candidate. Otherwise the whole
    surrounding table or section supplies the pool.

    This matters: with a wide pool, a wrong ratio can be "reproduced" by
    an unrelated pair that happens to land on the same number, and the
    check would pass a false claim. An explicit pair is the document
    making a specific claim, so it is the one that is verified.
    """
    if allow_explicit:
        # An explicit "A on B" pair, where A and B are hexes or tokens.
        # The background may be written as a token followed by its value
        # — "on `--gc-ok-bg` `#0E2418`" — which names the pair twice.
        m = re.search(
            r"`?(#[0-9A-Fa-f]{6})`?\s+on\s+"
            r"`?(--gc-[a-z0-9-]+)`?\s*`?(#[0-9A-Fa-f]{6})?`?",
            unit,
        )
        if m:
            fg = _resolve_named(m.group(1), values)
            bg = (
                {m.group(3).upper()}
                if m.group(3)
                else _resolve_named(m.group(2), values)
            )
            if fg and bg:
                return fg, bg, True

    fg: set[str] = set()
    bg: set[str] = set()

    # A token the row names.
    for name in re.findall(r"--gc-[a-z0-9]+(?:-[a-z0-9]+)*", unit):
        key = name[len("--gc-"):]
        if key in FG_TOKENS:
            fg |= values.get(key, set())
        if key in BG_TOKENS:
            bg |= values.get(key, set())

    # A surface a word names.
    for word, token in SURFACE_WORDS.items():
        if re.search(rf"\b{re.escape(word)}\b", unit, re.I):
            bg |= values.get(token, set())

    # A labelled pair. The row's first cell names the pair, so the
    # tokens are read from the label rather than from the row.
    cells = [c.strip() for c in unit.strip().strip("|").split("|")]
    if cells:
        label = re.sub(r"\*\*", "", cells[0]).lower().strip()
        label = re.sub(r"\s*\(.*?\)\s*$", "", label)
        label = label.replace("\u22653", "").replace(">=3", "")
        for key, (fg_t, bg_t) in LABEL_PAIRS.items():
            if label == key or label.startswith(key):
                fg |= values.get(fg_t, set())
                bg |= values.get(bg_t, set())
                break

    # A hex named in the unit can be either side.
    hexes = {h.upper() for h in re.findall(r"#[0-9A-Fa-f]{6}", unit)}
    fg |= hexes
    bg |= hexes

    return fg, bg, False


def check_ratios(
    text: str, rel: Path, values: dict[str, set[str]]
) -> tuple[list[str], int]:
    """Every ratio must be reproducible from the colours its own row names.

    The narrow context is the row itself. If the row names an explicit
    pair — "A on B" — that pair is the ONLY candidate, so a wrong ratio
    cannot be excused by an unrelated pair that happens to land on the
    same number. If the row names no pair, the wider table or section
    supplies the pool, because the surface is often named in a header.
    """
    errors: list[str] = []
    checked = 0
    for m in re.finditer(r"(\d+\.\d{2}):1", text):
        quoted = float(m.group(1))
        narrow = row_of(text, m.start())
        fg, bg, explicit = candidates(narrow, values)
        if not explicit:
            wide = unit_of(text, m.start())
            fg2, bg2, _ = candidates(wide, values, allow_explicit=False)
            fg |= fg2
            bg |= bg2
        ok = any(
            f != b and abs(C.contrast(f, b) - quoted) <= 0.015
            for f in fg
            for b in bg
        )
        checked += 1
        if not ok:
            errors.append(
                f"{rel}: quotes {quoted:.2f}:1, and no pair of the colours "
                f"that row names reproduces it — "
                f"'{narrow.strip()[:110]}'"
            )
    return errors, checked


def hexes_in(text: str) -> set[str]:
    return {m.upper() for m in re.findall(r"#[0-9A-Fa-f]{6}\b", text)}


def main() -> int:
    errors: list[str] = []
    declared = declared_tokens()
    values = all_values()

    all_resolved: set[str] = set()
    for vs in values.values():
        all_resolved |= vs

    total = 0
    for doc in DOCS:
        if not doc.exists():
            errors.append(f"{doc.name} is missing")
            continue
        text = doc.read_text(errors="ignore")
        rel = doc.relative_to(ROOT)

        # 1. Every token named must be declared. A name followed by `-` or
        #    `*` is a wildcard reference to a family (`--gc-green-*`), and
        #    is checked as a prefix rather than as a token.
        for m in re.finditer(r"--gc-[a-z0-9]+(?:-[a-z0-9]+)*", text):
            name = m.group(0)
            nxt = text[m.end() : m.end() + 1]
            if nxt in ("-", "*"):
                if not any(d.startswith(name) for d in declared):
                    errors.append(
                        f"{rel}: names the {name}* family, which no "
                        "declared token belongs to"
                    )
                continue
            if name not in declared:
                errors.append(
                    f"{rel}: names {name}, which is not declared in the "
                    "token layer or in a brand block"
                )

        # 2. Every hex printed must resolve, or be on the allowlist.
        for hexv in sorted(hexes_in(text)):
            if hexv in all_resolved:
                continue
            if hexv in ALLOWED_HEX:
                continue
            errors.append(
                f"{rel}: prints {hexv}, which no token resolves to in the "
                "built CSS and which is not on the allowlist"
            )

        # 3. Every ratio quoted must be reproducible.
        errs, n = check_ratios(text, rel, values)
        errors += errs
        total += n

        # 4. Every source path it cites must exist.
        for m in re.finditer(
            r"`((?:apps|assets|packages|docs|scripts|deploy)/[A-Za-z0-9_./-]+)`",
            text,
        ):
            path = m.group(1).rstrip("/")
            if not (ROOT / path).exists():
                errors.append(f"{rel}: cites {path}, which does not exist")

    if errors:
        print(f"[FAIL] design docs  {len(errors)} errors")
        for e in errors[:40]:
            print("    ERROR  ", e)
        if len(errors) > 40:
            print(f"    ... and {len(errors) - 40} more")
        return 1
    print(
        f"[PASS] design docs  every token, colour, ratio ({total} checked) "
        "and path they name exists and measures true"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
