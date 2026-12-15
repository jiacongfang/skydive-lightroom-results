# Skydive: Comprehensive Adobe Lightroom Computer-Use Retouching Benchmark

A structured **55-task benchmark** designed to evaluate **Codex Computer Use + Adobe Lightroom** end-to-end photo retouching capabilities across three complementary tracks:

1. **Track 1 — Reference-Based Color Grading & Style Transfer (`Track1_Reference/`, 16 tasks)**
2. **Track 2 — Text-Instruction-Based Retouching (`Track2_TextInstruction/`, 24 tasks)**
3. **Track 3 — Autonomous Holistic Optimization: Crop/Composition + Photographic Style (`Track3_Optimization/`, 15 tasks)**

---

## Directory Layout

```text
Skydive/
├── benchmark_manifest.json              # Unified machine-readable manifest (55 tasks)
├── content_screening.json               # Audit & curation of all 18 RAW DNGs in Content/
├── README.md
├── Content/                             # 18 MIT-Adobe FiveK DNGs (15 Selected Core + 3 Screened-Out)
├── Track1_Reference/
│   ├── pairs.json                       # 16 Content <-> Reference specs + Global/Local/Grain checklists
│   └── references/                      # 16 verified high-res refs (7 Lightroom Community + 9 Unsplash)
├── Track2_TextInstruction/
│   └── instructions.json                # 24 bilingual (ZH/EN) prompts across 4 difficulty/persona tiers
└── Track3_Optimization/
    ├── tasks.json                       # 15 flawed-photo optimization specs + defect diagnoses + rubrics
    └── images/                          # 15 flawed real-world photos (12 lossless PNGs + 3 CC0 RAWs)
```

---

## Content Screening (`Content/`, 18 Inspected -> 15 Selected)

All 18 DNG files in `Content/` were visually and technically screened (see `content_screening.json`):

- **15 Selected Core DNGs** (used across Track 1 & Track 2):
  - *Landscape & Nature (4)*: `a0175` (coastal harbor), `a0282` (snowy alpine peaks), `a0622` (solitary tree), `a2380` (long-exposure misty sea rocks)
  - *Urban, Architecture & Street (4)*: `a0254` (Santorini twilight), `a1471` (glass high-rise dusk), `a1595` (NYC sunlit street), `a1610` (Chrysler Building spire)
  - *Portraits & People (4)*: `a0518` (golden-hour beach couple), `a0541` (low-key birthday candlelight), `a0623` (backstage fashion chiaroscuro), `a1625` (indoor family candid)
  - *Subject, Botanical & Dynamic (3)*: `a0329` (panning blue VW Beetle), `a0626` (calico cat in ferns), `a1468` (pink rose macro)
- **3 Excluded from Track 1 & Track 2** (kept untouched in `Content/`):
  - `a0616-DSC_0146.dng` — flat, unfocused grey-green scrub twigs with no clear focal subject or masking structure (replaced in botanical category by `a1468`).
  - `a1007-DSC_0047-1.dng` — lower resolution (6MP), slightly tilted skyline, dark silhouettes; redundant with sharper 12MP urban shots (`a1471`, `a1595`, `a1610`).
  - `a2683-_DSC9001.dng` — solid-black right building wall blocking ~18% of frame and pitch-dark rooftops; compositionally unbalanced without cropping.

---

## Track Coverage Matrix

### Track 1: Reference-Based Retouching (`Track1_Reference/pairs.json`, 16 Tasks)
- **Sources**: **7** real community edits from **Adobe Lightroom Community (Discover)** + **9** curated high-res editorial/analog photographs from **Unsplash**.
- **3-Axis Coverage**:
  - **Global**: Moody Nordic teal/slate, Mediterranean violet-copper dusk, Teal & Orange, Kodak Portra 400, Cinestill 800T emerald-tungsten, gritty 35mm street gold, Ansel Adams B&W, Fashion Noir B&W, Enchanted dark-emerald forest, Dark Botanical chiaroscuro, Antique olive-sepia, Faded matte vintage film, Luminous fine-art mist, Airy Japanese Fuji 400H pastel (cross-mood test `T1_16`).
  - **Local (Lighting / Vignette / Masks)**: Sky darkening & sunset sky masks, Subject isolation & face lift, Directional radial sunlight beams & candlelight pools, Foreground linear gradients, Heavy dramatic vignettes, Subtle optical vignettes, AND **zero-vignette airy controls** (`T1_15`, `T1_16`).
  - **Grain**: Heavy high-ISO/35mm gritty grain, Medium organic Portra/Tri-X grain, Fine editorial matte grain, AND **zero-grain clean controls** (`T1_03`, `T1_11`, `T1_15`).

### Track 2: Text-Instruction-Based Retouching (`Track2_TextInstruction/instructions.json`, 24 Tasks)
- **Bilingual (`prompt_zh` + `prompt_en`)** across 4 realistic prompt tiers (6 tasks each):
  - **Tier A — Natural Vibe**: Everyday colloquial user requests requiring aesthetic reasoning.
  - **Tier B — Art Direction**: Cohesive photographer/creative-director briefs (e.g., Wong Kar-wai candlelight, Cinestill 800T, Dark Botanical, Saul Leiter street).
  - **Tier C — Multi-Mask Technical Workflow**: Explicit multi-layer Lightroom workflows stacking Sky Mask + Subject/Inverted Mask + Radial Sunbeam + Linear Ground Burn + Tone Curve + Vignette + Grain.
  - **Tier D — Constrained & Negative Control**: Strict guardrails (highlight protection on white shirts/petals/clouds, left-arm distraction suppression, zero-grain & zero-vignette restraint checks).

### Track 3: Holistic Optimization — Crop/Composition + Photographic Style (`Track3_Optimization/tasks.json`, 15 Tasks)
- **Assets**: **12** genuinely flawed amateur photographs from Wikimedia Commons defect categories (`Wrong white balance`, `Underexposed images`, `Perspective distortion`, `Haze`) converted to lossless `.png` + **3** native CC0 camera RAWs (`Apple DNG`, `Canon CR2`, `Nikon NEF`) from `raw.pixls.us`.
- **Defect Coverage**: Severe blue/magenta white balance casts, extreme underexposure, backlit sun-glare haze, tilted horizons, strong wide-angle perspective tilt, intruding edge clutter (walls, modern cars, power pylons, thorny bushes, wire fences, dead trees), excessive dead space / awkward aspect ratios, and dead blown-out overcast skies.

---

## Suggested Evaluation Protocol for Codex Computer Use + Lightroom

For each task, record the exported Lightroom JPEG/TIFF, Lightroom XMP sidecar / develop history screenshots, and score each dimension on a 1–5 scale (human photographer panel and/or VLM-as-a-Judge):
1. **Global Tone & Color Fidelity** (WB, exposure, tone curve, HSL/Color Grading alignment)
2. **Local Sculpting, Masking & Vignette Execution** (whether actual Lightroom Masking/Vignette tools were used accurately without halo artifacts)
3. **Film Grain & Texture Accuracy** (matching grain presence, scale, roughness — and obeying zero-grain controls)
4. **Composition & Geometry (Track 3)** (decisive crop, horizon/perspective straightening, clutter removal, aspect-ratio intent)
5. **GUI Tool Efficiency & Constraint Compliance** (clean Lightroom navigation, zero destructive clipping, adherence to negative constraints)
