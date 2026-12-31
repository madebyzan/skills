# Hand-Drawn Architecture Diagram Skill

Generate engineering-grade, English-first, hand-drawn software architecture diagrams purely from a **typed JSON IR** compiled deterministically into interactive SVG/HTML — with zero image-generation models.

## Highlights

- **Deterministic JSON IR Pipeline**: Any text LLM can author, diff, and refine the architecture JSON without fighting pixel-generation artifacts or garbled labels.
- **High-Contrast Light & Dark Themes**:
  - **Light (default)**: Pure `#ffffff` whiteboard canvas, crisp color-coded markers, diagonal hachure accents, and double-pass rough strokes.
  - **Dark**: Deep charcoal-slate `#0f141d` canvas with tinted dark card surfaces and luminous high-contrast hand-inked strokes.
- **Professional Layered Layout**: Dedicated `1680×1020` multi-tier host grid, right-hand external trust boundaries, explicit routing corridors, and top-pass floating edge pills.
- **Zero-Flicker Interaction**: Hover lifts cards cleanly without dimming the diagram; click any component to inspect its description, connected flows, and source path.
- **Font-Embedded SVG & 2× PNG Export**: Automatically fetches and base64-inlines `Caveat`, `Patrick Hand`, and `JetBrains Mono` `@font-face` rules into exported SVGs and 2× PNGs so hand-drawn typography stays intact everywhere.

## Directory Layout

- `SKILL.md` — Core workflow, layout rules, and quality checklist.
- `references/ir-schema.md` — JSON IR field reference, Light/Dark tone palette, built-in icons, and corridor geometry.
- `templates/ir-handdrawn-renderer.html` — Ready-to-use zero-dependency HTML/SVG compiler and exporter.
- `examples/knovum-architecture.ir.json` — Complete production reference IR.
