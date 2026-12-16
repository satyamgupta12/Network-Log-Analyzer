
import json
from pathlib import Path

from log_analyzer.ingestion import ingest_log_file
from log_analyzer.log_ids import (
    generate_log_id,
    generate_point_id,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

LOG_FILE = PROJECT_ROOT / "data/raw/network_logs.log"

DATASET_FILE = (
    PROJECT_ROOT / "data/evaluation/golden_dataset.json"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "data/evaluation/golden_dataset_v2.json"
)


def main():
    ingestion = ingest_log_file(LOG_FILE)

    id_mapping = {}

    for log in ingestion.logs:
        old_id = generate_log_id(log)
        new_id = generate_point_id(log)

        if (
            old_id in id_mapping
            and id_mapping[old_id] != new_id
        ):
            raise ValueError(
                f"Ambiguous legacy ID: {old_id}"
            )

        id_mapping[old_id] = new_id

    with DATASET_FILE.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    if dataset["version"] != "1.1":
        raise ValueError("Expected dataset version 1.1")

    for case in dataset["cases"]:
        case["expected_log_ids"] = [
            id_mapping[old_id]
            for old_id in case["expected_log_ids"]
        ]

    dataset["version"] = "2.0"

    with OUTPUT_FILE.open("x", encoding="utf-8") as file:
        json.dump(dataset, file, indent=2)

    print(f"Migrated log IDs: {len(id_mapping)}")
    print(f"Evaluation cases: {len(dataset['cases'])}")
    print(f"Dataset saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
