# Network Log Analyzer

An offline AI-assisted network troubleshooting prototype that parses Cisco-style logs, retrieves relevant events with vector search and generates evidence-grounded answers using Groq.

## Current capabilities

- Structured log parsing and error capture with Pydantic.
- Local 384-dimensional Sentence Transformers embeddings and Qdrant cosine search.
- Automatic hostname and BGP/OSPF facility inference, plus explicit hostname, facility and severity filters.
- Deterministic UUID5 identifiers and idempotent upserts.
- RAG answers with retrieved evidence and an offline retrieval evaluation suite.

## Quick start

```powershell
uv sync
uv run pytest -v
uv run python scripts/run_retrieval_eval.py
```

For generation, configure `GROQ_API_KEY` in a local `.env`, then run `uv run python scripts/run_rag_demo.py`. The demo recreates its local demo database; preserve needed data first.

## Documentation

- [Installation](docs/installation.md)
- [Architecture and modules](docs/architecture.md)
- [Data ingestion and identifiers](docs/data-ingestion.md)
- [Evaluation and baseline](docs/evaluation.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Design decisions and roadmap](docs/design-decisions.md)

Current baseline: Precision@3 0.400, Recall@3 0.917, MRR@3 0.833 on ten labeled retrieval questions over twelve sample logs. Not a production benchmark. Event-state classification, hybrid retrieval, generation evaluation, FastAPI and live network diagnostics remain planned.

Automatic filtering benchmark (same corpus): Precision@2 0.550 → 0.650, Recall@2 0.867 → 0.967, MRR@2 0.800 → 0.900. See [evaluation](docs/evaluation.md).
