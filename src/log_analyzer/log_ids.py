import re

from log_analyzer.models import NetworkLog


def generate_log_id(log: NetworkLog) -> str:
    """Generate a deterministic ID for a network log."""

    timestamp = log.timestamp.strftime("%H%M%S")

    hostname = re.sub(
        r"[^A-Z0-9]+", "_", log.hostname.upper()
    ).strip("_")

    mnemonic = re.sub(
        r"[^A-Z0-9]+", "_", log.mnemonic.upper()
    ).strip("_")

    message = log.message.upper()

    if re.search(r"\bDOWN\b", message):
        event = "DOWN"
    elif re.search(r"\bUP\b", message):
        event = "UP"
    else:
        event = "EVENT"

    return f"{hostname}_{mnemonic}_{event}_{timestamp}"