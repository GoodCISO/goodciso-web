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
