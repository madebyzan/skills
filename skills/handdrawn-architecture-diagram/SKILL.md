---
name: handdrawn-architecture-diagram
description: Design and render professional, English-first, hand-drawn software architecture diagrams from a typed JSON IR compiled deterministically into interactive SVG/HTML (zero image-generation models), with high-contrast Light & Dark themes and font-embedded SVG/2× PNG export. Use when the user asks for a hand-drawn, whiteboard, or Excalidraw-style architecture diagram for a codebase, system design, RFC, or README.
---

# Hand-Drawn Software Architecture Diagram

Build engineering-grade, English-first, hand-drawn architecture diagrams by authoring a structured **JSON IR** and compiling it with the deterministic zero-dependency renderer in `templates/ir-handdrawn-renderer.html`.

Do **not** use image-generation models. Every box, boundary, connector, label, and icon must be generated deterministically from the JSON IR so any text LLM can produce, diff, and refine the diagram reliably.

## Core Principles

1. **Ground Every Fact Before Drawing**: Inspect the real repository, docs, or user spec first. Never invent services, ports, protocols, crates, or paths. Explicitly note retired or disabled-by-default paths when relevant.
2. **Evergreen Labels (Avoid Volatile Numbers)**: Keep diagram labels durable across releases—omit volatile release versions (e.g., `v0.6.2`), commit hashes (e.g., `@ d117547`), exact crate/package counts (e.g., `19 Workspace Crates`), or engine counts (e.g., `5× TTS`). Prefer evergreen architectural phrasing such as `Rust Workspace Crates`, `Speech Studio`, and `Multi-Engine TTS` so the diagram does not rot on every release.
3. **English-First Architecture Labels**: Default to crisp, idiomatic English for all diagram titles, layer headers, component names, tech subtitles, and edge pills unless the user explicitly asks for another language.
4. **High-Contrast Light & Dark Dual Themes**:
   - **Light (default)**: Pure `#ffffff` whiteboard canvas (no dot grid), crisp color-coded markers, diagonal hachure accents, and double-pass hand-inked strokes.
   - **Dark (toggle)**: Deep charcoal-slate `#0f141d` canvas with tinted dark card surfaces, luminous high-contrast hand-inked strokes, and matching dark dock/drawer chrome.
5. **Zero-Flicker Interaction**: Hovering a node only lifts the card slightly (`translateY(-2px)`) and shows its soft focus ring—**never** dim sibling nodes or edges on hover. Focus dimming happens only on explicit click or invariant-toggle mode.
6. **Font-Embedded Export Fidelity**: Standalone SVG and 2× PNG exports must inline base64 `@font-face` rules (`Caveat`, `Patrick Hand`, `JetBrains Mono`) into `<svg><defs><style>` so hand-drawn typography never falls back to system fonts when exported.

## Workflow

### Step 1 — Decompose the System into Architectural Layers
Map the real system into a strict **4-tier vertical stack + right-hand external trust column**:
- **Left Main Frame (Primary System / Host)**:
  1. **Presentation / Entry Layer** (UI, CLI, API edge)
  2. **Cross-Process Bus / Gateway** (IPC, RPC, message bus — rendered as a full-width pill bar with `bus: true`)
  3. **Core Runtime / Control Plane** (domain services, policy engine, orchestration)
  4. **Compute / Subprocesses & Local Persistence** (workers, sidecars, databases, vector indexes, secret vaults)
- **Right Column (External Trust Boundaries)**:
  - Group external integrations into 2–3 stacked dashed zones (e.g., Browser/Clients, External Protocols, Optional Cloud / Third-Party APIs).
  - Mark opt-in or off-by-default external egress with `dashed: true` and `tone: "crimson"`.

### Step 2 — Author the JSON IR on the 1680×1020 Coordinate Grid
Follow the exact schema and layout rules in `references/ir-schema.md`:
- **Canvas**: `viewBox="0 0 1680 1020"`.
- **Main Outer Frame**: `x: 28, y: 88, w: 1188, h: 866`.
- **Right Trust Gutter**: `x: 1216..1258` (42px clean routing channel for all cross-boundary edges).
- **External Outer Frame**: `x: 1258, y: 88, w: 394, h: 866`.
- **Dedicated Routing Corridors** (keep cards out of these lanes so arrows never slice through text):
  - **Left Persistence Corridor**: `x ≈ 80` (narrow the middle compute layer to `x: 112` when core services route down to persistence).
  - **Center Security / Control Corridor**: `48–56px` vertical gap between side-by-side compute workers (e.g., `x: 622..672`, routing at `x = 647`).
  - **Horizontal Inter-Layer Channels**: `40–60px` vertical clearance between layers for orthogonal bends and edge pills.
- **Explicit Edge Labels (`pillAt`)**: Every labeled edge **must** set `pillAt: [x, y]` in open whitespace. Edge pills render in a dedicated top SVG pass so they never get crossed by connector lines.
- **Card Text Budgets**:
  - `title`: `<= 32` chars (`Patrick Hand` 15.5px)
  - `tech`: `<= 46` chars (`JetBrains Mono` 10.8px)
  - `sub`: `<= 54` chars (`Patrick Hand` 12.6px)
  - Keep every card to 3 tight lines so nothing clips or wraps.

### Step 3 — Compile with the Renderer Template
1. Copy `templates/ir-handdrawn-renderer.html` as the standalone deliverable HTML.
2. Replace `const ARCHITECTURE_IR = { ... };` with the project's JSON IR (and update `<title>`).
3. Verify the rendered HTML:
   - Zero overlapping cards, labels, or connectors.
   - Zero volatile version numbers, commit hashes, or fragile component counts in visible labels.
   - All nodes have accurate `path` and `desc` for the click-to-inspect drawer.
   - Both **Light** (`#ffffff`) and **Dark** (`#0f141d`) modes have crisp legibility across cards, edges, pills, and legend.
   - **Export SVG** and **Export 2× PNG** preserve `Caveat`, `Patrick Hand`, and `JetBrains Mono` via `buildPortableSvgString()`.

## Reference Files

- `references/ir-schema.md` — Complete JSON IR specification, Light/Dark tone palette, icon catalog, and corridor geometry rules.
- `templates/ir-handdrawn-renderer.html` — Production zero-dependency SVG/HTML compiler with Light/Dark themes, inspector drawer, pan/zoom, and font-embedded SVG/PNG export.
- `examples/knovum-architecture.ir.json` — Complete production reference IR for a local-first Tauri 2 + Rust + Python desktop application.
