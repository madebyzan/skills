---
name: handdrawn-architecture-diagram
description: Design and compile professional, English-first, hand-drawn software architecture diagrams from a deterministic Typed JSON IR (archify.architecture.ir/v3) into a zero-dependency interactive SVG/HTML renderer with Pure-White Whiteboard and Editorial Watercolor modes—no image-generation model required.
---

# Hand-Drawn Architecture Diagram (Typed JSON IR → SVG Compiler)

Build principal-grade, hand-drawn software architecture diagrams using **pure text models**—no image-generation model, no hallucinated labels, no jagged fake-sketchy clutter, and zero hover flicker.

## Core Pipeline

1. **Source Grounding (Never Guess)**
   - Inspect the real repository, README, manifests, crates/packages, and security boundaries first.
   - Record exact component names, runtime processes, ports, protocols, storage engines, and security invariants (e.g. credential isolation, opt-in cloud defaults).
2. **Emit Typed JSON IR (`archify.architecture.ir/v3`)**
   - Follow `references/ir-schema.md` strictly.
   - Default to **English** for all architecture labels, layer headers, edge tags, and technical subtitles so hand-lettered fonts (`Caveat`, `Patrick Hand`, `JetBrains Mono`) render cleanly and consistently across platforms.
3. **Compile via the Zero-Dependency Hand-Drawn SVG Renderer**
   - Inject your generated `ARCHITECTURE_IR` into `templates/ir-handdrawn-renderer.html`.
   - The compiler produces a self-contained single-file HTML/SVG viewer with:
     - **Pure-White Whiteboard** (`#ffffff` default, double-pass Excalidraw-grade organic ink, chisel-marker hachure accents, warm highlighter title swipe)
     - **Editorial Watercolor** (`#f5efe4` warm cold-press paper, restrained mineral watercolor washes)
     - **Zero-flicker hover** (card lift + soft ink ring only; never dims the full canvas on hover)
     - **Click-to-inspect source drawer**, **Security Invariant isolation**, **JSON IR viewer/copy**, and **Vector SVG / 2× PNG export**.

## Architectural Layout Laws

1. **Strict Vertical Abstraction Stack (Inside Host Boundary)**
   - Top → Bottom: `1. Presentation / Client` → `IPC / API Bus` → `2. Core Runtime` → `3. Isolated Workers / Subprocesses` → `4. Local Persistence / Data Stores`.
2. **Orthogonal External Trust Boundaries**
   - Place external integrations (`Browser Extensions`, `External Protocols / MCP / ACP`, `Optional Cloud / BYOK`) in a dedicated right-hand column aligned vertically with the exact internal layers they communicate with.
3. **Dedicated Non-Crossing Routing Corridors**
   - Reserve a left gutter for Core → Persistence links, a clean center gap between workers for security-invariant paths (e.g., `Unix 0600` read-only), and a right trust-boundary gutter for cross-boundary arrows.
   - Never route an arrow across a card body or behind a text label; always render edge pill labels in a dedicated top SVG layer after all wire strokes.
4. **Restrained Visual Craft**
   - Pure white `#ffffff` whiteboard background by default; zero SaaS navbars or noisy toolbars; single compact floating bottom dock; generous margins on all 4 sides.

## Bundled Resources

- `references/ir-schema.md` — Full `archify.architecture.ir/v3` schema, corridor rules, and QA checklist.
- `templates/ir-handdrawn-renderer.html` — Production single-file JSON IR → Hand-Drawn SVG compiler (Whiteboard + Watercolor).
- `examples/knovum-architecture.ir.json` — Verified reference IR for `madebyzan/knovum @ d117547`.
