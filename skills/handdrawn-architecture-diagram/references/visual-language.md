# Visual Language — Exhibition-Grade Code-Native Architecture Design (v3)

Design system for producing architecture diagrams that feel like **German architectural cutaway plates, Dieter Rams / Teenage Engineering technical manuals, and Stripe/Linear interactive engineering exhibits**—never flat PowerPoint or Visio flowcharts.

## 1. Four Signature Visual Styles

Choose the style that matches the product's identity and audience:

### Style A: `German Architectural Cutaway` (Default for Layered / Desktop / DevTools)
- **Atmosphere**: Mies van der Rohe / HfG Ulm / Braun precision—sunlit gallery white `#FFFFFF` and etched dot-matrix vellum `#FAFAFA`.
- **Spatial Form**: 2.5D isometric/axonometric floating translucent planes (`rotateX(52deg) rotateZ(-30deg)` or crisp isometric SVG projection) with `1px` tectonic steel hairlines, crisp corner ticks, and hairline leader lines pointing to clean horizontal callouts.
- **Color Budget (90/10)**: `#FFFFFF` / `#FAFAFA` paper + `#0D0E11` technical ink + **Cobalt `#014FC1`** (primary architectural spine & active signal pulses) + **Emerald `#059669`** (verified local boundary) + **Vermilion `#EA580C`** (external perimeter / opt-in boundary).

### Style B: `Monograph Ink & Hatch` (For Static READMEs, RFCs & Technical Books)
- **Atmosphere**: Stripe Press / O'Reilly classic monograph plate on warm cotton paper `#FBF9F4`.
- **Spatial Form**: Asymmetric golden-ratio 2D editorial plate with zero-dependency double-pass hand-inked SVG strokes, `45deg` diagonal cross-hatch (`///`) offset shadows, and open left-rail structural brackets.
- **Color Budget (90/10)**: `#FBF9F4` warm cotton + `#18181B` charcoal pigment liner + pure white `#FFFFFF` elevated cards + **1 focal ink accent** (`#014FC1` or `#D9480F`).

### Style C: `Kinetic Signal-Flow Schematic` (For Pipelines, AI Agents & Security Gateways)
- **Atmosphere**: Teenage Engineering technical manual meets Swiss transit diagram.
- **Spatial Form**: Open dot-grid canvas with weighted Bezier/orthogonal signal buses, optical aperture gates (pass vs. reject), and animated directional data pulses traveling along active routes.
- **Color Budget**: Crisp light vellum (`#F8F9FA`) or calibrated architectural dark (`#0F1115` ONLY when explicitly requested for dark-mode docs) with high-contrast semantic rails.

### Style D: `Three.js Architectural Glass Stack` (For Launches, Hero Embeds & Live Demos)
- **Atmosphere**: Interactive 3D frosted architectural glass slabs floating over a subtle drafting grid.
- **Spatial Form**: Orbit-controlled 3D WebGL scene with physical layer separation (Explode/Stack animation), luminous edge bevels, and 3D glowing signal particles—paired with **crisp HTML/CSS HUD overlays** for all labels so typography never blurs.

## 2. Why Flat Box Grids Look Amateur (And How v3 Eliminates Them)

| Amateur / Visio Anti-Pattern | v3 Exhibition-Grade Fix |
| --- | --- |
| 16 identical rectangles stacked in 4 flat rows | **2.5D Exploded Architectural Planes** or **Asymmetric Topology** with dramatic scale contrast |
| 4 layers of nested colored boxes | **Zero nested layer boxes** — use Z-axis elevation, open left-rail labels, or hairline leader lines |
| 4 muddy pastels (`#EEF1F8`, `#EAF3EE`, `#FBF1E8`, `#F2EFF9`) | **90/10 Ink-to-Accent Discipline** — crisp white planes + deep ink + 1 primary focal accent |
| Tangled black wires crossing behind boxes | **Dedicated Bus Channels + Flow Scenario Selector** (highlight 1 real call chain at a time with living pulses) |
| 7 library names crammed into one tiny card | **Name + 3–5 word role on the diagram**; full crate/module paths & stack live in the click-to-inspect drawer |
| Top-right boxed `LEGEND` + underlined Arial title | **Editorial Masthead + Single-Line Bottom Legend Rail + Numbered Marginalia (`① ② ③`)** |

## 3. Spatial & Typographic Discipline

- **Typography**: `Plus Jakarta Sans` (display titles & plane headers), `Inter` (`cv02/cv03/cv04/cv11` body & module labels), `JetBrains Mono` (protocols, ports, endpoints, architectural scale ticks).
- **Size Ladder**: `Title (26–32px) > Plane/Zone Header (12–13px mono) > Module Title (13–14px semibold) > Module Role (11–12px muted)`.
- **Generous Negative Space**: Minimum `8%` outer breathing room; never let a diagram feel packed edge-to-edge.
- **Interactive Flow Tracing (Mandatory for R2 / R3 / R4)**:
  - Always include **3–5 real architectural flow scenarios** (e.g., *All Flows*, *Local Search*, *External Protocol*, *Publishing Pipeline*, *Opt-in Cloud*) so viewers can watch real data move through the system rather than staring at a static spiderweb.
  - Always include an **Explode / Elevation Toggle** (for 2.5D/3D) or **Inspector Drawer** so the canvas stays clean while deep technical details remain one click away.

## 4. Technical Execution Rules (Model-Agnostic)

- **Zero fragile CDN assumptions**: Prefer pure SVG/HTML/CSS 3D (and inline deterministic hand-inked SVG math if organic strokes are needed) so diagrams render identically offline, in sandboxed iframes, and across every browser.
- **Three.js / WebGL**: Load pinned `three.min.js` (`r128+`) only when Renderer R4 is chosen, and always provide an automatic fallback or HTML HUD overlay for labels.
- **Exportability**: When building R1/R2 SVG plates, provide a 1-click `Export SVG` button; when building R3/R4 interactive scenes, provide clean view presets (Exploded / Flat / Top-Down) and keyboard/pointer controls.
