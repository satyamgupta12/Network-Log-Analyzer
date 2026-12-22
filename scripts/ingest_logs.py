from pathlib import Path

from log_analyzer.ingestion import ingest_log_file
from log_analyzer.embeddings import LogEmbedder
from log_analyzer.vector_store import LogVectorStore


PROJECT_ROOT = Path(__file__).resolve().parents[1]

LOG_FILE = PROJECT_ROOT / "data/raw/network_logs.log"
DB_PATH = PROJECT_ROOT / "data/qdrant"


def main():

    print("\n=== Persistent Network Log Ingestion ===\n")

    # 1. Parse network logs
    print("[1/4] Parsing network logs...")

    ingestion = ingest_log_file(LOG_FILE)

    print(f"Total lines: {ingestion.total_lines}")
    print(f"Parsed logs: {len(ingestion.logs)}")
    print(f"Parsing errors: {len(ingestion.errors)}")

    if not ingestion.logs or ingestion.errors:
        raise RuntimeError(
            "Verify network logs before ingestion."
        )

    # 2. Generate embeddings
    print("\n[2/4] Generating embeddings...")

    embedder = LogEmbedder()

    vectors = embedder.embed_logs(ingestion.logs)

    print(f"Generated embeddings: {len(vectors)}")

    # 3. Store logs permanently
    print("\n[3/4] Storing logs in Qdrant...")

    store = LogVectorStore(
        storage_path=str(DB_PATH)
    )

    try:
        stored_count = store.store_logs(
            logs=ingestion.logs,
            vectors=vectors,
        )

        print(f"Upserted logs: {stored_count}")

        # 4. Verify stored data
        print("\n[4/4] Verifying persistent storage...")

        total_points = store.client.count(
            collection_name=store.collection_name,
            exact=True,
        ).count

        print(f"Collection: {store.collection_name}")
        print(f"Total stored points: {total_points}")

        points, _ = store.client.scroll(
            collection_name=store.collection_name,
            limit=1,
            with_payload=True,
        )

        if points:
            print("\nSample stored payload:")
            print(points[0].payload)

    finally:
        store.close()

    print("\n=== Ingestion Completed ===")


if __name__ == "__main__":
    main()