# Assessment — `google-labs-code/stitch-skills`

**Date:** 2026-12-03
**Subject:** `github.com/google-labs-code/stitch-skills`
**Question asked:** assess this repository.
**Method:** the source. The tree, the `SKILL.md` bodies, the executable scripts, the CI workflow, the licence and the open issues.

---

## What it is

A library of **16 Agent Skills** for Google's **Stitch** — a design-to-code product that turns a prompt into a UI and then into React, React Native, shadcn/ui and Remotion components.

- **Apache-2.0.** Public, 16,014 stars, 1,843 forks.
- Created 2026-01-16; **last pushed 2026-12-03** — actively maintained.
- Follows the [Agent Skills](https://agentskills.io) open standard, so it loads into Antigravity, Gemini CLI, Claude Code, Codex, Cursor, Copilot and OpenCode.
- 109 files: 16 `SKILL.md` bodies, 4 plugins, ~15 test files, and a CI workflow that runs them.

**Everything requires the Stitch MCP server** at `stitch.googleapis.com/mcp` and a Stitch API key. There is no offline mode.

---

## The security posture is the strongest I have seen in a skills repository

I assessed three repositories this year. This one is the best-written, and the reason is specific: **the scripts that touch the network are the scripts that got the most attention.**

### `upload_to_stitch.py` — the exfiltration-shaped script, and it is well defended

This script reads a local file and sends it to a remote service. That is the shape of a data-exfiltration tool, so it is the one to read carefully. It enforces:

| Control | Why it matters |
|---|---|
| **HTTPS only** | The API key travels in `X-Goog-Api-Key`. Cleartext would leak it. |
| **Host allowlist** — `^(?:[a-z0-9-]+\.)*stitch\.googleapis\.com$` | The key cannot be sent to an arbitrary server. |
| **No credentials in the URL** | `parsed.username`/`password` are rejected outright. |
| **No query or fragment** | Defeats a smuggled destination. |
| **Only `/` or `/mcp` as the path** | Nothing else is accepted. |
| **Redirects REFUSED** | This is the sharpest control. urllib's default handler re-sends the original headers — including the API key — to whatever host the `Location` header names. A custom `HTTPRedirectHandler` raises instead. |
| **Project-ID regex** `^[A-Za-z0-9_-]+$` | The ID is interpolated into the request path. A `..` or `?` in it could redirect an *authenticated* request to a different path. |
| **SSL_CERT_FILE honoured** | A corporate CA bundle wins over certifi. |

Every one of these has a comment explaining the reasoning, and the reasoning is correct. I checked each against the actual code rather than the comments.

### `snapshot_security.ts` — SSRF and sandbox discipline

The headless-Chrome snapshot script refuses anything that is not `http:` or `https:` — so it cannot be pointed at `file://` or another local scheme — and it **prefers the Chromium sandbox**, falling back to `--no-sandbox` only when the failure is recognisably a host-sandbox constraint.

### The CI

- `permissions: contents: read` — the workflow cannot write to the repo.
- **Every action pinned to a commit SHA**, not a tag.
- The helper scripts' regression tests are run with `node --test`.
- Node 24 for the helper scripts, Node 18 for the React skills (matching their lockfiles).

### The disclosure

`SECURITY.md` says plainly: *"This is not an officially supported Google product. This project is not eligible for the Google Open Source Software Vulnerability Rewards Program."* That is the kind of sentence that is usually absent from a Google-adjacent repository. It is also **Apache-2.0**, whose trademark clause grants no permission to use Google's marks — so we may use this work and must not imply endorsement.

---

## What is actually good here, beyond the security

**The `design-md` format is the most useful artefact in the repository, and it is format, not tooling.**

`DESIGN.md` is a *semantic* design system: every colour carries a **role name and a value** — "Warm Barely-There Cream (#FCFAFA) – Primary background color… Creates an almost imperceptible warmth that feels more inviting than pure white" — plus atmosphere, key characteristics, typography hierarchy and the reasoning behind each choice.

That is a different thing from a token file. A token file says `--gc-bg: #F8FAFC`. A `DESIGN.md` says *what the colour is for and why it was chosen* — and that is the artefact a designer actually reads when they need to make a judgement call the tokens do not cover.

**`site-md` is a project constitution.** Seven sections: identity, mission, audience, voice, visual vibe, architecture, a live sitemap with `[x]`/`[ ]` marks, and a prioritised roadmap. It is the shape of a brief that stays true across many hands.

**`taste-design`** and the `KEYWORDS.md` reference are a prompt-enhancement vocabulary — a curated set of design terms with an emphasis on restraint.

---

## The gaps, honestly stated

**It is a wrapper around a Google-hosted service.** Every skill needs the Stitch MCP server and a Google API key. Nothing here runs offline. Adopting it means our design workflow depends on a third-party API we do not control, with a key that must live in an agent config.

**It targets React. We are not React.** The `stitch-build` skills emit `.tsx` with Tailwind, shadcn/ui, React Native and Remotion. Our sites are static HTML with a hand-built token layer and a Python renderer. Adopting the build skills would mean rewriting the platform.

**The extract skills are the only ones that are platform-agnostic** — `extract-design-md` pulls a semantic design system out of an existing codebase, across Angular, plain CSS, React/Tailwind, Svelte and Vue. Those are the parts with transfer value.

**Known-broken, per the open issues.** #68: *"generate-design Edit flow is a no-op — upstream edit_screens doesn't persist"*. #90: *"no $defs in schema"*. #48: *"Invalid URL on skill.sh page"*. #39: the `react:components` skill does not load in `copilot-cli` **because of the colon in the name** — a naming collision with the plugin namespace that has already broken one consumer.

**The `plugins/` layout means most files are nested two or three deep** under `plugins/<plugin>/skills/<skill>/`, and several skills are split across a `skills/` directory at the root *and* a `plugins/` copy — `design-md`, `enhance-prompt`, `site-md`, `stitch-loop` and `taste-design` exist in both. That is a maintenance hazard we would inherit.

---

## What I recommend, and what I do not

### Adopt the **format**, not the tooling

Two things here are worth taking, and neither requires Stitch:

**1. A `DESIGN.md` for GoodCISO and AWARE.** Our `packages/design-tokens/src/tokens.css` is a token file. It says `--gc-bg: #F8FAFC` and nothing about *why*. The design decisions are currently in ADR-like prose scattered across `docs/`, in commit messages, and in my head. A single `DESIGN.md` per brand — atmosphere, key characteristics, every colour with a role name and the reason it was chosen, the type scale, spacing rhythm, motion — would be the artefact a designer or an agent reads when the tokens don't answer the question.

This is a real gap in our system, and I found it by reading someone else's.

**2. A `SITE.md` per site.** Our corporate site, the AWARE site, the docs and the playground each have a nav and a set of pages, and that structure lives in Python lists. A constitution file — identity, mission, audience, voice, visual language, architecture, a live sitemap marked `[x]`/`[ ]`, and a roadmap — would make the structure legible to an agent without reading the source, and it would give us the `llms.txt` content we already write by hand, in a maintained form.

### Do **not** adopt

- **The Stitch MCP dependency.** Our sites are static and self-hosted. Adding a Google-hosted design API to the build chain of a security company's website, and putting a Google API key in the agent config, is a procurement and privacy decision I would not make unilaterally. And it is not needed — our visual system is a fixed token layer by design, and the brief says the identity should *communicate infrastructure, not AI hype*.
- **The build skills.** They emit React. We do not ship React.
- **The `plugins/` layout.** The duplicated skill directories are a hazard, and we would be copying the hazard without the tool.
- **Any implication of Google endorsement.** Apache-2.0's trademark clause does not grant it, and `SECURITY.md` is explicit that this is not an officially supported Google product. If we adopt a *format*, we adopt it as our own.

---

## The verdict

**The engineering here is exemplary and the ideas are worth taking. The dependency is not.**

Specifically: the network-facing scripts here are better defended than most production application code I have reviewed, and the `DESIGN.md` format exposes a real gap in our own design system — we have tokens, but we do not have a *record of the decisions*.

What I propose is a card to write `DESIGN.md` and `SITE.md` for both brands, informed by this format but written from our own brief — no Stitch, no Google dependency, no third-party API key, and no implication of endorsement.
