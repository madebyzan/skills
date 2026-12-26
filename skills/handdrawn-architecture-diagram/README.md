# handdrawn-architecture-diagram

English | [简体中文](./README.zh-CN.md) · [Back to Skills Collection](../../README.md)

A production-grade [Agent Skill](https://agentskills.io) for turning technical reports, design docs, RFCs, READMEs, and system descriptions into **architecturally accurate, legible, warm hand-drawn technical diagrams**—modeled after classic technical book plates rather than glossy AI infographics.

## Installation

```bash
# Install into the current project
npx skills add madebyzan/skills -s handdrawn-architecture-diagram

# Install globally
npx skills add madebyzan/skills -s handdrawn-architecture-diagram -g
```

## What's Included

- **Progressive-Disclosure Skill (`SKILL.md`)**: Lean core instructions covering four operating modes:
  1. **Direct Diagram Generation**: Extract verified system facts, select the right topology, plan spatial layout, render, and pass the 6-Point Verification Gate.
  2. **Spec-First**: For complex (>15 nodes) or ambiguous systems, produce a structured Architecture Brief and overview/detail split before rendering.
  3. **Editable / Two-Stage Hybrid**: Output deterministic SVG/vector diagrams or combine a text-free paper-and-ink backdrop with programmatic typography and orthogonal routing (essential for dense labels or CJK text).
  4. **Technical & Visual Review (Audit)**: Audit existing or AI-generated diagrams against source docs with `P0` (Architecture) / `P1` (Information Design) / `P2` (Visual Craft) severity tiers.
- **Modular References (`references/`)**:
  - `architecture-method.md`: YAML fact modeling with `explicit` / `inferred` / `unknown` evidence tagging, 6-archetype topology selection matrix, node & edge semantics, complexity budgets, zero-hallucination rules, and pre-delivery audit checklist.
  - `visual-language.md`: Complete warm-paper editorial design system—canvas ratios, hex color tokens (`#F7F4EC` paper, `#202A43` ink, muted indigo/sage/terracotta/lavender washes), stroke hierarchy, shape grammar, typography scale, de-AI-ifying fixes, and SVG filter notes.
  - `prompt-library.md`: Copy-ready master prompt, compact style booster, negative constraints, spec-first extraction prompt, two-stage text-free backdrop prompt, post-generation audit prompt, and a filled end-to-end example.
- **Worksheet & Worked Example**:
  - `templates/architecture-brief.md`: Pre-render intake and fact-verification worksheet.
  - `examples/support-qa-pipeline.md`: End-to-end worked example showing source extraction, branching preservation, and explicit metric/infra exclusions.

## Core Quality Hierarchy

```text
Architecture Accuracy  >  Relational Legibility  >  Information Hierarchy  >  Visual Craft
```

- **Zero hallucination**: Never invent databases, message queues, gateways, cloud logos, or protocols absent from the source.
- **Zero marketing noise**: Strip unrequested KPIs, counts, latencies, percentages, and buzzwords by default.
- **Disciplined craft**: Warm ivory paper, fine dark-ink linework, subtle organic pen texture, strict grid alignment, orthogonal routing, and readable typography at target display size.
