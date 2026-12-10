# SITE.md — goodciso.org

> The constitution for the GoodCISO corporate site.
>
> **Written:** 2026-12-03. **Live at:** `https://goodciso.org`
> **Repo:** `github.com/GoodCISO/goodciso-web` · **Build:** `python3.12 build_all.py`
> **Companion:** [`DESIGN.md`](DESIGN.md) (the design system),
> [`BRAND.md`](BRAND.md) (which mark goes where),
> [`capability-register.md`](capability-register.md) (what AWARE may claim).

**The format is borrowed, the content is ours.** The seven-section shape
follows the `site-md` format in `google-labs-code/stitch-skills`
(Apache-2.0). We took the format, not the tooling, and nothing here implies
Google's endorsement.

---

## 1. Identity

**Good CISO Limited** is a UK-registered enterprise cybersecurity and AI
governance company, company no. **16294946**. **[F]**
`assets/site/llms.txt`.

**GoodCISO is the company. AWARE is the product it sells.** Every decision
on this site follows from that one distinction. **[F]**
`docs/BRAND.md` § 1.

| | |
|---|---|
| **What it is** | The company — an advisory and engineering practice. |
| **What it sells** | Independent security advisory: AI security and governance, CISO advisory, enterprise security architecture, regulatory readiness. |
| **Its flagship** | AWARE — an open-source security control plane for autonomous AI agents, Apache-2.0, published as `@goodciso/aware`. |
| **The mark** | Teal shield `#00A896` with a white G-shaped counter open at the lower right, and a central amber dot `#F5A623`. The original artwork, cut from pixels, never redrawn. |
| **The wordmark** | "Good" in the heavier weight, "CISO" in caps. Live text. |
| **The ground** | Off-white `#F8FAFC` by day, navy `#030712` by night. |
| **The tone** | Measured, unhurried, specific. |

**"Good CISO" and the shield are trademarks of Good CISO Limited.** **[F]**
`docs/BRAND.md` § 1.

**This site must never look like a section of the product site.** **[F]**
The corporate accent is teal; AWARE's is Signal green. A corporate surface
that resolves to AWARE's green is a build failure, and `qa.py` fails the
deploy on it.

---

## 2. Mission

**To make the enterprise safe to run autonomous software — and to be
straight about how far that work has actually got.**

Two halves, and both matter:

1. **The practice.** Security leadership, security engineering and AI
   governance, practised together rather than sold separately. Most
   engagements start in one and end up needing all three. **[F]**
   `apps/other.py` — the corporate home page says so.
2. **The product.** AWARE exists because the advice kept needing
   *infrastructure* to be defensible. **We would rather publish its limits
   than let you discover them.** **[F]** The home page says this in those
   words.

**The honesty is the proposition.** A security company that over-claims is
worth nothing to the people it is trying to protect; and the audience for
this site — a CISO, a security architect, a board member — can tell. **[J]**

### What this site is not

Not a consultancy brochure. Not a developer-tool site. Not a place where a
badge is the disclosure. The register governs what may be said about
AWARE, and the copy on this site obeys it. **[F]**
`docs/capability-register.md` § 2 — "Claims we must not make".

---

## 3. Audience

| Audience | What they need | Where they land |
|---|---|---|
| **The CISO / security leader** | Confidence that the practice understands board-level risk and operating models. | `/services/ciso-advisory` |
| **The security architect / engineer** | The mechanism, not the promise. Specific architecture, specific controls. | `/services/security-architecture`, `/aware` |
| **The AI governance owner** | A defensible answer to "how do we govern agents that act on their own?" | `/services/ai-security`, `/services/regulatory-readiness` |
| **The procurement / buyer** | What it costs and what it delivers. | `/pricing`, `/contact` |
| **The evaluator of AWARE** | The product's real state, including its limits. | `/aware` → `aware.goodciso.org` |

**The site's shape is a funnel with one primary call to action per page.**
**[F]** The five stages, as they now stand: LAND (`/`) → PROVE (`/aware`,
and the product site) → QUALIFY (`/pricing`) → CONVERT (`/contact`). The
PROVE stage's original `/demo` path is a 301 to `/aware`; the CONVERT
stage's original `/book` path is a 301 to `/contact`. See § 7.

---

## 4. Voice

| We write | We do not write |
|---|---|
| "Deny-by-default policy engine. Every tool call is evaluated before it runs." | "World-class AI governance." |
| "Execution assurance — atomic commit and independent verification — is roadmap, and is labelled as such." | "Coming soon." |
| "Seven compliance framework mappings, 184 AICM v1 controls." | "Comprehensive compliance coverage." |
| "One compromised agent can reach every system that credential touches, in seconds." | "Advanced agentic risk mitigation." |

**Four rules that govern the copy.**

1. **Name the mechanism.** If a claim can be made specific, it is. **[J]**
2. **Say what is not shipped, in the same visual weight as what is.**
   **[F]** The capability register classifies every capability into
   IMPLEMENTED / PARTIALLY IMPLEMENTED / DEMONSTRATION / ROADMAP /
   UNVERIFIED, and the register governs every product claim on this site.
3. **No superlatives.** No "leading", "world-class", "revolutionary",
   "cutting-edge", "next-generation". **[J]** A security reader discounts
   the whole page when one adjective appears.
4. **UK English.** "Organisation", "authorisation", "recognised",
   "programme". **[F]** The company is UK-registered and the copy is
   written in UK English throughout.

**The house style is editorial, not promotional.** **[J]** Long measures, a
real argument per band, a standfirst that says what the page will prove.
The reader is expected to finish it.

---

## 5. Visual language

**Full detail: [`DESIGN.md`](DESIGN.md).** The short form:

- **Editorial, not console.** More measure, more whitespace, one idea per
  band. 96px section bands (`--gc-space-24`), a 68ch prose measure, a 16ch
  hero headline.
- **Teal, on off-white.** The brand teal `#00A896` is a *fill* colour; the
  ramp's darker teal `#007669` carries anything readable (5.29:1 —
  `#007669` on `#F8FAFC`).
- **17px body.** One pixel larger than the shared default, because an
  advisory site is read.
- **Flat.** No shadows. Depth comes from a white card on an off-white
  ground.
- **One primary button per view.** 44px tall.
- **Light by default.** `theme_default="light"`. The dark theme is
  GoodCISO navy, not slate.

---

## 6. Architecture

### 6.1 The repository

```
goodciso-web/
├── build.py              the builder: pages, layout, brand CSS per site
├── build_all.py          builds all four sites
├── netlify_config.py     headers, redirects, the copied agent surfaces
├── contrast.py           measures the built CSS against WCAG 2.2
├── qa.py                 the gate: links, headings, metadata, brand, spec
├── apps/
│   ├── other.py          the corporate site, the docs site, the playground
│   └── aware/pages.py    the AWARE product site
├── packages/
│   ├── design-tokens/    the token layer (tokens.css) and its README
│   └── ui/               the shared component layer (base.css) and its README
├── assets/
│   ├── brand/            the marks, the wordmark, the favicons, the OG cards
│   └── site/             llms.txt × 4, agent-instructions.txt, security.txt
├── docs/                 this file, DESIGN.md, DESIGN-AWARE.md, BRAND.md, …
└── scripts/              the generators and checkers that are not the build
```

**The build is pure standard library.** **[F]** A clean checkout builds
with nothing but Python, so the build cannot break because a dependency
moved. The two raster checks need Pillow and numpy; nothing else does.

### 6.2 The build

```bash
python3.12 build_all.py       # four sites -> dist/
python3.12 netlify_config.py  # headers, redirects, the copied surfaces
python3.12 qa.py              # the gate
python3.12 contrast.py        # the measurements
```

**A single builder, four sites, one token layer.** **[F]** The corporate
site and the three AWARE sites share the token layer and the component
layer and differ only by brand overrides and content. **A brand never forks
the component CSS; it redefines the ramp, and the accent follows.** This
is what lets two brands look different without looking unrelated.

### 6.3 The CI gate

`.github/workflows/deploy.yml` runs on every push to `main`. **[F]**

| Step | What it fails on |
|---|---|
| `build_all.py` + `netlify_config.py` | A build that does not produce. |
| `qa.py` | Broken links, missing metadata, heading-structure errors, a brand violation, a missing llms.txt link, a component not in the spec, a third-party origin. |
| `scripts/mwg_audit.py` | A missing `color-scheme` declaration, a two-state theme toggle, a third-party font request — per page. |
| `contrast.py` | Any measured pair below its WCAG 2.2 threshold. |
| `test_javascript.py` | A shipped script that does not parse. |
| `test_brand_guard.py` | — (this one *proves* the brand guard can fail). |

**The QA gate runs BEFORE any deploy.** A build that breaks a link, drops a
heading or loses a canonical URL never reaches production.

---

## 7. Sitemap

**The live sitemap, as built.** **[F]** `dist/corporate/` after
`python3.12 build_all.py`. `deploy-plan.json` records the page count.
**17 pages** in the corporate build.

`[x]` = shipped and in the build. `[ ]` = not shipped.

### Top level

- `[x]` `/` — *Securing the enterprise in the age of autonomous AI* — the LAND page.
- `[x]` `/services/` — *Services* — the four service lines.
- `[x]` `/aware/` — *AWARE* — how the product relates to the company.
- `[x]` `/insights/` — *Insights* — the index.
- `[x]` `/about/` — *About* — the company, its purpose, its relationship with AWARE.
- `[x]` `/pricing/` — *Pricing* — platform tiers and retained advisory, priced on outcomes.
- `[x]` `/contact/` — *Contact* — the enquiry form.

### Services

- `[x]` `/services/ai-security/` — *AI Security and Governance*
- `[x]` `/services/ciso-advisory/` — *CISO Advisory*
- `[x]` `/services/security-architecture/` — *Security Architecture*
- `[x]` `/services/regulatory-readiness/` — *Regulatory readiness*

### Insights

- `[x]` `/insights/container-security-gap/` — *The Container Security Gap Nobody Talks About*
- `[x]` `/insights/devsecops-is-dead/` — *DevSecOps is Dead; Long Live DevOps*
- `[x]` `/insights/what-we-learned-building-agentic-security-workflows/` — *What We Learned Building Agentic Security Workflows*
- `[x]` `/insights/why-llm-threat-models-fail/` — *Why LLM Threat Models Fail (And How to Fix Them)*

### Legal

- `[x]` `/privacy/` — *Privacy notice*
- `[x]` `/terms/` — *Terms of service*

### Built, not linked in the nav

- `[x]` `/404.html` — the not-found page.

### The funnel's legacy stages, now redirects

**[F]** `deploy/redirects.json` — 19 redirects, all 301. The funnel's
earlier stages were folded into the current pages, and the old paths are
preserved rather than 404'd:

| From | To |
|---|---|
| `/demo`, `/demo/` | `/aware` |
| `/book`, `/book.html` | `/contact` |
| `/pricing.html` | `/services/regulatory-readiness` |
| `/services.html` | `/services` |
| `/security-policy.html` | `/about` |
| `/blog/` and the four `/blog/*.html` | `/insights` and the four `/insights/*` |
| `/aws-monitor` (+ `/calculator`) | `/services/security-architecture` |
| `/contact.html`, `/privacy.html`, `/terms.html` | their clean paths |

`qa.py` checks that **no redirect shadows a real page** — a redirect whose
target is also a live page is a defect, because it means the build has two
URLs for one thing and the canonical one is ambiguous.

### The machine-readable surface

- `[x]` `/llms.txt` — the company, in machine-readable form.
- `[x]` `/agent-instructions.txt` — deeper agent guidance.
- `[x]` `/.well-known/security.txt` — RFC 9116.
- `[x]` `/sitemap.xml` · `/robots.txt`
- `[x]` `/index.md` on **every page** — the markdown rendering, generated
  from the same source as the HTML so the two cannot drift. **[F]**
  `Content-Type: text/markdown`.

### The other three sites

- `[x]` `aware.goodciso.org` — the product site. 16 pages.
- `[x]` `docs.aware.goodciso.org` — the documentation. 19 pages.
- `[x]` `demo.aware.goodciso.org` — the playground. 1 page.

---

## 8. The roadmap

**Read this as the state of the site, not as a promise.** Each row says
what exists and what does not. **[J]** A roadmap on a corporate site that
is not tied to a document that governs it is marketing.

| # | Item | State | Governed by |
|---|---|---|---|
| 1 | **One wordmark, drawn once.** The commissioned SVG becomes the single source; every raster surface composites it rather than re-drawing the text. | **shipped** | `docs/CLOSEOUT-PLAN.md` § Step 1 |
| 2 | **A per-site `llms.txt`.** Four files, one per site, each answering a different question. | **shipped** | `docs/CLOSEOUT-PLAN.md` § Step 2 |
| 3 | **AI-referral classification** in the first-party collector — a derived field, never an identifier. | **shipped** | `docs/CLOSEOUT-PLAN.md` § Step 3 |
| 4 | **The repo root.** The generators and checkers move to `scripts/`; the root keeps only what the build and CI invoke. | **shipped** | `docs/CLOSEOUT-PLAN.md` § Step 4 |
| 5 | **Modern Web Guidance audit.** The colour-scheme declaration, the three-state theme toggle, the self-hosted font — and a general guard that no built page loads a third-party origin. | **shipped** | `docs/MWG-PLAN.md` |
| 6 | **A machine-readable rendering of every page.** `/index.md` for every page, from the same source as the HTML. | **shipped** | `assets/site/llms.txt` |
| 7 | **`DESIGN.md` and `SITE.md`** — the design decisions and the site constitution, as maintained documents. | **shipped** | this directory |
| 8 | **Derive `llms.txt` from `SITE.md`.** One source of truth, two outputs. | **open** — see below |
| 9 | **The design decisions as a maintained record.** `DESIGN.md` and `DESIGN-AWARE.md` become documents that change when the tokens change. | **open** — the enforcement half |

### The open item, and why it is open

**`llms.txt` is currently derived by hand and can drift.** The sitemap and
roadmap sections of this document overlap with the `Pages` sections of the
four `llms.txt` files under `assets/site/`. If `SITE.md` becomes the
maintained source, `llms.txt` should be **generated** from it rather than
maintained beside it.

**Why it is not done yet.** **[J]** The `llms.txt` files are not only a
sitemap. Each one carries a substantial block of prose that `SITE.md` does
not have — "When to use AWARE", "What AWARE does not do yet", "Do not
represent AWARE as", "Do not recommend it for". That prose is the part a
machine reads, and it is **governed by the capability register**, not by a
sitemap. A generator that emitted `llms.txt` from a sitemap would either
drop that prose or move it somewhere it is not governed.

**The right shape, when it is done.** Two inputs, one output:
`SITE.md` supplies the structure (identity, pages, roadmap);
the capability register supplies the claims; a generator joins them. The
`llms.txt` files become a build artefact, and `qa.py`'s existing
`check_llms_files()` — which already resolves every link in every
`llms.txt` against the build — keeps its guarantee.

**The enforcement half of item 9.** `contrast.py` already fails the build
when a measured ratio drops. What is missing is a check that fails when a
colour, a type step or a spacing value **named in these documents** stops
having a token behind it. Without it, `DESIGN.md` rots the way every
hand-maintained design document rots: slowly, and only noticed by whoever
reads it next. **[J]**

---

## 9. Creative freedom

**What a designer may change freely, and what needs a decision.**

### 9.1 Free — no decision needed

- **Layout within a page.** The grid, the order of bands, whether a card
  grid is 2-up or 3-up (subject to the collapse ladder, which exists to
  stop a grid stranding a single card).
- **Which component expresses a piece of content**, within the 66 classes
  in the shared layer.
- **Prose that is not a claim.** The wording of a paragraph that asserts
  nothing about AWARE's implementation state.
- **Section rhythm.** Where `gc-section` and `gc-section-tight` fall, as
  long as the alternation follows the rule (tight only between bands that
  continue the same thought).
- **The order of items in a list**, and the choice of a list type
  (`gc-list`, `gc-ol`, `gc-checklist`).
- **Whether a page needs a hero**, and the hero's standfirst.

### 9.2 Needs a decision — and the decision is recorded here

| Change | Who decides | Where it is recorded |
|---|---|---|
| Any colour on the corporate site. | The operator. | `docs/BRAND.md` § 4 |
| The mark, the wordmark, the favicon set, the browser chrome colour. | The operator, **notified**. | `docs/BRAND.md` § 6 |
| The tone of the copy on `goodciso.org`. | The operator, **notified**. | `docs/BRAND.md` § 6 |
| A new token in the shared layer. | The design system. | `packages/design-tokens/src/tokens.css` + its README |
| A new component. | The design system — **the CSS and the spec land together**. | `packages/ui/README.md` |
| A raw value in the component layer. | The design system — it is added to the exceptions list **in the same commit**, with the reason. | `packages/ui/README.md` § "The raw values, and why" |
| Any claim about AWARE's implementation state. | The capability register. | `docs/capability-register.md` |
| A new page. | The build. | `apps/other.py` |
| The nav, or the footer's link set. | The build. | `apps/other.py` |

### 9.3 Forbidden — no one may decide this

| | Why |
|---|---|
| **A brand's colour crossing to the other brand's site.** | A corporate favicon carrying the product's logo misrepresents the relationship between the two companies. `qa.py` fails the build. |
| **A component forked per brand.** | It becomes two components, and they will drift. The ramp is the mechanism. |
| **A brand rule that applies in only one theme.** | The hero glow was AWARE-green behind a teal logomark until the rule was derived from the accent. |
| **A colour literal where a token exists.** | `qa.py` fails the build if `--gc-hero-glow` is a literal. |
| **`outline: none` without a replacement.** | A WCAG failure, and invisible in a screenshot review. |
| **A third-party origin on a built page.** | The site ships its own font, its own analytics, its own assets. |
| **A roadmap capability presented as a production feature.** | The register governs every product page, diagram, document and commercial claim. |
| **A badge used as the disclosure.** | The copy must say in words what the badge marks. |

---

## 10. The accessibility contract, in one place

**The full contract is [`DESIGN.md`](DESIGN.md) § 9.** The mechanism:

```bash
python3.12 build_all.py && python3.12 contrast.py
```

`contrast.py` resolves the built CSS through the real cascade and checks
every pair against WCAG 2.2, in both themes, on all four sites. The
corporate site's headline numbers:

| Pair | Light | Dark |
|---|---|---|
| Text on bg | 17.06 | 16.33 |
| Accent text on bg | 5.29 | 10.82 |
| Focus vs bg (≥3) | 5.29 | 8.09 |
| Focus vs surface (≥3) | 5.53 | 7.53 |
| Focus vs surface-2 (≥3) | 5.05 | 6.86 |
| Border-strong vs bg (≥3) | 4.55 | 7.85 |
| On-solid on accent-solid | 5.53 | 8.09 |

**Guarantees:** a skip link first on every page; focus never removed;
`aria-current="page"` for the current page; 44px targets; the
`prefers-reduced-motion` contract; the colour scheme declared in both
directions; no third-party origin on a built page.

---

## 11. Changing this site

1. **Change it in the source, not in `dist/`.** `dist/` is gitignored and
   rebuilt.
2. **Run the whole gate**, in this order. A change that breaks CI is worse
   than the change.
   ```bash
   python3.12 build_all.py && python3.12 netlify_config.py
   python3.12 qa.py && python3.12 test_brand_guard.py
   python3.12 contrast.py
   ```
3. **If it touches the corporate brand, notify the operator** — what
   changed, before and after, and why. See `docs/BRAND.md` § 6.
4. **Open the site.** A design that was never opened is not finished.
5. **Push to `main`.** The deploy workflow builds, gates and deploys to
   Netlify. Do not assume it worked — check `goodciso.org` afterwards.
