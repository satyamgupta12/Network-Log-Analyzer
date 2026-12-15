
from pathlib import Path
import shutil

from log_analyzer.ingestion import ingest_log_file
from log_analyzer.embeddings import LogEmbedder
from log_analyzer.vector_store import LogVectorStore
from log_analyzer.retrieval import LogRetriever
from log_analyzer.llm import GroqLLM
from log_analyzer.rag_pipeline import RAGPipeline


PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOG_FILE = PROJECT_ROOT / "data" / "raw" / "network_logs.log"
DEMO_DB = PROJECT_ROOT / "data" / "qdrant_e2e"


def main():
    print("\n=== Network Log Analyzer: RAG Demo ===\n")

    # 1. Ingest network logs
    print("[1/5] Ingesting network logs...")

    ingestion = ingest_log_file(LOG_FILE)

    print(f"Total lines: {ingestion.total_lines}")
    print(f"Successfully parsed: {len(ingestion.logs)}")
    print(f"Parsing errors: {len(ingestion.errors)}")

    if not ingestion.logs:
        raise RuntimeError("No valid network logs found.")

    # 2. Generate embeddings
    print("\n[2/5] Generating embeddings...")

    embedder = LogEmbedder()
    vectors = embedder.embed_logs(ingestion.logs)

    print(f"Generated {len(vectors)} embeddings.")

    # 3. Store logs in an isolated Qdrant database
    print("\n[3/5] Storing logs in Qdrant...")

    if DEMO_DB.exists():
        shutil.rmtree(DEMO_DB)

    vector_store = LogVectorStore(
        storage_path=str(DEMO_DB),
        collection_name="network_logs_demo",
    )

    try:
        stored_count = vector_store.store_logs(
            logs=ingestion.logs,
            vectors=vectors,
        )

        print(f"Stored {stored_count} logs.")

        # 4. Retrieve relevant logs and generate an answer
        print("\n[4/5] Initializing RAG pipeline...")

        retriever = LogRetriever(
            embedder=embedder,
            vector_store=vector_store,
        )

        llm = GroqLLM()

        pipeline = RAGPipeline(
            retriever=retriever,
            llm=llm,
        )

        question = input(
            "\nAsk a question about your network logs "
            "(press Enter for the default question): "
        ).strip()

        if not question:
            question = (
                "Summarize the important network events "
                "and identify any potential issues."
            )

        print("\n[5/5] Querying Groq with retrieved log evidence...")

        response = pipeline.ask(
            question=question,
            limit=5,
        )

        print("\n" + "=" * 60)
        print("RAG ANSWER")
        print("=" * 60)
        print(response.answer)

        print("\n" + "=" * 60)
        print("RETRIEVED SOURCE LOGS")
        print("=" * 60)

        for index, source in enumerate(response.sources, start=1):
            print(f"\nSource {index} | Score: {source.score:.4f}")
            print(f"Device: {source.log.hostname}")
            print(f"Severity: {source.log.severity}")
            print(f"Event: {source.log.mnemonic}")
            print(f"Message: {source.log.message}")

        print("\n=== RAG Demo Completed ===")

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
