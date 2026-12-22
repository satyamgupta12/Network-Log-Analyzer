from fastapi import HTTPException, Request, status

from log_analyzer.rag_pipeline import RAGPipeline
from log_analyzer.retrieval import LogRetriever


def get_pipeline(request: Request) -> RAGPipeline:

    pipeline = getattr(
        request.app.state,
        "pipeline",
        None,
    )

    if pipeline is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="RAG pipeline is not available.",
        )

    return pipeline


def get_retriever(request: Request) -> LogRetriever:

    retriever = getattr(
        request.app.state,
        "retriever",
        None,
    )

    if retriever is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Log retriever is not available.",
        )

    return retriever