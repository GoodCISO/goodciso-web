# Assessment — a Facebook share link: `share/r/1cPvT3aaRh`

**Date:** 2026-12-09
**Subject:** `facebook.com/share/r/1cPvT3aaRh/`
**Question asked:** assess this link.
**Method:** resolved it. A plain HTTP request gets a 400 from Facebook, and
the browser gets a 405. A real browser resolves the share link to the post,
whose full text is in the page title.

---

## What the post actually is

A Chinese-language technical walkthrough, by **Daniel Chiang**, of a
**virtual drone aerial-photography experiment** over London's Tower Bridge.

Its title, translated:

> *Do you really need to buy a plane ticket, apply for a no-fly permit over
> the Thames, or even actually take off, to film a cinematic aerial shot of
> Tower Bridge? This time I built the whole "virtual aerial → AI
> photorealism" experiment into a 15-second comparison video.*

The pipeline, in the post's own terms:

1. **GPS route planning** — Tower Bridge (51.50554°N, -0.07534°) as the
   point of interest, 11 waypoints along the Thames, altitude 88–125 m on a
   WGS84 ellipsoid height basis, Catmull-Rom smoothing with an ease-in-out
   speed curve, 1.12–2.39 m/s to mimic a DJI Mavic 3 Pro in Cinematic mode.
2. **Virtual camera control** — 35 mm equivalent, FOV 42°, roll locked, a
   heading sweep from 75.4° to 216.5°, a pitch sweep from -9.9° to -26.5°.
   300 seconds of raw render compressed to 15 seconds at 20×.
3. **Google Flow AI photorealism** — the raw 3D model has the geometry and
   the camera path right, but the sky, the water reflections and the stone
   look modelled. Flow adds the cloud layer, the Thames' ripples and the
   traffic. Then Python + FFmpeg align 30fps raw with 24fps AI frame by
   frame, keeping 16:9 and exporting 9:16 4K vertical.

The post is explicit that **it is not real drone footage** — it is virtual
aerial and AI image processing, with the source 3D geography from **Google
Photorealistic 3D Tiles**.

---

## Why it is worth 20 minutes of an operator's attention

Not because of the drones. Because of the **method**, which is a precise
example of the pattern this company exists to govern:

> **Measure against ground truth, generate a candidate, then verify the
> candidate did what you intended — and be explicit about which parts are
> real and which are simulated.**

### 1. Real data first, generation second

The route is planned against real GIS data and a simulated flight model
(altitude datum, Catmull-Rom smoothing, an ease-in-out speed curve,
waypoint telemetry). The AI step comes **after**, and it only fills in what
the geometry cannot represent: clouds, water, traffic, stone texture.

That ordering is the whole point. The AI is given a *verified* input and
asked to complete it, rather than being asked to invent the scene.

### 2. The comparison is the deliverable

The video is a **split-screen**: raw 3D on top, AI-photoreal output below,
and a live flight instrument in the middle. The deliverable is not a
picture of Tower Bridge — it is a *comparison* that lets a viewer judge,
frame by frame, what the model added and what it changed.

That is an evidence artefact. It is much harder to argue with than a
caption that says "AI-enhanced".

### 3. The author labels the boundary himself

> 本片為虛擬空拍及 AI 影像處理成果，非實際無人機拍攝
> "This film is a virtual-aerial and AI-image-processing result. It is not
> actual drone footage."

That sentence is the entire credibility of the post. Without it, the clip
is a fabrication. With it, it is a method demonstration.

---

## Where it maps to AWARE — and where it does not

**It maps directly onto the thing AWARE exists to do:**

| The post | AWARE |
|---|---|
| Route planned against real GIS data | An agent's intent checked against a policy, before it acts |
| Altitude datum, speed curve, telemetry made explicit | The evidence record: who, what authority, what was decided |
| Raw 3D rendered, then AI photorealism applied | A candidate produced, then **verified against the intended effect** |
| The frame-by-frame comparison | The before/after state evidence |
| "This is not actual drone footage" | A simulation labelled as a simulation; **never a roadmap capability presented as a shipped one** |

The last row is the one that matters most. AWARE's whole credibility rests
on not claiming capabilities that are not implemented — and this post does
the honest version of the same thing in a completely different domain. It is
a useful example precisely because it got it right *without being a security
product*.

**Where it does not map:** the post's verification is a human watching a
split screen. AWARE's intent is a machine comparing a before-state and an
after-state and reporting the difference. The first is judgement; the second
is evidence. They are not the same thing, and the post does not pretend
otherwise.

---

## What NOT to do with it

- **Do not lift the workflow into a product claim.** It demonstrates
  *virtual* aerial photography. It is not evidence that GoodCISO has a drone
  capability, a GIS capability, or a computer-vision capability. It has none
  of those.
- **Do not re-share it as an endorsement.** This is one person's experiment,
  in Chinese, on Facebook. There is no relationship to claim.
- **Do not treat the numbers as measurements.** "88–125 m", "35 mm", "FOV
  42°" are parameters the author chose for a simulated flight, and he says
  so. They are not findings.

---

## What IS worth taking

**The artefact discipline.** A split-screen comparison, with the raw input
on top, the processed output below, and the telemetry in the middle — is a
genuinely good shape for a demonstration of any system that transforms
something. It makes the transformation inspectable.

For the interactive playground, that suggests one thing: a **before /
after evidence panel** that shows the state a call was *intended* to
produce beside the state it *produced*, with the difference named. That is
exactly what the effect verification now records in the AWARE chain — the
delta is in the record. The playground could show it the same way the post
does: not as a caption, but as a comparison the reader can check.

That is a design suggestion for the demo, not a product claim. The demo is a
simulation and says so, which is the same honesty this post shows.

---

## The access note, for the record

The share link is a *video post* (`/share/v/<id>/`, `/videos/<id>/`). A
plain HTTP request returns **400**; the browser returns **405**. It resolves
only in a full browser session. Any link-sharing automation that assumes a
fetch will work will fail on Facebook video posts specifically.
