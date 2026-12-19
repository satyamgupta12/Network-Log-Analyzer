
from pathlib import Path
from log_analyzer.log_ids import generate_point_id


from qdrant_client import QdrantClient, models

from log_analyzer.models import NetworkLog
from log_analyzer.event_classifier import EventClassifier


class LogVectorStore:
    def __init__(
        self,
        storage_path: str = "data/qdrant",
        collection_name: str = "network_logs",
        vector_size: int = 384,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

        self.collection_name = collection_name
        self.vector_size = vector_size
        self.event_classifier = EventClassifier()

        self.client = QdrantClient(
            path=str(self.storage_path)
        )

        if not self.client.collection_exists(
            collection_name=self.collection_name
        ):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=self.vector_size,
                    distance=models.Distance.COSINE,
                ),
            )

    def store_logs(
        self,
        logs: list[NetworkLog],
        vectors: list[list[float]],
    ) -> int:
        if len(logs) != len(vectors):
            raise ValueError(
                "Each log must have exactly one embedding."
            )

        if not logs:
            return 0

        points = []

        for log, vector in zip(logs, vectors):

            payload = log.model_dump(mode="json")

            event_state = self.event_classifier.classify(log)

            payload["event_state"] = event_state.value

            points.append(
                models.PointStruct(
                id=generate_point_id(log),
                vector=vector,
                payload=payload,
        )
    )

        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
        )

        return len(points)

    
    def search(
        self,
        query_vector: list[float],
        limit: int = 5,
        hostname: str | None = None,
        facility: str | None = None,
        min_severity: int | None = None,
        max_severity: int | None = None,
        event_state: str | None = None,
    ):
        # Validate severity levels.
        for severity in (min_severity, max_severity):
            if severity is not None and not 0 <= severity <= 7:
                raise ValueError("Severity must be between 0 and 7.")

        if (
            min_severity is not None
            and max_severity is not None
            and min_severity > max_severity
        ):
            raise ValueError("min_severity cannot exceed max_severity.")

        # Build Qdrant metadata filters.
        conditions = []

        if hostname is not None:
            conditions.append(
                models.FieldCondition(
                    key="hostname",
                    match=models.MatchValue(value=hostname),
                )
            )

        if facility is not None:
            conditions.append(
                models.FieldCondition(
                    key="facility",
                    match=models.MatchValue(value=facility),
                )
            )

        if min_severity is not None or max_severity is not None:
            conditions.append(
                models.FieldCondition(
                    key="severity",
                    range=models.Range(
                        gte=min_severity,
                        lte=max_severity,
                    ),
                )
            )

        if event_state is not None:
            conditions.append(
            models.FieldCondition(
                key="event_state",
                match=models.MatchValue(
                    value=event_state
            ),
        )
    )

        query_filter = (
            models.Filter(must=conditions)
            if conditions
            else None
        )

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            query_filter=query_filter,
            limit=limit,
            with_payload=True,
        )

        return results.points
    def close(self):
        self.client.close()
