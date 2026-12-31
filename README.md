# Skills

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-agentskills.io-blue)](https://agentskills.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

English | [简体中文](./README.zh-CN.md)

A personal collection of production-grade [Agent Skills](https://agentskills.io) for software engineering workflows across TypeScript, Vue/React, Rust, Python, technical diagramming, and more.

## Quick Start

Install with the standard [Skills CLI](https://github.com/vercel-labs/skills) (works with Claude Code, Cursor, Gemini CLI, Codex, GitHub Copilot, Windsurf, OpenCode, Cline, and other Agent Skills compatible tools):

```bash
# Interactive install (choose which skills to add to the current project)
npx skills add madebyzan/skills

# Install a specific skill into the current project
npx skills add madebyzan/skills -s naming-conventions

# Install globally for your user profile
npx skills add madebyzan/skills -s naming-conventions -g

# Install for specific agents non-interactively
npx skills add madebyzan/skills -s naming-conventions -a claude-code -a cursor -y
```

### Updating and Managing

```bash
# Check for updates
npx skills check

# Update installed skills (add -g for global installs)
npx skills update

# List installed skills
npx skills list

# Remove a skill
npx skills remove naming-conventions
```

### Manual Installation

Copy any skill folder under `skills/<skill-name>/` into your agent's skills directory:

- Project-scoped: `.agents/skills/<skill-name>/` or `.claude/skills/<skill-name>/`
- Global: `~/.agents/skills/<skill-name>/` or `~/.claude/skills/<skill-name>/`

## Available Skills

| Skill | Description | Documentation |
| --- | --- | --- |
| [`naming-conventions`](./skills/naming-conventions/) | Domain-driven naming standards for TypeScript/Vue/React, Rust, and Python with a zero-dependency Python 3.9+ structural auditor script and modular references. | [README](./skills/naming-conventions/README.md) · [中文](./skills/naming-conventions/README.zh-CN.md) · [SKILL.md](./skills/naming-conventions/SKILL.md) |
| [`handdrawn-architecture-diagram`](./skills/handdrawn-architecture-diagram/) | English-first, hand-drawn software architecture diagrams compiled deterministically from a typed JSON IR into interactive SVG/HTML (zero image-generation models), with pure-white Whiteboard & Editorial Watercolor themes and font-embedded SVG/2× PNG export. | [README](./skills/handdrawn-architecture-diagram/README.md) · [中文](./skills/handdrawn-architecture-diagram/README.zh-CN.md) · [SKILL.md](./skills/handdrawn-architecture-diagram/SKILL.md) |

## Repository Structure

Each skill lives in its own self-contained directory under `skills/<skill-name>/` following the `agentskills.io` progressive-disclosure layout:

```text
skills/
├── skills/
│   ├── handdrawn-architecture-diagram/
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   ├── README.zh-CN.md
│   │   ├── references/
│   │   │   ├── architecture-method.md
│   │   │   ├── ir-schema.md
│   │   │   ├── prompt-library.md
│   │   │   └── visual-language.md
│   │   ├── templates/
│   │   │   ├── architecture-brief.md
│   │   │   └── ir-handdrawn-renderer.html
│   │   └── examples/
│   │       ├── knovum-architecture.ir.json
│   │       └── support-qa-pipeline.md
│   └── naming-conventions/
│       ├── SKILL.md
│       ├── README.md
│       ├── README.zh-CN.md
│       ├── scripts/
│       │   ├── audit_naming.py
│       │   └── naming_audit/
│       │       ├── discovery.py
│       │       ├── models.py
│       │       ├── preprocess.py
│       │       ├── extractors/
│       │       └── rules/
│       └── references/
│           ├── api-events-data.md
│           ├── examples.md
│           ├── python.md
│           ├── rust.md
│           ├── typescript-frontend.md
│           └── verb-lexicon.md
├── tests/
│   └── test_audit_naming.py
├── LICENSE
├── README.md
└── README.zh-CN.md
```

## Development & Testing

Run the automated test suite for skill scripts (requires Python 3.9+, zero third-party dependencies):

```bash
python3 -m unittest discover -s tests -v
```

## License

[MIT](./LICENSE)
