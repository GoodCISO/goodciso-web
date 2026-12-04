#!/usr/bin/env python3
"""Check that the design documents only name tokens and values that exist.

A DESIGN.md is only useful if it is true. The claims it makes are of four
kinds, and this script checks all four:

  1. Every `--gc-*` token it names is DECLARED in the token layer or in a
     brand block.
  2. Every hex colour it prints is a value the built CSS actually
     resolves to - for the brand the document is about - or is on the
     short allowlist below, which exists only for colours that are
     deliberately NOT tokens.
  3. Every contrast ratio it prints is reproducible from the PAIR it was
     measured on, using the repo's own `contrast.py` measurement.
  4. Every path it names as a source of truth exists.

A document that names a token that does not exist, or quotes a ratio that
cannot be reproduced, is worse than no document. This fails the build when
either happens.

HOW A RATIO IS READ
-------------------
A ratio is only meaningful against a PAIR. Each ratio in these documents
carries its pair in one of these forms, and the checker reads them:

  | `--gc-accent-text` | ... | **5.29:1** on `--gc-bg` |
      the row's token is the FOREGROUND; "on <surface>" names the
      BACKGROUND.

  | `--gc-accent-solid` | ... | 5.53:1 with white on `--gc-accent-solid` |
      "with <fg> on <bg>" names BOTH sides.

  | `--gc-accent-solid` | ... | 5.53:1 with white |
      "with <fg>" names the FOREGROUND; the row's token is the BACKGROUND.

  | `--gc-ok-text` on `--gc-ok-bg` | ... | **5.31:1** |
      the row's first cell names the pair.

  `#007669` on `#F8FAFC` is 5.29:1.
      prose names both sides.

  | Body text on the ground | **15.19:1** (dark), **17.06:1** (light) |
      a labelled summary row; the label carries the pair.

A surface may be named by token, by hex, or by one of the words the design
system itself uses ("the ground", "a card", "the wash", "the fill").
Anything that does not fit one of these forms is not a checkable claim,
and the checker reports it rather than guessing.

WHY THIS IS STRICT ON PURPOSE
-----------------------------
A ratio is only meaningful against a specific brand and a specific theme.
GoodCISO teal `#00A896` on the corporate off-white is 2.85:1; AWARE's
Signal green `#22C55E` on the AWARE off-white is 2.18:1. If the checker
pooled every colour from every site and every theme, a false ratio could
be "reproduced" by an unrelated pair that happened to land on the same
number - and the check would pass a false claim. So every document is
scoped to the brand it is about, a table under a "Light theme" or "Dark
theme" heading is scoped to that theme, and a claim is measured ONLY
against the pair its own row names.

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

# Which brand each document is about. The pool of colours a document may
# draw on is the pool of the brand it describes.
DOCS = {
    "docs/DESIGN.md": ("corporate",),
    "docs/SITE-CORPORATE.md": ("corporate",),
    "docs/DESIGN-AWARE.md": ("aware", "docs", "demo"),
    "docs/SITE-AWARE.md": ("aware", "docs", "demo"),
}

THEMES = ("light", "dark")

# Colours that are real in the brand but deliberately NOT tokens, or that
# belong to the OTHER brand and are named on purpose (to say a colour does
# not belong here). Each entry says why, so the list cannot grow silently.
ALLOWED_HEX = {
    "#F5A623": (
        "GoodCISO's amber centre dot. A MARK colour on the mark's own tile, "
        "not a UI colour - it is in no token on purpose (docs/DESIGN.md 3)."
    ),
    "#000000": (
        "Named only to say the midnight ground is NOT pure black "
        "(docs/DESIGN-AWARE.md 2)."
    ),
    # Cross-brand mentions. Each is a sentence that says the OTHER brand's
    # colour does not belong on this brand's surfaces.
    "#22C55E": (
        "AWARE's Signal green, named on purpose to say it must not appear "
        "on goodciso.org, or to describe AWARE's own ramp step."
    ),
    "#16A34A": (
        "AWARE's light-theme accent, named on purpose to describe AWARE's "
        "own ramp step, or to say it must not appear on goodciso.org."
    ),
    "#4ADE80": (
        "AWARE's dark-theme accent TEXT step. The corporate design document "
        "names it once, to explain WHY AWARE's ALLOW badge takes that ramp "
        "step rather than the bright fill step."
    ),
    "#15803D": (
        "AWARE's light-theme accent TEXT step, named on purpose to describe "
        "AWARE's own ramp."
    ),
    "#0B1220": (
        "AWARE's midnight ground. The corporate document names it once, in "
        "the cross-brand note, to say the two brands' grounds differ."
    ),
    "#030712": (
        "GoodCISO's navy. The AWARE document names it once, in the "
        "cross-brand note, to say the two brands' grounds differ."
    ),
}

# The tokens that can be a foreground.
FG_NAMES = frozenset((
    "text", "text-muted", "text-subtle", "accent",
    "accent-text", "accent-solid", "accent-on-solid", "link",
    "focus", "border-strong", "border", "ok-text", "warn-text",
    "danger", "code-text", "green-400", "green-500", "green-600",
    "green-700",
))

# The tokens that can be a background.
BG_NAMES = frozenset((
    "bg", "surface", "surface-2", "ok-bg", "warn-bg",
    "danger-bg", "accent-solid", "code-bg", "green-50",
))

# The words the design system uses for a BACKGROUND, and the token each
# one means. Longest first: the first match wins.
BG_WORDS = (
    ("the second surface", "surface-2"),
    ("surface-2", "surface-2"),
    ("the code background", "code-bg"),
    ("the ok wash", "ok-bg"),
    ("the warn wash", "warn-bg"),
    ("the danger wash", "danger-bg"),
    ("the off-white ground", "bg"),
    ("off-white ground", "bg"),
    ("the wash", "ok-bg"),
    ("the ground", "bg"),
    ("the page", "bg"),
    ("a card", "surface"),
    ("the card", "surface"),
    ("the fill", "accent-solid"),
    ("the surface", "surface"),
    ("navy", "bg"),
    ("midnight", "bg"),
    ("white", "surface"),
    ("bg", "bg"),
    ("surface", "surface"),
)

# The words that mean a FOREGROUND.
FG_WORDS = (
    ("navy text", "accent-on-solid"),
    ("midnight text", "accent-on-solid"),
    ("white text", "accent-on-solid"),
    ("the focus ring", "focus"),
    ("the brand colour", "accent"),
    ("the brand color", "accent"),
    ("signal green", "accent"),
    ("brand green", "accent"),
    ("brand teal", "accent"),
    ("the accent", "accent"),
    ("white", "accent-on-solid"),
)

# The labelled summary rows in the accessibility tables, and the pair each
# label names. These are the only rows where the LABEL, rather than a
# token in the row, carries the pair.
LABEL_PAIRS = {
    "body text on the ground": ("text", "bg"),
    "text on the ground": ("text", "bg"),
    "accent text on the ground": ("accent-text", "bg"),
    "the allow badge on its wash": ("ok-text", "ok-bg"),
    "the focus ring on the ground": ("focus", "bg"),
    "the focus ring on the second surface": ("focus", "surface-2"),
    "the focus ring on a card": ("focus", "surface"),
    "the perceivable boundary on the ground": ("border-strong", "bg"),
    "text on a solid button": ("accent-on-solid", "accent-solid"),
    "text on bg": ("text", "bg"),
    "text on surface": ("text", "surface"),
    "muted on bg": ("text-muted", "bg"),
    "accent text on bg": ("accent-text", "bg"),
    "accent text on surface": ("accent-text", "surface"),
    "link on bg": ("link", "bg"),
    "focus vs bg": ("focus", "bg"),
    "focus vs surface": ("focus", "surface"),
    "focus vs surface-2": ("focus", "surface-2"),
    "border-strong vs bg": ("border-strong", "bg"),
    "on-solid on accent-solid": ("accent-on-solid", "accent-solid"),
}

RATIO_RE = re.compile(r"(\d+\.\d{2}):1")
PAIR_RE = re.compile(
    r'`?((?:--gc-[a-z0-9-]+|#[0-9A-Fa-f]{6}))`?\s+on\s+'
    r'`?((?:--gc-[a-z0-9-]+|#[0-9A-Fa-f]{6}))`?'
)
TOKEN_RE = re.compile(r"--gc-[a-z0-9]+(?:-[a-z0-9]+)*")
GC_NAME = re.compile(r"--gc-[a-z0-9]+(?:-[a-z0-9]+)*")
HEX_RE = re.compile(r"#[0-9A-Fa-f]{6}")


def scoped_values(sites: tuple, themes: tuple) -> dict:
    """Every value every token resolves to, for the given sites and themes."""
    out: dict = {}
    for s in sites:
        for t in themes:
            vars_ = C.theme_vars(s, t)
            for name in vars_:
                value = (C.resolve(vars_, name) or "").strip().upper()
                if not re.fullmatch(r"#[0-9A-Fa-f]{6}", value):
                    continue
                out.setdefault(name[len("--gc-"):], set()).add(value)
    return out


def resolve_one(name: str, values: dict) -> set:
    """The colours a single named colour resolves to.

    The name may be a full token ("--gc-bg") or the bare key ("bg") that
    `values` is keyed by.
    """
    name = name.strip().strip("`")
    if not name:
        return set()
    if re.fullmatch(r"#[0-9A-Fa-f]{6}", name):
        return {name.upper()}
    key = name[len("--gc-"):] if name.startswith("--gc-") else name
    return values.get(key, set())


def resolve_bg(phrase: str, values: dict) -> set:
    """The background a phrase names."""
    phrase = phrase.strip().strip("`*_ ")
    if not phrase:
        return set()
    if HEX_RE.fullmatch(phrase):
        return {phrase.upper()}
    if phrase.startswith("--gc-"):
        return resolve_one(phrase, values)
    for word, key in BG_WORDS:
        if re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", phrase, re.I):
            return resolve_one(key, values)
    return set()


def resolve_fg(phrase: str, values: dict) -> set:
    """The foreground a phrase names."""
    phrase = phrase.strip().strip("`*_ ")
    if not phrase:
        return set()
    if HEX_RE.fullmatch(phrase):
        return {phrase.upper()}
    if phrase.startswith("--gc-"):
        return resolve_one(phrase, values)
    for word, key in FG_WORDS:
        if re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", phrase, re.I):
            return resolve_one(key, values)
    return set()


def cells_of(unit: str) -> list:
    """The cells of a markdown table row."""
    if not unit.strip().startswith("|"):
        return []
    return [c.strip() for c in unit.strip().strip("|").split("|")]


def label_pair(label: str):
    """The pair a labelled summary row names."""
    label = re.sub(r"\*\*", "", label).lower().strip()
    label = re.sub(r"\s*\(.*?\)\s*$", "", label).strip()
    label = label.replace("≥3", "").replace(">=3", "").strip()
    return LABEL_PAIRS.get(label)


def themes_for(text: str, pos: int) -> tuple:
    """The theme a ratio is scoped to, from the heading above it.

    A table under "#### Light theme" is the light theme's table. Anything
    else may be either theme, because prose often says "in light" and "in
    dark" in the same sentence.
    """
    above = text[:pos]
    heads = list(re.finditer(r"^#{1,6} .*$", above, re.M))
    if heads:
        head = heads[-1].group(0).lower()
        if "light theme" in head:
            return ("light",)
        if "dark theme" in head:
            return ("dark",)
    return THEMES


def unit_of(text: str, pos: int) -> tuple:
    """The context a ratio belongs to.

    A table row is checked against the row itself. A ratio in prose is
    checked against its PARAGRAPH - the paragraph is the smallest block
    that reliably contains both sides of a pair, because a sentence may
    split one. The paragraph is still far tighter than the document.
    """
    line_start = text.rfind("\n", 0, pos) + 1
    end = text.find("\n", pos)
    line = text[line_start : end if end > 0 else len(text)]
    if line.strip().startswith("|"):
        return line, line_start

    start = text.rfind("\n\n", 0, pos)
    start = 0 if start < 0 else start + 2
    nxt = text.find("\n\n", pos)
    stop = len(text) if nxt < 0 else nxt
    return text[start:stop], start


def row_subject(cells: list) -> tuple:
    """The (fg, bg) a table row's FIRST CELL names, if it names a pair.

    A row whose first cell is "A on B" names its pair outright. A row whose
    first cell names one token is about that token; whether it is the
    foreground or the background depends on the measured cell.
    """
    if not cells:
        return "", ""
    first = cells[0]
    on_pair = re.search(
        r"(--gc-[a-z0-9-]+)\s+on\s+(--gc-[a-z0-9-]+)", first
    )
    if on_pair:
        return (
            on_pair.group(1)[len("--gc-"):],
            on_pair.group(2)[len("--gc-"):],
        )
    toks = [t[len("--gc-"):] for t in GC_NAME.findall(first)]
    if len(toks) == 1:
        return toks[0], ""
    if len(toks) >= 2:
        fg_only = [t for t in toks if t in FG_NAMES and t not in BG_NAMES]
        bg_only = [t for t in toks if t in BG_NAMES and t not in FG_NAMES]
        if fg_only and bg_only:
            return fg_only[0], bg_only[0]
        for t in toks:
            if t in FG_NAMES:
                return t, ""
        for t in toks:
            if t in BG_NAMES:
                return "", t
    return "", ""


def label_pair_for(unit: str):
    """The pair a labelled summary row names, if the row is one.

    A row like "| Body text on the ground | **15.19:1** (dark), **17.06:1**
    (light) |" carries its pair in the LABEL rather than in a token, so
    it is read from the label.
    """
    cells = cells_of(unit)
    if not cells:
        return None
    label = re.sub(r"\*\*", "", cells[0]).lower().strip()
    label = re.sub(r"\s*\(.*?\)\s*$", "", label).strip()
    label = label.replace("≥3", "").replace(">=3", "").strip()
    return LABEL_PAIRS.get(label)


def pair_at(unit: str, values: dict, ratio_pos: int) -> tuple:
    """The (fg, bg) pair the ratio at `ratio_pos` claims, and its theme.

    A ratio is only meaningful against a pair, so every ratio in these
    documents states its pair explicitly, in one of two forms:

      **5.29:1** (`--gc-accent-text` on `--gc-bg`)
          the pair, in parentheses, right next to the number.

      `--gc-text` on `--gc-bg` ... 17.06:1
          the pair, in the same cell or sentence as the number.

    Each ratio is bound to the pair in its OWN SEGMENT. The unit is split
    at the ratios, so a sentence that measures two pairs side by side
    cannot let the first ratio borrow the second pair - which is the
    mistake a "nearest pair anywhere in the unit" rule would let
    through, and the mistake this check exists to prevent.
    """
    # This ratio's span.
    rm = RATIO_RE.search(unit, ratio_pos)
    if rm is None:
        return set(), set()
    ratio_start = rm.start()
    ratio_end = rm.end()

    # The pairs in the unit, in order.
    pairs = []
    for m in PAIR_RE.finditer(unit):
        fg = resolve_one(m.group(1), values)
        bg = resolve_one(m.group(2), values)
        if fg and bg:
            pairs.append((m.start(), m.end(), fg, bg))

    # The ratios in the unit, in order.
    ratios = [m.start() for m in RATIO_RE.finditer(unit)]

    # This ratio's segment: the text between the previous ratio's END and
    # the next ratio's START. The pair that belongs to this ratio is the
    # one in this segment - it may sit before the number or after it.
    lo = 0
    hi = len(unit)
    prev_end = 0
    for m in RATIO_RE.finditer(unit):
        if m.start() == ratio_pos:
            # This ratio. The segment starts where the PREVIOUS ratio
            # ended and ends where the NEXT one starts.
            lo = prev_end
            continue
        if m.start() > ratio_pos:
            hi = m.start()
            break
        prev_end = m.end()

    # The pair in this segment. The pair may sit BEFORE the number
    # ("`#22C55E` on `#0E2418` is 7.18:1") or AFTER it ("7.18:1
    # (`#22C55E` on `#0E2418`)"), so both are candidates.
    #
    # When there is exactly ONE pair in the segment, it is this ratio's
    # pair, whichever side of the number it is on. When there are several,
    # the nearest one wins - and a pair that ENDS before the ratio is
    # preferred over one that starts after it, because prose that names
    # the pair first is the common case.
    in_segment = [
        (s, e, fg, bg) for s, e, fg, bg in pairs
        if lo <= (s + e) // 2 < hi
    ]
    if not in_segment:
        return set(), set()
    if len(in_segment) == 1:
        return in_segment[0][2], in_segment[0][3]

    # The pair CLOSEST to the ratio wins. The gap is the distance between
    # the ratio's span and the pair's span, so a pair written right after
    # the number and a pair written right before it are both found.
    best = None
    best_gap = None
    for s, e, fg, bg in in_segment:
        if e <= ratio_start:
            gap = ratio_start - e
        elif s >= ratio_end:
            gap = s - ratio_end
        else:
            gap = 0
        if best_gap is None or gap < best_gap:
            best, best_gap = (fg, bg), gap
    return best


def table_header_for(text: str, pos: int) -> list:
    """The header cells of the table the row at `pos` belongs to.

    An empty list when the row is not in a table, or the table has no
    header row above it.
    """
    line_start = text.rfind("\n", 0, pos) + 1
    above = text[:line_start]
    for line in reversed(above.split("\n")):
        s = line.strip()
        if not s.startswith("|"):
            if s == "":
                continue
            break
        cells = [c.strip() for c in s.strip("|").split("|")]
        if any(c.lower() in ("light", "dark") for c in cells):
            return cells
        # A separator row is not a header.
        if set("".join(cells)) <= set("-: "):
            continue
    return []


def theme_for_ratio(text: str, pos: int, unit: str) -> tuple:
    """The theme a ratio belongs to, from its column or its marker.

    A summary table with a Light|Dark pair of columns says which theme
    each number is, in the column it sits in. A cell that carries two
    numbers says it in brackets next to each one. A table under a
    "Light theme" or "Dark theme" heading says it in the heading.
    """
    # The column: the Light|Dark table.
    line_start = text.rfind("\n", 0, pos) + 1
    line_end = text.find("\n", pos)
    line = text[line_start : line_end if line_end > 0 else len(text)]
    if line.strip().startswith("|"):
        row_cells = [c.strip() for c in line.strip().strip("|").split("|")]
        header = table_header_for(text, pos)
        if header:
            # The column the ratio is in.
            col = 0
            cursor = 0
            for i, c in enumerate(row_cells):
                idx = line.find(c, cursor)
                if idx < 0:
                    continue
                if idx <= pos - line_start < idx + len(c):
                    col = i
                    break
                cursor = idx + len(c)
            if col < len(header):
                h = header[col].lower()
                if h == "light":
                    return ("light",)
                if h == "dark":
                    return ("dark",)

        # The marker: "(dark)" or "(light)" in the cell, after the ratio.
        for c in row_cells:
            if RATIO_RE.search(c):
                m = RATIO_RE.search(c)
                if m and m.start() <= pos - line_start < m.end():
                    tail = c[m.end():]
                    if "dark" in tail.lower():
                        return ("dark",)
                    if "light" in tail.lower():
                        return ("light",)
                    head = c[: m.start()]
                    if "dark" in head.lower():
                        return ("dark",)
                    if "light" in head.lower():
                        return ("light",)

    return themes_for(text, pos)


def check_ratios(text: str, rel: Path, sites: tuple) -> tuple:
    """Every ratio must be reproducible from the pair its own row names."""
    errors: list = []
    checked = 0
    for m in RATIO_RE.finditer(text):
        quoted = float(m.group(1))
        unit, unit_start = unit_of(text, m.start())
        themes = theme_for_ratio(text, m.start(), unit)
        values = scoped_values(sites, themes)

        # The ratio's position WITHIN the unit. `unit` is a substring of
        # the text, so the ratio's text-absolute position has to be made
        # relative before it is used to find the pair next to it.
        fg, bg = pair_at(unit, values, m.start() - unit_start)

        # A labelled summary row: the label carries the pair, and the
        # cell says which theme each number belongs to.
        label_pair_ = label_pair_for(unit)
        if label_pair_:
            fg = resolve_one(label_pair_[0], values)
            bg = resolve_one(label_pair_[1], values)

        if not fg or not bg:
            missing = "background" if not bg else "foreground"
            errors.append(
                f"{rel}: quotes {quoted:.2f}:1 but does not name the {missing} "
                f"it was measured on - '{unit.strip()[:110]}'"
            )
            checked += 1
            continue

        ok = any(
            f != b and abs(C.contrast(f, b) - quoted) <= 0.015
            for f in fg
            for b in bg
            if f and b and f.startswith("#") and b.startswith("#")
        )
        checked += 1
        if not ok:
            best = min(
                (
                    (abs(C.contrast(f, b) - quoted), f, b, C.contrast(f, b))
                    for f in fg
                    for b in bg
                    if f != b and f.startswith("#") and b.startswith("#")
                ),
                default=None,
            )
            near = (
                f" (closest pair {best[1]} on {best[2]} is {best[3]:.2f}:1)"
                if best
                else ""
            )
            errors.append(
                f"{rel}: quotes {quoted:.2f}:1, and no pair of the colours "
                f"that row names reproduces it{near} - "
                f"'{unit.strip()[:110]}'"
            )
    return errors, checked


def hexes_in(text: str) -> set:
    return {m.upper() for m in re.findall(r"#[0-9A-Fa-f]{6}\b", text)}


def declared_tokens() -> set:
    """Every --gc-* name declared in the token layer or in a brand block."""
    names: set = set()
    for path in (
        ROOT / "packages" / "design-tokens" / "src" / "tokens.css",
        ROOT / "build.py",
    ):
        text = path.read_text(errors="ignore")
        names |= set(re.findall(r"(--gc-[a-z0-9]+(?:-[a-z0-9]+)*)\s*:", text))
    return names


def class_count() -> int:
    """The number of classes in the shared component layer.

    `qa.py` owns this count - it is the thing that fails the build when a
    class is in the layer and not in the spec, or the other way round - so
    the design documents are checked against the same number.
    """
    try:
        import qa
    except Exception:
        qa = None
    css = (ROOT / "packages" / "ui" / "src" / "base.css").read_text(
        errors="ignore"
    )
    if qa is not None and hasattr(qa, "css_class_selectors"):
        return len(qa.css_class_selectors(css))
    return len(set(re.findall(r"\.(gc-[a-z0-9-]+)", css)))


def bare_ratios(text: str, rel: Path, sites: tuple) -> tuple:
    """The bare numbers in the Light|Dark summary tables.

    The SITE documents' accessibility tables carry a number per theme
    ("17.06 | 16.33"), not a ratio ("17.06:1"). Each bare number in a
    column is a contrast ratio claim for that column's theme, and the
    pair comes from the row's label.

    These are checked separately from the ratio pass because the two
    forms need different parsing, and a table that uses one form must
    not be read as the other.
    """
    errors: list = []
    checked = 0
    lines = text.split("\n")
    header: list = []
    for i, line in enumerate(lines):
        s = line.strip()
        if not s.startswith("|"):
            header = []
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        lowered = [c.lower() for c in cells]
        if "light" in lowered and "dark" in lowered:
            header = cells
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        if not header:
            continue
        # The label carries the pair.
        label = re.sub(r"\*\*", "", cells[0]).lower().strip()
        label = re.sub(r"\s*\(.*?\)\s*$", "", label).strip()
        label = label.replace("\u22653", "").replace(">=3", "").strip()
        pair = LABEL_PAIRS.get(label)
        if not pair:
            continue
        for col, cell in enumerate(cells[1:], start=1):
            m = re.fullmatch(r"(\d+\.\d{2})", cell)
            if not m:
                continue
            if col >= len(header):
                continue
            theme = header[col].lower()
            if theme not in ("light", "dark"):
                continue
            quoted = float(m.group(1))
            values = scoped_values(sites, (theme,))
            fg = resolve_one(pair[0], values)
            bg = resolve_one(pair[1], values)
            checked += 1
            if not fg or not bg:
                errors.append(
                    f"{rel}:{i + 1}: quotes {quoted:.2f} for the {theme} "
                    f"theme but the pair it names does not resolve"
                )
                continue
            ok = any(
                f != b and abs(C.contrast(f, b) - quoted) <= 0.015
                for f in fg
                for b in bg
                if f and b and f.startswith("#") and b.startswith("#")
            )
            if not ok:
                best = min(
                    (
                        (abs(C.contrast(f, b) - quoted), f, b, C.contrast(f, b))
                        for f in fg
                        for b in bg
                        if f != b and f.startswith("#") and b.startswith("#")
                    ),
                    default=None,
                )
                near = (
                    f" (closest pair {best[1]} on {best[2]} is {best[3]:.2f}:1)"
                    if best
                    else ""
                )
                errors.append(
                    f"{rel}:{i + 1}: quotes {quoted:.2f} for the {theme} "
                    f"theme, and no pair the row names reproduces it{near}"
                )
    return errors, checked


def main() -> int:
    errors: list = []
    declared = declared_tokens()
    n_classes = class_count()

    total = 0
    for doc, sites in DOCS.items():
        path = ROOT / doc
        if not path.exists():
            errors.append(f"{doc} is missing")
            continue
        text = path.read_text(errors="ignore")
        rel = Path(doc)

        # The colours this brand may legitimately print.
        brand_values = scoped_values(sites, THEMES)
        resolvable: set = set()
        for vs in brand_values.values():
            resolvable |= vs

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

        # 2. Every hex printed must resolve for THIS brand, or be on the
        #    allowlist.
        for hexv in sorted(hexes_in(text)):
            if hexv in resolvable:
                continue
            if hexv in ALLOWED_HEX:
                continue
            errors.append(
                f"{rel}: prints {hexv}, which no token resolves to in the "
                "built CSS for this brand and which is not on the allowlist"
            )

        # 3. Every ratio quoted must be reproducible.
        errs, n = check_ratios(text, rel, sites)
        errors += errs
        total += n

        # 3b. Every bare number in a Light|Dark summary table must be
        #     reproducible too.
        errs, n = bare_ratios(text, rel, sites)
        errors += errs
        total += n

        # 4. The class-count claim must be true. The documents say how
        #    many classes the shared layer has, and that number drifts
        #    the moment a component is added.
        for m in re.finditer(r"(\d+)\s+classes", text):
            claimed = int(m.group(1))
            if claimed != n_classes:
                errors.append(
                    f"{rel}: says the shared layer has {claimed} classes, "
                    f"and it has {n_classes}"
                )

        # 5. Every source path it cites must exist.
        for m in re.finditer(
            r"`((?:apps|assets|packages|docs|scripts|deploy)/[A-Za-z0-9_./-]+)`",
            text,
        ):
            p = m.group(1).rstrip("/")
            if not (ROOT / p).exists():
                errors.append(f"{rel}: cites {p}, which does not exist")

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
