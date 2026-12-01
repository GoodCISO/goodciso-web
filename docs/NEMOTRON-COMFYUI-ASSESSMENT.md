# Assessment — integrating `Nemotron-Labs-Image-ComfyUI` with our systems

**Date:** 2026-11-29
**Subject:** `huggingface.co/PedroMarinhoDev/Nemotron-Labs-Image-ComfyUI`
**Question asked:** assess integrating this with our systems.
**Method:** the model card, the licences (both the derivative's and the upstream's), the file listing with sizes, and the ComfyUI node pack.

---

## What it is

A **quantised text-to-image model for ComfyUI**. It is a ComfyUI-native conversion of NVIDIA's `Nemotron-Labs-Image-30B-A3B` — a 30B mixture-of-experts language model, 3B active per token, that writes an image as 16×16-pixel codes row by row rather than denoising in latent space.

The upstream is `nvidia/Nemotron-Labs-Image-30B-A3B` (442 likes, 2,331 downloads, `arxiv:2611.31358`, `custom_code`). The ComfyUI conversion is by a third party, `PedroMarinhoDev`, who also wrote the node pack `ComfyUI-Nemotron-Image` (GPL-3.0, 8 stars).

| | |
|---|---|
| Weights | **176.4 GB** across five precisions, plus a 1.24 GB pixel decoder |
| Smallest usable | `w4a8` — 22.67 GB, **18.8 GiB of VRAM** on a 24 GB card |
| Throughput | ~1.5–4 s per image at W4A8; **~3.9 min** at bf16 with ~80 GB RAM |
| Licence | **NVIDIA License** — §3.3: *"only may be used or intended for use non-commercially… 'non-commercially' means for research or evaluation purposes only"* |
| Status | Active (pushed 2026-11-25), ungated, 16 likes, 0 downloads on the conversion |

The engineering is careful: the quantisation is on the *routed experts* (90% of the weights), the router and head stay bf16, and the README publishes the **KL divergence of each quantised file from the bf16 reference** rather than just asserting quality.

---

## The licence is the answer

This is not a judgement call and it is not about the derivative. **The upstream NVIDIA model carries the identical restriction**, and the derivative inherits it:

> **3.3 Use Limitation.** The Work and any derivative works thereof only may be used or intended for use non-commercially. Notwithstanding the foregoing, NVIDIA Corporation and its affiliates may use the Work and any derivative works commercially. As used herein, "non-commercially" means for research or evaluation purposes only.

GoodCISO is a commercial cybersecurity and AI-governance company. We sell advisory, enterprise security architecture and a licensed product. **Any use of these weights in a product we sell, in a demonstration a prospect runs, or in material published under our brand is commercial use.**

Three facts make this unambiguous, and all three were verified rather than inferred:

1. **The derivative's `LICENSE` is byte-identical to the upstream's.** Both files are 4,067 bytes and compare equal. The ComfyUI conversion did not alter, relax or annotate the licence terms — it reproduced them exactly, so the restriction carries through without argument.
2. **NVIDIA's own model card says so in its own words**: *"GOVERNING TERMS: This model is licensed for non-commercial research and evaluation"*, and it links the *NVIDIA One-Way Noncommercial License*. The restriction is not a footer on a third-party derivative; it is the upstream publisher's stated governing term.
3. **The upstream model card never mentions ComfyUI.** It is a `transformers` `custom_code` model. The ComfyUI conversion is entirely the third party's work, and it adds no permission of any kind — it only repackages the weights in a different format.

The one-way nature is worth stating plainly: this is not a mutually-licensed arrangement with an opt-in for commercial use. NVIDIA and its affiliates may use it commercially; everyone else may not.

The ComfyUI node pack's own description says it: *"native in ComfyUI (research and evaluation use)"*.

### What that rules out

| Use | Verdict |
|---|---|
| Generating imagery for the corporate or AWARE sites | **Prohibited** — commercial use |
| Generating imagery for the AWARE demo site | **Prohibited** — it is a commercial product demonstration |
| Any image in the social cards, the pitch deck, or the Insights articles | **Prohibited** — published under our brand for commercial purposes |
| Producing a brand asset and licensing it onward | **Prohibited** — the licence requires that *our* terms carry the same limitation to downstream users, which we cannot accept commercially |
| Internal evaluation — comparing it against another model, measuring quality, writing a benchmark | **Permitted**, and explicitly so |

Note the asymmetry in the licence: NVIDIA and its affiliates may use it commercially. Everyone else may not. That is a deliberate carve-out for the licensor, not an oversight.

---

## The second question: do we need it at all?

Even setting the licence aside, the fit is poor.

**We have no image-generation need.** Every raster asset on all four sites is produced by our own scripts from the vector wordmark, the original shield artwork and token colours:

```
apple-touch-icon.png   goodciso-logo.png    goodciso-wordmark-vector.png
favicon.png             goodciso-shield.png  goodciso-wordmark-vector.svg
favicon.svg   favicon-goodciso.png   og.png
```

The brand system is **geometric infrastructure**: a shield, a wordmark, and a colour ramp. That is a deliberate position — *"the design should communicate infrastructure, not AI hype"*. A generative model producing illustrative imagery would work **against** the identity, not for it.

**And the capability register is the wrong home for it.** AWARE is a security control plane. Its roadmap items are Commit Guard, atomic commit, target-side enforcement and independent execution verification — all *governance* of autonomous agents. A text-to-image model is not a governance capability, and it would not be a roadmap item for AWARE in any honest reading.

**The hardware is also wrong for our shape.** The smallest usable file is 22.67 GB with 18.8 GiB of VRAM, and the other three precisions need 27–57.5 GiB of *system* RAM. Our platform is four static Netlify sites, a Python renderer and a set of CI gates. There is no GPU, no model server, and no image pipeline to integrate into. Adding one would mean standing up a GPU service to produce assets we generate in milliseconds from vector paths.

---

## The one genuinely interesting thing

The **quantisation methodology is worth reading**, whatever we do with the model.

Each file quantises only the routed experts — 90% of the weights — and leaves the router, norms, convolutions, embedding, LM head and codebook in bf16. The README then publishes, for every file, the **KL divergence of the next-code distribution from the bf16 reference**, computed with bf16's expert choices forced. That is the honest way to report a quantisation: not a FID score on a sample set, but the divergence of the model's own next-token distribution against the reference, with the confound removed.

It also reports the *symmetry* of the trade: W6A8 is closer to bf16 and ~25% slower than W4A8; int8 is closest and 31–40% slower; and the on-card cache serves 97–99.7% of expert reads on a 24 GB card for W6A8 and int8 but only 84% for bf16.

**The lesson for AWARE is not about images.** It is about how to report a degraded-but-real implementation against a reference. AWARE's capability register makes exactly this kind of claim — "PARTIALLY IMPLEMENTED", "ROADMAP", with the evidence and the boundary stated. The Nemotron README does it for weights: it states the divergence from the reference, the confound that was controlled for, and the speed cost of each choice.

**That is the register's method applied to a model**, and it is a good example to have read.

---

## What the licence DOES permit — and it is not nothing

The restriction is on **commercial use**. Three things remain open, and they are worth naming precisely, because "we can't use it" is a weaker statement than "here is exactly where it could be used":

| Permitted | Where it would fit at GoodCISO |
|---|---|
| **Internal evaluation** — running it, comparing it against another model, measuring quality and throughput | An internal benchmark of image-generation capability, to decide whether the *capability* is worth pursuing with a commercially-licensed model |
| **Research** — publishing a method, a measurement, or a comparison | A write-up of how a 30B MoE autoregressive image model behaves, or of the quantisation-delta methodology below |
| **Training and evaluating our own models** | If GoodCISO ever trains or fine-tunes a model, a research-only model can be a *reference* or a *teacher*. It cannot be a component of a product. |

**None of these is an integration.** None of them produces a shipped asset, a demo, or a product feature. They are legitimate but they are not what was asked about.

**And the boundary has one sharp edge.** §3.1 requires that anyone we distribute the Work to must accept the same limitation. So we may not bake these weights into a repository, a container image, or a CI artifact that a customer can pull. Internal use only, and the artefacts of that use are ours to keep.

---

## What would change our mind

The decision is not "no image generation, ever". It is "this model, no". Three things would flip it:

1. **A commercially-licensed alternative.** The capability we would want — a text-to-image model for illustrative surfaces — does not have to be this one. A model under a licence that permits commercial use, with a comparable quantisation story, would change the assessment entirely.
2. **A permission from NVIDIA** for the specific use. NVIDIA can grant commercial rights under its own licence. That is a legal question with a commercial answer, not an engineering one.
3. **A commercial need that appears.** We do not have one today. Every raster asset on all four sites is drawn by our own scripts in milliseconds from vector paths, and the brand system is geometric infrastructure *on purpose*. A need that does not exist cannot justify 22 GB of weights.

---

## What we should not do

**Do not integrate it.** Not into the sites, not into the AWARE product, not into the demo, not into the brand pipeline. The licence forbids the commercial uses we would want, and the capability fit is wrong even if it did not.

**Do not present it as an AWARE capability or a GoodCISO technology.** It is NVIDIA's model, converted by a third party, under a research-only licence. Our capability register governs every public claim, and this would be a claim we cannot substantiate.

**Do not use it to generate brand assets**, even internally, for the same reason: the licence requires that any distribution carry the limitation onward, and an asset baked into a shipped site is distribution.

---

## If the question is "what would we use instead"

For illustrative imagery on marketing surfaces, the practical answer is a model whose licence permits commercial use — and for a security company, the better answer is usually **none at all**.

Our sites are infrastructure-shaped on purpose. The one place illustration genuinely helps is the **Insights** articles and the **architecture diagrams** — and those are drawn as SVG from the design system, not generated. The architecture pages need to be *diagrammatic and consistent*, because a reader has to trust that the diagram is what the software does. A generated image of an architecture is a picture of an architecture, and for this product that is a liability rather than an asset.

---

## Provenance

| | |
|---|---|
| Model | `huggingface.co/PedroMarinhoDev/Nemotron-Labs-Image-ComfyUI` |
| Upstream | `huggingface.co/nvidia/Nemotron-Labs-Image-30B-A3B` |
| Node pack | `github.com/PedroMarinhoDev/ComfyUI-Nemotron-Image` (GPL-3.0) |
| Read | The model card, the derivative's LICENSE, the upstream's LICENSE, the file listing with sizes, and the node pack's metadata |
| Licences verified | The NVIDIA License §3.3 use limitation, read in **both** the derivative and the upstream |
| Independent verification | **None.** No weights were downloaded, no image was generated, and no claim in the README about quality or throughput was reproduced. The throughput and VRAM figures are the author's. |
| Commercial-use determination | Based on the licence text, not on a legal opinion. **This is an engineering assessment, not legal advice** — a commercial deployment would need counsel. |
