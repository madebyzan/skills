# Architecture Method — From Technical Source to Verified Diagram

A rigorous methodology for extracting system facts, selecting the right topology, controlling complexity, and auditing diagrams before delivery.

## 1. Fact Modeling (Internal Intermediate Spec)

Before planning layout or writing a prompt, distill the source material into a structured intermediate model. This is an internal working representation—never dump raw YAML into the diagram itself.

```yaml
scope:
  name: "System or subsystem name"
  diagram_type: pipeline | layered | service-topology | event-driven | rag-platform | control-data-plane
  includes: []
  excludes: []
nodes:
  - id: source_input
    name: "Component Name"
    type: external | boundary | service | process | datastore | model | decision | artifact
    responsibility: "One-line responsibility"
    layer: "Stage or architectural layer"
    evidence: explicit | inferred | unknown
edges:
  - from: source_input
    to: stage_a
    kind: data | sync-call | async-event | control | dependency | feedback
    label: "Concrete data object, verb, or condition"
    evidence: explicit | inferred | unknown
branches:
  - condition: "Branch trigger or predicate"
    paths: ["Path A", "Path B"]
    merge_at: "Target node ID or terminal state"
supporting_capabilities:
  - name: "Shared capability"
    serves: ["stage_a", "stage_b"]
    relation: dependency | data | control
    evidence: explicit | inferred | unknown
open_questions: []
```

**Evidence discipline**:
- `explicit`: Directly stated in the source material. Safe to draw as solid, definite structure.
- `inferred`: Structural grouping that preserves exact semantics (e.g., grouping three sequential cleaning steps into a named stage) without adding new runtime components.
- `unknown`: Unstated protocol, store, or call direction. Never draw as fact—omit or record in `open_questions`.

## 2. Topology Selection Matrix

Match the diagram layout to the system's actual architecture instead of defaulting every system to a horizontal pipeline:

| Architecture Archetype | Reading Direction | Structural Strategy | Key Guardrail |
| --- | --- | --- | --- |
| **Data / ETL / AI Pipeline** | Left -> Right (stages), Top -> Bottom (within stages) | Ordered stage containers with explicit entry artifacts on the left and output artifacts on the right | Make conditional branches, merges, and fallbacks explicit—never flatten into a false straight line |
| **Layered Application** | Top -> Bottom | Presentation / Experience -> Application / Domain -> Infrastructure | Show cross-layer calls with clear downward/upward arrowheads; never mix runtime layers with folder structure |
| **Service / Microservice** | Modular cluster or Left -> Right request flow | Distinct service boundaries; external systems outside the system boundary | Do not conflate logical services with physical deployment hosts unless drawing a deployment view |
| **Event-Driven** | Left -> Right or Hub-and-Spoke | Separate producers, event channels/brokers, and consumers | Use distinct line styles for async events vs. synchronous RPC/HTTP calls |
| **Data Platform / RAG** | Dual-track (Offline top/left, Online bottom/right) | Separate **Offline Build / Indexing** from **Online Query / Retrieval**, meeting at shared stores/indexes | Never merge offline ingestion and online inference into one ambiguous flow |
| **Control Plane + Data Plane** | Top (Control) over Bottom (Data) | Orchestration, policy, and scheduling above; high-throughput processing below | Use only when the source clearly separates control from data execution |

When a system combines **ordered processing stages** with **shared supporting services** (models, storage, orchestration), keep the primary pipeline as the visual centerpiece (65–75% of canvas) and place shared capabilities in a compact supporting band below or beside it (15–25%).

## 3. Node Types & Visual Semantics

Every entity type must carry distinct visual meaning. Never draw boundaries, services, stores, and artifacts as identical cards.

| Node Type | Visual Representation | Rules |
| --- | --- | --- |
| **External System / Actor** | Distinct entity outside the main system boundary | Never place inside the system-under-design container |
| **System / Subsystem Boundary** | Large dashed or heavier-stroke enclosing container | Represents ownership/scope only, not an executable step |
| **Service / Module** | Named rectangle with subtle rounded corners | Separate concise component title from one-line responsibility |
| **Processing Step** | Compact step block inside a stage container | Connect in verified execution or data-handoff order |
| **Data Store / Index** | Semantic cylinder, stacked disk, or layered index icon/box | Name what is stored; never invent a specific DB product |
| **AI / Model Capability** | Dedicated model node inside the supporting layer or stage | Distinguish LLM, Embedding, Reranker, or ASR only when stated in source |
| **Decision / Router** | Diamond or explicit branching node | Label every outgoing branch with its condition or outcome |
| **Data Object / Artifact** | Document sheet or lightweight tag/pill | Visually separate passive data from active processing components |

## 4. Edge & Relation Semantics

Never use an unlabeled generic arrow to represent different relationship types simultaneously.

| Relation Type | Line Style | Arrowhead & Direction | Labeling Rule |
| --- | --- | --- | --- |
| **Data Flow / Handoff** | Solid ink line | Source -> Consumer | Name the concrete artifact or dataset passed |
| **Synchronous Call** | Solid ink line (slightly firmer) | Caller -> Callee | Use an action verb (e.g., `validate()`, `query`) |
| **Asynchronous Event** | Dashed line | Producer -> Channel -> Consumer | Name the event or topic; draw broker only if stated |
| **Control / Orchestration** | Dotted or thin dashed line | Controller -> Controlled | Label with `schedule`, `trigger`, or policy action |
| **Runtime Dependency** | Subtle muted connector | Dependent -> Capability | Keep short; do not draw as primary data flow |
| **Feedback / Retry Loop** | Curved or stepped return line | Downstream -> Upstream | Draw only when explicitly documented; label trigger condition |

## 5. Complexity Budget & Decomposition

- **Overview target**: 6–15 primary nodes total; 3–6 core nodes per stage.
- **When to group**: If a linear path exceeds 7 sequential steps, group related steps into 3–5 named stages.
- **When to split**: If the diagram requires more than ~15 primary nodes, multiple crossing dependency lines, or sub-10px text to fit, split into **1 Overview Diagram** plus **1–3 Zoomed Detail Diagrams**.
- **Supporting-layer discipline**: The supporting band is not a junk drawer. Include only capabilities genuinely shared across multiple stages. Avoid drawing 10+ vertical arrows across the main canvas; use a clean shared bus/rail or compact scoped connection indicators.
- **Logical vs. Runtime scope**: Before adding logging, tracing, caching, retries, or secrets management, confirm whether the diagram is a **logical architecture** or an **operational/runtime architecture**.
- **Keep implementation minutiae out of overviews**: Field-by-field validation rules, full prompt templates, hyperparameter tables, and stack traces belong in detail docs or appendices, not overview diagrams.

## 6. Handling Incomplete Sources (Zero-Hallucination Rules)

| Source Mentions | Draw This | Never Invent This |
| --- | --- | --- |
| "Vector search" / "semantic index" | `Vector Search` / `Vector Index` | Pinecone, Milvus, Qdrant, pgvector |
| "Model service" / "LLM" | `Model Service` / `LLM` | API Gateway, Load Balancer, OpenAI/Anthropic branding |
| "Cache" | `Cache` | Redis, Memcached |
| "Storage" / "persistence" | `Data Storage` (with stored object names) | PostgreSQL, MongoDB, S3, Kafka |
| "Automatic retry" / "checkpointing" | `Retry & Checkpoint` capability | Cron job, Celery, RabbitMQ, SQS |
| "Step A then Step B" | Ordered stage/data handoff | Synchronous HTTP/RPC service call |

## 7. Pre-Delivery Audit Checklist

### P0 — Architecture Accuracy (Must All Pass)
- [ ] System boundaries cleanly separate internal components from external systems/actors.
- [ ] Every node traces to the source; no invented services, stores, queues, or cloud logos.
- [ ] Every arrow's origin, target, direction, and relation type match the source.
- [ ] Data objects/artifacts are visually distinct from executable services/steps.
- [ ] Critical branches, merges, and failure fallbacks are accurately represented.
- [ ] Shared supporting capabilities are separated from the primary execution flow.

### P1 — Information Design
- [ ] A reader can trace the primary flow from input to output in 5–10 seconds.
- [ ] Each node uses a concise name + at most 1–2 short lines of non-repetitive responsibility text.
- [ ] Technical terminology is consistent across the entire diagram.
- [ ] No unrequested metrics, KPIs, counts, latencies, or marketing slogans appear.
- [ ] Overview density stays clean without cramming implementation-level minutiae.

### P2 — Visual Execution
- [ ] Stroke weights, color tokens, and line-art icons follow one coherent visual system.
- [ ] Connectors do not cross text, icons, or unrelated cards; orthogonal routing is preferred.
- [ ] Grid alignment, spacing, and 8–12% outer margins are respected.
- [ ] All text (Latin, identifiers, and any CJK labels) is spelled accurately with zero truncation or garbling.
- [ ] Every label remains legible when scaled to the target document or slide viewport.
