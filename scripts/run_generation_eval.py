import json
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from log_analyzer.ingestion import ingest_log_file
from log_analyzer.embeddings import LogEmbedder
from log_analyzer.vector_store import LogVectorStore
from log_analyzer.retrieval import LogRetriever
from log_analyzer.llm import GroqLLM
from log_analyzer.rag_pipeline import RAGPipeline
from log_analyzer.generation_evaluation import GenerationEvaluator


PROJECT_ROOT = Path(__file__).resolve().parents[1]

LOG_FILE = PROJECT_ROOT / "data/raw/network_logs.log"

DATASET_FILE = (
    PROJECT_ROOT / "data/evaluation/golden_dataset_v2.json"
)

TOP_K = 3


def main():

    print("\n=== RAG Generation Evaluation ===\n")

    # 1. Load golden dataset
    with DATASET_FILE.open(encoding="utf-8") as file:
        dataset = json.load(file)

    cases = dataset["cases"]

    if not cases:
        raise RuntimeError("No evaluation cases found.")

    print(f"Dataset: {dataset['dataset_name']}")
    print(f"Evaluation cases: {len(cases)}")
    print(f"Top K: {TOP_K}")

    # 2. Ingest network logs
    print("\n[1/5] Ingesting network logs...")

    ingestion = ingest_log_file(LOG_FILE)

    if not ingestion.logs or ingestion.errors:
        raise RuntimeError("Check network log ingestion.")

    print(f"Parsed logs: {len(ingestion.logs)}")

    # 3. Generate embeddings
    print("\n[2/5] Generating embeddings...")

    embedder = LogEmbedder()
    vectors = embedder.embed_logs(ingestion.logs)

    print(f"Generated embeddings: {len(vectors)}")

    # 4. Create isolated Qdrant database
    print("\n[3/5] Initializing RAG pipeline...")

    with TemporaryDirectory() as temp_dir:

        vector_store = LogVectorStore(
            storage_path=temp_dir,
            collection_name="generation_evaluation",
        )

        try:
            vector_store.store_logs(
                logs=ingestion.logs,
                vectors=vectors,
            )

            retriever = LogRetriever(
                embedder=embedder,
                vector_store=vector_store,
                auto_filter=True,
            )

            pipeline = RAGPipeline(
                retriever=retriever,
                llm=GroqLLM(),
            )

            evaluator = GenerationEvaluator()

            results = []
            errors = []

            # 5. Evaluate generated answers
            print("\n[4/5] Evaluating generated answers...")

            for case in cases:

                print("\n" + "=" * 65)
                print(f"{case['id']} - {case['category']}")
                print(f"Question: {case['question']}")

                try:
                    response = pipeline.ask(
                        question=case["question"],
                        limit=TOP_K,
                    )

                    result = evaluator.evaluate(
                        case=case,
                        generated_answer=response.answer,
                    )

                    results.append(result)

                    print(f"\nGenerated answer:\n{result.generated_answer}")
                    print(f"\nReference answer:\n{result.reference_answer}")
                    print(f"\nRetrieved logs: {len(response.sources)}")
                    print(f"Matched facts: {result.matched_facts}")
                    print(f"Missing facts: {result.missing_facts}")
                    print(f"Forbidden matches: {result.forbidden_matches}")
                    print(f"Fact coverage: {result.fact_coverage:.3f}")
                    print(f"Expected abstention: {result.expected_abstention}")
                    print(f"Actual abstention: {result.actual_abstention}")
                    print(f"Abstention correct: {result.abstention_correct}")

                    status = "PASS" if result.passed else "FAIL"

                    print(f"Result: {status}")

                except Exception as exc:
                    errors.append(case["id"])
                    print(f"Evaluation error: {type(exc).__name__}: {exc}")

            # 6. Overall evaluation report
            print("\n[5/5] Generation evaluation summary")
            print("=" * 65)

            print(f"Total cases: {len(cases)}")
            print(f"Evaluated cases: {len(results)}")
            print(f"Execution errors: {len(errors)}")

            if errors:
                print(f"Error case IDs: {errors}")

            if not results:
                raise RuntimeError("No cases evaluated successfully.")

            passed = sum(r.passed for r in results)

            answerable = [
                r for r in results
                if not r.expected_abstention
            ]

            abstention_accuracy = mean(
                r.abstention_correct for r in results
            )

            forbidden_rate = mean(
                bool(r.forbidden_matches) for r in results
            )

            print(f"Passed cases: {passed}")
            print(f"Failed cases: {len(results) - passed}")

            if answerable:
                fact_coverage = mean(
                    r.fact_coverage for r in answerable
                )
                print(f"Mean fact coverage: {fact_coverage:.2%}")

            print(f"Abstention accuracy: {abstention_accuracy:.2%}")
            print(f"Forbidden phrase rate: {forbidden_rate:.2%}")
            print(f"Rule-based pass rate: {passed / len(results):.2%}")

            if errors:
                print("Warning: Metrics exclude execution errors.")

            print("=" * 65)

        finally:
            vector_store.close()

    print("\n=== Evaluation Completed ===")


if __name__ == "__main__":
    main()