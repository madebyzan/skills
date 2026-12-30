---
name: handdrawn-architecture-diagram
description: Create rigorous, publication-grade software, data, and AI architecture diagrams with a refined hand-inked architectural visual language. Use when turning technical reports, design docs, RFCs, READMEs, workflows, or verbal system descriptions into clear architecture diagrams, auditing existing diagrams against source specs, or generating monograph-grade vector or illustrated diagrams instead of generic Visio/AI infographics.
---
# Hand-drawn Architecture Diagram (v2)

Translate real technical systems into **architecturally accurate, legible, publication-grade hand-inked diagrams**. Accuracy always governs aesthetics: the visual language exists to clarify boundaries, responsibilities, and flow—never to embellish, invent, or distort engineering facts.

**Priority hierarchy**: `Architecture Accuracy > Relational Legibility > Visual Hierarchy > Hand-Inked Craft`.

## When to Use

- Turning a design doc, RFC, README, codebase audit, or verbal walkthrough into a clean system architecture diagram.
- Extracting a structured architecture specification before rendering a complex multi-layer or distributed system.
- Producing editorial, monograph-grade hand-inked diagrams (via **Hand-Inked Vector SVG/HTML** as default for complex systems, or **Editorial Raster Illustration** for compact concept plates) instead of generic Visio boxes or glossy AI infographics.
- Auditing an existing or AI-generated architecture diagram against its source specification for hallucinated components, wrong arrow directions, or visual clutter.

## Reference Routing

Load only the files needed for the current task to keep context focused:

| Task Context | File to Load |
| --- | --- |
| Fact modeling, topology selection, node/edge semantics, complexity budgets, incomplete-source rules, and audit checklist | `references/architecture-method.md` |
| Engine selection, 3 design presets (Monograph Ink / Architectural Blueprint / Editorial Sketch), 90/10 color discipline, anti-Visio laws, and Rough.js/SVG craft | `references/visual-language.md` |
| Copy-ready generation prompts (raster & vector), style boosters, negative constraints, spec-first prompts, and post-generation review prompts | `references/prompt-library.md` |
| Structured intake or pre-render specification worksheet | `templates/architecture-brief.md` |
| End-to-end worked example showing source extraction, exclusions, and final prompt | `examples/support-qa-pipeline.md` |

## Rendering Engine Selection (Critical)

Do **not** force raster image generation models to draw dense 15-node orthogonal flowcharts—they routinely swap arrows, misspell technical terms, and produce stiff Visio-with-beige-filter layouts. Route by structural complexity:

### Engine A: Hand-Inked Vector (SVG / HTML + Rough.js) — **Default for Complex Systems (> 8 Nodes)**

Use whenever the system has **> 8 primary nodes**, exact protocol/crate/library names, CJK or bilingual labels, dense cross-layer routing, or needs to be maintained in docs/websites:

1. **Deterministic topology**: 100% accurate orthogonal routing, exact arrowheads, and zero hallucinated or swapped connections.
2. **Authentic hand-inked craft**: Use subtle double-pass organic strokes (`Rough.js` or fine SVG displacement filters on borders/paths only—never on text), architectural cross-hatching shadows (`///`), crisp pure-white cards over warm paper or dot-matrix vellum, and razor-sharp typography.
3. **Interactive & exportable**: Can include preset switching (e.g., Monograph Ink vs. Architectural Blueprint) and 1-click SVG/PNG export when delivered as a standalone HTML preview.

### Engine B: Editorial Monograph Raster Illustration — **For Compact Concept Plates (5–8 Hero Nodes)**

Use for high-impact blog headers, executive overviews, or conceptual plates with **<= 8 core nodes**:

1. Drop rigid equal-height Visio grids; embrace true technical-monograph pen-and-wash composition with bold focal hierarchy, 1-bit micro-schematics, and 90/10 ink-to-accent contrast.
2. Always run the **6-Point Verification Gate** after generation and fix any P0 routing/text defects before delivery.

## Operating Modes

### Mode 1: Direct Diagram Generation (Default)

1. **Extract facts**: Read the full source material and identify system boundaries, nodes, edges, data objects, branches, shared supporting capabilities, and unknowns. Tag every fact internally as `explicit`, `inferred` (safe structural grouping only), or `unknown`.
2. **Choose topology & engine**: Match layout to actual architecture (layered, pipeline, service topology, event-driven, data/RAG, control/data plane) and select **Engine A (Vector)** for > 8 nodes or **Engine B (Raster)** for <= 8 hero concepts.
3. **Apply Anti-Visio Craft**: Follow the 5 Anti-Visio Layout Laws in `references/visual-language.md` (max 2 enclosure levels, 90/10 color discipline, 3-tier visual weight, 1-bit micro-schematics, editorial title block + marginalia).
4. **Verify**: Run the **6-Point Verification Gate** against the source material before delivering.

### Mode 2: Spec-First (High-Complexity or Ambiguous Systems)

Use when the system exceeds ~15 primary nodes, mixes offline and online paths, or contains ambiguous source material:

1. Fill out `templates/architecture-brief.md` first.
2. Partition content into **Overview Diagram (must show, 8–12 nodes)** vs. **Detail Sub-Diagrams (zoom in separately)**.
3. Surface all `unknown` relationships as **Open Questions** before rendering.

### Mode 3: Technical & Visual Review (Audit)

Classify defects strictly by severity and fix **P0** before **P1/P2**:
- **P0 (Architecture Defect)**: Hallucinated components/infra, inverted/swapped arrow directions, conflated relation types, missing branches/fallbacks, or distorted technical terms.
- **P1 (Information Design Defect)**: Unreadable flow (> 10s to parse main path), > 2 nested box layers, muddy all-pastel palette with no focal point, overcrowded nodes (> 2 lines or library dumps), or leaked unrequested KPIs/marketing copy.
- **P2 (Visual Craft Defect)**: Generic top-right `LEGEND` box, underlined Arial headers, uniform box weights, crossed arrows, or garbled typography.

## Core Rules

1. **Understand and distill**: Never dump 7 library names into one box. Distill each node to **Component Name + 3–5 word responsibility** (max 2 short lines).
2. **Facts only, zero hallucination**: Every component, store, protocol, and connector must trace directly to the source.
3. **Engineering diagram, not marketing poster**: Ban counts, percentages, latencies, QPS, KPIs, and slogans unless explicitly requested.
4. **90/10 Color Discipline**: Keep 90% of the canvas in paper + crisp charcoal ink + pure white nodes. Reserve 1 primary accent (and at most 1 secondary boundary/alert accent) strictly for the critical flow or security boundary—never paint every group a different pastel.
5. **Kill nested boxes (Max 2 enclosure levels)**: Use open hairline brackets, left-rail vertical layer labels, negative space, or subtle background bands for layers instead of 3–4 nested bordered rectangles.
6. **3-Tier Visual Weight**: Visually separate **L1 Core Engine** (solid dark-ink header bar or fine diagonal hatch fill), **L2 Active Modules** (pure white card + subtle 2px ink-hatch offset shadow), and **L3 External / Opt-in Services** (unfilled dashed outline + muted graphite ink).
7. **Editorial Title Block & Marginalia**: Replace boxed top-right `LEGEND` widgets with a clean architectural masthead, a single-line bottom legend rail, and numbered marginalia callouts (`① ② ③`) in open margin space.

## 6-Point Verification Gate

Before delivering any diagram, verify all six gates:

1. **Source-traceable**: Every component, store, model, and connector traces directly to the source with zero invented infrastructure.
2. **Directional integrity**: Primary path reads clearly within 5–10 seconds, and every arrowhead origin/destination is verified against the real code or spec.
3. **Semantic clarity**: Local sync calls (solid), async/opt-in external calls (dashed), and IPC/bus rails are unmistakably distinct.
4. **Anti-Visio visual hierarchy**: Max 2 box nesting levels, 90/10 ink-to-accent contrast, clear L1/L2/L3 weight hierarchy, and zero boxed corner legend chrome.
5. **Zero noise**: No unrequested KPIs, counts, buzzwords, sparkles, mascots, or decorative clutter.
6. **Typographic legibility**: Every label is accurately spelled, uncropped, non-overlapping, and razor-sharp at presentation scale.
