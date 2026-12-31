# Architecture JSON IR Reference

The deterministic renderer (`templates/ir-handdrawn-renderer.html`) consumes a single JSON object (`ARCHITECTURE_IR`) and compiles it into a hand-inked `1680×1020` interactive SVG with synchronized **Light** (`#ffffff`) and **Dark** (`#0f141d`) themes.

## Top-Level Structure

```json
{
  "meta": {
    "title": "System Architecture",
    "subtitle": "v1.0 · Runtime Stack · Source Baseline",
    "repoBase": "https://github.com/org/repo/tree/main/",
    "exportPrefix": "system-architecture",
    "securityButtonLabel": "Security Invariant"
  },
  "legend": [
    { "label": "Local IPC / Data Flow", "tone": "indigo", "width": 2.2 },
    { "label": "Optional Cloud (Off by Default)", "tone": "crimson", "width": 2.0, "dashed": true },
    { "label": "Security Invariant", "tone": "crimson", "width": 2.6, "emphasis": true }
  ],
  "boundaries": [],
  "nodes": [],
  "edges": []
}
```

### `meta` Fields
- `title` (string, required): Display title rendered in `Caveat` (40px) centered at `(840, 48)`.
- `subtitle` (string, required): Single-line metadata subtitle in `JetBrains Mono` (12px) centered at `(840, 74)`.
- `repoBase` (string, optional): Base URL prepended to each node's `path` in the click-to-inspect drawer. Omit for non-repo architectures.
- `exportPrefix` (string, optional): Filename prefix for downloaded `.svg` and `-2x.png` files (defaults to slugified `title`).
- `securityButtonLabel` (string, optional): Label for the security-invariant focus button in the bottom dock. Shown automatically only when at least one node or edge sets `security: true`.

### `legend` Items
Theme-aware footer legend entries rendered centered at `y: 976`.

| Field | Type | Description |
| --- | --- | --- |
| `label` | string | Legend text. |
| `tone` | string | Tone token (`indigo`, `crimson`, `teal`, etc.) automatically resolved for both Light & Dark themes. |
| `width` | number | Optional stroke width (default `2.2`). |
| `dashed` | boolean | Optional dashed legend line. |
| `emphasis` | boolean | Optional. Renders legend text in the tone's accent ink instead of muted subtitle ink. |

### `boundaries` Items
Dashed outer frames and inner architectural layer zones.

| Field | Type | Description |
| --- | --- | --- |
| `id` | string | Unique deterministic seed ID (e.g., `local_host`, `layer_webview`). |
| `title` | string | Uppercase layer/zone heading rendered at `(x + 18, y + 24)`. |
| `x`, `y`, `w`, `h` | number | Bounding box in `1680×1020` canvas coordinates. |
| `tone` | string | Palette token (see Tone Tokens below). |
| `outer` | boolean | Optional. `true` for outer trust frames (thicker dashed border, `rx=18`). |
| `dashed` | boolean | Optional. Recommended `true` for all architectural zones. |

### `nodes` Items
Component cards and horizontal process buses.

| Field | Type | Description |
| --- | --- | --- |
| `id` | string | Unique deterministic seed ID. |
| `layer` | string | Category tag shown in the inspector drawer. |
| `title` | string | Primary card title (`<= 32` chars; wider cards can hold up to `40`). |
| `tech` | string | Monospace stack/protocol line (`<= 46` chars; empty for `bus: true`). |
| `sub` | string | Secondary summary line (`<= 54` chars; empty for `bus: true`). |
| `x`, `y`, `w`, `h` | number | Card coordinates and dimensions. Standard 4-column card: `w: 264, h: 96..106`. |
| `tone` | string | Palette token. |
| `icon` | string | Built-in icon name (omit when `bus: true`). |
| `bus` | boolean | Optional. Renders a full-width horizontal pill bar (e.g., IPC / Event Bus). |
| `dashed` | boolean | Optional. Dashed card border for opt-in / off-by-default external services. |
| `security` | boolean | Optional. Marks a security-critical node with thicker stroke, side hachure accent, and inclusion in the security focus filter. |
| `path` | string | Optional source directory/file path shown in the inspector drawer. |
| `desc` | string | Detailed architectural description shown when the user clicks the card. |

### `edges` Items
Orthogonal or direct hand-drawn connectors with open arrowheads and floating pills.

| Field | Type | Description |
| --- | --- | --- |
| `id` | string | Unique deterministic seed ID. |
| `from`, `to` | string | Source and target node IDs. |
| `pts` | `[number, number][]` | Explicit polyline waypoints from border to border (`>= 2` points). Bends are auto-rounded (`r=14`). |
| `tone` | string | Palette token matching the flow's semantic role. |
| `label` | string | Optional concise protocol/flow label (`""` for unlabeled bus spokes). |
| `pillAt` | `[number, number]` | Explicit center `[x, y]` for the floating label pill in open corridor whitespace. |
| `bidir` | boolean | Optional. Draws open arrowheads at both ends. |
| `dashed` | boolean | Optional. Dashed connector for optional / policy-gated egress. |
| `security` | boolean | Optional. Thicker stroke (`2.5px`), tinted pill, and security focus filter membership. |

## Tone Tokens (Light & Dark)

| Token | Semantic Role | Light Stroke (`#ffffff`) | Dark Stroke (`#0f141d`) |
| --- | --- | --- | --- |
| `slate` | Outer trust frames & neutral containers | `#334155` | `#94a3b8` |
| `cobalt` | Presentation / UI / WebView layer | `#1d4ed8` | `#60a5fa` |
| `indigo` | Core runtime / IPC / backend services | `#4338ca` | `#818cf8` |
| `teal` | Local compute / workers / sidecars | `#047857` | `#34d399` |
| `ochre` | Persistence / databases / policy control | `#b45309` | `#fbbf24` |
| `sky` | Browser extensions / channels / clients | `#0369a1` | `#38bdf8` |
| `plum` | External agent protocols (MCP / ACP) | `#7e22ce` | `#c084fc` |
| `crimson` | Security invariants & opt-in cloud egress | `#b91c1c` | `#f87171` |

## Built-In Icon Catalog

`canvas`, `book`, `mic`, `layers`, `graph`, `shield`, `film`, `plug`, `chip`, `bot`, `db`, `vector`, `lock`, `puzzle`, `mega`, `mcp`, `agent`, `cloud`

## Layout & Routing Checklist

- **Canvas**: `1680×1020`, header `y: 0..88`, main zones `y: 88..954`, centered legend footer `y: 976`.
- **Standard 4-Column Inner Grid**: `x = 68, 350, 632, 914` (`w = 264`, `gap = 18`).
- **Right External Column**: Outer `x = 1258, w = 394`; cards `x = 1296, w = 318`.
- **Zero Collisions**:
  - Every `pts` endpoint must land cleanly on the exact outer edge of its `from` and `to` card.
  - Route long vertical jumps through dedicated corridors (left `x ≈ 80`, center gap `x ≈ 647`, right gutter `x ≈ 1226..1236`)—never across card faces.
  - Stagger parallel horizontal lines by `12–18px` in `y` and place `pillAt` where no other edge crosses.
