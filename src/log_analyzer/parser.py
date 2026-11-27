import re

from datetime import datetime

from log_analyzer.models import NetworkLog


LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\S+)\s+"
    r"(?P<hostname>\S+)\s+"
    r"%(?P<facility>[A-Z0-9_]+)-"
    r"(?P<severity>[0-7])-"
    r"(?P<mnemonic>[A-Z0-9_]+):\s*"
    r"(?P<message>.*)$"
)


def parse_log(raw_log: str) -> NetworkLog:
    match = LOG_PATTERN.match(raw_log.strip())

    if not match:
        raise ValueError(f"Invalid network log: {raw_log}")

    data = match.groupdict()

    data["timestamp"] = datetime.fromisoformat(
        data["timestamp"].replace("Z", "+00:00")
    )

    data["severity"] = int(data["severity"])

    return NetworkLog(**data)