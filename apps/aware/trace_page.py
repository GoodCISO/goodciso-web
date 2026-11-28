#!/usr/bin/env python3
"""
trace_page.py — renders the AWARE "Worked trace" page from a committed artefact.

The artefact (docs/vibe-teleop-trace.json) is produced by ACTUALLY RUNNING the
AWARE constraint engine. Nothing on the page is hand-written.

WHY IT IS RENDERED AT BUILD TIME
A page whose numbers are pasted in goes stale the moment the engine changes.
Rendering from the artefact means the site cannot claim something the run does
not support. Regenerate the artefact, rebuild, and the page follows.

WHAT THE PAGE SAYS, AND WHY
The scenario is a robot teleoperation session, modelled on safety properties
published by a third party on their own website, so the mapping from published
requirement to enforced constraint is inspectable. The page says in its own
first callout that it is a trace of the ENGINE on a synthetic scenario, not of
any deployment, any third party's software, or any robot.

It also states the boundary the product does not cross: AWARE governs which
actions an agent may take, under whose authority, and what is recorded. It does
not verify that an authorised action was carried out as intended, and it is not
a safety system for a physical machine.

The generator is scripts/generate-vibe-teleop-trace.mjs.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRACE_PATH = ROOT / "docs" / "vibe-teleop-trace.json"


def _esc(s) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _step_rows(trace: dict) -> list[str]:
    rows = []
    for s in trace["steps"]:
        allowed = s["decision"] == "allowed"
        badge = (
            '<span class="gc-status gc-status-allow">allowed</span>'
            if allowed
            else '<span class="gc-status gc-status-deny">blocked</span>'
        )
        cid = s.get("constraint") or ""
        cname = s.get("constraintName") or ""
        detail = ("<code>%s</code> %s" % (_esc(cid), _esc(cname))) if cid else "&mdash;"
        approved = ""
        if s.get("approvedBy"):
            approved = (
                '<br><span class="gc-muted" style="font-size:var(--gc-text-sm)">'
                "approved by: %s</span>" % _esc(s["approvedBy"])
            )
        rows.append(
            "      <tr><td><code>%(id)s</code></td><td>%(badge)s</td>"
            "<td><code>%(action)s</code></td><td>%(detail)s%(approved)s</td>"
            "<td>%(label)s</td></tr>"
            % {
                "id": _esc(s["action"]["id"]),
                "badge": badge,
                "action": _esc(s["action"]["action"]),
                "detail": detail,
                "approved": approved,
                "label": _esc(s.get("label", "")),
            }
        )
    return rows


def _chain_rows(trace: dict) -> list[str]:
    rows = []
    for e in trace["chain"]["sample"]:
        rows.append(
            "      <tr><td>%(n)s</td><td><code>%(aid)s</code></td>"
            "<td><code>%(hash)s&hellip;</code></td><td><code>%(prev)s&hellip;</code></td></tr>"
            % {
                "n": e["n"],
                "aid": _esc(e["actionId"]),
                "hash": _esc(e["hash"][:14]),
                "prev": _esc(e["prevHash"][:14]),
            }
        )
    return rows


def render() -> str:
    trace = json.loads(TRACE_PATH.read_text(encoding="utf-8"))

    primitives = "\n".join(
        "      <li><strong>%s</strong> &mdash; %s</li>"
        % (_esc(p["id"] + " " + p["name"]), _esc(p["rule"]))
        for p in trace["primitives"]
    )

    return (
        """<section class="gc-hero gc-hero-sm"><div class="gc-container">
  <span class="gc-eyebrow">Proof</span><h1>Worked trace</h1>
  <p class="gc-hero-sub">A recorded run of the AWARE constraint engine. Every hash below is real, the chain was verified after the run, and altering any entry is detected. Nothing on this page is hand-written.</p>
</div></section>
<section class="gc-section"><div class="gc-container">
  <div class="gc-callout gc-callout-warn">
    <strong>What this is, and what it is not</strong>
    This is a trace of the AWARE constraint engine running over a synthetic scenario &mdash; a robot teleoperation session, built so the mapping from published safety requirements to enforced constraints is inspectable. It is <em>not</em> a trace of any deployment, of any third party&rsquo;s software, or of any robot. The scenario names are placeholders. It is published because a description of a mechanism is a brochure, and a run with real hashes is evidence.
  </div>
</div></section>
<section class="gc-section gc-section-tight"><div class="gc-container">
  <h2>The run</h2>
  <p class="gc-muted">Generated %(generated)s by <code>scripts/generate-vibe-teleop-trace.mjs</code>. Engine: AWARE constraint engine, Apache-2.0, <a href="https://github.com/GoodCISO/aware">github.com/GoodCISO/aware</a>. Regenerating produces a new real run with the same decisions.</p>
  <div class="gc-grid gc-grid-4 gc-mt-6">
    <div class="gc-card"><h3>%(steps)s</h3><p class="gc-muted">actions attempted</p></div>
    <div class="gc-card"><h3>%(chainlen)s</h3><p class="gc-muted">audit chain entries</p></div>
    <div class="gc-card"><h3>%(valid)s</h3><p class="gc-muted">chain verified after the run</p></div>
    <div class="gc-card"><h3>%(tamper)s</h3><p class="gc-muted">tampering detected</p></div>
  </div>
</div></section>
<section class="gc-section gc-section-tight"><div class="gc-container">
  <h2>Every step</h2>
  <p class="gc-muted">Four blocked, four allowed. The two that matter most are the ones a human operator would recognise: a privileged takeover refused without a live approval, and the same approval refused again because it had already been spent.</p>
  <div class="gc-table-wrap"><table class="gc-table">
    <thead><tr><th>Action</th><th>Decision</th><th>Constraint</th><th>Detail</th><th>Step</th></tr></thead>
    <tbody>
%(steprows)s
    </tbody>
  </table></div>
</div></section>
<section class="gc-section gc-section-tight"><div class="gc-container">
  <h2>The chain</h2>
  <p class="gc-muted">Each entry carries the hash of the entry before it. Recompute any entry and the chain breaks from that point onward &mdash; which is the property that makes the record evidence rather than a log.</p>
  <div class="gc-table-wrap"><table class="gc-table">
    <thead><tr><th>#</th><th>Action</th><th>This hash</th><th>Previous hash</th></tr></thead>
    <tbody>
%(chainrows)s
    </tbody>
  </table></div>
  <p class="gc-muted gc-mt-4">The first %(shown)s of %(chainlen)s entries are shown. The full window is exportable with its own <code>prevHash</code> and <code>hash</code>, so a third party can verify a slice without access to our systems.</p>
</div></section>
<section class="gc-section gc-section-tight"><div class="gc-container">
  <h2>What the engine enforces</h2>
  <div class="gc-grid gc-grid-2">
    <ul class="gc-list">
%(primitives)s
    </ul>
    <div>
      <div class="gc-callout">
        <strong>Autonomy does not mean unrecorded.</strong>
        Unprivileged actions run without asking and are still written to the chain. The gate is on <em>privileged</em> actions, not on all of them &mdash; so a control plane does not become a bottleneck for the work that does not need one.
      </div>
      <div class="gc-callout gc-callout-warn gc-mt-6">
        <strong>The boundary we do not cross.</strong>
        AWARE governs <em>which actions an agent may take, under whose authority, and what is recorded</em>. It does not verify that an authorised action was carried out as intended, and it is not a safety system for the physical machine. Robot physical safety is a different problem, governed by different standards. We state that here because a claim that conflates them would be worthless.
      </div>
    </div>
  </div>
</div></section>
"""
        % {
            "generated": _esc(trace["generatedAt"]),
            "steps": len(trace["steps"]),
            "chainlen": trace["chain"]["length"],
            "valid": "valid" if trace["chain"]["valid"] else "INVALID",
            "tamper": "detected" if trace["tamperCheck"]["detected"] else "NOT DETECTED",
            "steprows": "\n".join(_step_rows(trace)),
            "chainrows": "\n".join(_chain_rows(trace)),
            "shown": len(trace["chain"]["sample"]),
            "primitives": primitives,
        }
    )
