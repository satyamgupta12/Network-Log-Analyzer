# Troubleshooting

| Symptom | Action |
|---|---|
| uv init OS error 2 | Verify working directory exists and is writable; inspect uv installation. Exact historical cause was not established. |
| pytest import file mismatch | Manual script renamed to inspect_log_ids.py; pytest testpaths restricted to tests. |
| UnboundLocalError: results | Build available_ids from ingestion.logs; build retrieved_ids only after retrieval. |
| LF/CRLF warning | Git line-ending conversion warning on Windows; inspect staged diff. |
| Hugging Face unauthenticated warning | Optional HF_TOKEN improves download limits; not required for a completed evaluation. |
| Qdrant lock | Close existing clients/processes before opening or renaming local storage. |
| Duplicate old records | Back up UUID4 storage and rebuild from source using UUID5. |

Run `uv run pytest -v` after changes. Inspect `git status` and `git --no-pager diff --cached` before committing. Keep `.env` and database backups out of Git.
