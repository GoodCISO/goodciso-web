# DESIGN.md — AWARE (aware.goodciso.org, docs…, demo…)

> The AWARE design system as a **record of decisions**.
>
> `packages/design-tokens/src/tokens.css` says `--gc-accent-text:
> var(--gc-green-400)`. This document says what that colour is *for* and
> why it was chosen.
>
> **Written:** 2026-12-03. **Applies to:** `aware.goodciso.org`,
> `docs.aware.goodciso.org`, `demo.aware.goodciso.org` — the three share
> the token layer unmodified.
> **Companion:** [`DESIGN.md`](DESIGN.md) (the corporate brand),
> [`SITE-AWARE.md`](SITE-AWARE.md) (the sites' constitution),
> [`BRAND.md`](BRAND.md) (which mark goes where).

**The format is borrowed, the content is ours.** The role-plus-reason shape
follows the `design-md` format in `google-labs-code/stitch-skills`
(Apache-2.0). We took the format. We did not take the tooling, the API key
or the dependency, and no part of this implies Google's endorsement.

Markers: **[M]** measured · **[J]** judgement · **[F]** fact read out of the
repository.

---

## 1. The brand in one paragraph

AWARE is **security infrastructure for autonomous software agents**. Its
audience is an engineer who has to integrate it and an auditor who has to
believe it. The site therefore looks like **developer infrastructure** —
dense, technical, dark-first — and not like a consultancy's marketing.

**The quality references are Cloudflare, Tailscale, HashiCorp and Wiz — as
references, not as templates.** **[J]** What is taken from them is the
*posture*: precision, the willingness to show the mechanism, the absence of
exclamation marks, and the conviction that a product for engineers should
look like it was made by people who read the source. What is not taken is
any of their colour, type or layout. Copying a reference's visual identity
would make AWARE look like a smaller version of someone else.

**The identity should communicate infrastructure, not AI hype.** **[J]**
There is no gradient mesh, no glowing orb, no "agentic" illustration. The
hero glow is a 10% tint of the accent behind the fold — that is all the
atmosphere this brand spends.

**The one hard rule: AWARE must never look like a section of the
consultancy site, and the consultancy site must never carry AWARE's green.**
The two share typography and a component layer and nothing else. The
mechanism that keeps them apart is the ramp override: AWARE keeps the
shared green ramp; the corporate brand redefines it in teal. See
[`DESIGN.md`](DESIGN.md) § 4.1.

---

## 2. Atmosphere

| | |
|---|---|
| **Ground (default)** | Midnight `#0B1220` (`--gc-slate-950`) — the dark theme is the *default* for all three AWARE sites. |
| **Ground (light)** | Off-white `#F8FAFC` (`--gc-slate-50`) with `#FFFFFF` cards. |
| **Ink** | Slate-200 `#E2E8F0` in dark, slate-900 `#0F172A` in light. **[M]** 15.19:1 (`--gc-text` on `--gc-bg`) and 17.06:1 (`--gc-text` on `--gc-bg`). |
| **The accent** | Signal green — `#22C55E` in dark, `#16A34A` in light. It is a fill colour. |
| **The voice** | Declarative, specific, quantified. If a number can be given, it is given. If a capability is not shipped, the page says so in the same visual weight as the ones that are. |

**AWARE ships dark.** **[F]** `build.py:84` — `theme_default: str = "dark"`,
and only the corporate site overrides it to `"light"`. **[J]** A developer
evaluating infrastructure is usually reading it in a terminal-adjacent
context, often at night, and often alongside a dark editor and a dark
terminal. A light marketing page in that context is a bright rectangle in
the middle of a dark desktop. The light theme is fully supported and
one click away; the dark theme is the one a visitor lands on.

**The midnight ground is not pure black.** **[F]** `#0B1220` — a deep
blue-black, not `#000000`. **[J]** Pure black is a hole on an OLED panel
and a flat void on a laptop; a very dark blue keeps the dark theme
reading as a *surface* and lets the green accent sit on it without the
contrast feeling clinical. It is 1.5% lighter than true black, which is
enough to change the feeling and not enough to change the measurements.

**The ground is the same off-white as the corporate site's.** **[F]**
`--gc-bg` in the light theme is `--gc-slate-50` = `#F8FAFC` on both brands.
**[J]** The two brands share the light ground deliberately. The difference
between them is the accent and the type posture, not the paper.

---

## 3. The mark

**AWARE's mark is a shield with a checkmark.** **[F]**
`build.py:100` — an inline SVG, 22×22, drawn with `stroke: currentColor`
so it inherits the text colour, and the check in `stroke: var(--gc-accent)`
so it carries the brand.

| Element | Value |
|---|---|
| Shield | `currentColor` — the surrounding text colour. |
| Checkmark | `var(--gc-accent)` — the brand green. |
| Wordmark | "AWARE", live text. |

**The mark is inline SVG, not a raster file.** **[F]** Unlike the
GoodCISO shield — which is the *original artwork*, cut from pixels and
therefore an image — AWARE's mark was drawn for the web, so it is drawn as
a vector and scales without a second asset.

**AWARE's favicon is `assets/brand/favicon-aware.svg`.** **[F]** The
corporate site must never serve it, and the AWARE sites must never serve
the corporate shield. A corporate favicon carrying the product's logo
misrepresents the relationship between the two companies, and the favicon
is what ends up in a browser history, a bookmark and a shared link.
`qa.py`'s brand guard enforces this against the built output, and
`test_brand_guard.py` proves the guard can fail.

---

## 4. Colour

### 4.1 AWARE keeps the shared green ramp

Unlike the corporate brand, **AWARE does not override the ramp.** **[F]**
The green ramp in `packages/design-tokens/src/tokens.css` *is* AWARE's
ramp. The corporate brand redefines those same token names in teal; AWARE
simply does not override them.

| Token | Value | Role in AWARE |
|---|---|---|
| `--gc-green-50` | `#F0FDF4` | The accent wash — the selected surface. |
| `--gc-green-100` | `#DCFCE7` | Reserved. |
| `--gc-green-200` | `#BBF7D0` | Reserved. |
| `--gc-green-300` | `#86EFAC` | Reserved. |
| `--gc-green-400` | `#4ADE80` | **Dark-theme accent text.** The ALLOW badge's colour. |
| `--gc-green-500` | `#22C55E` | **The brand colour.** Dark-theme accent, accent-solid and focus. |
| `--gc-green-600` | `#16A34A` | **Light-theme accent.** Fills, icons. |
| `--gc-green-700` | `#15803D` | **Light-theme accent text, accent-solid and link.** |
| `--gc-green-800` | `#166534` | Light-theme accent hover. |
| `--gc-green-900` | `#14532D` | Reserved. |

**The four ramp steps in the middle are unused and are kept anyway.**
**[F]** `--gc-green-100`, `-200`, `-300` and `-900` are declared and
referenced nowhere outside the token file. **[J]** A ramp is a palette, not
a set of live tokens; the gaps are what let a future surface pick a step
without inventing a colour. They are held deliberately so that a new
component cannot reach for a hex.

### 4.2 The semantic surface tokens

**The resolved values, read through the cascade.** **[F]** `contrast.py`
resolves them the way a browser would.

#### Dark theme (the AWARE default)

| Token | Resolved value | Role | Measured |
|---|---|---|---|
| `--gc-bg` | `#0B1220` | The page. | — |
| `--gc-surface` | `#111C2E` | Cards, the read-out panel. | — |
| `--gc-surface-2` | `#16233A` | Table headers, hover, the callout fill. | — |
| `--gc-border` | `#243350` | Hairlines. | 1.48:1 (`--gc-border` on `--gc-bg`) |
| `--gc-border-strong` | `#556F9F` | A boundary that must be perceivable. | 3.71:1 (`--gc-border-strong` on `--gc-bg`) |
| `--gc-text` | `#E2E8F0` | Body and headings. | 15.19:1 (`--gc-text` on `--gc-bg`) |
| `--gc-text-muted` | `#94A3B8` | Secondary text. | 7.30:1 (`--gc-text-muted` on `--gc-bg`) |
| `--gc-text-subtle` | `#94A3B8` | The quietest text — the read-out labels. | 7.30:1 (`--gc-text-subtle` on `--gc-bg`) |
| `--gc-accent` | `#22C55E` | Signal green. Fills, icons, the mark's check. | 8.22:1 (`--gc-accent` on `--gc-bg`) |
| `--gc-accent-text` | `#4ADE80` | Accent **as text**: eyebrows, links, list markers, the ALLOW badge. | 10.74:1 (`--gc-accent-text` on `--gc-bg`) |
| `--gc-accent-solid` | `#22C55E` | The primary button's fill. | 8.22:1 (`--gc-accent-on-solid` on `--gc-accent-solid`) |
| `--gc-accent-on-solid` | `#0B1220` | The text on a solid button — **midnight, not white**. | 8.22:1 (`--gc-accent-on-solid` on `--gc-accent-solid`) |
| `--gc-accent-hover` | `#4ADE80` | Hover state. | — |
| `--gc-accent-soft` | `rgba(34, 197, 94, 0.12)` | The selected surface, at 12%. | — |
| `--gc-link` | `#4ADE80` | Every link. | 10.74:1 (`--gc-link` on `--gc-bg`) |
| `--gc-focus` | `#22C55E` | The focus ring. | 8.22:1 (`--gc-focus` on `--gc-bg`) |
| `--gc-ok-text` / `--gc-ok-bg` | `#4ADE80` / `#0E2418` | The "shipped" badge, the ALLOW status. | 9.38:1 (`--gc-ok-text` on `--gc-ok-bg`) |
| `--gc-warn-text` / `--gc-warn-bg` | `#FBBF24` / `#2A1F0C` | The "partial" badge, the AUDIT status. | 9.68:1 (`--gc-warn-text` on `--gc-warn-bg`) |
| `--gc-danger` / `--gc-danger-bg` | `#F87171` / `#2A1416` | The DENY status. | 6.27:1 (`--gc-danger` on `--gc-danger-bg`) |
| `--gc-code-bg` / `--gc-code-text` | `#060D18` / `#E2E8F0` | Code blocks. | 15.79:1 (`--gc-code-bg` on `--gc-code-text`) |

#### Light theme

| Token | Resolved value | Role | Measured |
|---|---|---|---|
| `--gc-bg` | `#F8FAFC` | The page. | — |
| `--gc-surface` | `#FFFFFF` | Cards. | — |
| `--gc-surface-2` | `#F1F5F9` | Table headers, hover, callout fill. | — |
| `--gc-border` | `#E2E8F0` | Hairlines. | 1.23:1 (`--gc-border` on `--gc-surface`) |
| `--gc-border-strong` | `#64748B` | A perceivable boundary. | 4.55:1 (`--gc-border-strong` on `--gc-bg`) |
| `--gc-text` | `#0F172A` | Body and headings. | 17.06:1 (`--gc-text` on `--gc-bg`) |
| `--gc-text-muted` | `#475569` | Secondary text. | 7.24:1 (`--gc-text-muted` on `--gc-bg`) |
| `--gc-accent` | `#16A34A` | Signal green. Fills, icons. | 3.15:1 (`--gc-accent` on `--gc-bg`) |
| `--gc-accent-text` | `#15803D` | Accent as text. | 4.79:1 (`--gc-accent-text` on `--gc-bg`) |
| `--gc-accent-solid` | `#15803D` | The primary button's fill. | 5.02:1 (`--gc-accent-on-solid` on `--gc-accent-solid`) |
| `--gc-accent-on-solid` | `#FFFFFF` | The text on a solid button. | 5.02:1 (`--gc-accent-on-solid` on `--gc-accent-solid`) |
| `--gc-link` | `#15803D` | Every link. | 4.79:1 (`--gc-link` on `--gc-bg`) |
| `--gc-focus` | `#16A34A` | The focus ring. | 3.15:1 (`--gc-focus` on `--gc-bg`) |
| `--gc-ok-text` / `--gc-ok-bg` | `#15803D` / `#F0FDF4` | The "shipped" badge, the ALLOW status. | 4.79:1 (`--gc-ok-text` on `--gc-ok-bg`) |
| `--gc-warn-text` / `--gc-warn-bg` | `#B45309` / `#FFFBEB` | The "partial" badge, the AUDIT status. | 4.84:1 (`--gc-warn-text` on `--gc-warn-bg`) |
| `--gc-danger` / `--gc-danger-bg` | `#B91C1C` / `#FEF2F2` | The DENY status. | 5.91:1 (`--gc-danger` on `--gc-danger-bg`) |

### 4.3 The trap, and the ALLOW badge

**Signal green `#22C55E` measures 2.18:1 (`#22C55E` on `#F8FAFC`) on the
off-white ground.** **[M]**
It is a bright, saturated mid-tone: it cannot carry text at AA (4.5:1). So
in the light theme it stays the accent *fill* while `--gc-accent-text`
drops to green-700 `#15803D` at **4.79:1** (`#15803D` on `#F8FAFC`). **[M]**

**In the dark theme the direction reverses, and this is where the ALLOW
badge comes from.** **[M]** On midnight `#0B1220`, green-400 `#4ADE80`
measures **10.74:1** (`#4ADE80` on `#0B1220`) — far above AA — while
green-500 `#22C55E` measures **8.22:1** (`#22C55E` on `#0B1220`). Both pass. But the badge is *small text on a wash*, and the
wash is darker still:

| Pair | Measured |
|---|---|
| `#4ADE80` on `#0E2418` | **9.38:1** (`#4ADE80` on `#0E2418`) |
| `#22C55E` on `#0E2418` | 7.18:1 (`#22C55E` on `#0E2418`) |
| `#4ADE80` on `#0B1220` | **10.74:1** (`#4ADE80` on `#0B1220`) |
| `#22C55E` on `#0B1220` | 8.22:1 (`#22C55E` on `#0B1220`) |

**The ALLOW badge uses `#4ADE80`, not `#22C55E`.** The reason is not that
green-500 fails — it does not. It is that green-400 is the step that
carries the *badge* with the most headroom while still reading as the same
green family, and because a status pill is a 12px label where the
difference between 7.18:1 (`#22C55E` on `#0E2418`) and 9.38:1 (`#4ADE80` on
`#0E2418`) is the difference between legible at
a glance and legible at a squint. **[J]** The rule that follows: **a
status badge is small text, so it takes the ramp step that is readable as
text, not the step that is bright as a fill.**

**The focus ring is the same problem in reverse.** **[M]** In the light
theme, `--gc-focus` is green-600 `#16A34A` at **3.15:1** (`#16A34A` on
`#F8FAFC`) against the ground — but **3.01:1** (`#16A34A` on `#F1F5F9`)
against `--gc-surface-2` (`#F1F5F9`). It passes,
by three hundredths of a point, against the *second* surface. That is
exactly why `contrast.py` checks the focus ring against the background
**and** the surface **and** the second surface, and why the check exists
as three separate pairs rather than one. A ring that is fine on the page
background can be invisible on a card.

### 4.4 The neutral ramp

Shared with the corporate brand, unchanged, except `--gc-slate-950`:
AWARE's is `#0B1220` (midnight), the corporate brand's is `#030712` (navy).

| Token | Value | Typical role in AWARE |
|---|---|---|
| `--gc-slate-50` | `#F8FAFC` | The light ground. |
| `--gc-slate-100` | `#F1F5F9` | The second surface. |
| `--gc-slate-200` | `#E2E8F0` | Dark-theme body text. |
| `--gc-slate-300` | `#CBD5E1` | Reserved. |
| `--gc-slate-400` | `#94A3B8` | Dark-theme muted text and strong border. |
| `--gc-slate-500` | `#64748B` | Light-theme strong border and subtle text. |
| `--gc-slate-600` | `#475569` | Light-theme muted text. |
| `--gc-slate-700` | `#334155` | Reserved. |
| `--gc-slate-800` | `#1E293B` | Reserved. |
| `--gc-slate-900` | `#0F172A` | Light-theme body text; the light theme's code background. |
| `--gc-slate-950` | `#0B1220` | The dark ground — AWARE's own. |

---

## 5. Typography

**Inter, self-hosted, with the system mono stack for code.** **[F]** The
typeface, the `size-adjust` reasoning and the "no second webfont" rule are
identical to the corporate brand and are set out in
[`DESIGN.md`](DESIGN.md) § 5.1. They are shared because the token layer is
shared — a brand that forked the typeface would be a different site, not
a different brand.

### 5.1 The AWARE differences

| | AWARE | Corporate |
|---|---|---|
| Body size | `1rem` (16px) | `1.0625rem` (17px) |
| Hero headline measure | **20ch** | 16ch |
| Hero top padding | `--gc-space-16` (64px) | `--gc-space-24` (96px) |
| Header height | **56px** (AWARE and docs); the playground uses the shared 60px | 72px |
| Section padding | `--gc-space-20` (80px) | `--gc-space-24` (96px) |

**[J]** AWARE's headline measure is *wider* than the corporate site's
(20ch against 16ch) because its headlines are noun phrases — "Agent
identity", "Execution assurance", "Hash-chained audit trail" — not
sentences. A 16ch measure would break "Hash-chained audit trail" into
three lines for no reason. AWARE's body is 16px and its sections are
tighter because the pages are *scrolled for reference*, not read for
pleasure: an engineer looking up the policy engine wants the answer in the
first screen, not the third.

### 5.2 The AWARE-specific type treatments

Three are declared in the AWARE brand block. **[F]** `build.py:144-147`.

| Class | What it does | Why |
|---|---|---|
| `body { font-feature-settings: "cv02","cv03","cv04","ss01"; }` | Inter's character variants and the stylistic set. | **[J]** These are the alternates that remove the ambiguity between `1`/`l`/`I` and `0`/`O`, and the single-storey `a`. On a page whose subject is *identities and hashes*, a glyph that can be misread between `l` and `1` is a defect, not a nicety. |
| `.gc-mono-label` | Monospace, 12px, `0.06em` tracking, uppercase, `--gc-text-subtle`. | **[J]** The label style for field names and identifiers. Uppercase mono at wide tracking is the register of a read-out panel, not of a paragraph. |
| `.gc-term` | Monospace, 14px, on `--gc-surface-2`, 1px border, `--gc-radius-md`. | **[J]** A tool name or a policy term, set as a chip. It is a term, not a button, so it has no hover and no cursor. |

**`font-feature-settings: "tnum"` on the playground.** **[F]**
`build.py` — the demo brand block. Tabular figures, so a numeric read-out
does not shift its columns as the digits change. **[J]** A read-out whose
numbers jitter while you read them is a read-out you cannot read.

---

## 6. Space, radius, elevation

### 6.1 The spacing scale

Shared with the corporate brand: a **4px base**, `--gc-space-1` (4px)
through `--gc-space-24` (96px). The values are in
[`DESIGN.md`](DESIGN.md) § 6.1.

**AWARE uses the shared defaults, not the corporate overrides.** **[F]**
`.gc-section` is `--gc-space-20` (80px) and `.gc-section-tight` is
`--gc-space-12` (48px) — the corporate brand overrides the first to
`--gc-space-24`.

### 6.2 Radius

Shared: `--gc-radius-sm` (4px), `--gc-radius-md` (6px), `--gc-radius-lg`
(10px), `--gc-radius-xl` (14px, reserved), `--gc-radius-full` (9999px).

**[J]** AWARE's radii are deliberately on the tight side of the scale. The
cards are panels in a read-out, not tiles in a gallery, and a 10px corner
on a 240px sidebar reads as friendly where the content wants to be
instrument-like.

### 6.3 Elevation

The three shadow tokens (`--gc-shadow-sm`, `-md`, `-lg`) are **declared and
unused** on all four sites. **[F]** **[J]** On a dark ground a shadow is
nearly invisible anyway — it is a dark smudge on a dark field — so the
layer earns its depth from the surface ramp instead: `--gc-bg` →
`--gc-surface` → `--gc-surface-2`, each a step lighter, plus a 1px
`--gc-border`.

### 6.4 The layout constants

| Token | Value |
|---|---|
| `--gc-container` | `1200px` |
| `--gc-container-narrow` | `780px` |
| `--gc-header-h` | **56px** (AWARE and the docs); the playground uses the shared **60px** |
| `--gc-focus-width` | `2px` |

**The docs site adds its own measure.** **[F]** `.gc-docs-body { max-width:
76ch; }` and `.gc-docs-layout { grid-template-columns: 240px
minmax(0,1fr); }`. **[J]** A documentation page is the one place a longer
measure is right — reference material is scanned for a term, not read
line-by-line — and the 240px sidebar is a fixed-width index that has to be
findable at a glance.

---

## 7. Motion

Identical to the corporate brand, because the token layer is shared. **[F]**

- **One transition:** `--gc-transition: 160ms cubic-bezier(0.4, 0, 0.2, 1)`,
  on `background`, `border-color` and `color`.
- **No layout, position or size animation** anywhere in the layer.
- **The reduced-motion contract** is the `prefers-reduced-motion` block in
  `packages/design-tokens/src/tokens.css:243`, which neutralises animation
  duration, animation iteration count, transition duration **and** smooth
  scrolling.

**[J]** The one thing AWARE would have liked to animate — the read-out
panel updating as a scenario is stepped through — does not animate. The
playground's eight scenarios switch instantly, because a cross-fade on a
decision readout suggests the decision is still being computed. It is not:
it has already been decided, and the site should look like it knows that.

---

## 8. Component principles

The full specification of all **65** classes is
[`packages/ui/README.md`](../packages/ui/README.md). `qa.py` fails the
build if a class is in the layer and not in that file, or in the file and
not in the layer.

### 8.1 The honesty components — AWARE's most important rule

Two families, and they are **not interchangeable**. **[F]**
`packages/ui/src/base.css:209-221`.

| Family | Class | State |
|---|---|---|
| `gc-badge` | `gc-badge-shipped` | Shipped |
| | `gc-badge-partial` | Partially shipped |
| | `gc-badge-roadmap` | Not shipped |
| | `gc-badge-demo` | A demonstration, not the product |
| `gc-status` | `gc-status-allow` | ALLOW |
| | `gc-status-deny` | DENY |
| | `gc-status-audit` | AUDIT |
| | `gc-status-none` | NO_POLICY |

**A badge states what exists; a status states what a decision was. Never
use one for the other.** And: **if a page needs to say "this capability is
not shipped", that is a badge, and the copy must say so in words as well
— the badge is not the disclosure.**

**[J]** This is the rule the whole site rests on. A reader who sees a
green pill labelled "Roadmap" may or may not read the sentence under it. A
reader who sees only the sentence will always read it. The badge is a
fast path for the informed; the sentence is the disclosure for everyone.

**The colours reinforce the words, they do not replace them.** The shipped
badge and the ALLOW status are both green; the partial badge and the AUDIT
status are both amber. Colour is the second signal, never the first.

### 8.2 The rest of the AWARE posture

- **Dense, not cramped.** **[J]** The information density of a reference
  page is a feature; the docs site packs a sidebar index, a 76ch body and
  code blocks into one screen, and the product site uses a five-across
  tier ladder so the T0–T4 progression reads in a single row.
- **One primary button per view.** **[F]**
- **44px targets.** **[F]** `min-height: 44px`.
- **The current page is `aria-current="page"`, never a class.** **[F]**
- **The theme toggle has three states.** **[F]**
- **The playground's scenario buttons are `aria-pressed`, not a class.**
  **[F]** `build.py` — `.gc-scenario[aria-pressed="true"]`.
- **The wordmark is live text.** **[F]**
- **`aria-current` on the docs sidebar**, which is the site's primary
  orientation device. **[F]** `build.py` — `.gc-docs-nav a[aria-current="page"]
  { color: var(--gc-accent-text); }`.

### 8.3 The grids

`.gc-grid-N` is a **column count**, and the layout honours it. The
collapse ladder is chosen so no grid strands a single card:

```
5 items -> 5, 3, 1     (4 and 2 leave one card alone)
4 items -> 4, 2, 1     (3 leaves one card alone)
3 items -> 3, 1        (2 leaves one card alone)
6 items -> 6, 3, 2, 1  (5 and 4 leave one card alone)
```

**The five-across tier ladder is the reason `gc-grid-5` exists.** **[F]**
The T0–T4 model is five levels that read as a progression, so it must be
one row — not a grid that orphans a card.

---

## 9. The accessibility contract

### 9.1 What is guaranteed

Identical to the corporate brand's contract, because the mechanism is
shared. See [`DESIGN.md`](DESIGN.md) § 9.1 for the table. The AWARE-specific
values:

| Guarantee | AWARE's measured value |
|---|---|
| Body text on the ground | **15.19:1** (dark), **17.06:1** (light) |
| Accent text on the ground | **10.74:1** (dark), **4.79:1** (light) |
| The ALLOW badge on its wash | **9.38:1** (dark), **4.79:1** (light) |
| The focus ring on the ground | **8.22:1** (dark), **3.15:1** (light) |
| The focus ring on the second surface | **6.90:1** (dark), **3.01:1** (light) |
| The perceivable boundary on the ground | **3.71:1** (dark), **4.55:1** (light) |
| Text on a solid button | **8.22:1** (dark), **5.02:1** (light) |

### 9.2 How it is measured

```bash
python3.12 build_all.py && python3.12 contrast.py
```

`contrast.py` reads the **built** CSS, resolves the custom properties
through the real cascade, and checks every pair against its WCAG 2.2
threshold, in both themes, on all four sites. It exits non-zero if any
fail, and a **missing built site is a failure, not a skip** — skipping it
would let a build that produced nothing report "ALL CONTRAST CHECKS PASS".

### 9.3 The defect the shared layer once shipped

**Every solid button on AWARE, the docs site and the demo rendered white
on Signal green — 2.28:1 (`#FFFFFF` on `#22C55E`), where AA needs
4.5:1.** **[F]**

The cause was a fallback declared as `:root, [data-theme="light"]`. Because
`:root` and `[data-theme="dark"]` have the same specificity (0,1,0), and
`base.css` loads after `tokens.css`, the dark theme inherited the light
theme's white.

The fix: **a fallback belongs where it is used, not on the root.**
`packages/ui/src/base.css:153` now reads
`:root:not([data-theme="dark"]) { --gc-accent-on-solid: #FFFFFF; }`.

`contrast.py` now reads the stylesheets the built page loads, so this class
of bug fails the build rather than shipping.

---

## 10. What is deliberately NOT done

| Not done | Why |
|---|---|
| **The brand green is never used as text in the light theme.** | Measured: `#22C55E` is 2.18:1 (`#22C55E` on `#F8FAFC`). **[M]** |
| **The brand green is never the light-theme focus ring.** | Measured: `#22C55E` on `#F8FAFC` is 2.18:1 (`#22C55E` on `#F8FAFC`) on the light ground; the focus token uses green-600 `#16A34A` at 3.15:1 (`#16A34A` on `#F8FAFC`) instead. **[M]** |
| **AWARE's green never appears on goodciso.org.** | A brand's colour crossing to another brand's site is a cross-brand defect, and `qa.py` fails the build when the corporate site's resolved accent is Signal green in **either** theme. **[F]** |
| **GoodCISO's teal and amber never appear here.** | Symmetrical rule. **[F]** |
| **No AI-hype visuals.** | No gradient mesh, no glowing orb, no agent illustration. The identity should communicate infrastructure. **[J]** |
| **The reference products are not copied.** | Cloudflare, Tailscale, HashiCorp and Wiz are quality references. Their colour, type and layout are not. **[J]** |
| **The read-out panel does not animate.** | An animation on a decision readout implies the decision is still being computed. **[J]** |
| **A badge is never the disclosure.** | The copy says in words what the badge marks. **[F]** |
| **The mono face is not downloaded.** | The system mono stack renders code correctly on every platform we support. **[F]** |
| **The layout is not animated.** | Only colour transitions exist in the layer. **[F]** |

---

## 11. Changing this brand

The mark, the palette and the wordmark are governed by
[`BRAND.md`](BRAND.md). A change to the **corporate** brand notifies the
operator; a change to AWARE's visual system does not, but it must still
pass the same checks:

```bash
python3.12 build_all.py && python3.12 netlify_config.py
python3.12 qa.py && python3.12 test_brand_guard.py
python3.12 contrast.py
```

**Then open the site.** A design that was never opened is not finished.
