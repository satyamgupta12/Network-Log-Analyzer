# Generation evaluation baseline

[Implementation 149e128](https://github.com/satyamgupta12/Network-Log-Analyzer/commit/149e128418bbb771b4462207d4343a6502cdce76) · 20 December 2026

Nine of eleven responses passed the rule-based checks. Both failures omitted the reporting device. The answers supplied the requested facts, but the rubric also requires a hostname for operational traceability.

## Reproduce the run

From the repository root, configure GROQ_API_KEY locally for the live run. Use the sample logs. The live command sends retrieved context to Groq and can consume API quota.

```powershell
uv run pytest tests/test_generation_evaluation.py -q
uv run pytest -q
uv run python scripts/run_generation_eval.py
```

The developer reported 118 passing local tests, including 33 evaluator cases. The live benchmark is separate. The runner embeds 12 logs in temporary Qdrant storage and calls RAGPipeline.ask with automatic filters and K=3 for all cases in [golden_dataset_v2.json](../data/evaluation/golden_dataset_v2.json). A query without results uses the pipeline fallback. Generated text may vary across runs.

## Local results

| Measure | Result | Interpretation |
|---|---:|---|
| Completed | 11/11 | Zero execution errors. The script excludes errors from scores. |
| Rule-based pass rate | 9/11 (81.82%) | Eight answerable passes and one appropriate abstention |
| Mean fact coverage | 94.17% | Mean over ten answerable questions only |
| Abstention decisions | 11/11 | Ten answered and one declined |
| Forbidden phrase matches | 0/11 | No listed phrase detected. Other unsupported claims remain possible. |

[GenerationEvaluator](../src/log_analyzer/generation_evaluation.py) matches literal terms case-insensitively with word boundaries. An answerable case requires every term, no forbidden match and no abstention. An insufficient-evidence case requires an abstention and no forbidden match.

## Review the exceptions

- **EVAL-007** correctly named BGP neighbor 10.0.0.2 and its new state Established. Missing R2 reduced coverage to 2/3.
- **EVAL-010** identified the failed SSH attempt by admin from 192.168.1.50. Missing SW2 reduced coverage to 3/4.
- **EVAL-005** retrieved three unrelated logs. The answer declined to identify a device for DHCP exhaustion. “Cannot determine” satisfied the abstention rule despite missing the literal phrase “insufficient evidence”.

## Next experiment

Ask the model to pair each reported event with its source hostname and log number when supported. Keep the same questions, model, K, filters and scoring rules. Compare both omissions and check all previous passes for regressions. Inspect the cited log for each hostname. A keyword match alone cannot establish that a device was linked to the correct event.

For a stronger benchmark, add unseen questions, several missing-evidence cases and deliberately contradictory answers. Report repeated runs separately. This small development set cannot establish production accuracy.
