# DESIGN.md — GoodCISO (goodciso.org)

> The GoodCISO design system as a **record of decisions**.
>
> `packages/design-tokens/src/tokens.css` says `--gc-bg: #F8FAFC`. This
> document says what that colour is *for* and why it was chosen.
>
> **Written:** 2026-12-03. **Applies to:** `goodciso.org` only.
> **Companion:** [`DESIGN-AWARE.md`](DESIGN-AWARE.md) (the product brand),
> [`SITE-CORPORATE.md`](SITE-CORPORATE.md) (the site's constitution),
> [`BRAND.md`](BRAND.md) (which mark goes where).

**The format is borrowed, the content is ours.** The role-plus-reason shape
of this document follows the `design-md` format in
`google-labs-code/stitch-skills` (Apache-2.0). We took the format. We did
not take the tooling, the API key or the dependency, and Apache-2.0's
trademark clause grants no permission to imply Google's endorsement. See
[`STITCH-SKILLS-ASSESSMENT.md`](STITCH-SKILLS-ASSESSMENT.md) § "What I
recommend, and what I do not take".

---

## How to read this document

Every colour, type step and spacing value below names the token that
produces it. Where a decision was made by **measurement**, the ratio is
quoted and the measurement is reproducible with the command in § 9. Where a
decision was a **judgement**, it says so. A judgement presented as a
measurement is worse than no document, so the two are never mixed in one
sentence.

Three markers are used throughout:

| Marker | Meaning |
|---|---|
| **[M]** | Measured. A WCAG contrast ratio computed by `contrast.py` against the **built** CSS. |
| **[J]** | Judgement. A design decision. No measurement is claimed. |
| **[F]** | Fact. Something read out of the repository — a file, a line, a commit. |

---

## 1. The brand in one paragraph

GoodCISO is an **advisory practice**. It sells judgement: security
leadership, security engineering, AI governance. Its site is therefore
**editorial** — it reads like a well-set publication rather than a console.
Generous measure, real whitespace, one idea per band, and a type hierarchy
that a reader can skim to find the argument. **[J]**

The visual reference is the trade press of serious security work — the
Harbour Group, Krebs on Security, the Journal of Cyber Policy — rather than
SaaS marketing. It should look like a firm that has read the standards and
can hold an argument about them. **[J]**

**The one thing the site must never do is look like a section of AWARE.** The
product brand is Signal green on midnight; this brand is teal on off-white.
They share typography and a component layer, and nothing else. The
mechanism that keeps them apart is the **ramp override**: the corporate
brand redefines the `--gc-green-*` ramp in teal, and every accent in the
system follows automatically. See § 4.

---

## 2. Atmosphere

| | |
|---|---|
| **Ground** | Off-white `#F8FAFC` (`--gc-bg`, slate-50) with true-white `#FFFFFF` cards (`--gc-surface`) sitting on it. |
| **Ground (dark)** | GoodCISO navy `#030712` (`--gc-bg` in the dark theme) — a true near-black with a blue cast, not a neutral grey-black. |
| **Ink** | Slate-900 `#0F172A` in light, slate-200 `#E2E8F0` in dark. **[M]** 17.06:1 (`--gc-text` on `--gc-bg`) and 16.33:1 (`--gc-text` on `--gc-bg`). |
| **The accent** | Teal `#00A896`. It is a *fill* colour — the mark, the rule, the icon. It is almost never the colour of a word. |
| **The voice** | Measured, unhurried, specific. Long measures. A reader is expected to finish the argument. |

**The off-white ground, and why it is not white.** **[J, with a measured
floor]** `--gc-bg` is `#F8FAFC`, not `#FFFFFF`. The reason is not
fashion: the site's cards are white, and a white card on a white page has
no edge — the boundary has to be carried by a 1px border at `--gc-border`
(`#E2E8F0`), which is 1.23:1 (`--gc-border` on `--gc-surface`) and therefore
invisible as a boundary. Putting the card on a faintly cool ground gives the whole page a
depth the border alone cannot. **[M]** `#FFFFFF` on `#F8FAFC` measures
1.05:1 (`--gc-surface` on `--gc-bg`), so the difference is real but
deliberately below the threshold of
"visible as a shape" — it is felt as depth, not read as an edge.

There is a second, softer reason, and it is a judgement rather than a
measurement: pure white behind dark navy text at the sizes this site uses
makes the text feel harder than it is. An off-white ground lowers the
apparent contrast a little without touching the measured ratio, which stays
at 17.06:1 (`--gc-text` on `--gc-bg`). **[J]** Anyone tempted to change `--gc-bg` to `#FFFFFF` should
know that this is the reason it is not.

**The dark theme is not an inversion.** It is a different room. **[J]**
GoodCISO's dark theme is navy `#030712`, not slate-950 `#0F172A` — the
corporate brand block redefines `--gc-slate-950` to carry its own navy,
because navy is the brand's ground colour and it is in the mark. The
inverted light theme would otherwise have put slate-950 behind a teal shield
that was drawn for `#030712`.

---

## 3. The mark

**The GoodCISO mark is the original artwork.** **[F]** It is cut from the
pixels of the source 1024×1024 JPEG by `scripts/extract_logo.py`; it is
never redrawn. A hand-traced vector version exists
(`scripts/trace_logo.py`) and is **not used**, because the trace lost the
G-shaped counter.

| Element | Value | Where |
|---|---|---|
| Shield ring | Teal `#00A896` | `assets/brand/goodciso-shield.png`, `assets/brand/goodciso-mark.svg` |
| The G counter | White `#FFFFFF`, open at the lower right | knocked out of the shield |
| Centre dot | Amber `#F5A623` | `scripts/make_brand_assets.py:71` |
| The wordmark | "Good" in the heavier weight, "CISO" in caps | live text, `build.py` `GOODCISO_WORDMARK` |

**The amber is a mark colour, not a UI colour.** **[F]** `#F5A623` appears
in exactly four places in the repository: the mark, the brand-asset
generator, the SVG trace, and `docs/LOGO-HISTORY.md`. It is **not** a
token, it is not in the UI, and it must not become one. **[J]** Amber on
the off-white ground measures **1.94:1** (`#F5A623` on `#F8FAFC`) and on
navy **9.93:1** (`#F5A623` on `#030712`) — it is a
mark colour on a mark's own tile, and the moment it is asked to carry text
it fails.

**The favicon is on a tile.** **[F]** The artwork's counter is knocked out
to transparency for the header, so a transparent favicon would show the G
against whatever colour the browser tab happens to be. The navy tile fixes
the backdrop.

---

## 4. Colour

### 4.1 The mechanism: a brand overrides the ramp

The token layer ships a **green** ramp named `--gc-green-50` … `--gc-green-900`.
The corporate brand does not rename it. It **redefines its values** in teal.
**[F]** `build.py:194-203`.

That is the whole mechanism, and it is why the two brands can look
different without looking unrelated:

```
--gc-accent        → var(--gc-green-600)   → teal  #00A896  (corporate)
                                           → green #16A34A  (AWARE)
```

Every accent in the system — the eyebrow, the link, the checklist tick, the
ordered-list marker, the callout rule, the hero glow, the focus ring, the
scenario selection — is written against `--gc-accent*` or `--gc-green-*`.
**No component names a brand colour.** **[F]** `packages/ui/src/base.css`
contains exactly one literal hex, `#FFFFFF`, and it is the fallback for
`--gc-accent-on-solid`.

**The consequence, and the trap.** A rule that applies in only one theme is
a bug waiting for a theme switch. The hero glow used to be a literal
`rgba()` of AWARE's green in the corporate site's dark theme only, so the
corporate site rendered **Signal green behind its teal logomark and teal
buttons**. It is now derived — `color-mix(in srgb, var(--gc-accent) 10%,
transparent)` — so it follows the brand in both themes. **[F]**
`packages/design-tokens/src/tokens.css:206`, and `qa.py` fails the build if
it is ever a literal.

### 4.2 The teal ramp (corporate)

| Token | Value | Role |
|---|---|---|
| `--gc-green-50` | `#F0FDFA` | Accent wash. The selected/pressed surface. |
| `--gc-green-100` | `#CCFBF1` | Reserved. Not used in the UI. |
| `--gc-green-200` | `#99F6E4` | Reserved. Not used in the UI. |
| `--gc-green-300` | `#5EEAD4` | Reserved. Not used in the UI. |
| `--gc-green-400` | `#2DD4BF` | **Dark-theme accent text.** The lightest step that stays readable on navy. |
| `--gc-green-500` | `#14B8A6` | **Dark-theme accent-solid and focus.** The mid step. |
| `--gc-green-600` | `#00A896` | **The brand colour.** Fills, icons, the mark, the logo's own hue. |
| `--gc-green-700` | `#007669` | **Light-theme accent text, accent-solid and focus.** |
| `--gc-green-800` | `#00685D` | Accent hover in the light theme. |
| `--gc-green-900` | `#005248` | Reserved. Not used in the UI. |

### 4.3 The semantic surface tokens

These are the tokens a page actually uses. Their values are the **resolved**
values in the built CSS, read through the cascade — not the declarations in
the file. **[F]** `contrast.py` resolves them the way a browser would.

#### Light theme (the corporate site's default)

| Token | Resolved value | Role | Measured |
|---|---|---|---|
| `--gc-bg` | `#F8FAFC` | The page. | — |
| `--gc-surface` | `#FFFFFF` | Cards, the header's mobile menu, code-free panels. | — |
| `--gc-surface-2` | `#F1F5F9` | The second-level surface: table headers, nav hover, callout fill. | — |
| `--gc-border` | `#E2E8F0` | Hairlines. Decorative, not a boundary you must be able to see. | 1.23:1 (`--gc-border` on `--gc-surface`) |
| `--gc-border-strong` | `#64748B` | A boundary that must be perceivable: secondary buttons, the roadmap badge. | 4.55:1 (`--gc-border-strong` on `--gc-bg`) |
| `--gc-text` | `#0F172A` | Body and headings. | 17.06:1 (`--gc-text` on `--gc-bg`) |
| `--gc-text-muted` | `#475569` | Secondary text: nav links, standfirsts, footers. | 7.24:1 (`--gc-text-muted` on `--gc-bg`) |
| `--gc-text-subtle` | `#64748B` | The quietest text: the legal line, the read-out labels. | 4.55:1 (`--gc-text-subtle` on `--gc-bg`) |
| `--gc-accent` | `#00A896` | Fills, icons, the mark. **Not text.** | 2.85:1 (`--gc-accent` on `--gc-bg`) |
| `--gc-accent-text` | `#007669` | Accent **as text**: eyebrows, links, list markers. | 5.29:1 (`--gc-accent-text` on `--gc-bg`) |
| `--gc-accent-solid` | `#007669` | The primary button's fill. | 5.53:1 (`--gc-accent-on-solid` on `--gc-accent-solid`) |
| `--gc-accent-on-solid` | `#FFFFFF` | The text on a solid accent button. | 5.53:1 (`--gc-accent-on-solid` on `--gc-accent-solid`) |
| `--gc-link` | `#007669` | Every link. | 5.29:1 (`--gc-link` on `--gc-bg`) |
| `--gc-focus` | `#007669` | The focus ring. | 5.29:1 (`--gc-focus` on `--gc-bg`) |
| `--gc-ok-text` / `--gc-ok-bg` | `#007669` / `#F0FDFA` | The "shipped" badge and the ALLOW status. | 5.31:1 (`--gc-ok-text` on `--gc-ok-bg`) |
| `--gc-warn-text` / `--gc-warn-bg` | `#B45309` / `#FFFBEB` | The "partial" badge, the AUDIT status. | 4.84:1 (`--gc-warn-text` on `--gc-warn-bg`) |
| `--gc-danger` / `--gc-danger-bg` | `#B91C1C` / `#FEF2F2` | The DENY status, the danger callout. | 5.91:1 (`--gc-danger` on `--gc-danger-bg`) |
| `--gc-code-bg` / `--gc-code-text` | `#0F172A` / `#F1F5F9` | Code blocks. | 16.30:1 (`--gc-code-bg` on `--gc-code-text`) |

#### Dark theme

| Token | Resolved value | Role | Measured |
|---|---|---|---|
| `--gc-bg` | `#030712` | GoodCISO navy. | — |
| `--gc-surface` | `#0A1220` | Cards. | — |
| `--gc-surface-2` | `#111C2E` | Table headers, hover, callout fill. | — |
| `--gc-border` | `#1E2D44` | Hairlines. | 1.45:1 (`--gc-border` on `--gc-bg`) |
| `--gc-border-strong` | `#94A3B8` | A perceivable boundary. | 7.85:1 (`--gc-border-strong` on `--gc-bg`) |
| `--gc-text` | `#E2E8F0` | Body and headings. | 16.33:1 (`--gc-text` on `--gc-bg`) |
| `--gc-text-muted` | `#94A3B8` | Secondary text. | 7.85:1 (`--gc-text-muted` on `--gc-bg`) |
| `--gc-accent` | `#00A896` | The brand teal, unchanged between themes. | — |
| `--gc-accent-text` | `#2DD4BF` | Accent as text. | 10.82:1 (`--gc-accent-text` on `--gc-bg`) |
| `--gc-accent-solid` | `#14B8A6` | The primary button's fill. | 8.09:1 (`--gc-accent-on-solid` on `--gc-accent-solid`) |
| `--gc-accent-on-solid` | `#030712` | The text on a solid button — **navy, not white**. | 8.09:1 (`--gc-accent-on-solid` on `--gc-accent-solid`) |
| `--gc-link` | `#2DD4BF` | Every link. | 10.82:1 (`--gc-link` on `--gc-bg`) |
| `--gc-focus` | `#14B8A6` | The focus ring. | 8.09:1 (`--gc-focus` on `--gc-bg`) |
| `--gc-ok-text` / `--gc-ok-bg` | `#2DD4BF` / `#0E2418` | The "shipped" badge, the ALLOW status. | 8.78:1 (`--gc-ok-text` on `--gc-ok-bg`) |
| `--gc-warn-text` / `--gc-warn-bg` | `#FBBF24` / `#2A1F0C` | The "partial" badge, the AUDIT status. | 9.68:1 (`--gc-warn-text` on `--gc-warn-bg`) |
| `--gc-danger` / `--gc-danger-bg` | `#F87171` / `#2A1416` | The DENY status. | 6.27:1 (`--gc-danger` on `--gc-danger-bg`) |
| `--gc-code-bg` / `--gc-code-text` | `#010409` / `#E2E8F0` | Code blocks. | 16.66:1 (`--gc-code-bg` on `--gc-code-text`) |

### 4.4 The trap: the brand colour fails AA as text

**GoodCISO teal `#00A896` measures 2.85:1 (`#00A896` on `#F8FAFC`) on the
off-white ground.** **[M]**
It is a bright, saturated, mid-tone colour; it cannot carry text at AA
(4.5:1) and it cannot carry a focus ring (3:1). **[M]**

So the brand colour is kept for the things it *is* good at — the mark, the
icon, the fill — and **the ramp carries darker steps for anything a person
has to read**:

| What | Token | Value | Measured on `#F8FAFC` |
|---|---|---|---|
| The brand colour | `--gc-accent` | `#00A896` | 2.85:1 (`--gc-accent` on `--gc-bg`) — **fill and icon only** |
| Accent as text | `--gc-accent-text` | `#007669` | **5.29:1** (`--gc-accent-text` on `--gc-bg`) |
| The focus ring | `--gc-focus` | `#007669` | **5.29:1** (`--gc-focus` on `--gc-bg`) |
| The solid button's fill | `--gc-accent-solid` | `#007669` | **5.53:1** (`--gc-accent-on-solid` on `--gc-accent-solid`) |

**This is the decision the ramp exists for, and it applies in reverse in
the dark theme.** On navy, the accent *as a fill* is the brand teal, but the
accent *as text* has to move **up** the ramp to `#2DD4BF` (`--gc-green-400`),
because `#00A896` on `#030712` is a fill-contrast problem in the opposite
direction. **[M]** `#2DD4BF` on `#030712` is 10.82:1 (`--gc-accent-text` on `--gc-bg`).

### 4.5 Neutral ramp

The neutrals are **slate**, and they are shared with AWARE unchanged — only
`--gc-slate-950` is overridden by the corporate brand (to navy `#030712`).
**[F]** `build.py:211`.

| Token | Value | Typical role |
|---|---|---|
| `--gc-slate-50` | `#F8FAFC` | The light ground. |
| `--gc-slate-100` | `#F1F5F9` | The second surface. |
| `--gc-slate-200` | `#E2E8F0` | Hairlines. |
| `--gc-slate-300` | `#CBD5E1` | Reserved. |
| `--gc-slate-400` | `#94A3B8` | Dark-theme muted text, dark-theme strong border. |
| `--gc-slate-500` | `#64748B` | Light-theme strong border, light-theme subtle text. |
| `--gc-slate-600` | `#475569` | Light-theme muted text. |
| `--gc-slate-700` | `#334155` | Reserved. |
| `--gc-slate-800` | `#1E293B` | Reserved. |
| `--gc-slate-900` | `#0F172A` | Light-theme body text; the light theme's code background. |
| `--gc-slate-950` | `#030712` (corporate) | The corporate dark ground. AWARE's is `#0B1220`. |

### 4.6 Status colours

Status is **semantic, not decorative**, and the three states map onto three
distinct hue families so that colour is never the only signal.

| State | Token | Light | Dark |
|---|---|---|---|
| OK / shipped / ALLOW | `--gc-ok-text` on `--gc-ok-bg` | `#007669` on `#F0FDFA` | `#2DD4BF` on `#0E2418` |
| Warning / partial / AUDIT | `--gc-warn-text` on `--gc-warn-bg` | `#B45309` on `#FFFBEB` | `#FBBF24` on `#2A1F0C` |
| Danger / DENY | `--gc-danger` on `--gc-danger-bg` | `#B91C1C` on `#FEF2F2` | `#F87171` on `#2A1416` |

**The ALLOW badge is `#4ADE80` in the AWARE dark theme, and it measures
9.38:1 on the dark wash.** **[M]** `#4ADE80` on `#0E2418` is 9.38:1 (`#4ADE80`
on `#0E2418`); on the midnight ground it is 10.74:1 (`#4ADE80` on
`#0B1220`). The reason is in
[`DESIGN-AWARE.md`](DESIGN-AWARE.md) § 4 — but the *principle* belongs to
both brands: **a status badge is small text, so it takes the ramp step that
is readable as text, not the step that is bright as a fill.** The corporate
site's equivalent is teal-400 `#2DD4BF` in dark, 8.78:1 (`#2DD4BF` on
`#0E2418`) on the wash.

---

## 5. Typography

### 5.1 The face

**Inter, self-hosted.** **[F]** `packages/design-tokens/src/tokens.css:41`.

The one variable file serves every weight from one request. `font-display:
swap` keeps the text readable while the file loads.

**Inter was a render-blocking request to `fonts.googleapis.com` and it was
removed.** **[F]** Two problems, and the second is worse than the first:
every page's first paint waited on a round trip to a third party, and the
visitor's IP address, user agent and referrer were disclosed to that third
party on every page load. The site ships a first-party analytics collector
precisely so it does not hand visitor data to a third-party tracker — and
then it was doing exactly that through a font. The guide's privacy principle
applies directly: *if you don't have the data, you can't lose it*.

**`size-adjust` is load-bearing.** **[F]** Inter's x-height ratio is 0.5459
(`sxHeight` 1118 / `unitsPerEm` 2048). The fallback stack resolves to the
system UI font, whose x-height ratio differs, so without `size-adjust` the
swap from fallback to Inter shifts every line of text — which is Cumulative
Layout Shift. `size-adjust: 100%` scales the fallback so it occupies the
same space as Inter.

**The monospace face is deliberately NOT loaded.** **[F]** `code`, `kbd`
and `pre` use the system mono stack — `ui-monospace`, `SFMono-Regular`,
`SF Mono`, `Menlo`, `Consolas` — every one of which is present on the
platforms we support and every one of which renders code correctly.
Downloading a second webfont for one rule bought nothing and cost a
third-party request.

### 5.2 The scale

| Token | Value | Used for |
|---|---|---|
| `--gc-text-xs` | `0.75rem` (12px) | The eyebrow, badges, status pills, the footer's legal line. |
| `--gc-text-sm` | `0.875rem` (14px) | Nav links, buttons, tables, callouts, code blocks. |
| `--gc-text-base` | `1rem` (16px) | Body copy. |
| `--gc-text-lg` | `1.125rem` (18px) | The hero standfirst, card titles. |
| `--gc-text-xl` | `1.25rem` (20px) | `h4`. |
| `--gc-text-2xl` | `1.5rem` (24px) | `h3`. |
| `--gc-text-3xl` | `1.875rem` (30px) | The pricing figure. |
| `--gc-text-4xl` | `2.25rem` (36px) | The `h2` ceiling. |
| `--gc-text-5xl` | `3rem` (48px) | The `h1` ceiling. |

**The corporate body size is 17px, not 16px.** **[F]** `build.py:257` sets
`body { font-size: 1.0625rem; }` for the corporate brand only. **[J]** An
advisory site is read, not skimmed; 17px is the point at which a long
sentence stops being tiring without becoming large. AWARE keeps 16px
because its pages are scrolled for reference, not read for pleasure.

### 5.3 Leading, weight, tracking

| Token | Value | Role |
|---|---|---|
| `--gc-leading-tight` | `1.15` | Headings (`h1`–`h4`). |
| `--gc-leading-snug` | `1.3` | Reserved. |
| `--gc-leading-normal` | `1.6` | Body copy. |
| `--gc-leading-relaxed` | `1.75` | Reserved. |
| `--gc-weight-normal` | `400` | Reserved. |
| `--gc-weight-medium` | `500` | Nav links. |
| `--gc-weight-semibold` | `600` | Headings, buttons, badges, the eyebrow. |
| `--gc-weight-bold` | `700` | "Good" in the wordmark, the checklist tick. |
| `--gc-tracking-tight` | `-0.02em` | Headings. |
| `--gc-tracking-normal` | `0` | Reserved. |
| `--gc-tracking-wide` | `0.06em` | The eyebrow, the footer's column headings. Uppercase. |

### 5.4 The measure

**Prose runs to 68 characters.** **[F]** `.gc-measure` and `.gc-prose` both
set `max-width: 68ch`. **[J]** 68ch is the widest measure that still lets
the eye find the next line without a conscious correction. A wider measure
is faster to scan and slower to read; the corporate site's job is reading.

**The hero headline runs to 16 characters.** **[F]** `build.py:259`. The
shared layer's default is 18ch; the corporate brand narrows it because its
headlines are sentences, not labels, and a 16ch measure forces a line break
at the thought's boundary rather than at the container's. AWARE widens its
own to 20ch.

**The hero standfirst runs to 62 characters.** **[F]** `.gc-hero-sub`.

**The container is 1200px, the narrow container 780px.** **[F]**
`--gc-container` and `--gc-container-narrow`.

---

## 6. Space, radius, elevation

### 6.1 The spacing scale

A **4px base**. **[F]** `--gc-space-1` (4px) through `--gc-space-24`
(96px).

| Token | Value | Token | Value |
|---|---|---|---|
| `--gc-space-1` | 4px | `--gc-space-6` | 24px |
| `--gc-space-2` | 8px | `--gc-space-8` | 32px |
| `--gc-space-3` | 12px | `--gc-space-10` | 40px |
| `--gc-space-4` | 16px | `--gc-space-12` | 48px |
| `--gc-space-5` | 20px | `--gc-space-16` | 64px |
| | | `--gc-space-20` | 80px |
| | | `--gc-space-24` | 96px |

**The section rhythm.** **[F]** `.gc-section` is `--gc-space-20` (80px) of
vertical padding; `.gc-section-tight` is `--gc-space-12` (48px).

**A page is a sequence of `gc-section` bands, with `gc-section-tight` only
between bands that continue the same thought.** Alternating the two without
a reason reads as a rhythm mistake. **[J]**

**The corporate site overrides both.** **[F]** `build.py:260` sets
`.gc-section { padding: var(--gc-space-24) 0; }` — 96px, the largest step
on the scale. **[J]** The editorial voice needs more air between bands
than the default; a 96px band on a 1200px container reads as a page, not a
stack.

### 6.2 Radius

| Token | Value | Where |
|---|---|---|
| `--gc-radius-sm` | `4px` | The focus ring's corner, inline code. |
| `--gc-radius-md` | `6px` | Buttons, nav pills, callouts, the theme toggle. |
| `--gc-radius-lg` | `10px` | Cards, code blocks. |
| `--gc-radius-xl` | `14px` | Reserved. |
| `--gc-radius-full` | `9999px` | Badges, status pills. |

### 6.3 Elevation

| Token | Value |
|---|---|
| `--gc-shadow-sm` | `0 1px 2px rgba(15, 23, 42, 0.06)` |
| `--gc-shadow-md` | `0 4px 12px rgba(15, 23, 42, 0.08)` |
| `--gc-shadow-lg` | `0 12px 32px rgba(15, 23, 42, 0.12)` |

**The three shadow tokens are declared and not used.** **[F]** No
stylesheet references `var(--gc-shadow-*)`. **[J]** This is deliberate for
the corporate site: the pages are flat. An editorial page earns its depth
from the ground (off-white behind white cards) and from hairlines, not
from drop shadows. A shadow on a card tells the reader the card is floating
above the page; nothing here is floating. They are kept in the token layer
because the shared layer is a system and the AWARE sites may need them.

### 6.4 Layout constants

| Token | Value | Meaning |
|---|---|---|
| `--gc-container` | `1200px` | The content width. |
| `--gc-container-narrow` | `780px` | The narrow measure. |
| `--gc-header-h` | `72px` (corporate) / `60px` shared | The header's height. AWARE and the docs use 56px; the playground uses the shared 60px. |
| `--gc-focus-width` | `2px` | The focus outline's width. |

---

## 7. Motion

**One transition.** **[F]** `--gc-transition: 160ms cubic-bezier(0.4, 0, 0.2,
1)`, applied to `background`, `border-color` and `color` on buttons.

**[J]** 160ms is below the threshold at which a transition reads as
"delayed" and above the threshold at which a state change reads as
"instantaneous and therefore accidental". The easing curve is the CSS
default `ease`: it accelerates out of the change and decelerates into the
new state, which is what a colour change wants.

**The system does not animate position, size or layout.** **[F]** The only
transition in the component layer is on colour properties. **[J]** A layout
animation on a static, self-hosted, four-site estate is cost without
benefit — and the site's one piece of real motion, the theme switch, is a
colour swap that this transition covers.

### The reduced-motion contract

**This is a guarantee, not an intention.** **[F]**
`packages/design-tokens/src/tokens.css:243`:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

Four properties are neutralised: **animation duration, animation iteration
count, transition duration, and smooth scrolling**. The last one matters:
`html { scroll-behavior: smooth; }` is set in the component layer, and
without this rule a reader with `prefers-reduced-motion` gets an animated
scroll on every in-page anchor. **[J]** The `0.01ms` rather than `0` is
deliberate — a zero duration can leave an animation's end state unset in
some engines, which is a worse failure than an instant one.

---

## 8. Component principles

The full specification of all **65** classes in the shared layer is
[`packages/ui/README.md`](../packages/ui/README.md). `qa.py` fails the
build if a class is in the layer and not in that file, or in the file and
not in the layer. What follows is the corporate brand's *stance*, not the
inventory.

### 8.1 The five rules

1. **No magic numbers.** Every value in a component is a token. The
   exceptions are listed, with reasons, in the component README.
2. **No raw colour in a component.** The layer contains exactly one
   literal hex, `#FFFFFF`, and it is the fallback for
   `--gc-accent-on-solid`.
3. **Brands override tokens, never components.** If a component needs to
   differ per brand, the difference belongs in a token.
4. **Contrast is measured, not assumed.** `contrast.py` resolves the built
   CSS and checks every pair against WCAG 2.2.
5. **A new component is added with its spec.** The CSS and the spec land
   together.

### 8.2 The corporate posture

**One primary button per view.** **[F]** `.gc-btn-primary` — "Two primary
buttons on a page mean neither is primary."

**Buttons are 44px tall.** **[F]** `min-height: 44px`. This is the WCAG
2.2 target size at AAA (SC 2.5.5; the AA minimum is 24px). It is not
decoration.

**The wordmark is live text, the mark is the artwork.** **[F]** The
commissioned vector wordmark is drawn once and the live text sits behind
it as the accessible name — the text is not a fallback, it is what a screen
reader announces and what a copy operation selects.

**The theme toggle has three states, not two.** **[F]** System, Light,
Dark. The System state *removes* the stored entry rather than storing a
third value, so the site's default behaviour returns to following the OS. A
two-state toggle would strand a visitor whose OS flips to dark at sunset.
The corporate site ships in **light** by default (`theme_default="light"`);
the AWARE sites ship in **dark**.

**Current page is marked with `aria-current="page"`, never with a class.**

**One hero, one standfirst, one row of actions.** **[F]** `.gc-hero`,
`.gc-hero-sub`, `.gc-hero-actions`.

**A badge states what exists; a status states what a decision was.** The
two families are not interchangeable — see § 10.

### 8.3 The grids

`.gc-grid-N` is a **column count**, and the layout honours it. The
collapse ladder is chosen so that no grid strands a single card:

```
5 items -> 5, 3, 1     (4 and 2 leave one card alone)
4 items -> 4, 2, 1     (3 leaves one card alone)
3 items -> 3, 1        (2 leaves one card alone)
6 items -> 6, 3, 2, 1  (5 and 4 leave one card alone)
```

**Before adding a grid, count the items.** The class must divide evenly at
every breakpoint, or the last row must hold two or more. **[J]** A last row
holding one card looks like a mistake, and the reader cannot tell it is not.

---

## 9. The accessibility contract

### 9.1 What is guaranteed

| Guarantee | How it is enforced | Measured |
|---|---|---|
| Every text/background pair is at least 4.5:1. | `contrast.py`, against the built CSS, in both themes, on all four sites. | Yes |
| Every focus ring is at least 3:1 against the background **and** every surface it can sit on. | `contrast.py` checks `--gc-focus` against `--gc-bg`, `--gc-surface` and `--gc-surface-2`. | Yes |
| Every perceivable boundary is at least 3:1. | `contrast.py` checks `--gc-border-strong` against `--gc-bg`. | Yes |
| Every page has a skip link, and it is the first focusable thing. | `.skip-link` in the component layer; `qa.py` checks it. | — |
| Focus is never removed. | `:focus-visible` paints a 2px `--gc-focus` outline with a 2px offset. `outline: none` without a replacement is a WCAG failure. | — |
| The current page is announced. | `aria-current="page"`. | — |
| Interactive targets are at least 44px. | `.gc-btn { min-height: 44px; }`. | — |
| Motion respects the reader. | The `prefers-reduced-motion` block, § 7. | — |
| The colour scheme is declared, in both directions. | `<meta name="color-scheme">` plus `color-scheme: light dark` on `:root`. | — |
| The page loads no third-party origin. | `qa.py`'s third-party check, run against the built pages. | — |

### 9.2 How it is measured

```bash
python3.12 build_all.py      # the tokens must be BUILT before they can be measured
python3.12 contrast.py
```

`contrast.py` reads the **built** CSS in `dist/`, resolves the custom
properties through the real cascade the way a browser would, and checks each
pair against its WCAG 2.2 threshold. It prints one line per check and exits
non-zero if any fail.

Two properties of the script matter more than the numbers it prints:

- It resolves **through the cascade**, not by reading a value in isolation.
  A token's value depends on which rule wins for the theme and on what it
  references. Reading `--gc-accent-text` out of the file would report the
  AWARE value for the corporate site, which overrides the same ramp.
- It runs against `dist/`, so it measures **what ships**, not what is
  intended.

The corporate site's full measured table is in
[`packages/design-tokens/README.md`](../packages/design-tokens/README.md).

### 9.3 The focus ring's placement

`:focus-visible` paints a 2px `--gc-focus` outline with `outline-offset:
2px`. The offset puts the ring **outside** the element's border box, so the
ring is drawn on the surface the element *sits on* — the card behind a link,
the translucent header behind a button — not on the page background.

**That is why `--gc-focus` is checked against `--gc-bg`, `--gc-surface` and
`--gc-surface-2`, each at 3:1.** A ring that is fine on the page background
can be invisible on a card: in the dark themes there are colours that pass
against the background and fail against the surface, and the surface check
is what catches them. **[M]** The corporate focus ring measures 5.29:1
(`--gc-focus` on `--gc-bg`) on the ground, 5.53:1 (`--gc-focus` on
`--gc-surface`) on a card and 5.05:1 (`--gc-focus` on `--gc-surface-2`) on
the second surface.

### 9.4 The fallback that must stay scoped

**The `#FFFFFF` fallback for `--gc-accent-on-solid` is scoped to the light
theme and must stay that way.** **[F]**
`packages/ui/src/base.css:153` — `:root:not([data-theme="dark"])`.

It used to read `:root, [data-theme="light"]`. Because `:root` and
`[data-theme="dark"]` have the same specificity (0,1,0), and `base.css`
loads after `tokens.css`, the dark theme inherited the light theme's white
— and every solid button on AWARE, the docs site and the demo rendered
**white on Signal green, 2.28:1** (`#FFFFFF` on `#22C55E`), where AA
needs 4.5:1.

The rule that fixes it: **a fallback belongs where it is used, not on the
root.** `:root` matches every theme; only `:root:not([data-theme="dark"])`
means "the light theme, or no theme at all".

---

## 10. What is deliberately NOT done

| Not done | Why |
|---|---|
| **The brand colour is never used as text.** | Measured: `#00A896` on `#F8FAFC` is 2.85:1 (`#00A896` on `#F8FAFC`). **[M]** |
| **The brand colour is never the focus ring.** | Measured: `#00A896` on `#F8FAFC` is 2.85:1 (`#00A896` on `#F8FAFC`), below the 3:1 SC 1.4.11 needs. **[M]** |
| **The amber `#F5A623` is never a UI colour.** | It is a mark colour on the mark's tile. Measured: 1.94:1 (`#F5A623` on `#F8FAFC`) on the off-white ground. **[M]** |
| **A component is never forked per brand.** | A brand overrides the ramp. A forked component is two components that will drift. **[J]** |
| **A brand rule never applies in only one theme.** | The hero glow was AWARE-green behind a teal logomark until the rule was derived. **[F]** |
| **A literal colour never stands in for a derived one.** | `qa.py` fails the build if `--gc-hero-glow` is a literal. **[F]** |
| **`outline: none` never appears.** | It is a WCAG failure and it is invisible in a screenshot review. **[J]** |
| **A shadow is not used to lift a card.** | The pages are flat by design; depth comes from the ground. **[J]** |
| **The header never carries the other brand's mark.** | `qa.py`'s header check keys on the **shape** of AWARE's shield, not its colour — the June 2026 defect put a *teal* square with a white check in the corporate header, and a colour-based guard would have passed it. **[F]** |
| **A third-party origin is never referenced.** | The site ships its own font, its own analytics and its own assets. **[F]** |
| **The mono face is not downloaded.** | The system mono stack renders code correctly on every platform we support. **[F]** |

---

## 11. Changing this brand

A change to the GoodCISO corporate brand — the mark, the palette, the
wordmark, the favicon set, the browser chrome colour, or the tone of the
copy on `goodciso.org` — **notifies the operator**. Notify, do not ask
permission: send what changed, before and after, and why. The reasoning
and the route are in [`BRAND.md`](BRAND.md) § 6.

The mechanical checks are in [`BRAND.md`](BRAND.md) § 5. The short form:

```bash
python3.12 build_all.py && python3.12 netlify_config.py
python3.12 qa.py && python3.12 test_brand_guard.py
python3.12 contrast.py
```

**Then open the site.** A design that was never opened is not finished.
