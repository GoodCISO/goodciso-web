# Plan — cut the AWARE npm release

**Date:** 2026-12-06
**Question asked:** shouldn't we cut a release?
**Answer:** yes — and the reason is sharper than "there are new features". **The last release never reached npm.**

---

## The finding

| | |
|---|---|
| npm `latest` | **2.12.3**, published **2026-11-12** |
| GitHub release | **v2.12.4**, published **2026-11-28** |
| The v2.12.4 tag | `523c0d53`, on GitHub, with a full release body |
| `package.json` on main | `2.12.4` |
| The publish guard, against the tag | **PASS** — 246 packed files, every one byte-identical to the tag |

**v2.12.4 was released on GitHub and never published to npm.** Eight days ago. So `npm install @goodciso/aware` today gives a package **five releases behind** the repository it comes from, and it is missing ACS support and governance-quantity provenance — two changes that were announced on GitHub as shipped.

Nothing is wrong with the tag. The guard passes it. The release is *ready to publish* and has been sitting ready since 28 November.

### Why it never went out

`~/.openclaw/credentials/ROTATION-REGISTER.md` already records it, with the reason:

> **NO LIVE TOKEN** — the previous token was a LEGACY `npm login` token, DEAD npm-side (401 on `/-/whoami`). … *"As of November 2025, only Granular access tokens are supported. Legacy access tokens have been removed."*

I verified both stores directly:

- the keychain item (`npm-token` / `alvin-chang`) — **does not exist** (`rc=44`);
- the fallback file `npm.env` — `NPM_TOKEN=` **empty**;
- `npm whoami` — **401**.

So this is not a release that failed. It is a release that **was never attempted**, because the credential died before it was made. And it will not be made until a new token exists.

---

## Why "cut a release" is the right question, but not the whole job

Cutting a release has two halves, and only one of them is blocked.

**Publishable today, with no token:**

1. **Publish 2.12.4** — the tag exists, the guard passes, `package.json` already says `2.12.4`. This needs only `npm publish`.
2. **Cut 2.13.0** for everything that has landed since — 23 commits, 21 files, including the effect verification, the pre-push hook fixes, the CORS allowlist, the post-quantum posture and the `jose` adoption.

**Blocked on one action of yours:**

- **A granular npm access token.** `npm login` as `alvin-chang`, then mint a **stage-only** token (`read-write-stage-only`) for the `@goodciso/aware` package, and put it in the keychain and the fallback file.

The register's own fix line is:

> `npm login` as `alvin-chang`, then `python3 ~/.hermes/profiles/orchestrator/scripts/provision_npm_token.py --token-file <file>`, then `node scripts/publish-guard.mjs --tag v2.12.4 --publish`.

Note the scope: **stage-only**, not publish. The first publish of a new version goes to `latest` only after `npm dist-tag` promotes it, and a stage-only token cannot promote. So the token needs to be able to write to `latest` too, or the promotion is a second manual step.

---

## The version question

**2.12.4 is a minor release, not a patch.** The CHANGELOG records it as *"Release type: minor. Adds a new capability"* — ACS policy decision engine support, which adds a capability rather than fixing one. Publishing it as `2.12.4` is therefore correct as it stands.

But there is a wrinkle worth naming: **the tag `v2.12.4` and `package.json` on `main` are now 23 commits apart**, and `main` still says `2.12.4`. So publishing the tag as-is would ship a tree that is *behind* `main` while claiming the same version. Two honest options:

| Option | What it means | What it costs |
|---|---|---|
| **A. Publish 2.12.4 from the tag now, then cut 2.13.0 from `main`** | The announced release ships as announced, and the 23 commits since get their own version | Two publishes; two CHANGELOG passes |
| **B. Cut 2.13.0 from `main` only, and leave 2.12.4 unpublished** | One release, and it is current | The v2.12.4 GitHub release stays ahead of npm — the same inconsistency, one release later, and anyone who reads the GitHub release notes for 2.12.4 finds nothing on npm |

**I recommend A.** The v2.12.4 release notes are *public*: they announce ACS support and governance-quantity provenance as shipped. Leaving them unfulfilled on npm for a second time makes the GitHub release page a record of a capability that npm users cannot get — and the register's own rule is that the published package must not claim a capability the source does not have, which cuts both ways.

---

## What I can do the moment a token exists

```bash
# 1. Publish 2.12.4 from its clean tag worktree.
node scripts/publish-guard.mjs --tag v2.12.4 --publish

# 2. Verify it landed and the tarball matches the tag.
npm view @goodciso/aware@2.12.4 dist.tarball
npm view @goodciso/aware versions

# 3. Cut 2.13.0: version bump, CHANGELOG, guard, tag, release.
```

**One thing I will not do without saying so:** publish from a working tree. `scripts/publish-guard.mjs` exists because `npm publish` was once run from the working tree and shipped 27 files that were never in any release — investor decks, a `.bak`, and other material. The guard packs a **clean detached worktree at the tag**, and that is the only way I will publish.

---

## The CHANGELOG, for 2.13.0

Seven `[Unreleased]` sections are queued, oldest-first and not in a tidy order:

| Section | Note |
|---|---|
| Post-quantum cryptographic posture | **States plainly that AWARE is not post-quantum today** and that the audit chain's SHA-256 is not yet digest-agile |
| Post-quantum capability probe + the `jose` adoption | Adds `jose@^6.3.0` — MIT, 416 KB, zero transitive dependencies — making the ML-DSA path reachable; `jsonwebtoken` remains the signing library |
| POST /v2/mandates (RiskMandate acceptance) | A new endpoint — **minor** |
| Disclosure record generator (C1) | A new artefact |
| v2 OpenAPI: /tier-promotions + Mandate schemas | New schemas |
| Tier-promotion audit log writer | New |
| AWARE Evolution COMPLETE | Dated 2026-04-02 — **stale**, and should be folded in or dropped |

Plus the three merged PRs from this work: the effect verification (ADR-084), the pre-push hook fixes, and the CORS allowlist.

**2.13.0 is a minor release** — new endpoints, new capabilities, a new dependency.

### One thing that has to be right before 2.13.0

The effect verification's evidence is **versioned**, and my own register entry was wrong about the boundaries until this morning. The shipped `669434a9` carried `VERIFIER_VERSION` `1.0.0` while its digest already meant *"digests of names"* — the meaning changed in PR #38 and the version did not move until PR #41.

PR #45 (open) makes the version reach the chain record and forbids reusing `1.0.0`. **That PR should land before 2.13.0**, because a release that ships a version number which means two different things is exactly the defect the ADR's §7.1 exists to prevent.

Similarly open: **#42** (the `status:'error'` guard is generic, not a repo convention) and **#43** (ADR-084 §2.2 says `types_total` is *"unbounded"*, which the digest does not do).

---

## The order

1. **Alvin:** `npm login` as `alvin-chang`; mint a granular token for `@goodciso/aware` with publish scope; run `provision_npm_token.py`.
2. **Me:** publish **2.12.4** from the tag. Verify against the registry, not the local cache.
3. **Me:** land **#45**, **#42**, **#43**; bump to **2.13.0**; fold the `[Unreleased]` sections into one release entry, drop the stale 2026-04-02 one, and record the three merged PRs.
4. **Me:** run the publish guard against the 2.13.0 tag, publish, and verify the tarball against the tag's tracked files.
5. **Me:** verify `npm view @goodciso/aware version` reports the new version and that the install line in the docs is correct.

---

## The verification, so it is not a matter of opinion

A release is not "cut" when the command returns 0. It is cut when:

- `npm view @goodciso/aware version` reports the new version, **from the registry**;
- the published tarball's file list is **identical** to the tag's tracked files — the guard's own check, re-run against the published artifact rather than the local one;
- `npm install @goodciso/aware` in a clean directory yields a tree that matches the tag;
- the version in the installed `package.json` is the version the CHANGELOG says.
