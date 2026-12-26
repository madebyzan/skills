# Visual Language — Refined Hand-drawn Technical Diagram

Design system specification for producing warm, editorial, technical-book-grade hand-drawn architecture diagrams—usable both as art direction for image generation and as exact tokens for SVG/HTML rendering.

## 1. Aesthetic North Star

Aim for the feel of a **plate in a classic technical monograph**, drawn by a senior information designer using a fine-nib pigment liner and restrained watercolor wash on warm cotton paper:

- Tactile warmth with subtle organic line character, paired with disciplined grid geometry.
- Calm, rational, publication-ready information design.
- **Never** a glossy AI tech infographic, cyberpunk neon poster, childish doodle, or chaotic whiteboard sketch.

## 2. Canvas, Aspect Ratio & Spatial Budget

| Layout Need | Recommended Ratio | Notes |
| --- | --- | --- |
| Standard system overview / 3–4 stage pipeline | `16:9` (default) | Fits slides, docs, and READMEs cleanly |
| Long multi-stage pipeline (5+ stages) | `2:1` | Prevents horizontal cramping and micro-text |
| Deep layered or dual-track RAG architecture | `3:2` or `4:3` | Gives vertical breathing room for layers |
| Mobile-first or vertical reading flow | `4:5` or `2:3` | Use only when requested or strictly vertical |

**Spatial allocation**:
- **Outer margin**: 8–12% clear breathing room on all four sides (never bleed boxes to the edge).
- **Primary flow / core system**: 65–75% of the active composition.
- **Shared supporting layer**: 15–25% of the active composition (bottom band or side rail).
- **Negative space**: 10–20% deliberate open paper between groups so boundaries read effortlessly.

**Paper substrate**:
- Base ground: Warm Ivory `#F7F4EC` or Soft Cotton `#FAF8F2`.
- Texture: Ultra-subtle, uniform paper fiber or cold-press grain at very low contrast so it never interferes with small text.
- Avoid stains, creases, coffee rings, heavy vignette, or distressed grunge noise.

## 3. Color Token System

Use **1 primary ink + 1 primary flow accent + at most 3 muted group accents**. Color encodes architectural grouping or boundary semantics—never rainbow decoration or random per-node colors.

| Role | Stroke / Accent | Soft Wash Fill | Usage |
| --- | --- | --- | --- |
| **Paper Ground** | — | `#F7F4EC` / `#FAF8F2` | Canvas backdrop |
| **Primary Ink** | `#202A43` | — | Titles, node names, primary borders, key arrowheads |
| **Secondary Ink** | `#4A5568` | — | Sub-labels, responsibility captions, minor annotations |
| **Connector Ink** | `#52618F` | — | Orthogonal flow lines, call arrows, dependency rails |
| **Primary Flow (Muted Indigo)** | `#6F83C8` | `#EEF1F8` | Core pipeline, primary system container |
| **Group A (Sage Green)** | `#6E9A84` | `#EAF3EE` | Ingestion, governance, normalization, data stores |
| **Group B (Terracotta)** | `#C98A5B` | `#FBF1E8` | Adjudication, validation, auditing, external boundary |
| **Group C (Dusty Lavender)** | `#8B7FB8` | `#F2EFF9` | Cross-cutting support, observability, fallback paths |

## 4. Stroke Hierarchy & Shape Grammar

Strokes should look like a fine-nib technical pen: delicate organic hand-drawn variation, yet always continuous, closed, and geometrically legible.

| Element | Stroke Weight | Style | Shape Guidance |
| --- | --- | --- | --- |
| **Outer System Boundary** | `2.0px` | Dashed or firm ink | Large enclosing container with clear title tab |
| **Stage / Layer Container** | `1.5px` | Solid muted accent | Equal-height containers aligned on a shared baseline |
| **Service / Process Node** | `1.25px` | Solid dark ink | Subtle rounded rectangle (`6–8px` radius), clean internal padding |
| **Data Store / Index** | `1.25px` | Solid ink + wash | Cylinder or stacked storage silhouette |
| **Decision / Branch** | `1.25px` | Solid terracotta/ink | Diamond or compact fork badge with labeled outgoing paths |
| **Data Object / Artifact** | `1.1px` | Light solid or folded corner | Document sheet or compact pill distinct from active services |
| **Connectors & Arrows** | `1.25–1.5px` | Orthogonal paths | Crisp open or filled ink arrowheads; dashed for async/control |

**Routing discipline**:
- Prefer horizontal and vertical (orthogonal) connectors with gentle rounded corners over arbitrary diagonal lines or sweeping arcs.
- Keep group-to-group spacing visibly larger than node-to-node spacing inside a group.
- When multiple inputs or outputs converge on one box, use a small junction/bus line rather than crowding five arrowheads onto one edge.

## 5. Iconography

- Use minimal monochrome or duotone fine-line icons with uniform stroke weight matching the diagram's pen width.
- Icons assist rapid scanning; they never replace clear text labels.
- Stick to stable, abstract technical motifs: document, cylinder/database, filter, cluster/nodes, balance scale, shield/check, layers, gear/orchestrator.
- **Ban**: cartoon robots, glowing brains, 3D icons, emojis, stock photos, or mixed icon styles.
- If an icon does not clarify the component's role, omit it.

## 6. Typography & Multilingual Legibility

- **Title**: Refined hand-lettered or warm editorial serif/humanist display face with clean spacing and no tangled strokes.
- **Nodes, edge labels, and captions**: Crisp, highly legible sans-serif (never messy cursive or scrawled handwriting for body labels).
- **Strict size ladder**: `Diagram Title > Stage / Layer Header > Node Name > Responsibility / Edge Label`.
- **Conciseness**: Short component name + 1 line of responsibility (max 2 short lines). Never shrink text below readable presentation size to cram extra words.
- **Terminology consistency**: Keep exact product, model, and protocol names from the source (e.g., `RAG`, `ASR`, `LLM`, `gRPC`). When rendering non-English or bilingual labels (such as Chinese + English technical terms), prioritize crisp legibility and consistent naming throughout.

## 7. Eliminating "AI Infographic" Artifacts

| Common AI Failure Mode | Editorial Hand-Drawn Fix |
| --- | --- |
| Neon cyan/purple glows and luminous gradients | Warm ivory paper, flat low-saturation watercolor wash, dark ink strokes |
| Glassmorphism, floating 3D cards, heavy drop shadows | Flat ink-on-paper geometry with light tint fills and crisp edges |
| Uniform grid of identical rounded cards | Differentiate boundaries, stages, services, data stores, and external actors |
| Glowing brains, robot mascots, circuit-board clichés | Minimal fine-line functional icons—or clean typography alone |
| Random sparkles, stars, light beams, banner ribbons | Remove completely; return space to structure and breathing room |
| Dense paragraphs squeezed into tiny unreadable boxes | Distill to 1-line responsibilities or split into overview + detail views |
| Sloppy marker doodle with crooked boxes | Retain subtle organic pen texture while enforcing strict grid alignment |

## 8. Two-Stage & SVG Implementation Notes

When rendering programmatically in **SVG/HTML** (Mode 3) for guaranteed typography and connector precision:

- Use a subtle SVG `<filter>` (low-frequency `feTurbulence` + tiny `feDisplacementMap` at `scale="1.2"`–`"1.8"`) on container borders and paths—never on `<text>` elements—to achieve authentic hand-inked edges while keeping typography razor-sharp.
- Layer a faint, low-opacity paper-grain pattern over `#F7F4EC` behind all diagram groups.
- Define reusable `<marker>` arrowheads in `#202A43` and `#52618F` so every connector terminates cleanly at box boundaries without overlapping borders.

## 9. Visual Acceptance Test

Zoom the finished diagram out to its actual slide or document viewing size. Your eye should read the composition in three strict passes:
1. **First glance (0–2s)**: System boundary and primary flow direction.
2. **Second glance (2–6s)**: Stage/layer groupings and key branches.
3. **Third glance (6–10s)**: Individual node responsibilities, edge labels, and supporting layer.

If the first thing you notice is decorative color, heavy texture, or a giant title banner rather than system structure, revise the visual hierarchy.
