# Generation evaluation

**Latest run** · 11/11 passed after the hostname prompt revision. [Compare both runs](#hostname-attribution-experiment).

## Baseline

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

## Hostname attribution experiment

[Prompt revision 52bef9a](https://github.com/satyamgupta12/Network-Log-Analyzer/commit/52bef9aa842aada224eb1995d680198d0d4767b5) changed only `llm.py`. The original prompt requested log numbers but left the reporting device implicit. Neither failed question explicitly requested that device. The evaluator required it so an operator could trace each event to the right equipment.

The revised prompt asks for the reporting hostname and log number together, separates events across devices and forbids guessing missing hostnames. It also makes insufficient-evidence wording explicit.

| Metric at K=3 | Baseline | Revised prompt |
|---|---:|---:|
| Rule-based passes | 9/11 (81.82%) | 11/11 (100%) |
| Mean required fact coverage, 10 answerable cases | 94.17% | 100% |
| Correct abstention decisions | 11/11 | 11/11 |
| Forbidden phrase matches | 0/11 | 0/11 |
| Execution errors | 0 | 0 |

EVAL-007 now associates R2 with BGP neighbor 10.0.0.2 reaching Established. EVAL-010 names SW2 for the failed admin SSH login from 192.168.1.50. Both answers cite Log 1 in their respective contexts. All nine previous passes held, including the DHCP abstention.

### Interview notes

**How did you choose the fix?** Both answers already contained the requested network details. I kept the rubric fixed and made the device attribution requirement explicit in the prompt.

**What did the gain establish?** The observed pass rate rose 18.18 percentage points on the same development set. One run per prompt cannot isolate sampling variability. A matching keyword does not verify that the cited log supports a claim. Next, test swapped hostnames, missing hostnames and incorrect log numbers against the actual retrieved evidence.

For a stronger benchmark, add unseen questions, several missing-evidence cases and deliberately contradictory answers. Report repeated runs separately. This small development set cannot establish production accuracy.
