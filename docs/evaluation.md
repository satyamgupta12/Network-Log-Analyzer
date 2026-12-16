# Retrieval evaluation

Run `uv run python scripts/run_retrieval_eval.py`. The runner uses 12 sample logs and golden dataset v2.0: 11 questions, 10 retrieval cases and one insufficient-evidence case excluded from retrieval metrics. It validates expected IDs, creates a temporary Qdrant store and retrieves once at K=4 for each question.

| Metric | K=2 | K=3 | K=4 |
|---|---:|---:|---:|
| Mean precision | .550 | .400 | .300 |
| Mean recall | .867 | .917 | .917 |
| MRR | .800 | .833 | .833 |

Reported results on 2026-12-16 match v1.1 after ID migration. Precision uses unique relevant hits divided by K; recall uses unique relevant hits divided by unique expected IDs; reciprocal rank is inverse rank of the first relevant hit, or zero. MRR averages reciprocal ranks. K=3 is a provisional operating point, not a production optimum.

Known failures: R1-specific question retrieves R2 events first; interface-down question misses a line-protocol event; OSPF failure and SSH success rank second. Future comparisons should retain frozen labels and expand held-out cases. Generation correctness, faithfulness, abstention and citation validity have not been benchmarked. These small synthetic results do not establish production reliability.
