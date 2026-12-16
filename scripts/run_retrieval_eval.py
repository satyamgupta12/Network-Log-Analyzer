import argparse
import json
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from log_analyzer.ingestion import ingest_log_file
from log_analyzer.embeddings import LogEmbedder
from log_analyzer.vector_store import LogVectorStore
from log_analyzer.retrieval import LogRetriever
from log_analyzer.log_ids import generate_point_id
from log_analyzer.evaluation import (
    precision_at_k,
    recall_at_k,
    mean_reciprocal_rank,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

LOG_FILE = PROJECT_ROOT / "data" / "raw" / "network_logs.log"
DATASET_FILE = (
    PROJECT_ROOT / "data/evaluation/golden_dataset_v2.json"
)

K_VALUES = [2, 3, 4]
MAX_K = max(K_VALUES)


def main():

    parser = argparse.ArgumentParser(
        description="Evaluate network log retrieval."
    )
    parser.add_argument(
        "--auto-filter",
        action="store_true",
        help="Enable automatic metadata filtering.",
    )
    args = parser.parse_args()
    print("\n=== RAG Retrieval Evaluation ===\n")
    print(f"Automatic filtering: {args.auto_filter}")

    # 1. Load evaluation dataset
    with DATASET_FILE.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    cases = [
        case
        for case in dataset["cases"]
        if case["evaluate_retrieval"]
    ]

    if not cases:
        raise RuntimeError("No retrieval evaluation cases found.")

    print(f"Dataset: {dataset['dataset_name']}")
    print(f"Retrieval evaluation cases: {len(cases)}")
    print(f"K values: {K_VALUES}")
    print(f"Maximum K: {MAX_K}")

    # 2. Ingest network logs
    print("\n[1/4] Ingesting network logs...")

    ingestion = ingest_log_file(LOG_FILE)

    if not ingestion.logs:
        raise RuntimeError("No valid network logs found.")

    available_ids = {
    generate_point_id(log)
    for log in ingestion.logs
    }

    expected_ids = {
        log_id
        for case in cases
        for log_id in case["expected_log_ids"]
    }

    missing_ids = expected_ids - available_ids

    if missing_ids:
        raise ValueError(
            f"Expected log IDs missing from source logs: {missing_ids}"
        )

    print(f"Parsed logs: {len(ingestion.logs)}")
    print(f"Stable log IDs verified: {len(available_ids)}")

    # 3. Generate embeddings and prepare isolated Qdrant
    print("\n[2/4] Generating embeddings...")

    embedder = LogEmbedder()
    vectors = embedder.embed_logs(ingestion.logs)

    print(f"Generated embeddings: {len(vectors)}")

    # Separate metric collections for each K
    metrics = {
        k: {
            "precision": [],
            "recall": [],
            "mrr": [],
        }
        for k in K_VALUES
    }

    # Temporary Qdrant database: existing data is preserved.
    with TemporaryDirectory(prefix="network-log-eval-") as temp_dir:
        vector_store = LogVectorStore(
            storage_path=temp_dir,
            collection_name="network_logs_eval",
        )

        try:
            vector_store.store_logs(
                logs=ingestion.logs,
                vectors=vectors,
            )

            retriever = LogRetriever(
                embedder=embedder,
                vector_store=vector_store,
                auto_filter=args.auto_filter,
            )

            # 4. Evaluate each question
            print("\n[3/4] Running retrieval evaluations...")

            for case in cases:
                question = case["question"]
                relevant_ids = case["expected_log_ids"]

                # Retrieve the maximum number of results only once.
                results = retriever.retrieve(
                    query=question,
                    limit=MAX_K,
                )

                retrieved_ids = [
                    generate_point_id(result.log)
                    for result in results
                ]

                print(f"\n{case['id']} - {case['category']}")
                print(f"Question: {question}")
                print(f"Expected IDs: {relevant_ids}")

                # Evaluate the same ranking at different K values.
                for k in K_VALUES:
                    top_k_ids = retrieved_ids[:k]

                    precision = precision_at_k(
                        top_k_ids,
                        relevant_ids,
                        k=k,
                    )

                    recall = recall_at_k(
                        top_k_ids,
                        relevant_ids,
                        k=k,
                    )

                    mrr = mean_reciprocal_rank(
                        top_k_ids,
                        relevant_ids,
                    )

                    metrics[k]["precision"].append(precision)
                    metrics[k]["recall"].append(recall)
                    metrics[k]["mrr"].append(mrr)

                    print(f"\n  K = {k}")
                    print(f"  Retrieved IDs: {top_k_ids}")
                    print(f"  Precision@{k}: {precision:.3f}")
                    print(f"  Recall@{k}:    {recall:.3f}")
                    print(f"  MRR@{k}:       {mrr:.3f}")

        finally:
            vector_store.close()

    # 5. Aggregate and compare results
    print("\n[4/4] Evaluation comparison")

    print("=" * 65)
    print(f"{'Metric':<20}{'K=2':>12}{'K=3':>12}{'K=4':>12}")
    print("-" * 65)

    for metric_name, metric_key in [
        ("Mean Precision@K", "precision"),
        ("Mean Recall@K", "recall"),
        ("Mean MRR@K", "mrr"),
    ]:
        values = [
            mean(metrics[k][metric_key])
            for k in K_VALUES
        ]

        print(
            f"{metric_name:<20}"
            f"{values[0]:>12.3f}"
            f"{values[1]:>12.3f}"
            f"{values[2]:>12.3f}"
        )

    print("=" * 65)
    print(f"Evaluated cases: {len(cases)}")
    print(f"Metric configurations: {len(cases) * len(K_VALUES)}")
    print("\n=== Evaluation Completed ===")


if __name__ == "__main__":
    main()
