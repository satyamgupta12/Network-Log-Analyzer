from fastapi import APIRouter, Depends

from log_analyzer.api.dependencies import get_pipeline
from log_analyzer.api.schemas import (
    AskRequest,
    AskResponse,
    SourceLogResponse,
)
from log_analyzer.rag_pipeline import RAGPipeline


router = APIRouter(
    prefix="/api/v1",
    tags=["Question Answering"],
)


@router.post("/ask", response_model=AskResponse)
def ask_question(
    request: AskRequest,
    pipeline: RAGPipeline = Depends(get_pipeline),
) -> AskResponse:

    response = pipeline.ask(
        question=request.question,
        limit=request.top_k,
    )

    sources = [
        SourceLogResponse(
            timestamp=source.log.timestamp,
            hostname=source.log.hostname,
            facility=source.log.facility,
            severity=source.log.severity,
            mnemonic=source.log.mnemonic,
            message=source.log.message,
            score=source.score,
        )
        for source in response.sources
    ]

    return AskResponse(
        answer=response.answer,
        sources=sources,
    )