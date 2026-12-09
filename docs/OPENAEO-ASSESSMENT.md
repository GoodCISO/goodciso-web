# Assessment — `wespreadjam/openaeo`

**Date:** 2026-12-09
**Subject:** `github.com/wespreadjam/openaeo`
**Verdict:** **LIFT — the site check, as a CI gate.** Not the prompt-and-score half.

---

## First: the name is misleading

**This has nothing to do with OpenEO the geospatial API.**

It is an **AEO** methodology — answer-engine optimisation. How to get your product *recommended* when a buyer asks ChatGPT, Claude, Gemini, Perplexity, Copilot or Google AI what to use.

MIT licensed, Python, 1,233 stars, created 2026-11-29.

Two things live in it:

1. **A skill** — a full AEO audit of a product, producing a ranked fix list.
2. **A knowledge base** — the method, case studies and playbooks behind it.

---

## What is worth taking

`skills/openaeo/scripts/site_check.py` — **22 KB, standard library only, no API keys, no paid tools.**

It checks the things an AEO audit needs and that our QA does not:

- **AI-crawler access, per host AND per path.** It distinguishes *search* crawlers (OAI-SearchBot, ChatGPT-User, PerplexityBot, Claude-SearchBot, Googlebot, Bingbot, DuckAssistBot, MistralAI-User) from *training* crawlers (GPTBot, ClaudeBot, Meta-ExternalAgent, Amazonbot) from *grounding* (Google-Extended). It fetches with each crawler's real user agent and detects a **challenge** — the case where a CDN blocks the crawler but robots.txt does not say so.
- `llms.txt` presence and length.
- `robots.txt` per host **and per path**.
- Sitemap `lastmod` coverage.
- JSON-LD presence.
- Whether prices are text or images.

---

## What it found on our four live sites

| Check | Result |
|---|---|
| **13 AI crawlers** | **all 200, none challenged**, on every site |
| robots.txt per path | no path blocked, on any host |
| `llms.txt` | **present** — 78 lines corporate, 88 AWARE |
| JSON-LD | **absent on all four** → **fixed** |
| `<lastmod>` in the sitemap | **0 of 17 / 16 / 19 / 1** → **fixed** |
| `/pricing` | 404 on the three AWARE sites → **not a defect** |

**So our AEO posture was genuinely good.** Every AI crawler can reach every page, and nothing is blocked. That is not something I had verified before, and it is worth knowing.

### The third finding was not true

The check reported `/pricing returned 404`. AWARE is **not sold per-seat** and there is no price to state. The checker is right that the path does not exist and wrong that it should. **Nothing was fixed**, and saying so is more useful than adding a page to satisfy a linter.

---

## What I took

1. **The AI-crawler check as a CI gate.** We publish `llms.txt`; we should be able to *prove* the crawlers that matter can actually fetch. It needs no key and no account, and it is the check with the most value.

2. **`<lastmod>` in the sitemap.** Done — from git, not the build clock.

3. **JSON-LD.** Done — `Organization` and `SoftwareApplication`, with the site's CSP permitting it by hash.

---

## What I did NOT take

**The prompt-and-score half.** It runs 20–30 buyer questions through Claude, Gemini, Perplexity, Google AI Mode and Copilot, and scores share of voice against competitors.

That needs accounts we do not have, it measures *other people's* answers rather than our site, and it is a **marketing activity, not a build activity**. The site-check half is the engineering half.

---

## The one thing that is worth keeping as a method

The checker's **crawler taxonomy** — search vs training vs grounding — is a genuinely useful piece of thinking, and it is now reflected in our `robots.txt`, which already groups its tokens by what they *do*. The check confirmed the grouping is correct and that every token is spelled exactly (our `qa.py` now asserts that).

And the CDN caveat it prints is the right instinct: a crawler test from your own IP is *evidence*, not proof, because a CDN verifies real bots by their IP address. It says so rather than claiming more than it knows.
