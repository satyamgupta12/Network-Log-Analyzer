
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class QueryFilters:
    hostname: str | None = None
    facility: str | None = None


class QueryUnderstanding:

    def analyze(self, query: str) -> QueryFilters:

        if not query.strip():
            raise ValueError("Query cannot be empty.")

        normalized_query = query.upper()

        # Extract hostname
        hostnames = set(
            re.findall(
                r"\b(?:R|SW|FW)\d+\b",
                normalized_query,
            )
        )

        hostname = (
            next(iter(hostnames))
            if len(hostnames) == 1
            else None
        )

        # Extract network protocol
        facilities = set(
            re.findall(
                r"\b(?:BGP|OSPF)\b",
                normalized_query,
            )
        )

        facility = (
            next(iter(facilities))
            if len(facilities) == 1
            else None
        )

        return QueryFilters(
            hostname=hostname,
            facility=facility,
        )
