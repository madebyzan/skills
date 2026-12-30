# Prompt Library — Code-Native Architecture Renderers (v3)

Always extract and verify the architecture facts first (`references/architecture-method.md`).
Select the prompt matching your chosen **Code-Native Renderer (R1–R4)** so **any LLM** (with or without image generation) can build an exhibition-grade diagram.

---

## A. Renderer R3 Prompt — 2.5D German Architectural Exploded Stack (Default for Layered Systems)

```text
Build a self-contained, exhibition-grade 2.5D Architectural Exploded Stack diagram in HTML + CSS 3D + Precision SVG for "{System Name}".

[VERIFIED ARCHITECTURE]
System Boundary: {Inside vs. Outside}
Architectural Planes (Top to Bottom — max 4 planes, each node = Name + 3–5 word role, plus exact code path for the inspector):
- Plane IV (Presentation): {nodes}
- Plane III (Core Engine — L1 focal spine): {nodes}
- Plane II (Local Runtimes / Workers): {nodes}
- Plane I (Persistence Foundation): {nodes}
Perimeter / External Docks (Right side, outside local boundary): {external protocols & opt-in services}
Interactive Flow Scenarios (3–5 verified end-to-end paths):
{List exact node-to-node call chains and protocol labels}

[EXHIBITION VISUAL CRAFT — GERMAN ARCHITECTURAL CUTAWAY]
1. Sunlit gallery-white (#FFFFFF) and etched dot-matrix vellum (#FAFAFA) backdrop with crisp technical ink (#0D0E11), anodized cobalt (#014FC1) primary spine, emerald (#059669) local trust indicators, and vermilion (#EA580C) external boundary accents.
2. Render the 4 system layers as floating translucent architectural planes in true 2.5D isometric/axonometric perspective with hairline structural mullions, crisp elevation index ticks (Z-axis scale), and subtle depth shadows—ZERO flat box-in-box nesting.
3. Include interactive controls:
   - View mode toggle: "2.5D Exploded Cutaway" vs. "2D Technical Elevation"
   - Layer spread slider to physically separate or compress the floating architectural planes
   - Flow Scenario pills (All Flows + 3–4 concrete end-to-end traces) that dim unrelated nodes and animate directional signal pulses along the exact verified route
   - Click any module or plane to inspect its exact repo path, responsibility, and invariants in a clean architectural side drawer (keep the main canvas clutter-free!)
4. Top-left editorial masthead (title + mono topology subtitle, no underline). Bottom single-line hairline legend rail + numbered marginalia (① ② ③). Never use a top-right boxed LEGEND.
5. Zero external JS dependencies (pure HTML + CSS + SVG + Tailwind) so it renders reliably offline and in any browser sandbox.
```

---

## B. Renderer R4 Prompt — Three.js / WebGL Interactive 3D Architecture Sandbox

```text
Build a self-contained interactive 3D architecture visualization using Three.js (r128) + crisp HTML HUD overlays for "{System Name}".

[VERIFIED ARCHITECTURE]
{Paste verified planes/nodes/edges/flow scenarios}

[3D ARCHITECTURAL CRAFT]
1. Light gallery studio lighting (soft ambient + directional key light + subtle floor grid on #FAFAFA), frosted architectural glass planes for each system layer, crisp metallic/cobalt structural spines for the core engine, and dashed perimeter docks for external/opt-in services.
2. Smooth pointer drag-to-orbit camera, scroll zoom, "Explode / Stack" toggle, camera angle presets (Isometric / Front Elevation / Top-Down), and Flow Scenario buttons that launch glowing 3D signal pulses along verified call trajectories.
3. Render all node titles and technical annotations via projected crisp HTML/CSS HUD overlays (never blurry WebGL canvas textures). Clicking any 3D node opens a clean architectural inspector card.
```

---

## C. Renderer R1/R2 Prompt — Precision Editorial SVG / Signal-Flow Schematic

```text
Build a self-contained HTML + Precision SVG architecture diagram for "{System Name}" using the "{Monograph Ink / Kinetic Signal-Flow}" style.

[VERIFIED ARCHITECTURE]
{Paste verified topology, nodes (Name + 3–5 word role), and exact edge list}

[CRAFT RULES]
1. Zero external JS dependencies (inline deterministic double-pass hand-inked SVG math if Monograph Ink is chosen; razor-sharp SVG text always).
2. 90/10 monochrome-to-accent contrast: 90% warm cotton/vellum + deep charcoal ink + pure white elevated cards with 45-degree diagonal cross-hatch shadows; 10% single focal accent strictly on the primary spine/boundary.
3. Max 2 levels of box enclosure (use open left-rail labels and hairline dividers instead of nested colored boxes).
4. Include click-to-trace path highlighting, 1-bit technical pen micro-icons, bottom hairline legend rail + marginalia (① ② ③), and a working 1-click "Export SVG" button.
```

---

## D. Optional Renderer R5 Prompt — Compact Editorial Raster Plate (5–8 Hero Nodes Only)

Use **only** when image generation is available and the diagram has `<= 8` hero concepts:

```text
Create a publication-grade technical monograph architecture plate titled "{Diagram Title}" on warm ivory cotton paper (#FBF9F4). 90% deep charcoal fine-nib ink (#18181B) and pure white elevated architectural plates with crisp diagonal cross-hatched shadows; use ONLY ONE primary accent ({Cobalt #014FC1 / Vermilion #D9480F}) for the main flow spine. Avoid flat Visio grids: use an architectural axonometric cutaway or asymmetric editorial composition with 1-bit micro-schematics, clean leader lines, zero nested pastel boxes, no top-right legend box, no counts/KPIs, no neon glows, no 3D glossy cards, and exact verified arrows.
```
