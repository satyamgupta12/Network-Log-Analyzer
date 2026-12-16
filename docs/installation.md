# Local installation

Prerequisites: Python 3.12+, uv, Git, and a Groq API key for generation only. First embedding model download requires network access.

```powershell
git clone https://github.com/satyamgupta12/Network-Log-Analyzer.git
cd Network-Log-Analyzer
uv sync
uv run pytest -v
uv run python scripts/run_retrieval_eval.py
```

Create a local `.env` containing `GROQ_API_KEY=your_key_here`. Never commit credentials. Run `uv run python scripts/run_rag_demo.py` for interactive generation. The demo recreates `data/qdrant_e2e`; back up any needed contents first. Evaluation uses a temporary database and does not require Groq. Use synthetic or sanitized logs only.

See [troubleshooting](troubleshooting.md) for Windows and migration issues.
