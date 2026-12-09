# Rust Naming Conventions

Follow [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/naming.html) and RFC 430 alongside domain-driven ownership rules.

## Casing Matrix

| Source Object | Convention | Example |
| --- | --- | --- |
| Crate | `kebab-case` (package) / `snake_case` (lib) | `inference-contracts` / `inference_contracts` |
| Module / Directory / File | `snake_case` | `status/parser.rs` |
| Struct / Enum / Trait / Type Alias | `UpperCamelCase` | `RunObservation`, `ArchiveMember` |
| Function / Method / Variable / Field | `snake_case` | `restore_workspace`, `session_id` |
| Constant / Static | `SCREAMING_SNAKE_CASE` | `MAX_RETRY_ATTEMPTS` |
| Type Parameter | Concise `UpperCamelCase` | `T`, `E`, `Store` |
| Lifetime | Short lowercase | `'a`, `'src` |

- Treat acronyms as words in `UpperCamelCase`: `HttpClient`, `Uuid`, `JsonParser` (not `HTTPClient` or `UUID`).

## Conversion and Cost-Signaling Prefixes

Encode ownership and allocation cost in conversion method names:

| Prefix | Ownership | Cost | Example |
| --- | --- | --- | --- |
| `as_` | `&self -> &T` (borrowed view) | Free / O(1) | `as_str()`, `as_bytes()` |
| `to_` | `&self -> T` (new value) | Expensive / allocates | `to_string()`, `to_owned()`, `to_dto()` |
| `into_` | `self -> T` (consumes receiver) | Variable / moves ownership | `into_inner()`, `into_bytes()` |
| `from_` | Associated constructor from input | Variable | `from_utf8()`, `from_config()` |
| `try_` | Fallible operation returning `Result` | Variable | `try_parse()`, `try_lock()` |

- **Getters**: Omit `get_` on in-memory struct attribute accessors (`user.email()`, not `user.get_email()`). Explicit IPC/RPC boundary handlers may retain `get_` (`get_node`) because they name a boundary read operation rather than a field accessor.
- **Iterators**: Use `iter` (`&T`), `iter_mut` (`&mut T`), and `into_iter` (`T`).
- **Builders and constructors**: Use `new` for primary construction and `with_<option>` for builder-style configuration (`Client::new(url).with_timeout_ms(5000)`).
- **Error types**: End concrete error types with `Error` (`StorageError`, `ValidationError`). Preserve standard trait methods (`From`, `TryFrom`, `Display`).

## Module Layout and Ownership

- **No sibling stem collisions**: An unsplit module uses `<name>.rs`. Once `<name>/` exists for submodules, move the entry to `<name>/mod.rs`. Never keep both `<name>.rs` and `<name>/` as siblings, never create empty directories for file-only modules, and avoid `#[path]` indirection.
- **Explicit imports**: Use explicit imports and re-exports for project-owned business interfaces (`use super::*` is fine inside test modules; vendor preludes may use documented glob imports). Use `super::` for nearby sibling modules and `crate::` when repeated parent traversal obscures ownership.
- **Dependency direction**: Shared or foundation modules (`db/`, `contracts/`) must never depend on a feature module solely to reuse a helper.
- **Boundary roles**:
  - `contracts`: Wire/boundary shapes or shared trait boundaries.
  - `schema`: Storage layout or executable structural schema.
  - `validation`: Input/query validation policy.
  - `decode`: Persistence decoding.
  - `repository`: Persistence operations.

## CQS: `queries/` vs. `commands/`

Split read and write modules by **observable business effects**, not by transport macros (a `#[tauri::command]` or HTTP handler may be a query):

- `queries/`: Read-only projections and response mapping with no writes or side effects.
- `commands/`: Atomic state-changing operations, persistence writes, or OS/execution control (may return receipts or accepted identifiers).
- Mirror sub-domain filenames across both sides so data flow is obvious (`queries/relations.rs` reads what `commands/relations.rs` writes).

## Tests

- Keep unit tests close to their owning module under `tests/mod.rs`, with concrete subject files inside `tests/`.
- Business modules contain only `#[cfg(test)] mod tests;` (do not embed large test bodies inside production files).
- Keep test-only helpers behind `#[cfg(test)]`.
- Put public-API integration tests in crate-level `tests/`.
