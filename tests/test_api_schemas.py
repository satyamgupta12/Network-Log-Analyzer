import pytest

from pydantic import ValidationError

from log_analyzer.api.schemas import (
    AskRequest,
    AskResponse,
    SourceLogResponse,
)

def test_valid_request():
    request = AskRequest(
        question="Which BGP neighbor went down?",
        top_k=5,
    )

    assert request.question == "Which BGP neighbor went down?"
    assert request.top_k == 5


def test_default_top_k():
    request = AskRequest(question="What happened on R1?")

    assert request.top_k == 3


def test_question_whitespace_removal():
    request = AskRequest(question="   Show BGP events   ")

    assert request.question == "Show BGP events"


@pytest.mark.parametrize(
    "question",
    ["", "   ", "a" * 1001],
)
def test_invalid_question(question):
    with pytest.raises(ValidationError):
        AskRequest(question=question)


@pytest.mark.parametrize(
    "top_k",
    [0, -1, 11, "3", True, 2.5],
)
def test_invalid_top_k(top_k):
    with pytest.raises(ValidationError):
        AskRequest(
            question="Show network events",
            top_k=top_k,
        )


def test_unexpected_field():
    with pytest.raises(ValidationError):
        AskRequest(
            question="Show network events",
            unexpected="invalid",
        )
@pytest.fixture
def source_data():
    return {
        "timestamp": "2026-11-27T09:22:10Z",
        "hostname": "R2",
        "facility": "BGP",
        "severity": 5,
        "mnemonic": "ADJCHANGE",
        "message": "Neighbor 10.0.0.2 Down",
        "score": 0.89,
    }


def test_valid_source_log(source_data):
    source = SourceLogResponse(**source_data)

    assert source.hostname == "R2"
    assert source.facility == "BGP"
    assert source.score == 0.89


@pytest.mark.parametrize("severity", [-1, 8])
def test_invalid_severity(source_data, severity):
    source_data["severity"] = severity

    with pytest.raises(ValidationError):
        SourceLogResponse(**source_data)


@pytest.mark.parametrize(
    "score",
    [float("nan"), float("inf"), float("-inf")],
)
def test_invalid_score(source_data, score):
    source_data["score"] = score

    with pytest.raises(ValidationError):
        SourceLogResponse(**source_data)


def test_valid_ask_response(source_data):
    response = AskResponse(
        answer="R2 reported a BGP failure.",
        sources=[source_data],
    )

    assert len(response.sources) == 1
    assert isinstance(response.sources[0], SourceLogResponse)
    assert response.sources[0].hostname == "R2"


def test_empty_sources():
    response = AskResponse(
        answer="Insufficient evidence.",
        sources=[],
    )

    assert response.sources == []


def test_empty_answer():
    with pytest.raises(ValidationError):
        AskResponse(
            answer="",
            sources=[],
        )