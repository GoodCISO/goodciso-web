# Plan — close out every open brand and AEO gap

**Date:** 2026-11-28
**Scope:** the defects found while commissioning the wordmark and assessing Ramp's AEO experiment. Everything here is a *known* gap, not a speculative improvement.

---

## The defect list

| # | Defect | Where | Severity |
|---|---|---|---|
| **1** | The **off-repo surfaces draw the wordmark in Inter 700/600**, not the commissioned Poppins Bold/Regular | `scripts/make_offsite_assets.py` | **High** — the LinkedIn avatar and cover carry a *different wordmark* from the website |
| **2** | The **social card** (`og.png`) draws its own wordmark, not the commissioned vector | `scripts/make_brand_assets.py` | **High** — the card is what a shared link shows, on every platform |
| **3** | **No `llms.txt` on the docs site** | `docs.aware.goodciso.org/llms.txt` → 404 | Medium — the docs are the surface an assistant is most likely to be asked about |
| **4** | **No `llms.txt` on the demo site** | `demo.aware.goodciso.org/llms.txt` → 404 | Low |
| **5** | The **docs site's markdown twins are not indexed** by any `llms.txt` | 19 files, unreachable by path alone | Medium |
| **6** | The **collector does not classify AI referrals** | `netlify/functions/analytics.mjs` | Medium — the AEO question cannot be answered at all without it |
| **7** | **26 loose scripts in the repo root** | `*.py` | Low — maintainability |

---

## The plan

### Step 1 — one wordmark, drawn once

The root cause of defects 1 and 2 is the same: **the wordmark is re-implemented in three places** (the commissioned SVG, the off-repo generator, the social-card generator), and the two rasters use a *different font*.

**The fix:** the commissioned vector becomes the single source, and every raster surface composites *that* rather than re-drawing the text.

- `scripts/make_offsite_assets.py`: the `wordmark()` function stops calling `ImageDraw.text` and instead composites the commissioned SVG, rendered at the required size. The word gap and the weights are then the commissioned ones by construction.
- `scripts/make_brand_assets.py`: the social card composites the same SVG.
- The social card's wordmark colour must match — currently white on navy, which the SVG's `#030712` fill would break. So the SVG needs a **colour parameter**: the paths are the source, the fill is applied at composite time.

**Verification:** a new check compares the wordmark's ink profile in the LinkedIn cover against the commissioned SVG's, and fails if the letterforms differ by more than the JPEG-free tolerance.

### Step 2 — `llms.txt` for the docs and demo sites

Both get one, following the corporate and AWARE files' structure:

- **docs** — the developer surface. It states what AWARE is, what it does not do yet, the install command with its verified version, and the API reference. It points at every markdown twin.
- **demo** — the playground. It states that every scenario is a **simulation**, explicitly, because that is the single most likely thing for an assistant to misrepresent.

Both must list their own markdown twins, which closes defect 5.

**Verification:** the existing `check_llms_files()` resolves every link in every `llms.txt` against the build. It must be extended to cover all four sites, not two.

### Step 3 — classify AI referrals in the collector

The AEO assessment concluded that "the outcome depends on the assistant, not the site" — and that we have no way of knowing whether we are cited. The collector already records the referrer; it just does not classify it.

**The fix:** a derived field, not a new one collected. The function classifies `ref` into an assistant when the referrer host is one of a small, explicit list, and records it as a separate field. The list is data, not code, so it can be extended without touching the function's logic.

**What must not happen:** the classification must not identify the visitor. It is a property of the *referring page*, not of the person, so it adds no personal data and needs no consent.

**Verification:** a POST with an AI referrer produces a `ai` field; a POST with a normal referrer does not. Both are negative-tested.

### Step 4 — the repo root

Twenty-six scripts in the root is a working directory, not a repository. They are grouped by purpose:

- `scripts/` — the generators and checkers that are not part of the build
- the root keeps only what the build and the CI workflow invoke directly

Each moved file's imports and paths are checked, and the CI workflow's steps are updated to the new paths. **A move that breaks CI is worse than the clutter**, so the rule is: move, run the full gate sequence, and only commit if it is green.

---

## Sequencing and rationale

**Step 1 first.** It is the only defect that makes the brand *wrong* on a surface the company controls. The other three are gaps or omissions.

**Step 2 before step 3.** The `llms.txt` files are what a crawler reads; the referral classification is how we find out whether it read them. Publishing first, then measuring, is the order that produces evidence.

**Step 4 last.** It touches no behaviour, so it carries the least risk and can absorb the attention of the earlier steps' verification.

---

## What is deliberately NOT in this plan

- **No per-page "AI" copy variants.** Ramp's finding is that the outcome depends on the assistant, not the site. Optimising for a specific assistant's retriever on a security company's site means optimising for claims the capability register forbids.
- **No schema markup.** Ramp's result was that Markdown *beat* schema markup. We ship markdown.
- **No JSON-LD marketing payload.** The capability register governs product claims; a structured-data block is another place a claim could drift from the register, and there is no evidence it helps.
- **No change to the A/B testing question.** It stays closed until the traffic data exists.

---

## Acceptance

| # | Done when | Result |
|---|---|---|
| 1 | The LinkedIn cover's wordmark ink profile matches the commissioned SVG's, and the check is negative-tested | **0.26% worst letter**, negative-tested |
| 2 | The social card's wordmark is the commissioned vector, same check | **0.21% worst letter**, negative-tested |
| 3 | `docs.aware.goodciso.org/llms.txt` is 200 and every link in it resolves | **live, 200** |
| 4 | `demo.aware.goodciso.org/llms.txt` is 200 and every link in it resolves | **live, 200** |
| 5 | The docs' 19 markdown twins are listed in the docs' `llms.txt` | **all 19 listed** |
| 6 | A POST with an AI referrer is classified; a normal one is not; both tested | **19 cases pass** |
| 7 | The repo root holds only what the build and CI invoke; the full gate sequence is green | **27 scripts -> 14 root + 13 scripts/** |

**Every one of these is verified against the live production sites, not the local build.**

---

## What the execution actually found

The plan listed seven defects. Executing it found **seven more**, none of which were in the plan. They are recorded here because they are the same *class* of problem, and the class is more interesting than the instances.

### The class: an assumption that was never checked

**1. The wordmark was re-implemented in three places.** The commissioned SVG, the social card, and the LinkedIn cover each drew the wordmark separately. Two of them used the brand's UI font, so the website and a shared link showed different lockups. Root cause: the vector did not exist as a *dependency*, only as a file. It is now one, and every raster surface composites it.

**2. The off-repo surfaces drew the wordmark in Inter 700/600.** Same root cause, different surfaces. Now they composite the vector.

**3. The link mapping ran at the wrong point in the migration.** It was applied before the `<a>` tags were converted to markdown, so the markdown form did not exist and the replacement matched nothing. The built pages were always right — the loader applies the mapping at render time — but the *committed source* read as broken links. A trap for the next reader, and for any tool that reads fragments rather than pages.

**4. sharp was never where the code said it was.** The renderer borrowed it from the AWARE checkout's `node_modules`, which does not contain it. The render had been working because of a *global* npm install — so the code depended on one thing and claimed another, and would have broken for anyone else, on a clean checkout, or on CI.

**5. The npm prefix was guessed.** Deriving it from the npm binary's path is wrong on most installations. `npm root -g` is the authoritative answer.

**6. The Node resolution working directory was wrong by one level.** Node's module resolution walks *up* from the working directory looking for `node_modules`, so the working directory must be the **parent** of the directory holding sharp. Returning the directory itself would look for `.../node_modules/node_modules/sharp`.

**7. The CI runner had no Python dependencies installed — and never needed any.** The build is deliberately pure standard library, so a clean checkout builds with nothing but Python. The two new checks needed Pillow and numpy, and the failure was `ModuleNotFoundError: No module named 'numpy'` — invisible locally, because a developer's environment has everything.

### The pattern

Every one of these is the same failure: **something that was true when it was written stopped being true, and nothing noticed.**

- The vector existed but was not a dependency, so two surfaces kept re-implementing it.
- The migration's mapping was correct but ordered wrongly, so it silently matched nothing.
- The sharp path was correct for the render and wrong for the repository.
- The build was correct and the checks were new, so the CI environment was missing what the checks needed.

The defence is the same in each case, and it is not a test — it is a **check that fails when the assumption stops holding**. The retired-asset guard catches a superseded logo. The wordmark-surface check catches a re-drawn lockup. The `llms.txt` check catches a dead link in a file machines read. The classifier test catches a stub. The requirements file catches a missing dependency.

**A guard that cannot fail is not a check.** Every new guard in this work is negative-tested, and the negative test is in CI.
