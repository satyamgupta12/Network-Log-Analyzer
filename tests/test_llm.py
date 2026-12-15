
from types import SimpleNamespace

import pytest

from log_analyzer.llm import GroqLLM


class FakeCompletions:
    def create(self, **kwargs):
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="Interface GigabitEthernet0/1 went down."
                    )
                )
            ]
        )


class FakeClient:
    def __init__(self):
        self.chat = SimpleNamespace(
            completions=FakeCompletions()
        )


def test_generate_answer():
    llm = GroqLLM.__new__(GroqLLM)
    llm.client = FakeClient()
    llm.model = "openai/gpt-oss-20b"

    answer = llm.generate_answer(
        question="Why did the interface go down?",
        context="Log 1: Interface GigabitEthernet0/1 down",
    )

    assert answer == "Interface GigabitEthernet0/1 went down."


def test_generate_answer_rejects_empty_question():
    llm = GroqLLM.__new__(GroqLLM)

    with pytest.raises(ValueError, match="Question cannot be empty"):
        llm.generate_answer(
            question=" ",
            context="Some network logs",
        )


def test_generate_answer_rejects_empty_context():
    llm = GroqLLM.__new__(GroqLLM)

    with pytest.raises(ValueError, match="Context cannot be empty"):
        llm.generate_answer(
            question="Why did the interface go down?",
            context=" ",
        )
