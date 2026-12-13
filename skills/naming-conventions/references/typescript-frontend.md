# TypeScript, Vue, and React Naming Conventions

## Casing Matrix

| Source Object | Convention | Example |
| --- | --- | --- |
| Directory | `kebab-case` | `media-player/` |
| TS module (functions, actions, repositories, schemas) | `kebab-case.ts` (or dot-role `*.store.ts` if repo-standard) | `relation-repository.ts`, `auth.store.ts` |
| TS single-entity / class / type file | `kebab-case.ts` OR `PascalCase.ts` (stay consistent per repo) | `search-match.ts` or `SearchMatch.ts` |
| Config / ambient declaration files | Dot-separated lowercase (`*.config.ts`, `*.d.ts`) | `vite.config.ts`, `env.d.ts` |
| Vue SFC / React Component file | `PascalCase.vue` / `PascalCase.tsx` | `RelationEditor.vue`, `ArtifactPicker.tsx` |
| Non-component TSX (hooks, render helpers) | `kebab-case.tsx` | `use-modal-portal.tsx` |
| Composable / Hook file and export | `use-<capability>.ts` / `useCapability` | `use-media-player.ts` / `useMediaPlayer` |
| Factory file and export | `create-<capability>.ts` / `createCapability` | `create-sync-queue.ts` / `createSyncQueue` |
| Type / Interface / Enum | `PascalCase` | `NodeRelation` |
| Function / Variable / Property | `camelCase` | `restoreWorkspace` |
| Constant (module-level invariant) | `SCREAMING_SNAKE_CASE` | `DEFAULT_NODE_WIDTH` |

- **Consistency over dogma for TS type files**: Both `kebab-case.ts` (`search-match.ts`) and `PascalCase.ts` (`SearchMatch.ts`) are valid for files that export a primary type, interface, or class. Avoid mixing `camelCase.ts` or `snake_case.ts` in TypeScript projects, and stay consistent within each folder or repository.
- **Framework file-based routing exemptions**: Preserve framework-mandated route filenames inside `pages/`, `app/`, or `routes/` (for example, Next.js `page.tsx`, `layout.tsx`, `route.ts`, `_app.tsx`, `[id].tsx`, `[...slug].tsx`, Nuxt `index.vue`, `[id].vue`, or SvelteKit `+page.ts`).

## Frontend File Suffixes

Apply a boundary role suffix only when the module actually owns that lifecycle or runtime responsibility (regardless of repo separator style: `kebab-case`, `dot.role`, or `PascalCase`):

- `client` (`*-client.ts`): An actual network or SDK client with request or connection lifecycle. Ordinary IPC or API wrapper functions use operation names; a thin forwarding function is not a client.
- `repository` (`*-repository.ts`): Aggregate persistence access or persistence policy; never UI state or projection decoding alone.
- `session/<feature>-store.ts`: Cross-view session composition root (Pinia, Zustand, etc.).
- `controller` (`*-controller.ts`): UI lifecycle and multi-primitive orchestration.
- `actions` (`*-actions.ts`): User or domain actions over one state owner.
- `schema/<subject>.ts`: Standalone runtime validation schema (Zod, Valibot, etc.) and its inferred types. Do not repeat the `schema` role token inside `schema/`. Keep single-operation IO schemas private beside their IO owner.
- `model` (`*-model.ts`, `*.model.ts`, `*Model.ts`, `model.ts`): Shared domain data structures paired with pure runtime model logic (constructors, normalizers, invariants, predicates, or pure projections). Never use the `model` role for a static type-only file.
- `presentation` (`*-presentation.ts`): Pure domain-to-view-model transforms.
- `runtime` (`*-runtime.ts`): Resources and lifecycle scoped to the current process/session.
- **Static type-only files**: Prefer co-locating types with their owning module or splitting an oversized module by runtime responsibility. When a standalone static type file is genuinely shared across independent owners, name it after its concrete concept (`search-match.ts` / `SearchMatch.ts`, `audio-recorder-options.ts`). Avoid `types/` catch-all directories, type-dump files (`types` role), and pure-type `model` files.
- **Avoid `service` and `database` role suffixes**: Prefer concrete domain nouns or the roles above; frontend/WebView layers should not imply direct database authority.
- **Avoid feature `index.ts` barrels**: Import functions and types directly from their defining modules. Adapters, stores, schemas, and projections must not re-export another module's declarations. (Package-root entry points such as `packages/foo/src/index.ts` are valid public API entries.)

## Directory Ownership

- **Feature roots**: Hold only the module entry, primary view, and genuine top-level owners. Place non-route UI in `<capability>/components/` (or `<capability>/presentation/`) and secondary routed pages in `views/`. Keep composables/hooks beside their owning capability, not in a global `hooks/` or `composables/` junk drawer.
- **No generic frontend layers**: Avoid `application/`, `domain/`, and `infrastructure/` directories in frontend apps. Name directories after product capabilities or concrete technical ownership.
- **Business-first `model/`, `schema/`, `contracts/`**: Never create global `models/`, `types/`, or `schemas/` spanning unrelated features.
  - `model/`: Pure shared data models, invariants, and pure projections within one capability. No stores, composables/hooks, IPC, persistence, or UI lifecycle.
  - `contracts/`: Shared interfaces between independent owners or generated wire types. Never place preview thresholds, visual budgets, or business policy here.
- **Settings and assets**: Keep settings panes with the capability they configure, and single-consumer assets (such as provider logos) with their sole consumer.

## Composables, Hooks, and Reactive Scope

- **Use `useCapability`** only for reactive behavior, component-context access, scoped effects, or composing other composables/hooks. Receiving or mutating a caller-owned `Ref` does not turn a command factory into a composable.
- **Use `createCapability`** for explicit state or resource factories where construction and ownership are the contract. Expose explicit `dispose()` / `cleanup()` for owned resources.
- **Store accessors**: Keep `useCapabilityStore`. Multiple controls for one session consume the same owner instance instead of spawning duplicates.
- **Direct context resolution**: Components and component-scoped composables resolve router, store, i18n, and query-client context directly where used instead of relaying them through composable parameters or return values. Acquire setup-context dependencies synchronously before async work.
- **DOM references**: Reserve `*Ref` for DOM or component template references (`inputRef`, `useTemplateRef`). A Vue `ref()` or React state value does not make `Ref` part of the domain name.

## Components, Design Tokens, and i18n

- Name components for their concrete interaction or domain information (`ConnectorInspection`, `VoiceCandidateReview`, `ArtifactPicker`), never visual containers (`ConnectorCard`, `ReviewBox`, `ArtifactPanel`).
- Boolean props use natural semantics without redundant `is` (`disabled`, `readOnly`, `renderingEnabled`, `showTimestamp`).
- Event/callback props use `on<Event>` (`onConfirm`, `onClose`); internal handlers use `handle<Event>` (`handleConfirm`, `handleClose`).
- **CSS custom properties / design tokens**: Name semantic tokens by UI role (`--surface-elevated`, `--border-subtle`, `--text-muted`), not raw visual values (`--gray-200`, `--gap-12`).
- **i18n translation keys**: Namespace keys by domain capability and semantic role (`workspace.archive.confirmTitle`), never by transient UI placement (`modal1.title`, `common.btnOk`).

## Tests

- Colocate unit tests under the nearest common owner's `__tests__/` directory with `.test.ts` suffix (`ArtifactPicker.vue` -> `ArtifactPicker.test.ts`).
- Put shared fixtures and mocks under `__tests__/support/` so production code never imports test utilities.
- Name cross-owner integration tests after the user capability covered (`archive-and-restore-workspace.test.ts`), not a single source file.
- Write test descriptions as executable behavior specs: `it("restores archived item when undo is triggered", ...)`.
