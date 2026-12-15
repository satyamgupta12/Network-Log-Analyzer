
import pytest

from log_analyzer.parser import parse_log
from log_analyzer.rag_pipeline import RAGPipeline
from log_analyzer.retrieval import RetrievedLog


class FakeRetriever:
    def __init__(self, results):
        self.results = results

    def retrieve(self, **kwargs):
        return self.results


class FakeLLM:
    def __init__(self):
        self.called = False

    def generate_answer(self, question, context):
        self.called = True
        assert "Hostname: R1" in context
        return "The interface went down according to the logs."


def test_rag_pipeline_with_retrieved_logs():
    log = parse_log(
        "2026-11-27T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/1 down"
    )

    retrieved_logs = [
        RetrievedLog(log=log, score=0.95)
    ]

    llm = FakeLLM()

    pipeline = RAGPipeline(
        retriever=FakeRetriever(retrieved_logs),
        llm=llm,
    )

    response = pipeline.ask(
        question="Why did the interface go down?",
        hostname="R1",
    )

    assert response.answer == (
        "The interface went down according to the logs."
    )
    assert len(response.sources) == 1
    assert llm.called is True


def test_rag_pipeline_without_retrieved_logs():
    llm = FakeLLM()

    pipeline = RAGPipeline(
        retriever=FakeRetriever([]),
        llm=llm,
    )

    response = pipeline.ask(
        question="Why did the interface go down?"
    )

    assert response.sources == []
    assert "No relevant network logs" in response.answer
    assert llm.called is False


def test_rag_pipeline_rejects_empty_question():
    pipeline = RAGPipeline(
        retriever=FakeRetriever([]),
        llm=FakeLLM(),
    )

    with pytest.raises(ValueError, match="Question cannot be empty"):
        pipeline.ask(question=" ")
