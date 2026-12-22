# FastAPI guide for network log investigations

[Implementation 3ece491](https://github.com/satyamgupta12/Network-Log-Analyzer/commit/3ece4914ed22ec6f4976a80db424041e2ab8f46c)

## Start locally

Set GROQ_API_KEY in your local .env file. Use sample logs because live requests can send retrieved evidence to Groq. Stop Uvicorn before ingestion so only one process opens embedded Qdrant. Run from the repository root.

```powershell
uv sync
uv run python scripts/ingest_logs.py
uv run uvicorn log_analyzer.api.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs). GET /health checks liveness. It cannot tell whether logs are indexed.

**Empty results after ingestion?** The script resolves data/qdrant from the project root. The API resolves it from the working directory. Check that both paths agree. Two local ingestions of the same 12 logs left 12 points in network_logs because stable IDs allow upserts.

## POST /api/v1/ask

The API trims the question and accepts 1–1,000 characters. Optional top_k is a strict integer from 1 to 10, default 3. Unknown fields are rejected.

```json
{"question":"Which BGP neighbor went down on R2?","top_k":3}
```

Example with the observed source and a shortened answer:

```json
{
  "answer": "R2 reported neighbor 10.0.0.2 going from Established to Idle (Log 1).",
  "sources": [{
    "timestamp": "2026-11-27T09:22:10Z",
    "hostname": "R2",
    "facility": "BGP",
    "severity": 5,
    "mnemonic": "ADJCHANGE",
    "message": "neighbor 10.0.0.2 Down BGP state changed from Established to Idle",
    "score": 0.6256033236741335
  }]
}
```

The score measures vector similarity. It cannot establish answer accuracy. Filters can leave fewer than top_k results.

## Request lifecycle

1. The application factory registers routes. Lifespan creates the Groq client, embedding model, local store, retriever and pipeline once per worker. Use a single worker with embedded Qdrant.
2. FastAPI validates the body and resolves get_pipeline from app.state. A missing pipeline yields HTTP 503. Startup failure can prevent the server from accepting requests entirely.
3. The route passes question and limit to the pipeline. Retrieval combines inferred filters with vector search. Zero results trigger a fallback without generation. Otherwise Groq receives the retrieved context.
4. The route maps each retrieved log to SourceLogResponse. On shutdown, ExitStack closes the store and Groq client.

## Live checks

| Scenario | Observed behaviour |
|---|---|
| BGP failure on R2 | One matching down event, neighbor 10.0.0.2 |
| DHCP exhaustion | Three unrelated sources. The model declined to name a device. |
| Interface failures | Three records across R1 Gi0/1 and R2 Gi0/2 |
| Empty question and negative top_k | HTTP 422 with two validation errors |
| Unknown R99 | Empty sources and the no-evidence fallback |

The DHCP answer used “not possible to determine”. Include this paraphrase when testing the regex abstention detector.

## Tests and interview notes

```powershell
uv run pytest tests/test_api_ask.py -v
uv run pytest -q
```

The developer reported 159 local passes, including 41 API cases (3 health, 22 schema, 4 dependency and 12 ask).

**Why separate ingestion from serving?** A restart reuses stored vectors without re-embedding the corpus.

**What do the API tests prove?** The ask tests disable resource initialization and override get_pipeline with a mock. They verify validation, argument forwarding and response mapping. Invalid requests never call the mocked pipeline. The live checks exercise the real retrieval and generation paths.
