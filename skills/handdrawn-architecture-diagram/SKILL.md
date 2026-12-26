---
name: handdrawn-architecture-diagram
description: Create rigorous, publication-grade software, data, and AI architecture diagrams with a refined hand-drawn editorial visual language. Use when turning technical reports, design docs, RFCs, READMEs, workflows, or verbal system descriptions into clear architecture diagrams, auditing existing diagrams against source specs, or generating warm paper-and-ink technical illustrations instead of glossy AI infographics.
---
# Hand-drawn Architecture Diagram

Translate real technical systems into **architecturally accurate, legible, restrained, hand-illustrated diagrams**. Accuracy always governs aesthetics: the visual language exists to clarify boundaries, responsibilities, and flow—never to embellish, invent, or distort engineering facts.

**Priority hierarchy**: `Architecture Accuracy > Relational Legibility > Information Hierarchy > Visual Craft`.

## When to Use

- Turning a design doc, RFC, README, technical report, or verbal walkthrough into an architecture diagram.
- Extracting a structured architecture specification before rendering a complex multi-stage or distributed system.
- Producing warm, technical-book-style hand-drawn diagrams (via image generation, SVG/HTML, or a two-stage hybrid workflow) instead of generic glossy AI infographics.
- Auditing an existing or AI-generated architecture diagram against its source specification for hallucinated components, wrong arrow directions, or visual clutter.

## Reference Routing

Load only the files needed for the current task to keep context focused:

| Task Context | File to Load |
| --- | --- |
| Fact modeling, topology selection, node/edge semantics, complexity budgets, incomplete-source rules, and audit checklist | `references/architecture-method.md` |
| Canvas ratios, warm-paper color tokens, stroke hierarchy, shape grammar, typography, de-AI-ifying fixes, and SVG hybrid craft | `references/visual-language.md` |
| Copy-ready generation prompts, style boosters, negative constraints, spec-first prompts, and post-generation review prompts | `references/prompt-library.md` |
| Structured intake or pre-render specification worksheet | `templates/architecture-brief.md` |
| End-to-end worked example showing source extraction, exclusions, and final prompt | `examples/support-qa-pipeline.md` |

## Operating Modes

Select the mode that fits the system's complexity and the user's delivery needs:

### Mode 1: Direct Diagram Generation (Default)

Use for clear, self-contained systems (typically 6–15 primary nodes):

1. **Extract facts**: Read the full source material and identify system boundaries, nodes, edges, data objects, branches, shared supporting capabilities, and unknowns. Tag every fact internally as `explicit`, `inferred` (safe structural grouping only), or `unknown`.
2. **Choose the right topology**: Match the layout to the actual architecture (pipeline, layered, service topology, event-driven, data platform/RAG, or control/data plane) rather than forcing everything into a left-to-right chain.
3. **Establish hierarchy and layout**: Plan a clean grid with 8–12% outer margins, 65–75% primary flow, 15–25% supporting layer, and orthogonal connectors before rendering.
4. **Render and verify**: Generate the diagram using the visual system in `references/visual-language.md`, then run the **6-Point Verification Gate** against the source material before delivering.

### Mode 2: Spec-First (High-Complexity or High-Stakes Systems)

Use when the system exceeds ~15 primary nodes, mixes offline and online paths, or contains ambiguous source material:

1. Do **not** render immediately. Fill out `templates/architecture-brief.md` first.
2. Partition content into **Overview Diagram (must show)** vs. **Detail Sub-Diagrams (zoom in separately)**.
3. Surface all `unknown` relationships and unstated components as **Open Questions** for user confirmation.
4. Render only after the specification and scope are aligned.

### Mode 3: Editable / Two-Stage Hybrid Delivery

Use when text density is high, labels include CJK or exact technical identifiers, the diagram will be maintained in engineering docs, or image models struggle with typography/routing:

- **Editable-first**: Author a clean, structured SVG (with subtle paper background, warm-ink palette, semantic shapes, and orthogonal routing) or Mermaid/draw.io source so every label and arrow is 100% deterministic.
- **Two-stage raster + vector**: Generate a clean, text-free paper-and-ink visual base (palette, subtle grain, framing), then overlay exact vector boxes, connectors, arrowheads, and typography programmatically. Never ship garbled model-rendered text as final output.

### Mode 4: Technical & Visual Review (Audit)

Use when reviewing an existing or newly generated diagram against a source document:

1. Cross-check every node, edge, label, and boundary against the source material.
2. Classify defects by severity:
   - **P0 (Architecture Defect)**: Hallucinated components/infra, inverted or wrong edge direction, conflated relation types (e.g., dependency drawn as sync call), missing critical branches/fallbacks, or renamed/distorted technical terms.
   - **P1 (Information Design Defect)**: Unreadable flow (>10s to parse main path), leaked unrequested KPIs/marketing copy, overcrowded nodes (>2 lines), or supporting-layer arrows crossing the main flow.
   - **P2 (Visual Craft Defect)**: Inconsistent stroke weights or icon styles, glossy/neon AI artifacts, cramped margins, or cropped/garbled typography.
3. Fix all **P0** structural issues before polishing **P1/P2** visuals.

## Core Rules

1. **Understand before drawing**: Never copy source paragraphs verbatim into boxes. Distill each node to **Component Name + 1-line responsibility** (maximum 2 short lines). Keep 3–6 core nodes per stage in an overview diagram.
2. **Facts only, zero hallucination**: Never invent databases, queues, gateways, cloud providers, protocols, deployment boundaries, or security layers absent from the source. If the source says "vector search," draw "Vector Search"—never invent a specific vendor or product. Omit unstated relations or list them as open questions.
3. **Engineering diagram, not marketing poster**: Exclude counts, percentages, compression ratios, latencies, QPS, success rates, KPI callouts, slogans, and summary banners unless the user explicitly asks to include them.
4. **Distinguish semantics visually**: Never render every entity as an identical rounded card. Visually differentiate system boundaries, stage containers, services/steps, data stores, AI models, decisions, data objects, and external actors.
5. **Distinguish relation types**: Never use one unlabeled line to mean data flow, sync call, async event, control, and dependency simultaneously. Label ambiguous edges with the concrete data object, verb, or condition.
6. **Hand-drawn yet disciplined**: Aim for a senior technical illustrator working with a fine-nib pigment liner and restrained watercolor wash on warm ivory paper—never a childish doodle, messy whiteboard, or glowing neon AI infographic.
7. **Legibility over decoration**: Connectors must never cross text, icons, or cards. Preserve generous negative space. If a diagram gets crowded, split it into an overview plus detail views instead of shrinking font sizes.

## Default Delivery Contract

Unless the user asks for an image only (in which case keep accompanying prose minimal) or specifically requests an editable source file:

1. Deliver the **verified architecture diagram** (image and/or editable SVG/source).
2. Add a **brief reading guide** (2–4 sentences covering reading direction, main layers, and key branches—no promotional copy).
3. List **Open Questions / Unspecified Details** for any ambiguous relationships that were intentionally left unassumed.

## 6-Point Verification Gate

Before delivering any diagram, verify all six gates:

1. **Source-traceable**: Every component, store, model, and connector traces directly to the source with zero invented infrastructure.
2. **Directional integrity**: The primary path reads clearly from entry to exit within 5–10 seconds, and every arrowhead direction is verified.
3. **Semantic clarity**: Data flow, sync calls, async events, control flow, and dependencies are clearly distinguished; data objects are not confused with services.
4. **Branch completeness**: Real conditional branches, merges, and failure fallbacks are preserved rather than flattened into a fake linear chain.
5. **Zero noise**: No unrequested metrics, KPIs, buzzwords ("enterprise-grade", "end-to-end closed loop", "AI-powered"), sparkles, mascots, or decorative filler.
6. **Typographic & visual legibility**: All labels (including exact product/model names and any CJK text) are accurately spelled, uncropped, non-overlapping, and readable at the target display size.

## Gotchas

- **Never trust a pretty render**: Image generation models frequently duplicate nodes, flip arrows, garble text (especially CJK or camelCase identifiers), and hallucinate familiar cloud icons. Always audit the rendered image pixel-by-pixel against your extracted spec.
- **Do not flatten non-linear architectures into a pipeline**: Event-driven systems, RAG platforms (offline indexing vs. online query), and control/data plane architectures break semantically if forced into a single left-to-right chain.
- **Do not turn the supporting layer into arrow spaghetti**: Only place genuinely shared cross-cutting capabilities (e.g., model services, shared storage, orchestration) in the supporting layer, and connect them via clean, minimal dependency links or subtle scoped badges rather than dozens of crossing arrows.
- **Do not leak report metrics into architecture nodes**: Technical reports often pair component descriptions with benchmark numbers (e.g., "1024-dim", "98.4% precision", "42ms"). Strip those metrics from overview architecture diagrams unless explicitly requested.
- **Do not sacrifice readability for handwriting**: A subtle handwritten feel is acceptable for the main title, but node labels, edge annotations, and technical terms must use clean, legible sans-serif typography.
