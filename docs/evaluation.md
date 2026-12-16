# Retrieval evaluation

Run `uv run python scripts/run_retrieval_eval.py`. The runner uses 12 sample logs and golden dataset v2.0: 11 questions, 10 retrieval cases and one insufficient-evidence case excluded from retrieval metrics. It validates expected IDs, creates a temporary Qdrant store and retrieves once at K=4 for each question.

| Metric | K=2 | K=3 | K=4 |
|---|---:|---:|---:|
| Mean precision | .550 | .400 | .300 |
| Mean recall | .867 | .917 | .917 |
| MRR | .800 | .833 | .833 |

Reported results on 2026-12-16 match v1.1 after ID migration. Precision uses unique relevant hits divided by K; recall uses unique relevant hits divided by unique expected IDs; reciprocal rank is inverse rank of the first relevant hit, or zero. MRR averages reciprocal ranks. K=3 is a provisional operating point, not a production optimum.

Known failures: R1-specific question retrieves R2 events first; interface-down question misses a line-protocol event; OSPF failure and SSH success rank second. Future comparisons should retain frozen labels and expand held-out cases. Generation correctness, faithfulness, abstention and citation validity have not been benchmarked. These small synthetic results do not establish production reliability.

## Automatic filtering experiment (2026-12-16)

Run baseline: `uv run python scripts/run_retrieval_eval.py`. Run treatment: `uv run python scripts/run_retrieval_eval.py --auto-filter`. Same 12 logs, 10 retrieval cases and K values. User-reported full regression suite: 39 passing tests.

| Metric | K=2 baseline / filtered | K=3 baseline / filtered | K=4 baseline / filtered |
|---|---|---|---|
| Precision | .550 / .650 | .400 / .433 | .300 / .325 |
| Recall | .867 / .967 | .917 / .967 | .917 / .967 |
| MRR | .800 / .900 | .833 / .900 | .833 / .900 |

EVAL-004 R1-specific retrieval improves from zero relevant hits at K=2 to both expected logs. FW1 and protocol queries return fewer unrelated records, even when fixed-K precision is unchanged. Remaining failures: missing line-protocol event in EVAL-001; OSPF failure and SSH success ranked second. K=2 is a provisional candidate on this corpus, not a changed application default. Fixed-K precision divides by K even when fewer results return. Small development dataset; held-out validation required.
