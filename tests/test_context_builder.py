
from log_analyzer.context_builder import build_context
from log_analyzer.parser import parse_log
from log_analyzer.retrieval import RetrievedLog


def test_build_context():
    log = parse_log(
        "2026-11-27T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/1 down"
    )

    retrieved_logs = [
        RetrievedLog(log=log, score=0.9125)
    ]

    context = build_context(retrieved_logs)

    assert "Hostname: R1" in context
    assert "Severity: 3" in context
    assert "Interface GigabitEthernet0/1 down" in context
    assert "Similarity Score: 0.9125" in context


def test_build_context_with_no_logs():
    context = build_context([])

    assert context == "No relevant network logs were found."
