import re

from log_analyzer.models import NetworkLog
import json
from datetime import timezone
from uuid import NAMESPACE_URL, uuid5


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

def generate_point_id(log: NetworkLog) -> str:
    """Generate a deterministic UUID for a network log."""

    payload = log.model_dump(mode="json")

    if log.timestamp.tzinfo is None:
        raise ValueError("Log timestamp must include a timezone.")

    payload["timestamp"] = (
        log.timestamp.astimezone(timezone.utc).isoformat()
    )

    canonical_data = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
    )

    return str(
        uuid5(
            NAMESPACE_URL,
            f"network-log-analyzer:v1:{canonical_data}",
        )
    )
