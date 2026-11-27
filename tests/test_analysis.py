
from log_analyzer.analysis import analyze_logs
from log_analyzer.parser import parse_log


def test_analyze_logs():
    raw_logs = [
        "2026-11-27T09:15:22Z R1 %LINK-3-UPDOWN: Interface down",
        "2026-11-27T09:16:05Z R1 %LINK-2-UPDOWN: Interface down",
        "2026-11-27T09:18:30Z SW1 %LINK-5-UPDOWN: Interface up",
    ]

    logs = [parse_log(line) for line in raw_logs]

    result = analyze_logs(logs)

    assert result["total_logs"] == 3
    assert result["severity_counts"]["Error"] == 1
    assert result["severity_counts"]["Critical"] == 1
    assert result["severity_counts"]["Notification"] == 1
    assert result["hostname_counts"]["R1"] == 2
    assert result["hostname_counts"]["SW1"] == 1
    assert len(result["critical_logs"]) == 1
