
import re
from dataclasses import dataclass
from log_analyzer.event_classifier import EventState


@dataclass(frozen=True)
class QueryFilters:
    hostname: str | None = None
    facility: str | None = None
    event_state: str | None = None


class QueryUnderstanding:

    def extract_event_state(self, query: str) -> str | None:

        normalized_query = query.upper()

        # Avoid filtering negated queries
        if re.search(
            r"\b(?:NOT|NEVER|WITHOUT|NO)\b",
            normalized_query,
        ):
            return None

        network_context = bool(
            re.search(
                r"\b(?:INTERFACES?|LINKS?|BGP|OSPF|ADJACENCY|NEIGHBORS?)\b",
                normalized_query,
            )
        )

        auth_context = bool(
            re.search(
                r"\b(?:SSH|LOGINS?|AUTHENTICATION|AUTHENTICATED)\b",
                normalized_query,
            )
        )

        matched_states = set()

        if re.search(r"\bDOWN\b", normalized_query):
            matched_states.add(EventState.DOWN)

        if re.search(
            r"\b(?:UP|RECOVERED|RESTORED|RECOVERY)\b",
            normalized_query,
        ):
            matched_states.add(EventState.UP)

        if re.search(
            r"\b(?:FAILED|FAILURES?)\b",
            normalized_query,
        ):
            if network_context and auth_context:
                return None
            elif network_context:
                matched_states.add(EventState.DOWN)
            elif auth_context:
                matched_states.add(EventState.FAILURE)
            else:
                return None

        if re.search(
            r"\b(?:SUCCESS|SUCCESSFUL|SUCCESSFULLY)\b",
            normalized_query,
        ):
            matched_states.add(EventState.SUCCESS)

        if re.search(
            r"\b(?:DENIED|BLOCKED|REJECTED)\b",
            normalized_query,
        ):
            matched_states.add(EventState.DENIED)

        if len(matched_states) == 1:
            return next(iter(matched_states)).value

        return None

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
        event_state=self.extract_event_state(query),
    )
