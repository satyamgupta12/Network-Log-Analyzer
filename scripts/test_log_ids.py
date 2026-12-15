
from pathlib import Path

from log_analyzer.ingestion import ingest_log_file
from log_analyzer.log_ids import generate_log_id


PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOG_FILE = PROJECT_ROOT / "data" / "raw" / "network_logs.log"


def main():
    ingestion = ingest_log_file(LOG_FILE)

    for log in ingestion.logs:
        print(
            f"{log.hostname}: "
            f"{generate_log_id(log)}"
        )


if __name__ == "__main__":
    main()
