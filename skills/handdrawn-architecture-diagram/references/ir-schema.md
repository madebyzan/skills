# Typed Architecture JSON IR (`archify.architecture.ir/v3`)

Any text LLM can generate a deterministic, verifiable architecture diagram by emitting this JSON schema and injecting it into `templates/ir-handdrawn-renderer.html`.

## Schema Structure

```json
{
  "schema": "archify.architecture.ir/v3",
  "meta": {
    "title": "System Name Architecture",
    "subtitle": "vX.Y.Z · Runtime Summary · Source Baseline: owner/repo @ sha",
    "repoBase": "https://github.com/owner/repo/tree/<sha>/"
  },
  "boundaries": [
    {
      "id": "local_host",
      "title": "LOCAL DESKTOP HOST · ...",
      "x": 28, "y": 88, "w": 1188, "h": 866,
      "tone": "slate",
      "outer": true,
      "dashed": true
    }
  ],
  "nodes": [
    {
      "id": "rust_ai",
      "layer": "Rust Core · Control Plane",
      "title": "AI Orchestrator & Policy",
      "tech": "3-Mode Approvals · Space Policy",
      "sub": "Local-first router · Signed registry",
      "x": 350, "y": 398, "w": 264, "h": 106,
      "tone": "ochre",
      "icon": "shield",
      "security": true,
      "dashed": false,
      "bus": false,
      "path": "src-tauri/src/ai",
      "desc": "Detailed architectural responsibility shown in the side inspector."
    }
  ],
  "edges": [
    {
      "id": "e_0600",
      "from": "store_vault",
      "to": "rust_ai",
      "label": "0600 Policy Read (Rust Core Only)",
      "security": true,
      "bidir": false,
      "dashed": false,
      "tone": "crimson",
      "pillAt": [818, 764],
      "pts": [[1004, 822], [1004, 764], [647, 764], [647, 546], [482, 546], [482, 504]]
    }
  ]
}
```

## Supported Semantic Tones

- `slate` — Outer host & external boundary frames
- `cobalt` — Presentation / client / WebView layer
- `indigo` — Core runtime & IPC bus
- `teal` — On-device workers / compute subprocesses
- `ochre` — Control planes & primary persistence
- `sky` — Browser extensions & direct local publishing
- `plum` — External agent protocols (MCP, ACP, RPC)
- `crimson` — Security invariants (e.g. `0600` vault) & opt-in cloud egress (`dashed: true`)

## Supported Hand-Drawn Icons

`canvas`, `book`, `mic`, `layers`, `graph`, `shield`, `film`, `plug`, `chip`, `bot`, `db`, `vector`, `lock`, `puzzle`, `mega`, `mcp`, `agent`, `cloud`

## Pre-Delivery QA Checklist

1. **Zero text clipping**: Every `title` (`<= 28 chars`), `tech`, and `sub` fits comfortably inside its card width.
2. **Zero wire-over-card crossings**: All long routes travel through dedicated left, center, or right corridors.
3. **Zero wire-over-label collisions**: Every labeled edge provides an explicit `pillAt: [x, y]` in open whitespace.
4. **Security invariants verified**: Sensitive vaults/credentials connect ONLY to their authorized reader(s) and are tagged `security: true`.
5. **Single-row dock & visible footer**: Legend footer sits cleanly above the floating dock with generous outer margins.
