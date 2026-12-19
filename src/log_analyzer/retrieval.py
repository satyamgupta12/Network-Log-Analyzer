from log_analyzer.query_understanding import QueryUnderstanding
from dataclasses import dataclass

from log_analyzer.embeddings import LogEmbedder
from log_analyzer.models import NetworkLog
from log_analyzer.vector_store import LogVectorStore


@dataclass(frozen=True)
class RetrievedLog:
    log: NetworkLog
    score: float


class LogRetriever:
    def __init__(
        self,
        embedder: LogEmbedder,
        vector_store: LogVectorStore,
        auto_filter: bool = True,
    ):
        self.embedder = embedder
        self.vector_store = vector_store
        self.query_understanding = QueryUnderstanding()
        self.auto_filter = auto_filter

    def retrieve(
        self,
        query: str,
        limit: int = 5,
        hostname: str | None = None,
        facility: str | None = None,
        min_severity: int | None = None,
        max_severity: int | None = None,
        event_state: str | None = None,
    ) -> list[RetrievedLog]:

        if not query.strip():
            raise ValueError("Query cannot be empty.")
        if self.auto_filter:
            inferred_filters = self.query_understanding.analyze(query)

            if hostname is None:
                hostname = inferred_filters.hostname

            if facility is None:
                facility = inferred_filters.facility

            if event_state is None:
                event_state = inferred_filters.event_state

        query_vector = self.embedder.embed_query(query)

        results = self.vector_store.search(
            query_vector=query_vector,
            limit=limit,
            hostname=hostname,
            facility=facility,
            min_severity=min_severity,
            max_severity=max_severity,
            event_state=event_state,
        )     

        return [
            RetrievedLog(
                log=NetworkLog.model_validate(point.payload),
                score=point.score,
            )
            for point in results
        ]
