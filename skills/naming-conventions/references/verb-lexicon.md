# Semantic Verb Lexicon

Use this lexicon as a semantic reference, not a closed token allowlist. Choose the verb that matches the actual operation and keep the same term for the same intent across languages (camelCase in TypeScript, snake_case in Rust and Python). New domain verbs are valid when their meaning is clear; never force an unrelated operation into a listed verb just to match the table.

## Public and Command Verbs

| Group | Intent | Verb |
| --- | --- | --- |
| Lifecycle | Create a durable business object | `create` |
| Lifecycle | Change fields of a business object | `update` |
| Lifecycle | Permanently delete a durable business object | `delete` |
| Lifecycle | Soft-delete a business object so undo can reverse it | `trash` |
| Lifecycle | Reconstruct a business object from soft deletion or a package | `restore` |
| Lifecycle | Delete an owned file, model, or temporary resource | `remove` |
| Lifecycle | Withdraw a granted relation or authority | `revoke` |
| Lifecycle | Take a durable object out of active use, reversibly | `archive` |
| Lifecycle | Return an archived object to active use | `unarchive` |
| Lifecycle | Change only the title or label of an object | `rename` |
| Lifecycle | Create a new revision of a revisioned object | `revise` |
| Lifecycle | Mark a durable object as a favorite | `favorite` |
| Lifecycle | Remove the favorite mark | `unfavorite` |
| Lifecycle | Activate a downloaded artifact as the running version | `install` |
| Lifecycle | Deactivate and remove an installed artifact | `uninstall` |
| Lifecycle | Drop uncommitted work, leaving nothing durable | `discard` |
| Lifecycle | Enable or disable a toggleable feature or extension | `enable` / `disable` |
| Persistence | Write the current state of a record idempotently | `save` |
| Persistence | Write client-produced bytes under application ownership | `persist` |
| Persistence | Record a business fact, audit event, or recent-activity history | `record` |
| Staged work | Create a temporary authorized resource pending completion | `stage` |
| Staged work | Finalize a staged resource | `commit` |
| Staged work | Apply a patch or a prepared command | `apply` |
| Staged work | Decline a staged proposal | `reject` |
| Staged work | Produce an editable proposal for review | `draft` |
| Staged work | Arrange work to run at a later lifecycle point | `schedule` |
| Async work | Begin a long-lived activity or service | `start` |
| Async work | End a running activity or service | `stop` |
| Async work | Abandon an in-flight job that has not finished | `cancel` |
| Async work | Record that a job already ended in error | `fail` |
| Async work | Execute one unit of queued work | `run` |
| Async work | Hand a client-produced result to the backend for recording | `submit` |
| Async work | Return a completed generation or response | `complete` |
| Async work | Close out a multi-step capture or workflow | `finalize` |
| Async work | Make a resource ready for a later operation | `prepare` |
| Async work | Suspend a running activity without abandoning it | `pause` |
| Async work | Continue a paused activity | `resume` |
| Async work | Run failed work again as a new attempt | `retry` |
| Async work | Subscribe to state snapshots of a running activity | `observe` |
| Async work | Accept work for later execution | `request` |
| Async work | Wait for a defined lifecycle condition | `await` |
| Read | Read one known identity | `get` |
| Read | Return a collection | `list` |
| Read | Query by free text or criteria | `search` |
| Read | Load a durable aggregate or session projection | `load` |
| Read | Read from a network boundary | `fetch` |
| Read | Assemble a snapshot or aggregate representation | `collect` |
| Read | Show or produce a non-committing view of content | `preview` |
| Read | Examine a boundary resource or installation | `inspect` |
| Read | Discover system installations or capabilities | `detect` |
| Sync | Bring derived state back in sync | `reconcile` |
| Sync | Discard and reconstruct a derived index | `rebuild` |
| Sync | Re-read from the authoritative source | `refresh` |
| Sync | Return persisted state to its baseline | `reset` |
| Sync | Write a copy for safekeeping | `backup` |
| Assignment | Assign a scalar or preference directly | `set` |
| Assignment | Record a state transition or timestamp | `mark` |
| Assignment | Reserve a managed output path | `allocate` |
| Assignment | Move an object between containers | `move` |
| Assignment | Append to an ordered stream | `append` |
| Assignment | Reveal a resource in its owning surface | `open` |
| Assignment | Choose which of several alternatives is active | `select` |
| Assignment | Fork a linear sequence into a new branch | `branch` |
| Transfer | Bring external data under app ownership | `import` |
| Transfer | Write app-owned data to a user-selected location | `export` |
| Transfer | Transfer bytes down from a remote source | `download` |
| Transfer | Transfer bytes up to a remote destination | `upload` |
| Transfer | Store a network response for reuse | `cache` |
| Transfer | Write content to the system clipboard | `copy` |
| Compare | Compare local state against an authoritative source | `check` |
| Compare | Check an input against invariants without writing | `validate` |
| Production | Produce model/AI-generated text or artifacts | `generate` |
| Production | Produce deterministic rendered media or artifacts | `render` |
| Production | Execute a transformation producing a derived asset | `derive` |
| Production | Produce a copy of an existing object | `duplicate` |
| Production | Reverse or re-apply a recorded edit | `undo` / `redo` |
| Response | Confirm receipt of a request so its owner stops waiting | `acknowledge` |
| Response | Record a user decision on a pending request or review | `decide` |
| Response | Close a transient surface without acting on its content | `dismiss` |
| Authority | Record consent for a guarded use | `authorize` |
| Authority | Supply user configuration to a published definition | `configure` |
| Authority | Establish or end an authorized external connection | `connect` / `disconnect` |

## Internal Persistence and Local Verbs

Keep implementation-level persistence verbs inside storage or local layers; do not leak `insert` or `upsert` into public IPC or API boundaries. Read verbs (`get`, `load`, `find`, `read`) may appear at public boundaries when they accurately describe the public intent.

| Intent | Verb |
| --- | --- |
| Read one known identity without I/O (or explicit IPC read) | `get` |
| Read one known identity or assemble a durable aggregate through I/O | `load` |
| Locate something that may not exist | `find` |
| Read raw files or bytes | `read` |
| Derive a final value from inputs or fallbacks | `resolve` |
| Purely assemble a representation in memory | `build` |
| Receive an event or protocol message | `handle` |
| Insert a persistence row | `insert` |
| Idempotent insert or update inside one persistence module | `upsert` |
| Replace a business object wholesale | `replace` |
| Wipe a collection | `clear` |
| Drop records past a retention window | `prune` |
| Adopt or clean up orphaned resources | `reclaim` |

## Key Disambiguation Rules

- **`record` vs. `track` vs. `log` vs. `mark`**:
  - Use `record` to persist or append a business fact, audit event, or recent-activity history (`recordSpaceOpened`, `recordAudit`) without implying primary workflow orchestration. Note that `record*` is a clean **verb**, whereas `*Record` as a generic **noun** suffix remains a smell.
  - Use `track` strictly for product analytics or telemetry instrumentation (`trackCheckoutCompleted`).
  - Use `log` strictly for technical diagnostic output (`logRequestError`).
  - Use `mark` for lightweight state-flag or timestamp transitions (`markMessageRead`, `markSpaceOpened` inside a narrow recent-list module).
- **Getters in Rust vs. IPC**: In-memory Rust attribute getters usually omit `get_` (following Rust API Guidelines and RFC 430). Explicit IPC or RPC read boundaries may retain `get_` because they name a boundary operation rather than an attribute accessor.
- **`get` vs. `load` at boundaries**: Use `get_<entity>` to read one known identity; use `load_<aggregate>` to assemble durable session state, snapshots, or projections. I/O alone does not dictate the choice.
- **`availability` vs. `capabilities`**: Use `availability` for read readiness; use `capabilities` for a supported operation set.
- **Tool and execution I/O**: Use `context` for invocation inputs or execution context and `output` for produced artifacts or responses. Keep upstream vendor tool-result fields unchanged.
