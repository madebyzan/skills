# Before and After Refactoring Examples

Use these examples to calibrate judgment when designing or auditing names.

## 1. Visual Shape -> Concrete Responsibility (UI Component)

- **Before**: `UserDetailCard.vue`, `BillingInfoPanel.vue`, `ItemListManager.tsx`
- **After**: `AccountProfileHeader.vue`, `InvoiceBreakdown.vue`, `PlaylistOrdering.tsx`
- **Why**: `Card`, `Panel`, `Manager`, `Detail`, and `Info` describe container shape or vague control. Replacing `Card` with `Panel` fixes nothing; name the actual user interaction or information role.

## 2. Compound Verb -> Single Intent (Command / API)

- **Before**: `check_and_install_update()`, `validateAndSaveOrder(data)`
- **After**: `install_update()` (when checking is intrinsic to installing), or split into `validate_order()` + `save_order(order)` (when both are distinct user-visible steps)
- **Why**: Every command carries one intent and one verb. `_and_` compounds hide side effects and break cleanly composable workflows.

## 3. Boolean Soup -> Explicit State Machine

**Before**:

```ts
interface SyncState {
  isIdle: boolean;
  isLoading: boolean;
  isDone: boolean;
  hasError: boolean;
  disableAutoRetry: boolean;
}
```

**After**:

```ts
type SyncStatus = "idle" | "syncing" | "succeeded" | "failed";

interface SyncState {
  status: SyncStatus;
  autoRetryEnabled: boolean;
  failureReason?: string;
}
```

**Why**: Mutually exclusive booleans allow impossible states (`isLoading: true, isDone: true`). Positive flag `autoRetryEnabled` prevents double negation (`!disableAutoRetry`).

## 4. Positional Boolean Flag -> Explicit Operation or Options

- **Before**: `setArchived(id, true)`, `copyText(value, false)`
- **After**: `archiveWorkspace(workspaceId)` / `unarchiveWorkspace(workspaceId)`, or `extractSelection(range, { preserveFormatting: false })`
- **Why**: Call sites reading `setArchived(id, true)` obscure intent and use bare `id`. Public boundaries expose domain verb pairs or named option objects.

## 5. Catch-All Barrel and Type Dump -> Concrete Ownership

**Before**:

```text
src/common-utils/index.ts
src/features/search/types/search-types.ts
src/features/search/schema/query-schema.ts
```

**After**:

```text
src/features/search/query-normalization.ts
src/features/search/search-match.ts        # or SearchMatch.ts if repo uses PascalCase for entity/type files
src/features/search/schema/query.ts
```

**Why**: Eliminates catch-all `common-utils`, feature `index.ts` barrels, redundant `types/` containers, and `-schema` suffix repetition inside `schema/`.

## 6. Event vs. Command vs. Handler Alignment

- **Before**: Prop `handleSave`, internal function `onSave`, event name `saveDocument`
- **After**: Prop `onSave`, internal function `handleSave`, command `saveDocument`, emitted event `documentSaved`
- **Why**: Commands are imperative, events are past-tense facts, props declare `on<Event>`, and internal implementations use `handle<Event>`.

## 7. Untyped Numeric Ambiguity -> Explicit Units

- **Before**: `timeout: number`, `maxSize: number`, `price: number`, `created: string`
- **After**: `timeoutMs: number`, `maxPayloadBytes: number`, `unitPriceCents: number`, `createdAt: string`
- **Why**: Prevents silent unit mismatches (ms vs. sec, dollars vs. cents, date vs. timestamp) across service boundaries.

## 8. Rust Sibling Stem Collision -> Clean Module Split

- **Before**: `src/scenes.rs` alongside `src/scenes/validation.rs`
- **After**: `src/scenes/mod.rs` alongside `src/scenes/validation.rs`
- **Why**: A file and directory must never share the same stem; moving the entry into `mod.rs` keeps module ownership unambiguous.

## 9. History / Telemetry / Logging Verb Separation (`record` vs. `track` vs. `log`)

- **Before**: `trackSpaceOpened(spaceId)` (actually updates recent-spaces history), `handleAudit(event)`
- **After**: `recordSpaceOpened(spaceId)`, `recordAudit(event)` (while keeping `trackOnboardingCompleted` for analytics and `logGatewayWarning` for diagnostics)
- **Why**: `record` clearly signals persisting a business fact or history entry without conflating it with analytics telemetry (`track`) or technical logging (`log`).

## 10. Domain `items` -> Concrete Plural Nouns (Keep `items` Only in Generic Primitives)

- **Before**: `const items = computed(...)` inside `SpaceRelatedContent.vue`, `return { items }` from `useSpreadsheetAnnotations()`
- **After**: `const relatedNodes = computed(...)`, `return { annotations }` — while keeping `:items="menuItems"` on domain-agnostic `UiDropdownMenu.vue` and `UiOutlineRail.vue`
- **Why**: Generic UI primitives cannot know the domain entity, so `items` fits there; business modules should remain self-explanatory without hovering for types.

## 11. Mixed-State `*Metrics` -> Narrower Domain Role

- **Before**: `interface SelectionMetrics { selectedIds: string[]; count: number; bounds: Rect; canGroup: boolean; }`
- **After**: `SelectionSnapshot` (for mixed state + capabilities), `SelectionBounds` (for pure geometry), or `TextMetrics` (for pure numeric counts like words/characters/lines)
- **Why**: Keeping `*Metrics` strictly for pure quantitative measurements prevents types from quietly accumulating unrelated IDs and boolean flags.

## 12. Cross-Boundary `raw` -> Concrete Representation or Lifecycle Stage

- **Before**: `rawData`, `rawPayload`, `RawEvent` (DB table / domain model), `rawHtml`, `RawDataPanel.vue`
- **After**: `bodyBytes` / `wireResponse`, `ingestedEvents`, `unescapedHtml`, `JsonPayloadInspector.vue` — while keeping `parseDuration(raw: string)` as a local parser parameter and `rawBody` for webhook HMAC verification
- **Why**: Outside a single parse/transform function, `raw` hides both the physical format and the missing processing step. Naming the representation, trust boundary, or lifecycle stage keeps cross-boundary contracts self-explanatory as pipelines evolve.
