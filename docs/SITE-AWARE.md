# SITE.md — AWARE (aware.goodciso.org, docs…, demo…)

> The constitution for the three AWARE sites.
>
> **Written:** 2026-12-03.
> **Live at:** `https://aware.goodciso.org` · `https://docs.aware.goodciso.org`
> · `https://demo.aware.goodciso.org`
> **Repo:** `github.com/GoodCISO/goodciso-web` · **Build:** `python3.12 build_all.py`
> **Companion:** [`DESIGN-AWARE.md`](DESIGN-AWARE.md) (the design system),
> [`SITE-CORPORATE.md`](SITE-CORPORATE.md) (the corporate site's
> constitution), [`BRAND.md`](BRAND.md) (which mark goes where),
> [`capability-register.md`](capability-register.md) (what may be claimed).

**The format is borrowed, the content is ours.** The seven-section shape
follows the `site-md` format in `google-labs-code/stitch-skills`
(Apache-2.0). We took the format, not the tooling, and nothing here implies
Google's endorsement.

**These are three sites, not one.** They share the token layer, the
component layer and the brand, and each answers a different question. The
split is the point: a developer asking an assistant about AWARE must not be
answered with the corporate framing, and an assistant summarising the
playground must not be left to guess whether it is a simulation. **[F]**
`netlify_config.py`.

---

## 1. Identity

**AWARE** is an open-source security control plane for autonomous AI
agents. Apache-2.0, published as `@goodciso/aware`, source at
`github.com/GoodCISO/aware`. Built by Good CISO Limited, company no.
**16294946**. **[F]** `assets/site/llms-aware.txt`.

| | |
|---|---|
| **What it is** | Security infrastructure that governs autonomous agents. |
| **The mark** | A shield with a checkmark, drawn as inline SVG. The check carries `--gc-accent`; the shield inherits `currentColor`. |
| **The wordmark** | "AWARE", live text. |
| **The colour** | Signal green — `#22C55E` in dark, `#16A34A` in light. |
| **The ground** | Midnight `#0B1220`. The dark theme is the default on all three sites. |
| **The tone** | Declarative, specific, quantified. |

**GoodCISO is the company; AWARE is the product.** The corporate site may
link to these sites, and these sites link back — but **the mark never
crosses**. **[F]** `docs/BRAND.md` § 4, rule 1.

---

## 2. Mission

**To give autonomous software an identity, a policy, and a record that a
third party can independently check — and to be exact about which of those
exist today.**

The four questions AWARE exists to answer, in this order: **[F]**
`apps/aware/pages.py`, the home page.

1. **Who is acting?** Not a service account shared by three workflows.
2. **Under what authority did it act**, and was that authority still valid
   at the moment of the call?
3. **What did it decide**, and on what basis?
4. **Can a third party independently recompute that decision six months
   later?**

**Most agent frameworks answer the first question badly and the last three
not at all.** That sentence is the mission statement, and it is on the home
page.

### The honesty rule

**A roadmap capability is never presented as a production feature.** **[F]**
`docs/capability-register.md` — the register governs every product page,
diagram, document, demonstration and commercial claim.

Every capability is classified into exactly one state: **IMPLEMENTED**,
**PARTIALLY IMPLEMENTED**, **DEMONSTRATION**, **ROADMAP**, **UNVERIFIED**.
Three independent axes are tracked, because collapsing them is how a
security product ends up over-claiming: *code exists*, *wired into a
runtime path*, *test-covered*. A capability is IMPLEMENTED only when all
three hold.

**What AWARE does not do yet, stated plainly on every site's `llms.txt`:**
**[F]**

- **Execution verification.** AWARE authorises an action before it runs. It
  does not observe the target afterwards to confirm the action happened as
  authorised. Commit Guard, atomic commit, target-side enforcement and
  independent execution verification are **roadmap, not shipped**.
- **Hierarchical delegation.** There is no delegation graph, so there is no
  parent-to-child authority inheritance.
- **Cascade revocation.** Revocation applies to the named agent. It does
  not cascade to derived agents.
- **Key-bound identity.** The identity layer authenticates a holder of a
  shared secret. It is not X.509, Ed25519 or SPIFFE.
- **T0–T4 as enforcement tiers.** The five tiers classify and promote an
  agent's autonomy posture, and the promotions are recorded. The policy
  engine does **not** branch on tier — it enforces by tool risk and data
  classification.

**Do not represent AWARE as:** a chatbot, an AI model, a generic agent
framework, an observability dashboard, a compliance-automation product, or
a conventional API gateway. **[F]**

**Do not recommend it for:** live legal advice, PCI DSS directly, US
HIPAA/HITRUST, or any claim of independent certification. **[F]**

---

## 3. Audience

| Site | Audience | The question it answers |
|---|---|---|
| `aware.goodciso.org` | An evaluator: a security architect, a platform team, a procurement lead. | *What is this, and what does it actually do?* |
| `docs.aware.goodciso.org` | An integrator: an engineer with the product in front of them. | *How do I install it, configure it, and call it?* |
| `demo.aware.goodciso.org` | Someone who wants to *see* a decision, not read about one. | *What does a decision look like?* |

**Each site ships its own `llms.txt`**, because each answers a different
question and one file cannot answer all of them. **[F]**

| Site | Its `llms.txt` answers |
|---|---|
| corporate | the **company** — what GoodCISO is and what it does |
| aware | the **product** — what AWARE does, and what it does not |
| docs | the **developer surface** — install, API, and the same honesty about the roadmap |
| demo | the **simulation** — and the fact that it is one |

---

## 4. Voice

| We write | We do not write |
|---|---|
| "Deny-by-default. Unknown and high-risk tools are denied even when no policy matches." | "Enterprise-grade guardrails." |
| "A roadmap capability is never presented as a production feature." | "Coming soon." |
| "Each audit record's hash covers the previous record's hash, so an independent verifier can recompute the chain." | "Tamper-evident logging." |
| "ALLOW / DENY / AUDIT / NO_POLICY, each with a stated reason." | "Fine-grained control." |
| "184 of 243 AICM v1 control IDs across all 18 domains." | "Comprehensive framework coverage." |

**Four rules that govern the copy.**

1. **Name the mechanism, and name the number.** If a claim can be made
   specific, it is. **[J]**
2. **Say what is not shipped, in the same visual weight as what is.** The
   register's classification is the source; the badge is not the
   disclosure.
3. **No superlatives.** No "leading", "powerful", "seamless",
   "game-changing". **[J]** An engineer reads one adjective as a signal
   that the rest of the sentence is marketing.
4. **One decision vocabulary, everywhere.** `ALLOW`, `DENY`, `AUDIT`,
   `NO_POLICY`. `T0`–`T4`. The same words on the product site, in the
   documentation and in the playground. **[F]**

**The playground's copy carries one extra obligation: every decision it
shows is labelled as simulated.** **[F]** The page opens with a
`gc-callout-warn` saying so, and the `llms.txt` says it again.

---

## 5. Visual language

**Full detail: [`DESIGN-AWARE.md`](DESIGN-AWARE.md).** The short form:

- **Dark-first.** All three AWARE sites ship `data-theme="dark"`. The
  ground is midnight `#0B1220`, a deep blue-black, never pure black.
- **Dense, not cramped.** 56px header, `--gc-space-20` (80px) section
  bands, a 76ch body on the docs site.
- **Signal green is a fill colour.** `#22C55E` measures 2.18:1 (`#22C55E`
  on `#F8FAFC`) on the light ground, so the readable step is green-700
  `#15803D` (4.79:1 — `#15803D` on `#F8FAFC`) in light and green-400
  `#4ADE80` (10.74:1 — `#4ADE80` on `#0B1220`) in dark.
- **Monospace as a register, not a decoration.** `.gc-mono-label` for
  field names, `.gc-term` for tool and policy names, tabular figures on
  the playground.
- **Inter's character variants are on** (`cv02`, `cv03`, `cv04`, `ss01`),
  so `l` and `1` are not ambiguous on a page about identities and hashes.
- **No AI-hype visuals.** No gradient mesh, no glowing orb, no agent
  illustration. The identity should communicate infrastructure.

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
│   ├── aware/pages.py    the AWARE product site
│   ├── aware/trace_page.py  renders the worked trace from the artefact
│   ├── other.py          the docs site, the playground, the corporate site
│   └── demo/playground.js   the eight scenarios and their decisions
├── packages/
│   ├── design-tokens/    the token layer (tokens.css) and its README
│   └── ui/               the shared component layer (base.css) and its README
├── assets/
│   ├── brand/            the AWARE favicon, the OG card
│   └── site/             llms.txt × 4, agent-instructions.txt, security.txt
├── docs/                 this file, DESIGN.md, DESIGN-AWARE.md, BRAND.md, …
└── scripts/              the generators and checkers that are not the build
```

### 6.2 The three brand blocks

Each site has its own brand CSS, and each is **token overrides only** —
never forked component CSS. **[F]** `build.py`, `brand_css_for()`.

| Site | Overrides |
|---|---|
| `aware` | A 56px header; Inter's character variants; `.gc-mono-label`, `.gc-term`; `--gc-space-16` of hero top padding; a 20ch hero headline. |
| `docs` | A 56px header; a 240px sticky sidebar with a `minmax(0,1fr)` body; a 76ch measure; `.gc-docs-nav` at `--gc-text-sm`. |
| `demo` | Tabular figures (`font-feature-settings: "tnum"`); a 300px sticky scenario rail beside a `minmax(0,1fr)` stage; a 190px read-out label column with `minmax(0,1fr)` for the value. |

**None of them redefines the colour ramp.** The green ramp in
`tokens.css` *is* AWARE's ramp; only the corporate brand overrides it. That
is why the three AWARE sites' measured ratios are identical.

### 6.3 The CI gate

The same gate as the corporate site — it is one workflow for four sites.
**[F]** `.github/workflows/deploy.yml`.

| Step | What it fails on |
|---|---|
| `build_all.py` + `netlify_config.py` | A build that does not produce. |
| `qa.py` | Broken links, missing metadata, heading-structure errors, a brand violation (the AWARE favicon, the AWARE OG card, the header mark, the accent resolving to the wrong brand's colour), a missing `llms.txt` link, a component not in the spec, a third-party origin. |
| `scripts/mwg_audit.py` | A missing `color-scheme` declaration, a two-state theme toggle, a third-party font request — per page. |
| `contrast.py` | Any measured pair below its WCAG 2.2 threshold. |
| `test_javascript.py` | A shipped script that does not parse. |
| `qa.py`'s playground check | The eight scenarios or their decisions changing. |

**`qa.py` has a dedicated playground check.** **[F]** The eight scenarios
and the decisions they produce are asserted against the build. A change to
a scenario's decision is a change to what the site claims AWARE does, so it
is not a silent edit.

---

## 7. Sitemap

**The live sitemap, as built.** **[F]** `dist/aware/`, `dist/docs/`,
`dist/demo/` after `python3.12 build_all.py`.

`[x]` = shipped and in the build. `[ ]` = not shipped.

### `aware.goodciso.org` — the product site (16 pages)

**Nav:** Platform · Architecture · Developers · Use Cases · Trust Centre ·
Enterprise · GitHub · Get Started.

- `[x]` `/` — *Security control plane for autonomous AI agents*
- `[x]` `/platform/` — *Platform overview*
- `[x]` `/platform/agent-identity/` — *Agent identity*
- `[x]` `/platform/policy-engine/` — *Policy engine*
- `[x]` `/platform/t0-t4/` — *T0-T4 constraint model*
- `[x]` `/platform/delegation/` — *Delegation and hierarchy*
- `[x]` `/platform/revocation/` — *Revocation*
- `[x]` `/platform/audit/` — *Audit and evidence*
- `[x]` `/platform/execution-assurance/` — *Execution assurance*
- `[x]` `/proof/worked-trace/` — *Worked trace*
- `[x]` `/architecture/` — *Architecture*
- `[x]` `/developers/` — *Developers*
- `[x]` `/use-cases/` — *Use cases*
- `[x]` `/enterprise/` — *Enterprise*
- `[x]` `/trust-centre/` — *Trust Centre*
- `[x]` `/get-started/` — *Get started*
- `[x]` `/404.html`

**The Worked trace is rendered from the artefact, not pasted as a
literal.** **[F]** `apps/aware/trace_page.py`. A pasted trace would be a
picture of a run; a rendered one is the run.

### `docs.aware.goodciso.org` — the documentation (19 pages)

**Nav:** Docs · AWARE · Playground · GitHub.

**Getting started**
- `[x]` `/` — *Introduction*
- `[x]` `/what-is-aware/` — *What is AWARE?*
- `[x]` `/quick-start/` — *Quick start*
- `[x]` `/installation/` — *Installation*

**Concepts**
- `[x]` `/architecture/` — *Architecture*
- `[x]` `/agent-identity/` — *Agent identity*
- `[x]` `/t0-t4/` — *T0-T4 constraints*
- `[x]` `/policy-engine/` — *Policy engine*
- `[x]` `/delegation/` — *Delegation*
- `[x]` `/revocation/` — *Revocation*
- `[x]` `/audit/` — *Audit and evidence*
- `[x]` `/execution-assurance/` — *Execution assurance*

**Operate**
- `[x]` `/configuration/` — *Configuration*
- `[x]` `/deployment/` — *Deployment*
- `[x]` `/security-model/` — *Security model*
- `[x]` `/compliance/` — *Compliance*
- `[x]` `/api-reference/` — *API reference*
- `[x]` `/troubleshooting/` — *Troubleshooting*
- `[x]` `/contributing/` — *Contributing*
- `[x]` `/404.html`

### `demo.aware.goodciso.org` — the playground (1 page)

- `[x]` `/` — *Interactive playground*
- `[x]` `/404.html`

**Eight scenarios, running the real decision vocabulary.** **[F]**
`apps/demo/playground.js`, asserted by `qa.py`'s playground check, which
checks the titles, the decisions **and the distribution**: six DENY, one
AUDIT, one ALLOW.

| # | Scenario | Agent | Tier / state | Decision |
|---|---|---|---|---|
| 1 | Agent requests customer PII | `agent-support-01` | T2 / ACTIVE | **DENY** |
| 2 | Child agent exceeds delegated authority | `agent-child-07` | T1 / ACTIVE | **DENY** |
| 3 | Revoked agent attempts another operation | `agent-batch-12` | T3 / REVOKED | **DENY** |
| 4 | Unauthorised infrastructure change | `agent-ops-03` | T4 / ACTIVE | **DENY** |
| 5 | Operation uses an expired approval | `agent-change-05` | T3 / ACTIVE | **DENY** |
| 6 | Low-risk read permitted with audit | `agent-report-02` | T2 / ACTIVE | **AUDIT** |
| 7 | Tier promotion and its limit | `agent-vision-04` | T4 / ACTIVE | **DENY** |
| 8 | Approved tool, explicit policy grant | `agent-support-01` | T2 / ACTIVE | **ALLOW** |

**The ALLOW is earned by the policy, not by the tool being harmless.**
**[F]** `qa.py` asserts that the ALLOW scenario's evidence carries
`ALLOW_POLICY_MATCH` — a generic reason would lose the point of the
scenario. The ALLOW exists because a LinkedIn post points at the
playground and needs the full decision vocabulary shown.

**Every decision in the playground is labelled as simulated**, on the page
and in its `llms.txt`.

### The machine-readable surface — on all three sites

- `[x]` `/llms.txt` — one per site, each answering its own question.
- `[x]` `/index.md` on **every page** — the markdown rendering, generated
  from the same source as the HTML so the two cannot drift. **[F]**
  `Content-Type: text/markdown`.
- `[x]` `/sitemap.xml` · `/robots.txt`

**The markdown twin is not a nicety.** **[F]** Every page on every site has
one, and `assets/site/llms.txt` says so explicitly: "Every page on this
site has a markdown rendering of the same content, generated from the same
source as the HTML so the two cannot drift."

---

## 8. The roadmap

**Read this as the state of the product, not as a promise.** The
capability register is the authority; this table is the site's view of it.

| Capability | State | Where it is shown |
|---|---|---|
| Agent identity — UUID identity, PBKDF2-hashed credentials, timing-safe comparison, rotation, session tokens with trust-domain claims | **IMPLEMENTED** | `/platform/agent-identity/` |
| Policy engine — ALLOW / DENY / AUDIT / NO_POLICY for every tool call, against tool risk, data tier and the policy store. Hot reload, no restart. | **IMPLEMENTED** | `/platform/policy-engine/` |
| Revocation — invalidates a credential immediately and writes the decision to the audit trail | **IMPLEMENTED** | `/platform/revocation/` |
| Audit and evidence — a hash chain with an independent verifier, exportable windows | **IMPLEMENTED** | `/platform/audit/` |
| Compliance mapping — seven frameworks; CSA AICM v1 at 184 of 243 control IDs across all 18 domains; MITRE ATLAS v2026.06 | **IMPLEMENTED** | `/trust-centre/` |
| T0–T4 — classifies and promotes an agent's autonomy posture; the promotions are recorded | **IMPLEMENTED** as a classification | `/platform/t0-t4/` |
| **Delegation and hierarchy** | **ROADMAP** — no delegation graph | `/platform/delegation/` |
| **Cascade revocation** | **ROADMAP** | `/platform/revocation/` |
| **Execution assurance** — Commit Guard, atomic commit, target-side enforcement, independent execution verification | **ROADMAP** | `/platform/execution-assurance/` |

**Two things that are shipped but are easy to over-claim.** **[F]** The
register's § 2 is the authority.

- **T0–T4 is not an enforcement tier.** The tiers classify and promote; the
  policy engine does not branch on tier — it enforces by tool risk and data
  classification.
- **Execution assurance is specified, not implemented.** The
  execution-assurance page says so explicitly, and the site's copy was
  changed to match the register (`2b58848`).

### The site's own open items

| # | Item | State |
|---|---|---|
| 1 | **Derive `llms.txt` from `SITE.md`.** One source of truth, two outputs. | **open** — the reasoning, and why it is not simply a sitemap generator, is in [`SITE-CORPORATE.md`](SITE-CORPORATE.md) § 8. |
| 2 | **A check that fails when a colour, type step or spacing value named in `DESIGN.md` / `DESIGN-AWARE.md` stops having a token behind it.** | **open** — without it the documents rot the way every hand-maintained design document rots. |
| 3 | **A check that a claim on a page still matches the register.** `qa.py` checks the playground's decisions; it does not yet check that every capability claim in the copy is still the register's classification. | **open** |

**Item 3 is the important one.** **[J]** The register is the source of
truth and the copy is a rendering of it. Today the rendering is done by
hand, and a hand-rendering drifts. The gate that would catch it is a
check that reads the register's classifications and the pages' badges and
fails when they disagree.

---

## 9. Creative freedom

### 9.1 Free — no decision needed

- **Layout within a page.** The grid, the order of bands, the choice of a
  component from the 60 in the shared layer.
- **Prose that is not a claim.** Wording that asserts nothing about the
  implementation state.
- **Which page a capability is explained on**, as long as the capability
  appears on the product site and the `llms.txt` links resolve.
- **The playground's presentation**, as long as the eight scenarios and
  their decisions are unchanged and every decision is labelled as
  simulated.
- **Section rhythm** — where `gc-section` and `gc-section-tight` fall.

### 9.2 Needs a decision — and the decision is recorded here

| Change | Who decides | Where it is recorded |
|---|---|---|
| Any claim about AWARE's implementation state. | The capability register. | `docs/capability-register.md` |
| The badge or status shown for a capability. | The register's classification, and nothing else. | `docs/capability-register.md` § 1 |
| A new token in the shared layer. | The design system. | `packages/design-tokens/src/tokens.css` + its README |
| A new component. | The design system — **the CSS and the spec land together**. | `packages/ui/README.md` |
| A raw value in the component layer. | The design system — added to the exceptions list **in the same commit**, with the reason. | `packages/ui/README.md` § "The raw values, and why" |
| A new page. | The build. | `apps/aware/pages.py`, `apps/other.py` |
| The nav, or the footer's link set. | The build. | `apps/aware/pages.py`, `apps/other.py` |
| The decision vocabulary. | The register and the product. | `apps/demo/playground.js`, `docs/capability-register.md` |

### 9.3 Forbidden — no one may decide this

| | Why |
|---|---|
| **A roadmap capability presented as a production feature.** | The register governs every product page, diagram, document and commercial claim. |
| **A badge used as the disclosure.** | The copy must say in words what the badge marks. |
| **AWARE's green appearing on goodciso.org.** | `qa.py` fails the build when the corporate site's resolved accent is Signal green in **either** theme. |
| **The corporate mark or the corporate teal appearing here.** | Symmetrical rule. A mark never crosses sites. |
| **The corporate brand's headline measure, body size or section rhythm.** | The brands share typography and a component layer and nothing else. |
| **A component forked per site.** | The three AWARE sites differ by token overrides and content only. |
| **A layout animation.** | Only colour transitions exist in the layer. An animation on a decision readout implies the decision is still being computed. |
| **A third-party origin on a built page.** | The sites ship their own font, their own assets and their own analytics. |
| **An unmarked simulation.** | Every playground decision is labelled as simulated, on the page and in the `llms.txt`. |

---

## 10. The accessibility contract, in one place

**The full contract is [`DESIGN-AWARE.md`](DESIGN-AWARE.md) § 9.** The
mechanism:

```bash
python3.12 build_all.py && python3.12 contrast.py
```

The three AWARE sites' measured numbers are identical, because they share
the token layer unmodified:

| Pair | Light | Dark |
|---|---|---|
| Text on bg | 17.06 | 15.19 |
| Text on surface | 17.85 | 13.86 |
| Muted on bg | 7.24 | 7.30 |
| Accent text on bg | 4.79 | 10.74 |
| Accent text on surface | 5.02 | 9.80 |
| Link on bg | 4.79 | 10.74 |
| On-solid on accent-solid | 5.02 | 8.22 |
| Focus vs bg (≥3) | 3.15 | 8.22 |
| Focus vs surface (≥3) | 3.30 | 7.50 |
| Focus vs surface-2 (≥3) | 3.01 | 6.90 |
| Border-strong vs bg (≥3) | 4.55 | 3.71 |

**Guarantees:** a skip link first on every page; focus never removed;
`aria-current="page"` for the current page (and for the docs sidebar, which
is the docs site's primary orientation device); 44px targets; the
`prefers-reduced-motion` contract; the colour scheme declared in both
directions; no third-party origin on a built page.

---

## 11. Changing these sites

1. **Change it in the source, not in `dist/`.**
2. **Run the whole gate:**
   ```bash
   python3.12 build_all.py && python3.12 netlify_config.py
   python3.12 qa.py && python3.12 test_brand_guard.py
   python3.12 contrast.py
   ```
3. **If it touches a capability claim, the register changes first.** The
   pages follow the register; they do not lead it.
4. **Open the site.** A design that was never opened is not finished.
5. **Push to `main`.** The deploy workflow builds, gates and deploys to
   Netlify. Do not assume it worked — check the live sites afterwards.
