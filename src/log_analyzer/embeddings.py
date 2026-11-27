
from sentence_transformers import SentenceTransformer

from log_analyzer.models import NetworkLog


class LogEmbedder:
    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    ):
        self.model = SentenceTransformer(model_name)

    @staticmethod
    def log_to_text(log: NetworkLog) -> str:
        """Convert a structured network log into searchable text."""
        return (
            f"Device: {log.hostname}. "
            f"Facility: {log.facility}. "
            f"Severity: {log.severity}. "
            f"Event: {log.mnemonic}. "
            f"Message: {log.message}"
        )

    def embed_logs(
        self,
        logs: list[NetworkLog],
    ) -> list[list[float]]:
        """Generate embeddings for multiple network logs."""
        if not logs:
            return []

        texts = [self.log_to_text(log) for log in logs]

        vectors = self.model.encode(
            texts,
            normalize_embeddings=True,
        )

        return vectors.tolist()

    def embed_query(self, query: str) -> list[float]:
        """Generate an embedding for a natural-language query."""
        vector = self.model.encode(
            query,
            normalize_embeddings=True,
        )

        return vector.tolist()
