from unittest.mock import Mock

import pytest
from fastapi import HTTPException, Request

from log_analyzer.api.main import create_app
from log_analyzer.api.dependencies import (
    get_pipeline,
    get_retriever,
)
from log_analyzer.rag_pipeline import RAGPipeline
from log_analyzer.retrieval import LogRetriever


@pytest.fixture
def app():
    return create_app(initialize_resources=False)


@pytest.fixture
def request_obj(app):
    return Request({
        "type": "http",
        "app": app,
    })


def test_get_pipeline(app, request_obj):

    mock_pipeline = Mock(spec=RAGPipeline)

    app.state.pipeline = mock_pipeline

    result = get_pipeline(request_obj)

    assert result is mock_pipeline


def test_get_retriever(app, request_obj):

    mock_retriever = Mock(spec=LogRetriever)

    app.state.retriever = mock_retriever

    result = get_retriever(request_obj)

    assert result is mock_retriever


def test_pipeline_unavailable(request_obj):

    with pytest.raises(HTTPException) as exc:
        get_pipeline(request_obj)

    assert exc.value.status_code == 503


def test_retriever_unavailable(request_obj):

    with pytest.raises(HTTPException) as exc:
        get_retriever(request_obj)

    assert exc.value.status_code == 503