# Prompt Library — Publication-Grade Architecture Prompts (v2)

Always extract and verify the architecture facts first (`references/architecture-method.md`).
**Engine Rule**: If the diagram has **> 8 primary nodes** or dense cross-layer routing, use **Engine A (Prompt B — Hand-Inked Vector SVG/HTML)** by default. Use **Engine B (Prompt A — Raster Illustration)** only for compact 5–8 node editorial plates.

---

## A. Master Raster Prompt (Engine B — Compact 5–8 Hero Nodes Only)

```text
Create a publication-grade technical monograph architecture plate titled "{Diagram Title}". This is an architectural engineering illustration in the tradition of Stripe Press and German technical drafting—NOT a PowerPoint flowchart, NOT a Visio diagram, and NOT a glossy AI infographic.

[ARCHITECTURE SPECIFICATION]
Diagram Title: {Diagram Title}
Subtitle: {Concise 4–7 word topology subtitle}
System Boundary: {What is inside vs. outside}
Core Layers / Stages (5–8 hero nodes max; each node = Name + 3–5 word role):
{Structured node list}
External / Opt-in Actors: {Receded dashed nodes outside boundary}
Verified Connectors (exact From -> To, solid local vs. dashed opt-in, 1–2 word label):
{Verified edge list}

[VISUAL DIRECTION — MONOGRAPH INK PRESET]
Warm ivory cotton paper (#FBF9F4) with ultra-subtle cold-press fiber grain. 90% monochrome ink-on-paper: deep charcoal fine-nib pigment liner (#18181B), pure white elevated component cards (#FFFFFF) with crisp 2px diagonal cross-hatched offset shadows, and graphite secondary ink (#52525B). Use ONLY ONE primary focal accent ({Cobalt #014FC1 / Vermilion #D9480F}) strictly on the primary data spine and key boundary highlights—never paint every group a different pastel color.

[ANTI-VISIO LAYOUT RULES]
- Maximum 2 levels of box enclosure: divide layers using open architectural hairline brackets or subtle background bands, NEVER nested colored boxes inside boxes.
- 3-tier visual weight: L1 Core Engine uses a solid dark-ink top accent bar or fine diagonal hatching; L2 active nodes are crisp white ink-bordered cards; L3 external/opt-in services are unfilled dashed graphite outlines.
- Include minimalist 1-bit technical pen micro-schematics inside 2–3 landmark nodes (e.g., tiny cylinder stack, keyhole lock, waveform) to aid instant visual scanning.
- Clean architectural masthead at top-left (no underline). Single-line hairline legend rail at the bottom edge (NEVER a floating boxed LEGEND in the top-right corner).
- Generous 8–10% outer margins, clean orthogonal connectors with crisp arrowheads, zero crossing lines.

[STRICT PROHIBITIONS]
No counts, percentages, latencies, QPS, KPIs, or marketing slogans. No 4-color pastel box grids, no boxed corner legends, no glossy gradients, no neon glows, no 3D cards, no glowing brains, no robot mascots, no emojis, no childish doodles, no invented components or arrows.
```

---

## B. Hand-Inked Vector Spec Prompt (Engine A — Default for > 8 Nodes)

Use this prompt when instructing an agent or developer to build a deterministic, interactive, exportable hand-inked SVG/HTML architecture diagram (e.g., with `Rough.js` + crisp SVG typography):

```text
Build a self-contained, publication-grade Hand-Inked Architecture Diagram in HTML + SVG (using Rough.js for subtle organic pen strokes and cross-hatching, while keeping all SVG/HTML typography razor-sharp).

[ARCHITECTURE SPECIFICATION]
{Paste verified boundaries, nodes (Name + 3–5 word role), and exact edge list}

[DESIGN SYSTEM — MONOGRAPH INK + ARCHITECTURAL BLUEPRINT SWITCHER]
1. Provide a clean top-right preset toggle between "Monograph Ink" (warm cotton paper #FBF9F4, charcoal ink #18181B, cobalt #014FC1 focal spine, diagonal hatch shadows) and "Architectural Blueprint" (dot-matrix vellum #FAFAFA, crisp drafting ink #0D0E11, Prussian cobalt #014FC1, vermilion #EA580C boundary).
2. Enforce all 5 Anti-Visio Laws:
   - Max 2 levels of enclosure: use open left-rail vertical layer titles and hairline horizontal datum dividers instead of nested colored boxes.
   - 3-tier visual weight: L1 Core Engine with dark-ink header bar / fine hatching; L2 Active Modules as pure white cards with 3px diagonal hatch offset shadow; L3 External / Opt-in services as unfilled dashed graphite outlines.
   - 1-bit technical pen micro-icons inside landmark nodes (canvas grid, cylinder DB, keyhole vault, waveform, browser tab).
   - Editorial masthead at top-left (title + subtitle) and a single-line hairline legend rail at the bottom—no floating corner legend box.
   - Numbered marginalia notes (① ② ③) along the right/bottom margin explaining critical architectural invariants.
3. Orthogonal bus routing: every connector must land cleanly on node edges with SVG arrowheads, zero text overlap, and exact directional integrity.
4. Include a working "Export SVG" button and click-to-highlight path tracing so hovering/clicking any component illuminates its upstream and downstream dependencies.
```

---

## C. Negative Constraints Block (For Raster Image Generation)

```text
No Visio flowchart look, no PowerPoint template, no 4-color muddy pastel boxes, no 3-or-4-level nested boxes, no top-right boxed LEGEND widget, no underlined Arial title, no glossy AI infographic, no neon glow, no luminous gradients, no glassmorphism, no 3D UI cards, no metallic textures, no robot mascots, no glowing brains, no emoji, no sparkles, no childish doodles, no invented infrastructure, no invented KPIs or counts, no crossing arrows, no garbled text.
```

---

## D. Post-Generation Technical & Visual Audit Prompt

```text
Act as a principal software architect and editorial information designer. Audit this architecture diagram strictly against the source specification and v2 Visual Language:

1. [P0 — Architecture & Routing] Are any components, stores, or protocols hallucinated? Is every arrow origin, destination, and direction (solid local vs. dashed opt-in) 100% accurate?
2. [P1 — Anti-Visio Hierarchy] Are there more than 2 levels of box nesting? Did muddy multi-pastel fills replace 90/10 ink-to-accent contrast? Do L1/L2/L3 weights clearly separate core vs. active vs. external?
3. [P1 — Information Hygiene] Did any unrequested metrics, counts, slogans, or 7-item library dumps leak into nodes?
4. [P2 — Editorial Craft] Is there a boxed corner LEGEND or underlined header? Are any labels misspelled, cramped, or crossed by connectors?

List defects grouped by P0 / P1 / P2 with exact fixes first.
```
