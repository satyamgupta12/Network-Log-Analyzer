
from log_analyzer.retrieval import RetrievedLog


def build_context(
    retrieved_logs: list[RetrievedLog],
) -> str:
    if not retrieved_logs:
        return "No relevant network logs were found."

    context_parts = []

    for index, result in enumerate(retrieved_logs, start=1):
        log = result.log

        context_parts.append(
            f"""Log {index}:
Timestamp: {log.timestamp.isoformat()}
Hostname: {log.hostname}
Facility: {log.facility}
Severity: {log.severity}
Event: {log.mnemonic}
Message: {log.message}
Similarity Score: {result.score:.4f}"""
        )

    return "\n\n".join(context_parts)
