# Visual Language — Publication-Grade Hand-Inked Architecture Diagrams (v2)

Design system specification for producing calm, razor-sharp, monograph-grade hand-inked architecture diagrams—eliminating the "Visio flowchart with a beige filter" uncanny valley.

## 1. Aesthetic North Star

Aim for the tactile authority of **Stripe Press technical plates, German architectural drafting monographs, and senior systems-architect ink notebooks**:

- **90% Paper & Ink, 10% Intentional Accent**: High figure-ground contrast using warm cotton paper or architectural vellum, crisp deep-charcoal ink, pure white elevated component plates, and fine cross-hatching (`///`) for structural weight.
- **No Uncanny Valley**: Never combine stiff, equal-height PowerPoint rectangles with muddy pastel fills and call it "hand-drawn." Either commit to **crisp hand-inked vector drafting** (Engine A) or **genuine editorial pen-and-wash illustration** (Engine B).

## 2. Three Curated Design Presets

Choose the preset that best matches the target product and document context instead of defaulting to one washed-out pastel palette:

### Preset 1: `Monograph Ink` (Default — Technical Book / README / RFC)
- **Paper Ground**: Warm Ivory Cotton `#FBF9F4` (ultra-subtle grain)
- **Primary Ink**: Deep Charcoal `#18181B` (borders, titles, L1 core accents)
- **Secondary Ink**: Graphite `#52525B` (responsibilities, edge verbs)
- **Elevated Node Fill**: Pure White `#FFFFFF` with `2px` offset architectural ink/hatch shadow
- **Primary Focal Accent (10% budget)**: Anodized Cobalt `#014FC1` (or Architectural Vermilion `#D9480F`) — used strictly for the primary data/control spine and focal callouts
- **Boundary / Security Accent (optional)**: Emerald `#059669` (verified/local) or Vermilion `#D9480F` (trust boundary / external gate)

### Preset 2: `Architectural Blueprint` (Systems Boundary / Security / Modern DevTools)
- **Paper Ground**: Architectural Dot-Matrix Vellum `#FAFAFA` (`1px` subtle `rgba(13,14,17,0.09)` grid at `20px` pitch)
- **Primary Ink**: Technical Drafting Ink `#0D0E11`
- **Structural Accent**: Prussian Cobalt `#014FC1`
- **Boundary / Alert Accent**: Vermilion `#EA580C`
- **Character**: Precision `1px` tectonic hairlines, hairline crosshair registration ticks (`+`) at major junctions, subtle double-pass ink emphasis on core containers, architectural title block.

### Preset 3: `Editorial Sketch` (Talks / Blog Posts / Concept Narratives)
- **Paper Ground**: Warm Cotton `#F7F4EC`
- **Primary Ink**: Deep Navy Ink `#1E293B`
- **Wash Discipline**: Pure white `#FFFFFF` ink-bordered cards floating over **at most 2** ultra-light, borderless translucent wash zones (`#EEF2FA` indigo wash for core, `#FAF0E6` terracotta wash for external boundary)—never 4 competing pastel boxes.

## 3. The 5 Anti-Visio Layout Laws

1. **Max 2 Levels of Enclosure (Kill Box-in-Box Nesting)**
   - Never stack `Outer Frame -> Dashed System Box -> Colored Layer Box -> Colored Node Box`.
   - Express horizontal layers using **open left-rail vertical titles**, **thin horizontal datum dividers (`1px` dashed/solid)**, or **open architectural brackets (`[ ... ]`)**—reserving closed ink boxes strictly for active components and data stores.

2. **3-Tier Visual Weight Hierarchy**
   - **L1 — Core Engine / Kernel**: Stronger visual gravity—solid `#18181B` dark-ink top header strip (`3px`–`4px`), fine diagonal cross-hatching (`///`) strip, or slightly heavier `1.8px` hand-inked border.
   - **L2 — Standard Services / UI Modules**: Pure white `#FFFFFF` fill, crisp `1.25px` ink border, subtle `3px` offset ink-hatch shadow so nodes lift cleanly off the paper.
   - **L3 — External / Opt-in / Async Services**: Unfilled (transparent paper ground) with `1.25px` dashed graphite border (`#52525B`) so they visually recede behind the core system.

3. **Node Conciseness + 1-Bit Micro-Schematics**
   - Keep every node to **Component Name + 3–5 word role** (e.g., `SQLite & FTS5` / `Spaces, graph & publishing`). Never cram 7 library names into one box.
   - Pair key architectural landmarks with minimalist **1-bit technical pen micro-diagrams** (e.g., a 3-node mini canvas, cylinder stack, keyhole lock for `0600` vault, audio waveform for local ASR)—never cheesy clipart, 3D icons, or glowing brains.

4. **Architectural Title Block + Bottom Legend Rail (Ban Corner Legend Boxes)**
   - Top-left: Editorial display title (no heavy underline) + subtle monospace/sans architectural subtitle (e.g., `System Topology · Local-First Desktop Architecture`).
   - Bottom strip: Single-line hairline legend rail (`Solid: Local sync`, `Dashed: Opt-in network`, `Double rail: IPC bus`) integrated cleanly into the lower datum line—never a floating rectangle in the top-right corner.

5. **Marginalia Annotations Instead of Bloated Arrow Labels**
   - Keep edge labels to 1–2 crisp words (`OAuth 2.1`, `ACP`, `CDP`, `IPC`).
   - Place architectural rationale (e.g., `① Embeddings remain strictly local; zero cloud fallback`) as numbered marginalia notes in open margin space.

## 4. Canvas Ratios, Spatial Budget & Connectors

| Layout Need | Recommended Ratio | Notes |
| --- | --- | --- |
| Standard system overview / layered core + right rail | `16:9` (default) | Fits READMEs, docs, and slides cleanly |
| Long multi-stage pipeline (5+ stages) | `2:1` | Prevents horizontal cramping |
| Deep vertical architecture | `3:2` or `4:3` | Breathing room for stacked layers |

- **Outer margin**: `6–10%` open breathing room on all four sides.
- **Orthogonal routing**: Strictly horizontal and vertical paths with subtle `4px`–`6px` corner fillets; use clean bus rails when 3+ modules share a layer boundary (e.g., `Tauri IPC` double-rail bus).
- **Line semantics**:
  - `Solid ink (#18181B / #014FC1)` = Local synchronous call or primary data flow.
  - `Dashed graphite (#52525B)` = Async, optional, or external opt-in network call.
  - `Double hairline rail` = Cross-process IPC / message bus.

## 5. Hand-Inked Vector Craft (Engine A — Rough.js / SVG)

When rendering via **Engine A (HTML/SVG + Rough.js)** for deterministic accuracy:
- Use `roughjs` (`roughness: 0.7–1.1`, `bowing: 0.6`, `strokeWidth: 1.35`) or subtle dual-pass SVG paths on boxes, brackets, and cylinders—**never** distort `<text>` elements.
- Add crisp SVG `<pattern>` diagonal cross-hatching (`45deg`, `4px` spacing, `rgba(24,24,27,0.08)`) for offset shadows and L1 structural emphasis.
- Define clean `<marker>` arrowheads so every connector lands flush on node boundaries with zero overlap.

## 6. Visual Acceptance Test (3-Second Scan)

Zoom out to actual viewing size:
1. **0–2s**: Immediately distinguish **Core System (high-contrast L1/L2)** vs. **External / Opt-in Boundary (receded L3 dashed)** and primary flow spine.
2. **2–5s**: Read every layer band without tracing through nested boxes.
3. **5–8s**: Confirm every arrow origin, destination, and 1–2 word label is unambiguous.
