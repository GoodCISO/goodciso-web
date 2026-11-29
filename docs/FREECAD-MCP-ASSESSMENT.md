# Assessment — `neka-nat/freecad-mcp`

**Date:** 2026-11-29
**Question asked:** assess this repository.
**Method:** the source, not the README. The tree, the access-policy module, the HTTP transport's listen guards, the auth tests, the CI matrix, the PyPI releases and the open issues were read directly.

---

## What it is

An MCP server that lets an AI assistant drive **FreeCAD**, the open-source parametric CAD tool. Two components: an addon that runs inside FreeCAD and speaks XML-RPC, and a Python MCP server (`freecad-mcp` on PyPI) that the AI client launches.

It lets the model create and edit 3D models, run Python inside FreeCAD, inspect documents, and run FEM analyses.

| | |
|---|---|
| Repository | `neka-nat/freecad-mcp` |
| Stars / forks | **3,520 / 404** |
| License | MIT |
| Language | Python 3.12+ |
| PyPI | `freecad-mcp` **0.1.32**, 33 versions published |
| Files | 119, of which **50 are test files** |
| Contributors | 1 primary (204 commits) + 8 others |
| Last push | 2026-11-29 — **actively maintained** |
| Registry manifest | `server.json`, published under the MCP registry schema |
| Badge | A third-party "MseeP.ai security assessment" badge |

It was GitHub's Trending Repository of the Day at some point in 2026.

---

## The engineering is genuinely good

This is not a hobby script. The signals are consistent and specific:

**The dangerous surface is guarded.** `execute_code` is arbitrary code execution inside FreeCAD. The HTTP transport's own docstring says so, and the transport acts on it:

> *"The MCP server exposes `execute_code`, which is arbitrary code execution in FreeCAD, so network listeners are locked down by default: the listener binds to loopback unless told otherwise; binding to a non-loopback address is refused unless a bearer token is set; DNS-rebinding protection is always on, with an allow-list of Host headers."*

Verified in the source: `DEFAULT_LISTEN_HOST = "127.0.0.1"`, and `validate_listen_config()` raises `UnsafeListenConfigError` for a non-loopback bind with no token. The override for containers logs a warning rather than being silent.

**A restricted mode that narrows the interface.** `access_policy.py` defines `BLOCKED_METHODS` (`execute_code`, `run_fem_analysis`, `reload_document`, …), `SCOPED_METHODS`, and a per-primitive property allow-list (`Part::Box` may take Length, Width, Height — nothing else). Property values are validated as finite numbers within ±1,000,000, and vectors must contain only x, y and z. Its docstring is honest about its own limits:

> *"This narrows the RPC interface. It is not an OS sandbox for FreeCAD or addons."*

That sentence matters. Most projects in this space would not write it.

**Auth is constant-time and tested.** Bearer tokens are compared with `hmac.compare_digest`, and `tests/test_auth.py` covers the match, the mismatch, trailing whitespace, and Basic auth.

**The CI is thorough.** A version matrix (3.12, 3.13), an MCP SDK compatibility matrix (`mcp>=1.28.1,<2` and `mcp>=2,<3`), a Windows job that downloads a *verified* FreeCAD 1.1.4, a lockfile check, `compileall`, and a check that the built wheel installs and runs. It is not one job that runs the tests.

**Concurrency and failure are tested, not assumed.** `test_rpc_concurrency.py`, `test_client_timeouts.py`, `test_client_replay.py`, `test_execute_rollback.py`, `test_runtime_recovery.py`, `test_dispatch_health.py`, `test_browser_guard.py`, `test_restricted_mode.py`.

---

## Why it matters to AWARE

This repository is a **worked example of the problem AWARE exists to govern**, and of one part AWARE does not yet ship.

**It is an agent with authority over a real system.** The model can create, edit and delete geometry, run arbitrary Python in the CAD kernel, and drive FEM solvers that write files. That is consequential authority over a system with real value, delegated to an autonomous actor.

**It has the same "did it actually work?" problem.** Open issue #142 — *"Check edits instead of assuming they worked"* — is the sharpest thing in the repository:

> *"A wrong boolean rarely announces itself. It leaves a valid, single solid with a plausible volume, so the model reports success and the mistake is found much later, after further edits have been built on top of it."*

The proposed fix fingerprints every shape before a script runs, re-checks the ones that changed, and returns a `shape_check` for invalid shapes, split solids, null shapes, removed objects, and bounding boxes that grew outward. It also adds `measure_probe` and `measure_compare`, which probe along rays to catch an edit that stayed inside the old bounding box.

**That is execution assurance.** The model authors a change; the system verifies the change actually had the intended effect; the evidence is returned. AWARE's capability register lists *independent execution verification* as **roadmap, not shipped** — because in AWARE it is.

**And the rollback machinery is the closest thing to AWARE's Commit Guard.** `execute_code` takes a `rollback` flag, and the response distinguishes `rolled_back`, `cleanup_incomplete` and `not_started` as `mutation_outcome` values, with the honest caveat: *"Undo-recorded document changes were rolled back. Python state, files and view settings are not restored."*

Three mutation outcomes, an honest statement of what was not restored, and a dedicated test file. That is a more careful treatment of "the change was applied" than most production agent systems have.

---

## The gap between them

**FreeCAD MCP governs the CAD session. It does not govern the agent.**

Its controls are all *within* one tool: restrict which methods the RPC server exposes, restrict which properties a primitive may take, restrict the network listener, require a token off-loopback. There is no agent identity, no per-agent authority, no revocation, no delegation, no audit chain.

The `execute_code` path takes **whatever Python the model produced**. The restricted mode blocks it entirely — but that is a mode the *operator* chooses, not a control the *engine* applies per call. There is no policy evaluation between "the model wants to run this" and "the code runs", because the model *is* the caller.

**So the layers invert.** AWARE sits in front of the tool call, deciding whether it may happen and recording that it did. FreeCAD MCP sits inside the tool, deciding what the tool will accept.

Neither is wrong. They are complementary, and a deployment of FreeCAD MCP is a plausible AWARE use case: an agent identity with a scoped grant to the CAD session, every `execute_code` call policy-evaluated and recorded in a hash-chained audit trail, and the restricted mode bound to the agent's authority rather than set globally by an operator.

---

## The honest concerns

**1. It is arbitrary code execution with a UI.** `execute_code` runs model-authored Python inside the CAD application. The restricted mode exists precisely because of this, and the default is not restricted. An agent that can run arbitrary Python in a desktop application can do whatever that application's user can do. This is a *design property*, not a bug — but it is the property that matters, and it is why the HTTP transport is so carefully locked down.

**2. Issue #115 is an open denial-of-service in the GUI dispatch.** A FreeCAD-side exception that leaves a broken `FeaturePython` object makes later calls — including read-only ones like `list_documents()` — hang indefinitely. The only recovery is restarting FreeCAD. Reported 2026-08-09, still open. This is a reliability defect in the target-side integration, and it is exactly the class of failure that a policy engine in front of the tool would not prevent but would at least contain: an authorised-but-wedged session is visible in an audit trail; an unexplained hang is not.

**3. The security badge is third-party and unverified.** The README carries an "MseeP.ai Security Assessment Badge". A badge from an unrelated vendor, with no published methodology in the repository, is not evidence. The *source* is good — that is what I assessed. Do not cite the badge.

**4. Issue #176 is a vendor pitch, not a finding.** A scan-tool maintainer offering a free compatibility pilot. The framing is careful — "not reporting a security finding", "with your explicit consent", "private report" — and the underlying idea is legitimate: tracing model-controlled arguments toward code execution is the right question for this codebase. But it is a proposal with a commercial interest, it has no maintainer response, and it should not be treated as an independent assessment.

**5. Concentration.** 204 of ~240 commits are from one maintainer. The bus factor is one person. The 50 test files are a genuine mitigation, and the modularity is good, but this is a single-maintainer project with 3,520 stars.

---

## Verdict

**A well-built project that AWARE should be able to govern, and that demonstrates the gap AWARE has not yet closed.**

It is a good candidate for a worked example: a real agent, real authority, real consequences, and a published open issue about verifying that an edit had the intended effect. That is more honest than a synthetic demo, because the problem is documented by the people who hit it.

**What we should not do:** present FreeCAD MCP as a customer, a partner, an integration, or a deployment. There is no such relationship, and the repository's own maintainers are not AWARE users. If AWARE is used to govern it in the future, that is a case study we would have to *create* — by doing it — not one that exists.

**The one concrete thing worth stealing.** Issue #142's `shape_check` idea — *fingerprint before, re-check after, report the difference, and never fail the script on the check alone* — is a directly usable model for how AWARE's execution-verification roadmap item should be shaped when it is built: evidence-producing and non-blocking, rather than a gate that could deadlock a legitimate operation. That is a design lesson, and it costs nothing to note.

---

## Provenance

| | |
|---|---|
| Repository | `github.com/neka-nat/freecad-mcp` |
| Read | The tree, `access_policy.py`, `http_transport.py`, `operations/core.py`, `AGENTS.md`, `README.md`, `server.json`, the CI workflow, `tests/test_auth.py`, and 48 open issues |
| PyPI | `freecad-mcp` 0.1.32, 33 versions |
| Independent verification | **None attempted.** No security audit was commissioned, and the repository's third-party badge was excluded from the assessment. |
| Claims audited | The "MseeP.ai security assessment" badge — **excluded as unverified**. The AI-agent security framing — **not found in the source**. |
