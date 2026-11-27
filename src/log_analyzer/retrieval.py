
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
    ):
        self.embedder = embedder
        self.vector_store = vector_store

    def retrieve(
        self,
        query: str,
        limit: int = 5,
        hostname: str | None = None,
        facility: str | None = None,
        min_severity: int | None = None,
        max_severity: int | None = None,
    ) -> list[RetrievedLog]:

        if not query.strip():
            raise ValueError("Query cannot be empty.")

        query_vector = self.embedder.embed_query(query)

        results = self.vector_store.search(
            query_vector=query_vector,
            limit=limit,
            hostname=hostname,
            facility=facility,
            min_severity=min_severity,
            max_severity=max_severity,
        )

        return [
            RetrievedLog(
                log=NetworkLog.model_validate(point.payload),
                score=point.score,
            )
            for point in results
        ]
