# Python Naming Conventions

Combine PEP 8 with domain-driven ownership and explicit boundary naming.

## Casing Matrix

| Source Object | Convention | Example |
| --- | --- | --- |
| Distribution / CLI package | `kebab-case` | `agent-runtime` |
| Importable package / module | `snake_case` | `agent_runtime/checkpoints.py` |
| Class / Exception / Protocol / TypeAlias | `PascalCase` | `RunObservation`, `QuotaExceededError` |
| Function / Method / Variable / Parameter | `snake_case` | `restore_workspace`, `timeout_ms` |
| Constant | `SCREAMING_SNAKE_CASE` | `DEFAULT_CHUNK_SIZE_BYTES` |
| Internal / non-public helper | Single leading underscore `_snake_case` | `_build_request_headers` |

- Treat acronyms as words in `PascalCase`: `HttpClient`, `JsonDecoder`, `SqlRepository` (avoid mixing `HTTPClient` and `HttpResponse`).
- Reserve double leading underscores (`__attr`) strictly for avoiding subclass attribute name clashes; use single underscore (`_helper`) for module- or class-private internals.

## Protocols, Classes, and Models

- **No Java-style interface prefixes**: Name `Protocol` and `ABC` types after the capability or role (`BlobStorage`, `TokenVerifier`), never `IBlobStorage` or `BlobStorageImpl`. Name concrete implementations after their mechanism (`S3BlobStorage`, `LocalDiskBlobStorage`).
- **Separate wire schemas from domain models**: When using Pydantic or dataclasses, keep external/wire validation schemas in `schema/` or `contracts/` (`CreateInvoicePayload`, `InvoiceResponse`) and pure domain entities in `model/` (`Invoice`, `BillingCycle`). Do not pass raw `dict[str, Any]` across module boundaries under the name `data` or `metadata`.
- **Exceptions**: Always suffix custom exceptions with `Error` (`CredentialExpiredError`, `CheckpointCorruptedError`), never `Exception` or `Failed`.
- **Async functions**: Do not prefix async functions with `async_` (`fetch_manifest`, not `async_fetch_manifest`) unless a module intentionally exposes both sync and async variants side by side.
- **Avoid catch-all `__init__.py` barrels**: Keep `__init__.py` minimal. Export only intentional package-level public APIs via `__all__`; do not turn every subpackage `__init__.py` into a re-export dump.

## Modules and Packages

- Paths describe ownership; module names describe responsibility within that owner (`billing/reconciliation.py`, not `billing/billing_reconciliation.py`).
- Avoid `utils.py`, `helpers.py`, `common.py`, and `types.py` (which also shadows Python's stdlib `types` module!). Place helpers in their real owner or a concrete module (`text_normalization.py`, `retry_policy.py`).
- Never shadow Python builtins or stdlib modules (`id`, `type`, `list`, `dict`, `input`, `format`, `types`, `logging`, `json`, `email`). Use entity-scoped names (`account_id`, `content_type`, `output_format`).

## Tests (pytest)

- Mirror the package structure under `tests/` using `test_<subject>.py` (`tests/billing/test_reconciliation.py`).
- Name test functions as readable behavior specs: `def test_rejects_expired_token_on_refresh():`, not `def test_refresh_2():`.
- Name fixtures after the concrete resource or state they provide (`archived_workspace`, `expired_session_token`), not `mock_data` or `fixture_1`.
