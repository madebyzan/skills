---
name: naming-conventions
description: Design, audit, and refactor domain-driven names across TypeScript, Vue, React, Rust, and Python. Use when naming identifiers, files, APIs, or events, auditing naming quality, refactoring vague names, or planning cross-layer renames.
---
# Naming Conventions

Treat names as part of the architecture contract. Prefer concrete domain responsibility over visual container shapes or implementation details, keep one term for one concept across languages and layers, and adapt casing defaults to the host repository's established conventions instead of fighting healthy existing patterns.

## When to Use

- Designing names for new types, functions, variables, components, composables/hooks, files, directories, APIs, or events.
- Auditing a PR, git diff, directory, or codebase for naming smells, vague suffixes, structural collisions, or inconsistent verbs.
- Refactoring catch-all modules (`utils`, `common`, `core`, `types/`, `index.ts`) into explicit ownership boundaries.
- Planning safe vs. breaking renames across wire, IPC, database, and UI contracts.

## Reference Routing

Load only the references relevant to the current task to keep context focused:

| Task Context | Reference to Load |
| --- | --- |
| Choosing or auditing operation verbs (lifecycle, async, read, sync, persistence, history) | `references/verb-lexicon.md` |
| APIs, RPC/IPC, wire casing, events, handlers, errors, units/time/currency, DB/env/flags/metrics | `references/api-events-data.md` |
| TypeScript, JavaScript, Vue, React (components, composables/hooks, tokens, i18n, routes, tests) | `references/typescript-frontend.md` |
| Rust modules, RFC 430, conversion prefixes (`as_`/`to_`/`into_`), CQS, tests | `references/rust.md` |
| Python modules, PEP 8, Protocols, async, Pydantic vs. domain models, pytest | `references/python.md` |
| Calibrating judgment with concrete Before/After refactorings | `references/examples.md` |

## Operating Modes

Select the mode that matches the user's request:

### Mode 1: Design (Naming from Scratch)

1. Identify **owner** (capability/module), **boundary** (local, cross-module, or wire/persisted), and **effect** (query, command, event, or pure transform).
2. Respect the host repo's existing casing style (for example, `PascalCase.ts` vs. `kebab-case.ts` for single-type files, or dot-suffixes like `user.store.ts`).
3. Propose **1 primary recommendation** and **1 concise alternative** (only when a genuine trade-off exists), explaining the domain rationale in one sentence.
4. Run the 5-Point Verification Gate before answering.

### Mode 2: Audit (Code, PR, or Directory Review)

1. When auditing a local codebase or PR, run `python3 scripts/audit_naming.py <target_path>` first. Key flags:
   - `--changed-only` (audit local git modified, staged, and untracked files under target)
   - `--base <ref>` (audit files changed relative to a git base ref such as `origin/main` for CI PR checks)
   - `--ts-casing auto|kebab|pascal` (`auto` is default: accepts `kebab-case.ts`, dot-role `*.store.ts`, and `PascalCase.ts` for single-type/entity files)
   - `--ignore <pattern>` (repeatable; also auto-reads `.namingignore` from the repo root and target directory)
   - `--format md|json` (output Markdown report by default, or structured JSON)
   - `--structural-only` / `--fail-on-structural` (CI gate on deterministic structural defects only)
2. Inspect flagged candidates and surrounding code semantically. Never treat script warnings as blind errors; verify real domain intent, framework route conventions, package entry points, and local-scope exceptions.
3. Group findings by severity:
   - **P0 (Contract or Semantic Defect)**: Misleading verbs, `_and_` compound intents, negative booleans causing double-negation risk, bare `id` on public commands, missing units on numeric fields, or stem collisions.
   - **P1 (Ownership or Smell)**: Vague suffixes (`*Card`, `*Data`, `*Detail`, `*Manager`), bare `items` at domain boundaries, mixed-state `*Metrics` grab-bags, catch-all modules (`utils`, `common`, feature `index.ts`, `types/`), role-lying `model` files containing only static types, or boolean soup that should be a state union.
   - **P2 (Consistency Polish)**: Acronym casing inconsistencies, minor test-name clarity, or redundant parent-path repetition.
4. For each finding, report: `Current -> Proposed`, concise reason, and contract impact (`local-only` vs. `breaking wire/IPC/DB`).

### Mode 3: Refactor Plan (Breaking Contract Renames)

When a rename touches serialized JSON, IPC/RPC commands, database columns, or public APIs:

1. Separate **safe local renames** from **breaking contract renames**.
2. Produce an atomic migration checklist covering backend, frontend, schema/type generation, permissions/ACLs, tests, and docs.
3. Never suggest silent compatibility readers or alias shims unless the user explicitly requires phased external-client deprecation.

## Core Rules (Language-Agnostic)

### 1. Eliminate Vague Smells

Never swap one vague suffix for another (for example, changing `Card` to `Panel` or `Data` to `Info`) just to pass review.

| Smell / Avoid | Why It Fails | Name This Instead |
| --- | --- | --- |
| `Card`, `Box`, `Widget`, `Panel`, `Manager`, `List`, `Row` (as component identity) | Names visual shape or vague control instead of responsibility | Actual interaction or info: `ArtifactPicker`, `VisualAnalysis`, `ConnectionConfiguration` |
| `result`, `*Data`, `*Application`, `Entry`, `*Record` (noun suffix) | Hides what the payload represents (`record*` as a verb is valid for facts/history) | Concrete role: `Receipt`, `Observation`, `Projection`, `Revision`, `ArchiveMember` |
| `detail`, `details`, `*Detail*`, `*Details*` | Ambiguous filler for settings, policies, or messages | Actual content: `PreviewPolicy`, `TextureSettings`, `statusMessage`, `diagnosticText` |
| `items` (at domain boundaries: stores, composables, DTOs, feature components) | Hides what collection is held once separated from its type annotation | Domain plural noun: `annotations`, `relatedNodes`, `auditEvents`, `slashCommands` (generic UI primitives like `UiDropdownMenu` / `VirtualList<T>` are exempt) |
| `*Metrics` (when holding non-measurement state, IDs, or capability flags) | Invites unrelated state into a measurement type and collides with telemetry | Pure measurements only (`UsageMetrics`, `TextMetrics`); otherwise `*Bounds`, `*Counts`, `*Snapshot`, or `*Observation` |
| `Summary` (on arbitrary reduced DTOs) | Implies prose summarization | Purpose-based read model: `RunObservation`, `UsageMetrics`, `SelectionSnapshot` |
| `metadata` (for arbitrary blobs) | Becomes an untyped junk drawer | Descriptive attributes only; otherwise name the concrete payload |
| `raw`, `raw*` (on cross-boundary DTOs, stores, DB, or persistent models) | States only "unprocessed" without naming format or missing step; decays as pipelines evolve | Representation, trust state, or lifecycle stage: `wirePayload`, `bodyBytes`, `unparsedJson`, `unescapedHtml`, `ingestedEvents`, `verbatimTranscript` (local parse vars like `parseDuration(raw)` and standard contracts like `rawBody`, `rawSql`, `as_raw_fd` are exempt) |
| `core-*`, `base-*`, `common-*`, `utils` | Catch-all buckets that obscure ownership | Concrete boundary: `scalar-schema`, `content-schema`, or move to real owner |
| Feature `index` barrels, `types/` buckets, type-dump files (`types` role), `service` catch-alls | Hides ownership, creates barrels, or pools unrelated declarations | Import named owners directly; co-locate types with their owner, split by responsibility, or name cross-owner static interfaces after their concrete concept (package root `src/index.ts` is exempt) |
| `native` (as code prefix in single-product apps) | Separates nothing | Actual mechanism: `rust`, `webview`, `system`, `menu` |

### 2. Core Semantic Principles

- **Role integrity**: Architecture role suffixes (`model`, `repository`, `client`, `controller`) must be backed by real runtime responsibility, never used to disguise a structural smell. Do not label a static type-only file with the `model` role (regardless of casing or separator: `model`, `*Model`, `*-model`, `*_model`, `*.model`); co-locate types with their single owner, split oversized modules by runtime responsibility, or name genuinely shared static contracts after their concrete concept.
- **One intent, one verb**: Ban `_and_` compounds (`check_and_install` -> `install_update` if checking is intrinsic, or split into two commands).
- **Distinct destructive, async, and recording verbs**: Keep `delete` / `remove` / `trash`+`restore` / `revoke` separate; keep `cancel` / `stop` / `fail` separate; keep `record` (business fact/history) / `track` (analytics telemetry) / `log` (diagnostic logging) / `mark` (state/timestamp flag) separate.
- **Positive booleans only**: Prefer `cacheEnabled`, `hasItems`, `shouldRetry` over `disableCache`, `isNotEmpty`, `noRetry`. Do not mechanically prefix explicit flags with `is` (`renderingEnabled`, not `isRenderingEnabled`). Replace 3+ mutually exclusive booleans with a state union (`idle | running | succeeded | failed`).
- **No positional boolean flags across boundaries**: Replace `operation(value, true)` with explicit operations (`copySelection` / `cutSelection`), a union (`"active" | "dormant"`), or named options (`{ preserveTitle: true }`).
- **Explicit identifiers and units**: Use `<entity>Id` / `<entity>_id` (never bare `id` as a command parameter; `id` is valid inside a semantic entity/input object). Include units on untyped numbers (`timeoutMs`, `maxBytes`, `priceCents`). Distinguish `*At` (timestamp), `*On`/`*Date` (calendar date), and `*DurationMs`.
- **Acronyms and abbreviations**: Treat acronyms as words in camelCase/PascalCase (`HttpClient`, `userId`, not `HTTPClient` mixed with `XmlHTTPRequest`). Avoid vowel-stripped abbreviations (`usr`, `mgr`, `cfg`, `res`) at public boundaries.
- **Boundary respect**: Keep vendor APIs, framework file-routing conventions (`[id].vue`, `page.tsx`), standard library types (`Result`, DOM `ImageData`, `FormData`, HTML `<details>`), and upstream protocol fields untouched. Allow short local names (`row`, `item`, `value`, `busy`) in small unambiguous scopes.

## 5-Point Verification Gate

Before finalizing any name or rename recommendation, verify:

1. **Self-evident**: Can a teammate guess its responsibility without opening the implementation?
2. **Domain-first**: Does it name the domain concept or role rather than visual shape or generic container?
3. **Single intent**: Does every operation carry one clear verb without hidden side effects?
4. **Safe semantics**: Are booleans positive, numeric units explicit, and identifiers entity-scoped?
5. **Boundary-aligned**: Does it match language, framework, and repository idioms while preserving external/vendor contracts?

## Gotchas

- **Scripts assist review; they never replace it**: `scripts/audit_naming.py` catches deterministic structural flaws and flags review candidates, because regex/token allowlists cannot judge domain semantics (such as generic UI `items` vs. domain `items`, or pure numeric `*Metrics` vs. mixed-state grab-bags).
- **Do not disguise a type dump behind a `model` role**: Renaming a static type-only file from `types` to `model` (in any casing or separator style) violates role integrity rather than solving ownership. Reserve `model` for shared domain structures paired with pure runtime logic; otherwise co-locate types or split by responsibility.
- **Do not fight healthy repo conventions**: If a codebase consistently uses `PascalCase.ts` for type/class files or dot-roles (`auth.store.ts`), keep it consistent instead of forcing an unnecessary mass rename.
- **Do not over-expand local names**: Turning `row` into `tableSelectionPreviewRow` inside a 5-line callback harms readability. Enforce strictness at module, component, type, and API boundaries.
- **Do not create empty layers**: Small features should not pre-create empty `model/`, `contracts/`, `schema/`, or `components/` folders before genuine shared ownership exists.
