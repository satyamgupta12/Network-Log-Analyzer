
from pathlib import Path

from log_analyzer.models import (
    IngestionResult,
    LogIngestionError,
)
from log_analyzer.parser import parse_log


def ingest_log_file(file_path: str | Path) -> IngestionResult:
    logs = []
    errors = []
    total_lines = 0

    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        for line_number, raw_line in enumerate(file, start=1):
            total_lines += 1

            if not raw_line.strip():
                continue

            try:
                parsed_log = parse_log(raw_line)
                logs.append(parsed_log)

            except ValueError as exc:
                errors.append(
                    LogIngestionError(
                        line_number=line_number,
                        raw_line=raw_line.strip(),
                        error=str(exc),
                    )
                )

    return IngestionResult(
        total_lines=total_lines,
        logs=logs,
        errors=errors,
    )
