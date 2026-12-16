# Design decisions and roadmap

- Deterministic parsing before LLM generation: structured, testable evidence.
- Local Sentence Transformers embeddings: reproducible semantic retrieval without per-embedding API calls.
- Qdrant cosine search with metadata filters: semantic similarity plus explicit structured constraints.
- UUID5 canonical content IDs: idempotent ingestion, with documented identical-event deduplication tradeoff.
- Pure Python core before orchestration frameworks: reduce unnecessary dependencies.
- Implemented query understanding: regex for single R/SW/FW numeric hostname and BGP/OSPF facility, with ambiguous values left unfiltered initially. Explicit filters take precedence; conflicts are not rejected. SSH is represented by SEC_LOGIN in the sample logs.

Next: event-state classification, hybrid retrieval, threshold calibration, generation evaluation, citation validation and FastAPI. Longer-term: authorized read-only MCP diagnostics, anomaly detection, traffic forecasting, bounded LangGraph orchestration, dashboard and deployment. These are planned, not implemented.

At each milestone record implementation, tests, measured results, limitations and design changes. Preserve the evaluation baseline and avoid claiming unmeasured improvements.
