# Prompt Library — Copy-Ready Prompts for Architecture Diagrams

Always extract and verify the architecture facts first (`references/architecture-method.md`). **Never paste a raw long-form document directly into an image model**—populate a clean node, edge, and boundary list first.

## A. Master Generation Prompt (General Purpose)

```text
Transform the verified system specification below into a rigorous, publication-grade software / data / AI architecture diagram. This is an engineering diagram, not a marketing poster, KPI dashboard, or conceptual illustration.

[ARCHITECTURE SPECIFICATION]
Diagram Title: {Diagram Title}
System Boundary: {What is inside vs. outside the system}
External Inputs: {Upstream data sources / actors / external systems}
Primary Flow: {Ordered stages, layers, or services with concise 1-line responsibilities}
Key Branches & Fallbacks: {Conditional forks, merges, and failure paths; write "None" if linear}
Shared Supporting Capabilities: {Model services, storage, orchestration, caching, retries — only items explicitly stated in source}
Outputs: {Downstream artifacts / systems / consumers}
Terminology Lock (preserve verbatim): {Exact technical terms, protocol names, or model names}
Label Language: {English / Bilingual / Target language}

[LAYOUT & TOPOLOGY]
Use a clear {left-to-right pipeline / top-to-bottom layered / modular service topology / event-driven / dual-track RAG} layout on a {16:9 / 2:1 / 3:2} canvas. Place external inputs on the left (or top), the primary system in the center (65-75% of canvas), outputs on the right (or bottom), and shared supporting capabilities in a clean band below or beside the main flow (15-25%). Maintain 8-12% outer margins. Visually distinguish system boundaries, stage containers, processing nodes, data stores, decisions, and data artifacts. Follow the exact arrow directions and relation labels provided—do not invent extra edges.

[VISUAL DIRECTION]
Refined hand-illustrated technical book diagram drawn with a fine-nib dark-ink pigment liner and restrained watercolor washes on warm ivory cotton paper (#F7F4EC) with ultra-subtle paper grain. Primary ink and text in deep navy (#202A43), connectors in ink slate (#52618F), and at most 3-4 muted group washes (indigo #EEF1F8, sage green #EAF3EE, terracotta #FBF1E8, dusty lavender #F2EFF9). Delicate natural hand-drawn line variation paired with strict editorial grid alignment, consistent thin-line icons, orthogonal connectors, and crisp arrowheads. Calm, tactile, rational, and understated.

[TYPOGRAPHY & LABELING]
Every label must be accurately spelled, crisp, uncropped, and legible at presentation size. Title reads only "{Diagram Title}". Each node contains only its concise component name plus at most one short responsibility line. Use clean sans-serif typography for all node and edge labels; never sacrifice legibility for cursive handwriting.

[STRICT PROHIBITIONS]
Do not display counts, percentages, latencies, QPS, compression ratios, KPIs, or benchmark metrics. Do not add slogans, value propositions, conclusion banners, or filler copy. Do not invent components, databases, queues, gateways, cloud logos, or connections absent from the specification. Do not use neon glows, luminous blue-purple gradients, glassmorphism, 3D cards, metallic effects, robot mascots, glowing brains, emojis, stock photos, sparkles, stars, light beams, childish doodles, or messy whiteboard styling.
```

## B. Compact Style Booster

Append this block to any architecture prompt when an image model responds best to dense visual direction tokens:

```text
Visual direction: refined hand-illustrated technical book diagram on warm ivory paper (#F7F4EC), ultra-subtle cold-press paper grain, fine dark-ink outlines (#202A43), restrained flat watercolor washes in muted indigo, sage green, terracotta, and dusty lavender. Disciplined editorial grid, generous negative space (8-12% margins), consistent thin-line functional icons, clean orthogonal connectors (#52618F), and unambiguous arrowheads. Delicate organic pen character with highly controlled geometry and professional information design—handcrafted, never childish, never a glossy AI infographic.
```

## C. Negative Constraints Block

Use in negative-prompt fields or as a closing constraint section:

```text
No glossy AI infographic, no neon glow, no luminous gradients, no glassmorphism, no 3D UI cards, no metallic textures, no cyberpunk, no holograms, no heavy drop shadows, no random decorative lines, no stars or sparkles, no robot mascots, no glowing brains, no emoji, no stock photos, no childish doodles, no messy whiteboard, no fake vendor logos, no invented infrastructure, no invented metrics or KPIs, no marketing slogans, no duplicated nodes, no crossing arrows, no unreadable micro-text, no garbled letters or CJK characters, no cropped labels.
```

## D. Spec-First Extraction Prompt (For Complex Systems)

Run this before generating an image whenever the source document is dense, ambiguous, or exceeds ~15 components:

```text
Do not generate an image yet. First extract a verified Architecture Diagram Specification from the source material containing:
1. System boundary (included, external actors/sources, explicitly excluded)
2. Recommended topology and reading direction
3. Primary stages/layers and core nodes (Component Name + 1-line responsibility + evidence status)
4. Explicit branches, merges, and failure fallbacks
5. Shared supporting capabilities (only those explicitly named in source)
6. Complete edge list (From -> To | Relation Type | Label | Evidence)
7. Open questions / unstated details that must not be assumed
8. Scope split: "Overview Diagram (must show)" vs. "Detail Sub-Diagrams (defer)"

Do not invent missing infrastructure, protocols, or metrics. Wait for confirmation before rendering.
```

## E. Two-Stage Base-Only Prompt (For High-Density or CJK-Heavy Diagrams)

Use when rendering a clean paper-and-ink visual backdrop that will receive deterministic SVG/HTML text and connector overlays:

```text
Create a clean, text-free, warm ivory cotton paper (#F7F4EC) editorial diagram backdrop (16:9) with ultra-subtle paper fiber texture, generous 10% outer margins, and a light hand-inked architectural frame layout in muted navy (#202A43) and soft watercolor washes (indigo #EEF1F8, sage #EAF3EE, terracotta #FBF1E8, lavender #F2EFF9). Include subtle fine-line hand-drawn container zones for a 4-stage horizontal flow above a compact supporting band. Do not render any text, letters, numbers, arrowheads, or complex icons—leave all label zones clean and open for vector typography overlay.
```

## F. Post-Generation Technical & Visual Audit Prompt

Run this against every generated diagram alongside the original source material:

```text
Act as a principal software architect and technical illustration editor. Audit this architecture diagram strictly against the source specification:

1. [P0 - Hallucination Check] Are there any components, databases, queues, gateways, protocols, cloud logos, or connections not present in the source?
2. [P0 - Completeness Check] Were any real stages, conditional branches, merges, or failure fallbacks omitted or flattened?
3. [P0 - Edge Integrity] Is every arrow's origin, destination, direction, and relation type (data flow vs. sync call vs. async event vs. dependency) accurate?
4. [P1 - Information Hygiene] Did any unrequested metrics, counts, KPIs, buzzwords, or promotional banners leak into the diagram?
5. [P2 - Typography & Layout] Are any labels misspelled, garbled, duplicated, truncated, overlapped by connectors, or too small to read at slide size?

List all defects grouped by P0 / P1 / P2 with exact fixes first. Never sacrifice technical accuracy for visual simplicity.
```

## G. Filled End-to-End Example Prompt

See `examples/support-qa-pipeline.md` for the full extraction brief behind this prompt:

```text
Draw a rigorous, publication-grade engineering architecture diagram titled "Support Transcript QA & RAG Pipeline". Show architecture only—no counts, percentages, latencies, benchmark numbers, or promotional copy.

[ARCHITECTURE]
External Inputs (left): Support Call Recordings; ASR Transcripts.
Primary Processing Pipeline (center, 4 ordered stages from left to right):
1. QA Extraction & Cleaning: Pre-Filter (drop non-substantive calls) -> LLM QA Extractor (extract per-call QA) -> Transcript Normalizer (ASR noise cleanup, case generalization, intra-call contradiction fix).
2. Semantic Deduplication: Normalized Exact Dedup -> Question Embedding -> Similarity Clustering (cosine + Union-Find) -> Tiered Adjudication branch (High-Confidence Rule Auto-Merge path vs. LLM Semantic Adjudication path) -> Final Exact Dedup.
3. Conflict Resolution: Corpus Evidence Retrieval -> LLM Evidence-Based Adjudication (preserve conditional coexisting facts; select supported majority facts; discard unsupported contradictions).
4. Fact Audit: Critical Entity Verification; URL Verification; Phone Number Verification.
Outputs (right): Curated QA Knowledge Base; RAG Retrieval Index.
Shared Supporting Layer (bottom band): Model Services (LLM, Embedding Model); Data Storage (Raw Corpus, Intermediate Artifacts, Vector Index, Curated Knowledge); Engineering Capabilities (Task Orchestration, Checkpoint & Resume, Cache Reuse, Retry Handling).

[LAYOUT & VISUAL DIRECTION]
16:9 canvas, 10% outer margins. Place External Inputs outside the main boundary on the left, the 4 stages inside a clean central pipeline container (70% of canvas), Outputs on the right, and the Shared Supporting Layer below (20% of canvas) connected via minimal, non-crossing dependency links. Keep the Tiered Adjudication fork visibly branched inside Stage 2. Distinguish external inputs, stage containers, processing steps, data stores, and output artifacts visually.

Refined hand-illustrated technical book diagram on warm ivory paper (#F7F4EC) with subtle grain, fine dark-ink outlines (#202A43), ink-slate orthogonal connectors (#52618F), and restrained watercolor washes (muted indigo, sage green, terracotta, dusty lavender). Crisp sans-serif node labels, consistent thin-line icons, zero crossing arrows.

[STRICT PROHIBITIONS]
Do not include any call counts, QA totals, vector dimensions, cluster sizes, durations, or KPIs. Do not invent specific database products, vector DB vendors, message queues, cloud providers, API gateways, or deployment nodes. No neon glow, gradients, 3D cards, robot mascots, emojis, or childish doodles.
```
