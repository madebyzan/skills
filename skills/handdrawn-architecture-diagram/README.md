# Hand-Drawn Architecture Diagram (`Typed JSON IR → SVG`)

Generate principal-grade, hand-drawn software architecture diagrams using **pure text LLMs**—no image-generation models required.

## Why Typed JSON IR?

- **100% deterministic & source-grounded**: Every layer, component, port, protocol, and security invariant comes from structured JSON (`archify.architecture.ir/v3`).
- **Two built-in visual editions**:
  - **Pure-White Whiteboard** (`#ffffff` default, double-pass organic ink, diagonal chisel-marker hachure accents, warm title highlighter).
  - **Editorial Watercolor** (`#f5efe4` cold-press paper with restrained mineral washes).
- **Professional layered layout**: Top-to-bottom abstraction layers inside the Host Boundary, orthogonal External Trust Boundaries on the right, dedicated non-crossing routing corridors, and zero-flicker interactive inspection + SVG / 2× PNG export.

## Quick Start

1. Follow `SKILL.md` and `references/ir-schema.md` to emit an `archify.architecture.ir/v3` JSON object from your codebase.
2. Replace `ARCHITECTURE_IR` inside `templates/ir-handdrawn-renderer.html` with your JSON.
3. Open the HTML file in any browser to inspect, switch between Whiteboard and Watercolor, highlight security invariants, copy the JSON IR, or export SVG / 2× PNG.
