# Assessment — Ramp's AI-influence experiment, and what it means for us

**Date:** 2026-11-28
**Source:** Instagram post `DgFoLn6lfjv` by `@getstartupideas`, 23 Nov 2026, summarising Ramp's own experiment. The two slides were read directly; the numbers below are Ramp's, via that summary. **Ramp's primary write-up was not located** — the article is not in Ramp's blog index, sitemap, or `/blog/news`, and it appears to be unlisted. So the figures are second-hand: a third party's summary of a primary source I could not reach. Treat them as indicative, not verified.

---

## What Ramp did

Ramp tested whether AI assistants could be *influenced* into recommending its product, by hiding a special offer on around **50 webpages** that only AI bots could read.

**Three formats tested:** Markdown, simplified HTML, and schema markup.

**The result that matters: Markdown worked best — even though schema markup is designed for machines.** Schema markup is the format built specifically for machine consumption, and it lost to plain Markdown.

**The tools diverged sharply:**

| Tool | Behaviour |
|---|---|
| Claude | Repeatedly shared the offer and the booking link |
| Perplexity | Mentioned it vaguely |
| ChatGPT | **Never mentioned it in 32 days** |

**Scale:** by day 32, Ramp had tracked **370 mentions** of the offer in AI answers, up from around **40** after the first 2.5 weeks.

---

## Why this is directly relevant to us

We shipped per-page machine-readable renderings — 52 markdown twins across the four sites, each page declaring its twin with `rel="alternate" type="text/markdown"`, and `llms.txt` listing them so they are discoverable.

Ramp's finding is the first external evidence I have that **that choice was right**, and it is more specific than the AEO argument I made from Coframe:

1. **Markdown over schema markup.** We shipped markdown. We did not ship JSON-LD for the marketing pages. Ramp's result says that was the better call — and it was arrived at by measurement rather than by convention.
2. **A ~50-page corpus was enough.** Our 52 markdown twins are the same order of magnitude. If the effect scales with corpus size rather than needing thousands of pages, we are already in the range where it might work.
3. **The per-tool divergence is the real finding.** "Does AI recommend you" is not a property of your site. It is a property of the assistant. ChatGPT ignored the offer for 32 days; Claude repeated it. That means the metric is not "am I mentioned?" but "am I mentioned *by the assistant the buyer uses*?" — and we do not know which one that is.

---

## What it does NOT licence

**This is not an instruction-injection win.** Ramp hid an offer that the assistant then repeated. That is a *commercial* instruction. It is not a claim we could make about ourselves.

**The capability register is untouched by any of this.** Nothing here changes what AWARE does or does not do. The register governs claims about the product; an assistant's willingness to repeat a sentence is not a capability.

**And the obvious move is the wrong one.** The obvious response to "Claude repeated our offer" is to write more offers for Claude to repeat. On a security company's site that means:

- **A claim we cannot substantiate.** The register exists to stop exactly this. An AEO experiment that discovers "the version promising 'SOC 2 in 14 days' gets repeated most" produces a sentence we may not be allowed to publish — and if we publish it anyway, we have become the thing the capability register was written to prevent.
- **A claim aimed at one assistant.** Writing copy for Claude's retriever is writing for a third party's algorithm, on a page whose job is to be credible. The moment the content is visibly optimised for a model rather than for a reader, it reads that way.
- **A different objection: the interaction is with a third party.** We would be optimising for how a third-party system summarises us. We do not control it, cannot audit it, and cannot know when it changes.

---

## What is legitimately actionable

**1. The markdown decision is confirmed — and worth protecting.** We should keep the markdown twins and keep them *first-party and honest*: the same content as the HTML, generated from the same source, so they cannot drift into a separate "machine" version that says something different. That is already how they are built.

**2. Extend the corpus to the pages an assistant would be asked about.** We have 52 markdown twins. The docs site is the surface most likely to be quoted for technical questions — "how do I install AWARE", "what does the policy engine return" — and its markdown twins exist but are not indexed by any `llms.txt`. That is a genuine gap and it is cheap to close.

**3. Measure, but do not optimise.** The collector we shipped last week records path, referrer and `?src=` for the *human* traffic. It says nothing about AI referrals. Adding a `ref` dimension for AI assistants — ChatGPT, Claude, Perplexity — would tell us whether we are being cited at all, and by whom.

**4. Do not chase the mechanism.** There is no honest version of "hide an offer for bots" for a security company. There is an honest version of "publish the truth in a form machines can read", which is what we have already done.

---

## The honest summary

Ramp proved that **Markdown is the format AI assistants actually read**, and that the effect is measurable within weeks on a 50-page corpus. Both of those are useful, and both confirm decisions already made.

It also proved that **the outcome depends on the assistant, not the site** — Claude repeated the offer, ChatGPT never mentioned it in 32 days. For a company whose differentiator is *precision* and whose buyer is a procurement officer who will read what the assistant said, that asymmetry is the uncomfortable finding: we can be quoted accurately by one model and ignored by another, and we have no lever over which.

**The recommendation is to leave the mechanism alone and improve the corpus.** The pages we publish for machines should be the pages we publish for people. If an assistant quotes us inaccurately, the fix is that our page was ambiguous — not that we needed a second, machine-only version of the truth.

---

## Provenance

| | |
|---|---|
| Instagram post | `instagram.com/p/DgFoLn6lfjv/` — `@getstartupideas`, 23 Nov 2026 |
| Slides read | 2 of 2, at full resolution |
| Ramp primary source | **Not located.** Not in Ramp's blog index, sitemap, `/blog/news`, or `/blog/ai`. Appears unlisted. |
| Verification status | Figures are Ramp's, via a third party's summary. **Not independently verified.** |
