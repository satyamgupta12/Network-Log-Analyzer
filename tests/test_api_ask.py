from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from log_analyzer.api.main import create_app
from log_analyzer.api.dependencies import get_pipeline
from log_analyzer.rag_pipeline import RAGPipeline, RAGResponse
from log_analyzer.retrieval import RetrievedLog
from log_analyzer.parser import parse_log


@pytest.fixture
def mock_pipeline():
    return Mock(spec=RAGPipeline)


@pytest.fixture
def client(mock_pipeline):

    app = create_app(initialize_resources=False)

    app.dependency_overrides[get_pipeline] = (
        lambda: mock_pipeline
    )

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

def test_ask_success(client, mock_pipeline):

    log = parse_log(
        "2026-11-27T09:22:10Z R2 "
        "%BGP-5-ADJCHANGE: Neighbor 10.0.0.2 Down"
    )

    mock_pipeline.ask.return_value = RAGResponse(
        answer="R2 reported BGP neighbor 10.0.0.2 down.",
        sources=[
            RetrievedLog(
                log=log,
                score=0.89,
            )
        ],
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "Which BGP neighbor went down?",
            "top_k": 3,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "R2" in data["answer"]
    assert len(data["sources"]) == 1
    assert data["sources"][0]["hostname"] == "R2"
    assert data["sources"][0]["facility"] == "BGP"
    assert data["sources"][0]["score"] == 0.89

    mock_pipeline.ask.assert_called_once_with(
        question="Which BGP neighbor went down?",
        limit=3,
    )
def test_ask_no_results(client, mock_pipeline):

    mock_pipeline.ask.return_value = RAGResponse(
        answer="No relevant network logs were found.",
        sources=[],
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "What happened on R99?",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["sources"] == []
    assert "No relevant" in data["answer"]

    mock_pipeline.ask.assert_called_once_with(
        question="What happened on R99?",
        limit=3,
    )
@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"question": ""},
        {"question": "   "},
        {"question": "Show logs", "top_k": 0},
        {"question": "Show logs", "top_k": -1},
        {"question": "Show logs", "top_k": 11},
        {"question": "Show logs", "top_k": "3"},
        {"question": "Show logs", "top_k": True},
        {"question": "Show logs", "extra": "invalid"},
        {"question": "a" * 1001},
    ],
)
def test_invalid_ask_request(
    client,
    mock_pipeline,
    payload,
):

    response = client.post(
        "/api/v1/ask",
        json=payload,
    )

    assert response.status_code == 422

    mock_pipeline.ask.assert_not_called()