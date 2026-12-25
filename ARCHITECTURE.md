# Nyaya AI: National Judicial & AI Intelligence Architecture
Developer: Sharanya S

```mermaid
flowchart TD
  U[Browser] --> S[Python server: login, audit]
  S --> D[Deadline rules]
  S --> R[BM25 search + treatment flags]
  R --> A[AI claims, optional] --> V[Quote check, verifier, counter-evidence]
  S --> DB[(SQLite)]
  E[Case folder, command line] --> C[Cheque field comparison]
```

"National" is the long-term vision. Today it covers part of one workflow (Section 138),
with paraphrased law summaries and no bundled judgments.

Planned, not built: official-source ingestion, hybrid retrieval and reranker, precedent graph,
OCR, Indian languages, analytics, PostgreSQL/React deployment. See ROADMAP.md.
