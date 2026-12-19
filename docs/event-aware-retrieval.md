# Event-aware network log retrieval

[Implementation](https://github.com/satyamgupta12/Network-Log-Analyzer/commit/661b6fbf556b97bc4c076baa3abe2feb1def6561) · Phase 2B

For “Which BGP neighbor went down on R2?”, a recovery log can mention the same router, neighbor and protocol. The retriever narrows the candidate set to R2, BGP and DOWN before ranking by vector similarity.

## How a query reaches Qdrant

1. During ingestion, `event_classifier.py` reads facility, mnemonic and message. LINK, LINEPROTO, BGP and OSPF transitions map to DOWN or UP. Login events map to FAILURE or SUCCESS. Recognized firewall denials map to DENIED. Unrecognized messages yield UNKNOWN.
2. `vector_store.py` adds `event_state` to the serialized payload. The original NetworkLog still supplies the deterministic point ID. Re-ingest older records before enabling state filters, since missing fields cannot match an exact state.
3. `query_understanding.py` treats “BGP failure” as DOWN and “login failure” as FAILURE. “Up and down” and recognized negations leave the state unset. This differs from UNKNOWN, which describes a stored record.
4. `retrieval.py` fills only missing filters when automatic filtering is enabled. An explicit UP overrides inferred DOWN. Qdrant combines active conditions with `must`. Retrieved logs and scores feed context construction.

## Reproduce the comparison

From the repository root, run the same dataset with both settings.

```powershell
uv run pytest -q
uv run python scripts/run_retrieval_eval.py
uv run python scripts/run_retrieval_eval.py --auto-filter
```

The local run reported 85 passing tests. Six retrieval scenarios use identical vectors to isolate filtering, including recovery, mixed states, disabled inference and explicit overrides.

| K | Precision baseline → filtered | Recall baseline → filtered | MRR baseline → filtered |
|---|---|---|---|
| 2 | .550 → .650 | .867 → .967 | .800 → 1.000 |
| 3 | .400 → .467 | .917 → 1.000 | .833 → 1.000 |
| 4 | .300 → .350 | .917 → 1.000 | .833 → 1.000 |

The 12 logs and 10 retrieval questions form a small development set. The two runs compare semantic search with all automatic filters together. An earlier hostname/facility run recorded MRR@2 of .900. To isolate state filtering, repeat that intermediate configuration on the same inputs.

Every filtered query ranked a relevant log first. OSPF failure and SSH success moved from rank two to one. The interface failure question needs three logs, so top two can recover at most two thirds. With seven single-answer and three multi-answer queries, fixed-denominator mean Precision@2 tops out at (7 × 1 + 3 × 2) / 20 = .65. K=3 is the smallest tested cutoff with full recall.

## Debugging and interview notes

- **OSPF appeared in a BGP result.** The retriever forwarded a missing facility. Restoring the inferred facility when the explicit argument is absent fixed the regression. Keep the assertion that exactly one BGP result matches.
- **A down event disappeared.** “Interface down” misses the current “state to down” rule. Fixtures now use the supported message format. Add held-out vendor variants before broadening rules.
- **Why use exact filters?** Similarity can rank opposite transitions together. Exact filters resolve known constraints but an incorrect inferred state can hide evidence. Evaluate paraphrases and inspect missed IDs.
- **What remains unmeasured?** Retrieval metrics do not establish answer accuracy. Next, check each generated claim against cited logs, compare required facts, assess relevance and test abstention on missing evidence.
