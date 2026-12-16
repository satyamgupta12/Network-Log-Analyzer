# Architecture

The current application is an offline, Python-based network log RAG prototype.

```mermaid
flowchart TD
 A[Raw Cisco-style logs] --> B[Parser and Pydantic models]
 B --> C[Sentence Transformers embeddings]
 C --> D[Local Qdrant]
 Q[Question] --> E[Query embedding]
 E --> F[Filtered vector search]
 D --> F
 F --> G[Context builder]
 G --> H[Groq LLM]
 H --> I[Answer and retrieved sources]
```

## Modules

| Module | Responsibility |
|---|---|
| models, parser, ingestion | Structured validation, parsing and error capture |
| analysis | Host/severity counts and critical events |
| embeddings | Normalized 384-dimensional all-MiniLM-L6-v2 embeddings |
| log_ids | Legacy display labels and deterministic UUID5 point IDs |
| vector_store | Local cosine search, metadata filters and upserts |
| retrieval | Query understanding, query embedding and typed retrieved logs |
| context_builder | Numbered evidence formatting |
| llm | Groq completion with evidence-grounding instructions |
| rag_pipeline | Retrieval, generation and source return |
| evaluation | Precision, recall and reciprocal rank |

## Boundaries

No live network collection, FastAPI, MCP, anomaly detection, forecasting, LangGraph or dashboard is implemented in the current baseline. Hybrid retrieval, relevance thresholds and citation validation are planned. Prompt instructions are not security guarantees. Local Qdrant is not a production multi-worker design.

## Automatic metadata filtering

`QueryUnderstanding.analyze` extracts a single R/SW/FW numeric hostname and BGP/OSPF facility using case-insensitive regex and sets. Multiple distinct matches leave that field unset. `LogRetriever(auto_filter=True)` fills missing filters before vector search; explicit values take precedence. Disable inference with `auto_filter=False`. Negation, arbitrary hostnames and event states are not supported yet. Conflicting explicit and inferred filters are not rejected.
