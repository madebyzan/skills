# Example — Support Transcript QA & RAG Pipeline

This worked example demonstrates how to extract an accurate, noise-free architecture specification from a technical pipeline report without leaking benchmark metrics, promotional copy, or invented infrastructure.

## 1. Diagram Scope

- **System**: Offline processing pipeline that transforms raw customer support call recordings and ASR transcripts into normalized, conflict-resolved, fact-audited QA knowledge for a RAG retrieval foundation.
- **Topology**: 4-stage left-to-right data/AI pipeline with an explicit conditional branch inside Stage 2 and a compact shared supporting layer underneath.
- **Explicitly Excluded**: Online user query path, live call-center telephony infrastructure, and physical deployment topology (none are established in the source report).

## 2. External Inputs (Left, Outside System Boundary)

- Support Call Recordings
- ASR Transcripts

## 3. Primary Processing Pipeline (Center, Left -> Right)

### Stage 1: QA Extraction & Cleaning
- **Pre-Filter**: Drops calls lacking substantive answers or sufficient conversational context.
- **LLM QA Extractor**: Extracts candidate QA pairs per call using the configured LLM.
- **Transcript Normalizer**: Cleans ASR transcription noise, generalizes case-specific phrasing, and resolves intra-call contradictions.

### Stage 2: Semantic Deduplication
- **Normalized Exact Dedup**: Removes identical normalized question-answer pairs.
- **Question Embedding**: Generates vector representations for candidate questions.
- **Similarity Clustering**: Groups semantically equivalent questions via cosine similarity and Union-Find.
- **Tiered Adjudication (Explicit Branch)**:
  - *High-confidence path*: Rule-based automatic merge.
  - *Ambiguous path*: LLM semantic adjudication.
- **Final Exact Dedup**: Runs a closing exact-deduplication pass after branch merge.

### Stage 3: Conflict Resolution
- **Corpus Evidence Retrieval**: Retrieves supporting passages from the full transcript corpus.
- **LLM Evidence-Based Adjudication**: Resolves conflicting answers by preserving conditionally coexisting facts, selecting evidence-backed majority facts, and discarding unsupported mutually exclusive variants.

### Stage 4: Fact Audit
- **Critical Entity Verification**: Validates key domain entities against authoritative corpus references.
- **URL Verification**: Checks embedded links for accuracy.
- **Phone Number Verification**: Verifies service phone numbers against source records.

## 4. Outputs (Right, Outside Processing Boundary)

- Curated QA Knowledge Base
- RAG Retrieval Index

## 5. Shared Supporting Capabilities (Bottom Band)

- **Model Services**: LLM (extraction & semantic/conflict adjudication), Embedding Model (question vectorization).
- **Data Storage**: Raw Corpus, Intermediate Artifacts, Vector Index, Curated Knowledge.
- **Engineering Capabilities**: Task Orchestration, Checkpoint & Resume, Cache Reuse, Retry Handling.

## 6. Deliberate Exclusions & Diagramming Constraints

| Excluded Item | Why It Was Excluded |
| --- | --- |
| Call totals, QA counts, cluster counts, compression ratios, run durations, QPS | Result metrics belong in an evaluation report, not an architecture diagram |
| Vector dimension size (e.g., `1024-dim`) | Implementation parameter; omit from overview unless explicitly requested |
| Specific database/vector DB/queue/cloud products (e.g., PostgreSQL, Milvus, Kafka, S3) | Not established in the source report—never backfill concrete vendor products |
| Synchronous HTTP/RPC call labels between all 4 stages | Source establishes ordered stage handoffs, not synchronous service invocations |
| Flattening Stage 2 into a single box | Would hide the real Tiered Adjudication fork (Rule Auto-Merge vs. LLM Adjudication) |
| Merging Stage 3 and Stage 4 | Conflict Resolution (semantic/evidence adjudication) and Fact Audit (entity/URL/phone checks) are distinct responsibilities |

## 7. Ready-to-Use Prompt

See Section **G. Filled End-to-End Example Prompt** in `references/prompt-library.md` for the exact prompt derived from this specification.
