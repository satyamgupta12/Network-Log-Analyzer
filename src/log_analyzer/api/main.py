from fastapi import FastAPI

from log_analyzer.api.lifespan import lifespan
from log_analyzer.api.routes.ask import router as ask_router


def create_app(
    initialize_resources: bool = True,
) -> FastAPI:

    app = FastAPI(
        title="AI-Powered Network Log Analyzer",
        description=(
            "An AI-powered network log investigation system "
            "using RAG, semantic retrieval and network event analysis."
        ),
        version="0.1.0",
        lifespan=lifespan if initialize_resources else None,
    )

    @app.get("/health", tags=["Health"])
    def health_check():
        return {
            "status": "healthy",
            "service": "Network Log Analyzer",
        }

    app.include_router(ask_router)
    return app


app = create_app()