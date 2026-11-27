
from collections import Counter

from log_analyzer.models import NetworkLog


SEVERITY_LEVELS = {
    0: "Emergency",
    1: "Alert",
    2: "Critical",
    3: "Error",
    4: "Warning",
    5: "Notification",
    6: "Informational",
    7: "Debug",
}


def analyze_logs(logs: list[NetworkLog]) -> dict:
    severity_counts = Counter(
        log.severity for log in logs
    )

    hostname_counts = Counter(
        log.hostname for log in logs
    )

    critical_logs = [
        log for log in logs if log.severity <= 2
    ]

    return {
        "total_logs": len(logs),
        "severity_counts": {
            SEVERITY_LEVELS[level]: count
            for level, count in sorted(severity_counts.items())
        },
        "hostname_counts": dict(hostname_counts),
        "critical_logs": critical_logs,
    }
