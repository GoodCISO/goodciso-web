# Assessment — `ChromeDevTools/chrome-devtools-mcp`

**Date:** 2026-12-09
**Subject:** `github.com/ChromeDevTools/chrome-devtools-mcp`
**Verdict:** **LIFT — the CLI, as a CI gate.** Not the MCP server, and not the tool surface.

---

## What it is

The Chrome DevTools team's own MCP server and CLI for coding agents. Apache-2.0, **61,713 stars**, v1.15.0, actively maintained (last pushed the day before this assessment).

It exposes ~60 tools: navigation, input, emulation, performance traces, network inspection, console, Lighthouse, heap snapshots, network mocks, extensions, WebAuthn, PWAs.

**It ships two forms.** An MCP server for agents, and a **CLI** (`chrome-devtools <command>`) that scripts the same tools from a terminal.

---

## What I lifted, and what it found

The CLI found **six real defects** on our live production sites that our own QA could not see:

| # | Site | Defect |
|---|---|---|
| 1 | all four | The footer's `h4` skipped a heading level (`heading-order`) |
| 2 | aware, demo | `<dt>`/`<dd>` outside a `<dl>` (`dlitem`) |
| 3 | docs, demo | The AWARE logo's `aria-label="GoodCISO"` — **the wrong brand's name in the accessible tree** |
| 4 | docs | The same heading-order failure |
| 5 | aware, docs, demo | `errors-in-console` — Netlify's HUD blocked by our CSP |
| 6 | aware, docs, demo | `inspector-issues` — the same block, surfaced in the Issues panel |

**Accessibility went from 98 / 94 / 98 / 96 to 100 on all four.**

### And two defects it found that were invisible to any parser

The CI gate then found two more, both in the structured data I had just shipped:

1. **Chrome accepts at most TWO hash sources** in a CSP directive, and it *ignores* every hash in an over-long list. I measured it: 2 accepted, 3 rejected. The shipped header had **57 hashes** and a length of **3,174 characters** — so the structured data was being **silently dropped on every page** while the page looked exactly like it had it.

2. **A CSP hash containing `+` or `/` must be QUOTED.** Chrome's parser treats `+` as a source delimiter, so an unquoted hash ends the source and the whole list is rejected. I measured it: unquoted rejected (padded and unpadded), quoted accepted.

Both were in the HTML, and both were correct-looking. **Only a browser could see them.**

---

## Why the CLI and not the MCP server

**Hermes already has a `browser` toolset.** Adding a second browser-automation path duplicates capability and doubles the review surface.

**The CLI is the right form for CI** — it is scriptable, so it runs in a workflow. The MCP server is the right form for an *interactive* agent session, and we already have that.

## What I did NOT take

- **The MCP server.** Redundant with the existing browser toolset.
- **The full tool surface.** The gate uses four things: navigate, Lighthouse, list console messages, list pages.
- **`evaluate_script` in CI.** It is the tool that executes caller-provided JavaScript in the page. The gate does not need it.
- **The extensions, WebMCP, PWAs, WebAuthn, heap-snapshot and third-party categories.** All are disabled by default and none is needed.

---

## The privacy posture, which matters more than usual

This is a security company's website. The gate runs with:

- `--no-usage-statistics` — no usage data to Google;
- `--no-performance-crux` — no real-user data leaves the machine;
- `--headless --isolated` — a throwaway profile, no personal data;
- the sites served **locally**, so nothing about our traffic is exposed.

The repository's own `SECURITY.md` is unusually honest: it states that the server *"exposes content of the browser instance to the MCP clients"*, that the client is responsible for validating tool calls, and that web content is returned as-is — so **prompt injection is the client's problem**. It is eligible for the Google VRP.

---

## The gate is on audits, not on scores

A Lighthouse score drifts with machine load. A score threshold makes CI flaky, and **a flaky gate gets ignored** — the same failure mode that made three false blocks in AWARE's pre-push hook teach every agent to reach for `--no-verify`.

So the gate is on the **specific audits** that must pass. A page that passes every audit today must still pass.

**Not gated:** `errors-in-console` and `inspector-issues`. Those catch the Netlify HUD injection, which is a *hosting* artefact — the sites deploy through the API, so Netlify injects its HUD and our CSP correctly blocks it. Gating it would make the gate fail for a reason that is not about the site. The HUD is still blocked in production, on purpose, and `verify_production.py` asserts it there.

---

## The four bugs in my own gate, all found by testing it

Worth recording, because a gate that has never failed is not a gate:

1. **The servers died immediately.** `PIDS+=("$(serve_root ...)")` runs the function in a command substitution — a subshell — which inherits the `EXIT` trap, so `cleanup` fired and killed the server it had just started. The script died at the first site, silently.
2. **The ports did not match.** The server loop used a counter 1–4; the audit loop kept incrementing it (5–8). It failed for the *wrong reason*.
3. **An empty report PASSED.** The navigation failed, Lighthouse audited nothing, the report was empty, and the gate said PASS. **That is the worst way for a gate to fail** — it tells you the site is verified when nothing was verified. The report must contain the scores, or the gate FAILS.
4. **The audit names were not extracted.** The failing audits are indented, and the set passed to `tr` must not start with a dash.

Each was found by making the gate fail and reading *why* it failed.
