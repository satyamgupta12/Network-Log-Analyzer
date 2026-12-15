
from dataclasses import dataclass

from log_analyzer.context_builder import build_context
from log_analyzer.llm import GroqLLM
from log_analyzer.retrieval import LogRetriever, RetrievedLog


@dataclass(frozen=True)
class RAGResponse:
    answer: str
    sources: list[RetrievedLog]


class RAGPipeline:
    def __init__(
        self,
        retriever: LogRetriever,
        llm: GroqLLM,
    ):
        self.retriever = retriever
        self.llm = llm

    def ask(
        self,
        question: str,
        limit: int = 5,
        hostname: str | None = None,
        facility: str | None = None,
        min_severity: int | None = None,
        max_severity: int | None = None,
    ) -> RAGResponse:

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        retrieved_logs = self.retriever.retrieve(
            query=question,
            limit=limit,
            hostname=hostname,
            facility=facility,
            min_severity=min_severity,
            max_severity=max_severity,
        )

        if not retrieved_logs:
            return RAGResponse(
                answer="No relevant network logs were found. "
                       "Unable to provide an evidence-based diagnosis.",
                sources=[],
            )

        context = build_context(retrieved_logs)

        answer = self.llm.generate_answer(
            question=question,
            context=context,
        )

        return RAGResponse(
            answer=answer,
            sources=retrieved_logs,
        )
