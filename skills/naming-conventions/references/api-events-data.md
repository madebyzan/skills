# API, Events, Data, and Cross-Boundary Naming

Use these conventions whenever naming crosses a process, network, storage, or observability boundary.

## Cross-Language Wire Casing

Keep each language idiomatic internally (`snake_case` in Rust and Python, `camelCase` in TypeScript) and bridge casing declaratively at the serialization boundary:

- **Rust (Serde / ts-rs)**: Use `#[serde(rename_all = "camelCase")]` on wire structs/enums so generated TypeScript contracts stay idiomatic `camelCase`.
- **Python (Pydantic)**: Configure `alias_generator=to_camel` (with `populate_by_name=True`) on external API schemas rather than leaking `snake_case` into frontend models or forcing `camelCase` onto Python variables.

## Command vs. Event vs. Handler Triad

Keep these three roles strictly separate so readers immediately know who initiates work versus who reacts to it:

| Role | Grammatical Form | Examples |
| --- | --- | --- |
| Command / Action (imperative request) | Imperative `verb + noun` | `placeOrder`, `archiveWorkspace`, `renderVideoEdit` |
| Domain Event (fact that already happened) | Past tense `noun + pastParticiple` | `orderPlaced`, `workspaceArchived`, `paymentSettled` |
| Durable / Wire Event Type | Reverse-DNS (CloudEvents style) | `com.example.order.placed`, `com.example.workspace.archived` |
| Callback Prop / Listener (interface contract) | `on + Event` | `onSubmit`, `onProgress`, `onStage`, `onSelectionChange` |
| Internal Handler (implementation) | `handle + Event` | `handleSubmit`, `handleProgress`, `handleSelectionChange` |

- Do not name an event with an imperative verb (`publishOrder` is a command; `orderPublished` is an event).
- Do not mix `on*` and `handle*` randomly: components expose `onSave` as a prop/callback, and the parent passes `handleSave`.

## RPC, IPC, and REST Namespaces

- **Namespaced / plugin commands**: When the namespace already carries the owner (`plugin:<owner>|<verb>_<noun>` or `service.owner/VerbNoun`), never repeat the owner prefix inside the command name (`plugin:spaces|list_nodes`, not `plugin:spaces|list_space_nodes`). Omit the noun only for the namespace's own aggregate root (`plugin:store|reset`).
- **Flat-namespace commands**: When commands share one global namespace, always include the explicit entity (`get_update_state`, `install_update`) to prevent collisions.
- **Plurality**: Use plural nouns for collection reads (`list_scenes`, `GET /invoices`) and bulk mutations (`create_nodes`), singular nouns for singleton reads (`get_node`, `GET /invoices/{invoiceId}`). Preserve idiomatic mass nouns (`list_provenance`, `list_related_content`) rather than inventing unnatural plurals.
- **Resource over UI**: Name operations after the resource or aggregate operated on, never the UI tab or panel displaying it.

## Units, Time, and Currency Safety

Never leave untyped numeric fields ambiguous. Encode the unit or scale directly in the identifier unless wrapped in a strong domain type (`Duration`, `Money`):

| Category | Pattern | Good | Avoid |
| --- | --- | --- | --- |
| Duration / Latency | `*Ms`, `*Sec`, `*Minutes`, `*Days` | `timeoutMs`, `retryDelaySec`, `ttlDays` | `timeout`, `delay`, `ttl` |
| Size / Capacity | `*Bytes`, `*KiB`, `*Count`, `*Limit` | `maxPayloadBytes`, `retryCount` | `maxSize`, `retries` |
| Instant / Timestamp | `*At` / `*_at` | `createdAt`, `expiresAt`, `lastSyncedAt` | `createdTime`, `expiry` |
| Calendar Date (no time) | `*Date` / `*On` / `*_date` / `*_on` | `billedOn`, `birthDate`, `effectiveDate` | `billingAt`, `birthTimestamp` |
| Currency / Ratios | `*Cents`, `*MinorUnits`, `*Bps`, `*Ratio` | `unitPriceCents`, `discountBps`, `taxRateRatio` | `price`, `discount`, `tax` |

## Measurement Types vs. Derived State (`*Metrics`, `*Bounds`, `*Snapshot`)

Reserve `*Metrics` strictly for **pure quantitative measurements** (counts, dimensions, timings, usage figures such as `UsageMetrics` or `TextMetrics`) so types do not silently turn into mixed-state grab-bags:

- **Geometry / layout dimensions only**: Prefer `*Bounds` or `*Geometry` (`SelectionBounds`, `ViewportBounds`).
- **Numeric counts only**: Prefer `*Counts` (`SelectionCounts`, `UnreadCounts`).
- **Mixed counts, entity IDs, flags, or derived capabilities**: Prefer `*Snapshot`, `*Observation`, or `*Projection` (`SelectionSnapshot`, `RunObservation`).

## Unprocessed & Boundary Representations (`raw` vs. Explicit Stage/Format)

`raw` is boundary-sensitive: it states only that data has not been processed, without specifying its **representation** (bytes, text, wire JSON) or **which step has not happened** (parsing, validation, escaping, normalization).

- **Keep `raw` when**:
  - Used as a short local variable inside a focused parser or adapter where input and output appear together (`parseDuration(raw: string)`, `const raw = await response.text()`).
  - Used in established low-level or protocol contracts where "untransformed/direct" is the exact contract (`rawBody` for signature verification, `rawSql` warning of non-parameterized queries, Rust `as_raw_fd` / `into_raw`).
- **Replace `raw` across module, API, UI, and storage boundaries**:
  - **By wire / physical representation**: `bodyBytes`, `fileBytes`, `unparsedJson`, `wireResponse`, `upstreamPayload` (never `rawData`, `rawPayload`, or `rawResult`).
  - **By security / trust boundary**: `unescapedHtml`, `untrustedInput`, `unsanitizedMarkdown` (explicitly surfaces XSS/injection risk).
  - **By domain lifecycle stage (for persistent stores & models)**: `ingestedEvents`, `sourceDocuments`, `verbatimTranscript`, `capturedSnapshot` (avoids decay into `raw_v2` as pipelines grow).

## State Machines Over Boolean Soup

When 2+ boolean flags represent mutually exclusive lifecycle states, replace them with a single explicit state union or enum:

- **Avoid**: `isIdle`, `isLoading`, `isSuccess`, `hasError`, `isCancelled`
- **Prefer**: `status: "idle" | "running" | "succeeded" | "failed" | "cancelled"` (plus optional `failureReason` or `errorCode` when `status === "failed"`).

## Error Types and Codes

- Name error types after the **failure domain**, not the HTTP status or handler name: `CredentialExpiredError`, `RateLimitExceededError`, `QuotaExhaustedError` (not `BadRequestError` or `AuthHandlerError`).
- Machine-readable error codes use stable `SCREAMING_SNAKE_CASE` or dot-namespaced tokens (`CREDENTIAL_EXPIRED`, `storage.quota_exhausted`), distinct from user-facing `statusMessage` or `diagnosticText`.

## Database, Environment Variables, Feature Flags, and Metrics

- **Database**: Use `snake_case` consistently. Pick singular or plural table names and stay consistent across the schema. Foreign keys follow `<referenced_table_singular>_id` (`account_id`). Boolean columns use `is_*` or `has_*` (`is_archived`), timestamps use `*_at` (`deleted_at`).
- **Environment variables**: `SCREAMING_SNAKE_CASE` with a clear namespace prefix (`APP_LOG_LEVEL`, `DB_POOL_MAX_CONNECTIONS`, `AUTH_TOKEN_TTL_SEC`). Include units on numeric env vars.
- **Feature flags**: Use positive domain booleans with a capability prefix (`billing_proration_enabled`, `editor_collab_enabled`), never negative flags (`disable_new_checkout`).
- **Metrics / Telemetry**: `<domain>_<subject>_<unit>` in `snake_case` (Prometheus style): `http_request_duration_seconds`, `queue_jobs_processed_total`, `cache_hit_ratio`.
