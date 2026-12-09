# Assessment — `GoogleChrome/modern-web-guidance`

**Date:** 2026-12-09
**Subject:** `github.com/GoogleChrome/modern-web-guidance`
**Verdict:** **LIFTED — the corpus is the specification, and the audit is the enforcement.** Google Chrome team's own, Apache-2.0, 29,881 stars.

---

## What it is

**215 guides** across 17 categories, plus a plugin for Claude Code, Cursor, Codex, Gemini and others. Its own scanner covers ~20% of the corpus with deterministic rules; the rest is for an agent to read.

The categories, and how many guides each holds:

| Category | n | Category | n |
|---|---|---|---|
| ui-behaviors | 39 | css | 18 |
| performance | 29 | security | 17 |
| ui-components | 25 | ui-atoms | 13 |
| visual-design | 22 | html | 8 |
| forms | 19 | js | 6 |

---

## What we had already lifted

The first pass covered six acceptance criteria and **all six pass**:

| # | Done when | Result |
|---|---|---|
| 1 | The audit reports zero failures on all four sites | **52 checks, 0 failures** |
| 2 | A visitor can cycle the toggle to "System" and the stored entry is removed | Verified in a real browser |
| 3 | The built pages contain no `fonts.googleapis.com` or `fonts.gstatic.com` | **Zero third-party resources** on all four |
| 4 | The `color-scheme` meta and the CSS are both present | Both present |
| 5 | The font is served from the site's own origin | `/assets/fonts/inter-variable.woff2` |
| 6 | The check is added to CI | In the build job, passing |

**That last one is the one that matters.** The same class of defect — a third-party request that leaks visitor data — is what the first-party collector was built to avoid. A guard that says *"no third-party origin may appear in the built pages"* is the general form of the fix.

---

## What this pass added, and how the corpus was read properly

The gap I flagged was honest: **"the audit covers ~20% of it"** is not the same as *"the other 80% does not apply"*. So this pass read the corpus properly.

**140 critical rules** (`MUST`, `DO NOT`, `NEVER`, `ALWAYS`, `REQUIRED`, `MANDATORY`) across the categories that can apply to a static site. Extracting the ones with a *concrete, checkable* attribute gave a short list: `fetchpriority`, `loading`, `integrity`, `crossorigin`, `referrerpolicy`, `autocomplete`, `inputmode`, `color-scheme`, `prefers-reduced-motion`, `content-visibility`, and the ARIA attributes.

### The one real finding: **no Subresource Integrity anywhere**

`security/secure-external-subresources.md` says:

> On external `<script>`, `<link rel=stylesheet>`, `<link rel=preload>` and `<link rel=modulepreload>` elements, **always set `integrity`, `crossorigin`, and `referrerpolicy` together.**

**We had zero integrity attributes on any subresource.**

We self-host every asset, so the guide's cross-origin case does not arise. But the principle applies **more strongly** to same-origin assets here: our assets are served from the same origin as the HTML, under the same CSP. A replaced asset — by a compromised deploy, a stale artefact, or a supply-chain change in a build step — would otherwise **execute**. An integrity attribute makes the browser refuse it.

**Implemented:** `sha384` over the built file's bytes, base64, computed *after* the assets are written — because the hash has to be over the bytes the browser receives, and the source is not those bytes.

**Verified in a real browser, in both directions:**

- with the correct hash — the stylesheet is **APPLIED**, Inter loads, no console error;
- with a tampered file — **"Failed to find a valid digest in the 'integrity' attribute"**, and the browser refuses the asset.

### One finding that was NOT true

The audit flagged "the CSS has no `prefers-reduced-motion` block". **False** — it is in `packages/design-tokens/src/tokens.css`, which is copied to `tokens.css`, and the audit only looked at `base.css`. My check was too narrow; the CSS was right.

That is worth recording: the audit was wrong before the code was. A checker that cannot distinguish "not present" from "not where I looked" produces noise, and noise trains people to ignore it.

### Rules that turned out not to apply

- **`fetchpriority="high"` on the LCP image** — our LCP element is **text** (the `h1`), so `fetchpriority` does not apply. Our only images are the logo in the header and footer, which are decorative and above the fold; the guide says to prefer default priority and omit the attribute rather than set `auto`.
- **`loading="lazy"`** — with four images per site, all of them the logo, lazy loading would be counterproductive.
- **The `forms` category** — we have one form (the contact form) and it is Netlify-hosted; the guide's rules are about client-side validation, which Netlify's server-side validation does better.

---

## The guard

`check_subresource_integrity` requires a real, **current** hash on every self-hosted subresource, and distinguishes three states:

| State | Consequence |
|---|---|
| **no attribute** | the asset would execute if replaced |
| **EMPTY attribute** | the browser **refuses** the asset — the page loses its stylesheet. Worse than none. |
| **STALE hash** | exactly the same, and it is what happens for real when a deploy changes an asset without re-rendering the pages that use it |

The guard **recomputes** the digest from the built file and compares it, so a stale hash is caught rather than merely an absent one.

Three negative tests: no integrity, an EMPTY integrity, and a STALE one.

---

## What the corpus did NOT change

- **The design system** — the tokens are ours, and `DESIGN.md` records why each one is what it is.
- **The component layer** — shared, and specified.
- **The theme toggle** — already a three-state System/Dark/Light control, verified in a browser.

---

## The honest remainder

This pass read the corpus and checked the concrete rules. **What it did not do** is check the *prose* guidance — the parts that read "consider X" rather than "set Y" — against every page. That is a manual judgement, not a rule, and I have not pretended otherwise.

The categories I did not rule on individually are `js`, `built-in-ai`, `wasm`, `pwa`, `webmcp` and `chrome-extensions` — our sites have no JavaScript framework, no PWA, no WebMCP, and the extensions skill is for building a Chrome extension, which is not a thing we ship.

`ui-behaviors` (39 guides) is the largest category and the least mechanical. It covers scroll, hover, transitions and animation behaviour. Our CSS has a `prefers-reduced-motion` block, and the audit is the right shape for it, but a guide-by-guide review of that category is a **design review**, not a rule set, and it needs eyes rather than a script.
