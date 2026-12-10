# Plan — lift the Modern Web Guidance into the four GoodCISO/AWARE sites

**Date:** 2026-11-29
**Subject:** Google Chrome's [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance) — 216 guides, stewarded by the Chrome, Edge, Firefox and MDN teams, Apache-2.0, 27,541 stars.

---

## What the guidance is, and what it is not

It is a **coding-agent skill**. `npx modern-web-guidance@latest install` teaches an agent to reach for the modern web platform instead of the legacy patterns its training data is full of. The guides are dense, opinionated and specific — "use `fetchpriority=\"high\"`", "never `loading=\"lazy\"` the LCP image", "a `<link rel=stylesheet>` in `<head>` is render-blocking".

It is **not** a lint rule set. Its own `legacy-scan` command applies deterministic rules over **~20%** of the corpus and found exactly **one** issue in our code.

**So the CLI's output is the floor, not the assessment.** The remaining 80% has to be read deliberately, against our actual stack, and the rules that do not apply have to be recorded as decisions rather than left unexamined.

---

## The audit

`scripts/mwg_audit.py` checks the rules that bear on a static, hand-built, multi-page marketing site with one small script and one form. Every rule is reported as PASS, FAIL or **N/A** — because "we checked and it does not apply" is a decision, and a decision nobody recorded is a decision nobody made.

**Result: 52 checks, 16 failures, and 3 real defects.**

---

## The three real defects

### 1. No `<meta name="color-scheme">` — on all four sites

The theme toggle sets `data-theme` on the root element and persists it. Nothing tells the browser.

**What breaks:** the browser's native UI — form controls, scrollbars, the date picker, checkbox ticks — keeps rendering for the *system* scheme. On our dark theme a native `<select>` or scrollbar appears light-on-light. It also means the page's `color-scheme` is not declared, so the browser guesses.

**The fix** is the guide's three-part pattern:

1. `<meta name="color-scheme" content="light dark">` in the head — the base declaration stays `light dark` so the site follows the system by default.
2. CSS maps the meta back to the property, because author CSS overrides the meta:
   ```css
   :root { color-scheme: light dark; }
   :root:has(> head > meta[name="color-scheme"][content="dark"]) { color-scheme: dark; }
   :root:has(> head > meta[name="color-scheme"][content="light"]) { color-scheme: light; }
   ```
3. The inline script that applies the stored theme **also** updates the meta's `content`.

### 2. The theme toggle cannot return to "follow the system" — on all four sites

The guide is explicit that the data model has **three** states: System (nothing stored), Light, Dark. Ours has two.

**What breaks:** once a visitor clicks the toggle, there is no way back to their system preference. For someone whose OS flips to dark at sunset, the site stays light until they clear localStorage by hand.

**The fix:** the toggle cycles three states, and the "System" state **removes** the stored entry rather than storing a third value — which is what the guide prescribes, and which means the site's default behaviour returns to following the OS.

### 3. Google Fonts is a render-blocking third-party request — on all four sites

```html
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:...">
```

A `<link rel=stylesheet>` in `<head>` blocks rendering until it loads, from a third-party origin. **We already vendored `Inter.ttf` into the repo and never used it.**

**What breaks:** two things, and the second is worse than the first.

- **Performance.** Every page's first paint waits on a round trip to Google. On a UK audience behind a corporate proxy this is frequently the slowest thing on the page.
- **Privacy, and this is the serious one.** A render-blocking request to `fonts.googleapis.com` **leaks the visitor's IP address, user agent and referrer to a third party on every page load.** We built a first-party collector last week *specifically so this site would not ship a third-party tracking pixel to the buyer it is trying to reassure* — and then shipped a third-party request that discloses more, on every page. The guide's privacy section names this: *"Data Minimization — if you don't have the data, you can't lose it."*

**The fix:** self-host the fonts we already have, and drop the third-party request entirely.

- Inter — we have `assets/brand/Inter.ttf` (876 KB, the full family).
- JetBrains Mono — used for `code, kbd, pre`. It is **not** vendored, and it is used on exactly one rule across all four sites. The mono stack already falls back to `ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas` — every one of which is a **system** font, present on every platform we care about.

**So: self-host Inter, and drop JetBrains Mono entirely** — the system mono stack is better than a downloaded one, and it removes the second third-party request. The mono font is used for `code, kbd, pre`, and the system stack renders those perfectly.

**The font weight problem.** We vendored the *variable* `Inter.ttf` (876 KB). A variable font in a `@font-face` with `font-weight: 100 900` serves every weight we use from **one file**, so the variable file is the right choice — 876 KB, one request, no FOUT from weight-specific files.

**`font-size-adjust`.** The guide's `visually-stable-font-fallbacks` says to set it so the fallback occupies the same space as the web font, because a swap between fonts of different x-height causes layout shift. Inter's x-height ratio is **0.727** (it is unusually large for a UI sans), and our fallback stack's first entry — `ui-sans-serif` — resolves to the system UI font, whose ratio differs. So the fallback is not metric-compatible with Inter, and the swap will shift.

Inter's documented `ascent-override`, `descent-override` and `line-gap-override` values are the correct fix, and `size-adjust` from the ratio is the modern equivalent. We use the `size-adjust` form with Inter's real ratio, so the fallback occupies the same space.

---

## What we deliberately do NOT lift

The guidance is 216 guides. Most of it does not apply, and applying it would be a mistake. Each exclusion is recorded with its reason.

| Category | Why not |
|---|---|
| **Web Components, Shadow DOM, custom elements** (9 guides) | Our pages are server-rendered static HTML with one small script. A component framework would add a runtime dependency, a hydration cost and a JS failure mode to a site whose value is that it loads and reads. The guide's own direction — use native HTML — is what we already do. |
| **Passkeys, WebAuthn, client-side encryption, digital signatures** (14 guides) | We have one form that sends an enquiry. It is not an account system. Adding passkey registration to a contact form would be a security feature with no security problem to solve. |
| **View transitions, parallax, scrollytelling, drag, spatial navigation** (20+ guides) | The brief asks for *restrained and purposeful* animation. These are showcase effects. |
| **`light-dark()`, container queries, `@property`, `light-dark()` colour** | `light-dark()` needs a `color-scheme` that is per-element, and would mean restating every colour token twice. Our token system has explicit light and dark themes, which is the same idea expressed once. |
| **WebAssembly, WebMCP** | Not relevant to a marketing site. |
| **Animated select pickers, rich media pickers, branded select styling** (6 guides) | We have one `<select>`. Replacing a native select with a custom widget to satisfy a design preference is exactly the "custom control where a native one works" pattern the accessibility guide warns against. |
| **Input validation after interaction** | Our form has one field and no validation beyond `required`. The guide's advice targets complex forms that validate on blur. |

---

## The fix list

| # | Fix | Sites |
|---|---|---|
| 1 | `<meta name="color-scheme">` + the CSS that maps it back | all 4 |
| 2 | Three-state theme toggle, with a way back to "system" | all 4 |
| 3 | Self-host Inter; drop Google Fonts and JetBrains Mono entirely | all 4 |
| 4 | `size-adjust` on the font faces, so the fallback is metric-compatible | all 4 |
| 5 | `preload` the font, with `crossorigin` | all 4 |
| 6 | `font-display: swap` — already implicit, made explicit | all 4 |

---


---

## The corpus, guide by guide

The first pass lifted three defects and excluded roughly fifty guides. That
left a gap: the rest of the 215-guide corpus was neither lifted nor
recorded as excluded. **An exclusion that nobody recorded is a decision
nobody made**, so this section records it.

Measured against what this stack actually is - server-rendered static HTML,
one small script, one enquiry form, no accounts, no framework:

| Category | Guides | Verdict for this stack |
|---|---|---|
| `performance` | 29 | **Mostly not applicable** - they are about long tasks, INP, animation frames and heavy JavaScript. Our JavaScript is one small file. Stateful and I/O costs do not arise. The two that do apply are (a) image priority and (b) deferring non-critical rendering - both already covered by the loading attributes and by having no heavy client work |
| `ui-behaviors` | 39 | **Not lifted, with a reason** - these are interaction patterns for interactive applications: drag, parallax, spatial navigation, view transitions. The brief asks for restrained, purposeful animation. None of these belongs on a marketing site |
| `ui-components` | 25 | **Not lifted** - component patterns for a framework we do not use. Our equivalent is the component layer in `packages/ui`, which is asserted by `check_component_spec` |
| `visual-design` | 22 | **Not lifted as rules** - typography, spacing and colour guidance. Our equivalent is the token system in `packages/design-tokens`, verified by `check_design_docs.py`, which measures every ratio a document quotes |
| `forms` | 19 | **Not lifted beyond the errors guide** - we have one form with one field. The animated select and rich picker guides are excluded for the reason recorded above: replacing a native control with a custom widget is the exact pattern the accessibility guide warns against |
| `security` | 17 | **Lifted what applies; the rest is a different product.** Passkeys, WebAuthn, client-side encryption and digital signatures are account-system features, and we have no accounts. `sanitize-untrusted-html` and `trusted-types` apply to a DOM that renders untrusted markup; ours renders none. `secure-external-subresources` is moot by construction - **there are zero third-party subresources on any site**, which the QA gate asserts |
| `css` | 18 | **Not lifted as rules** - `light-dark()`, container queries and `@property` are noted above. Container queries ARE used now, for the text-scale reflow, which is the one the guidance's accessibility chapter points at |
| `ui-atoms` | 13 | **Not lifted** - atom-level patterns. Our equivalent is the token and component layer, and the atom exists to be a single source of truth, which `check_component_spec` enforces |
| `html` | 8 | **Already what we do** - native HTML, no web components, no shadow DOM. The accessibility chapter of the guidance says the same thing in different words |
| `js` | 6 | **Not applicable** - event handling, global calendars and high-precision timestamps for applications with a large JavaScript surface. Ours is one file |
| `accessibility` | 4 | **Lifted** - `respect-os-text-scale` (below) and `accessible-error-announcement`, which is a rule our form already follows: errors are announced, not merely coloured |
| `privacy` | 1 | **Lifted** - the first-party analytics collector records no IP, no user agent, no cookie and no persistent identifier, and `check_analytics` proves it |
| `pwa` | 2 | **Not lifted** - installability. A marketing site that asks to be installed is asking for something it has not earned |
| `built-in-ai` | 5 | **Not lifted** - browser-native AI APIs. There is no browser AI feature on a marketing site, and adding one to satisfy a guide would be the inverse of the discipline this document is recording |
| `webmcp` | 3 | **Not applicable** - exposing tools to a browser agent. Our sites are read |
| `wasm` | 1 | **Not applicable** |
| `user-experience` | 3 | **Recorded, not lifted** - general UX guidance. The parts that apply (readable measure, responsive reflow) are already in the token and component layers |

### `respect-os-text-scale` - the lift, and the defect it exposed

This guide is the one that produced a real fix. Measured in a real browser
at 400% text scale, the document **scrolled horizontally**: a scrollWidth
of 2762 in a 1200px viewport, on all four sites. That is a WCAG 1.4.10
(Reflow) failure.

The cause was not text. It was that every breakpoint in the layer is
width-based, and a visitor who sets their OS text size does not get a
narrower viewport - so the mobile navigation never engaged for them, and
the header's flex row of nav links did not fit. `em` in a *media* query
does not respond to the OS text scale either, because it is relative to
the initial font size; only a *container* query does, because its `em` is
relative to the container's font size, which inherits the scaled root.

And a plain CSS defect was hiding in it: the footer's column headings
were changed from `h4` to `h3`, but the footer's typography rule still
selected `h4`, so the footer's `h3` fell through to the global `h3` rule
at 1.5rem instead of 0.875rem.

`test_reflow.py` now asserts, in a real browser at four text scales, that
the document does not scroll horizontally - and it fails if it measured
nothing.

---

## Acceptance

| # | Done when |
|---|---|
| 1 | The audit reports zero failures on all four sites |
| 2 | A visitor can cycle the toggle to "System" and the stored entry is removed |
| 3 | The built pages contain **no** reference to `fonts.googleapis.com` or `fonts.gstatic.com` |
| 4 | The `color-scheme` meta and the CSS are both present, and the CSS uses the `:has()` mapping rather than hardcoding `light` or `dark` |
| 5 | The font is served from the site's own origin |
| 6 | The **awareness check is added to CI**, so a reintroduced third-party font request fails the build |

**Point 6 is the one that matters.** The same class of defect — a third-party request that leaks visitor data — is exactly what the first-party collector was built to avoid. A guard that says *"no third-party origin may appear in the built pages"* is the general form of this fix, and it is worth far more than the four specific changes.

---

## Delivered

| # | Done when | Result |
|---|---|---|
| 1 | The audit reports zero failures on all four sites | **52 checks, 0 failures** |
| 2 | A visitor can cycle the toggle to "System" and the stored entry is removed | **Verified in a real browser**: System → Dark → Light → System, with the attribute, the meta, localStorage, the computed `color-scheme`, the icon and the aria-label all in sync at every step |
| 3 | The built pages contain no reference to `fonts.googleapis.com` or `fonts.gstatic.com` | **Zero third-party resources on all four live sites** |
| 4 | The `color-scheme` meta and the CSS are both present, and the CSS uses the `:has()` mapping rather than hardcoding `light` or `dark` | **Both present** |
| 5 | The font is served from the site's own origin | **`/assets/fonts/inter-variable.woff2`, 342 KB** |
| 6 | The check is added to CI, so a reintroduced third-party font request fails the build | **In the build job, passing** |

### Two things the first pass got wrong

**The audit was not in CI.** It was written, it ran locally, and it was never wired into the workflow — so it would have stopped being run the moment the next person changed something. It is now a build step, between the QA gate and the contrast check.

**Two of its rules used the union of every page's HTML**, which cannot detect a page that is wrong. If 17 of 18 pages declared the colour scheme, the 18th would have shipped without it — and that page's native form controls and scrollbars would render for the system scheme while the rest of the site was dark. The same held for the third-party font. Both are now checked **per page**, and both name the pages that fail.

Negative-tested in CI: removing the meta from **one** page fails it, and loading a third-party font on **one** page fails it.

### And the general guard

The audit caught the three specific defects. The general guard is what stops the next one:

> **No built page may load a resource from a third-party origin.**

A `<link>`, a `<script>`, an `<img>`, an `<iframe>`, a `<source>`, a `url(...)`. A **link** to a third party is not a request — the visitor clicks it on purpose — so the guard distinguishes the two, and it runs against the **built** pages, because the source can be clean while the build is not.

It also caught a leftover: the Content Security Policy still *permitted* `fonts.googleapis.com`. The point of the fix is not only that the site stopped making the request — it is that the site stopped permitting it.
