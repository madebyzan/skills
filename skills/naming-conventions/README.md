# naming-conventions

English | [简体中文](./README.zh-CN.md) · [Back to Skills Collection](../../README.md)

A production-grade [Agent Skill](https://agentskills.io) for designing, auditing, and refactoring domain-driven software names across **TypeScript / Vue / React**, **Rust**, and **Python**. Includes modular per-language reference guides and a zero-dependency Python 3.9+ structural naming auditor script.

## Installation

```bash
# Install into the current project
npx skills add madebyzan/skills -s naming-conventions

# Install globally
npx skills add madebyzan/skills -s naming-conventions -g
```

## What's Included

- **Progressive-Disclosure Skill (`SKILL.md`)**: Lean core instructions covering three operating modes:
  1. **Design**: Name new types, functions, components, composables/hooks, modules, APIs, and events from scratch.
  2. **Audit**: Review PRs, git diffs, or entire directories with `P0` / `P1` / `P2` severity classification and contract-impact analysis.
  3. **Refactor Plan**: Separate safe local renames from breaking wire/IPC/DB contract renames with an atomic migration checklist.
- **Modular References (`references/`)**:
  - `verb-lexicon.md`: Semantic verb reference across lifecycle, persistence, async, read, sync, and authority operations.
  - `api-events-data.md`: Command/Event/Handler triad, cross-language wire casing (Serde / Pydantic), units/time/currency safety, state machines over boolean soup, errors, DB, env vars, feature flags, and metrics.
  - `typescript-frontend.md`: TypeScript, Vue, and React casing, boundary suffixes, directory ownership, composables vs. factories, design tokens, i18n keys, and tests.
  - `rust.md`: RFC 430, conversion prefixes (`as_`/`to_`/`into_`/`from_`/`try_`), module layout, CQS (`queries/` vs. `commands/`), and tests.
  - `python.md`: PEP 8, Protocols/ABCs, Pydantic vs. domain models, async naming, avoiding builtin/stdlib shadowing, and pytest.
  - `examples.md`: Concrete Before/After refactorings to calibrate judgment.
- **Zero-Dependency Auditor (`scripts/audit_naming.py` + `scripts/naming_audit/`)**:
  - Deterministic structural checks (`STRUCTURAL`): sibling stem collisions, feature `index.ts`/`index.tsx` barrels, catch-all files/directories (`utils`, `common`, `types/`), language casing mismatches, redundant `-schema` suffixes, and `-database` frontend suffixes.
  - High-signal semantic review pre-scanner (`REVIEW`): `_and_` compound intents, negative booleans, multiline bare `id` parameters, multi-positional boolean flags, unitless numeric fields/parameters, and vague container/payload suffixes (`*Card`, `*Box`, `*Panel`, `*Manager`, `*Detail`, `*Data`, `*Entry`, `*Record`, `*Info`, `*Summary`, `*Service`).
  - Framework-aware exemptions: Next.js / Nuxt / SvelteKit file-based routing, package root `src/index.ts`, DOM/domain types (`FormData`, `ImageData`, `DnsRecord`), and `.namingignore` inheritance from both repo root and target directory.

## Auditor CLI Usage

Requires Python 3.9+ (standard library only, no `pip install` needed).

```bash
# Audit an entire directory (Markdown report)
python3 scripts/audit_naming.py ./src

# Audit only local git modified, staged, and untracked files
python3 scripts/audit_naming.py . --changed-only

# CI PR check: audit files changed relative to origin/main and fail on structural defects
python3 scripts/audit_naming.py . --base origin/main --structural-only --fail-on-structural

# Enforce strict kebab-case or PascalCase for TypeScript files (default: auto)
python3 scripts/audit_naming.py ./src --ts-casing kebab

# Output JSON for custom tooling
python3 scripts/audit_naming.py ./src --format json
```

### Custom Ignores (`.namingignore`)

Create a `.namingignore` file at your repository root or audit target root (same glob style as `.gitignore`), or pass repeatable `--ignore <pattern>` flags:

```gitignore
# Generated bindings and legacy snapshots
src/bindings/*
legacy/**
```
