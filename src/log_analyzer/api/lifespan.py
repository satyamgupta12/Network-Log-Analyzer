from contextlib import asynccontextmanager, ExitStack

from fastapi import FastAPI

from log_analyzer.embeddings import LogEmbedder
from log_analyzer.vector_store import LogVectorStore
from log_analyzer.retrieval import LogRetriever
from log_analyzer.llm import GroqLLM
from log_analyzer.rag_pipeline import RAGPipeline


@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Initializing Network Log Analyzer...")

    with ExitStack() as stack:

        # Initialize LLM client
        llm = GroqLLM()
        stack.callback(llm.client.close)

        # Load embedding model
        embedder = LogEmbedder()

        # Initialize vector database
        vector_store = LogVectorStore()
        stack.callback(vector_store.close)

        # Initialize retriever
        retriever = LogRetriever(
            embedder=embedder,
            vector_store=vector_store,
            auto_filter=True,
        )

        # Initialize RAG pipeline
        pipeline = RAGPipeline(
            retriever=retriever,
            llm=llm,
        )

        # Store shared resources
        app.state.retriever = retriever
        app.state.pipeline = pipeline

        print("Application resources initialized.")

        try:
            yield
        finally:
            print("Releasing application resources...")

            del app.state.pipeline
            del app.state.retriever

    print("Application shutdown complete.")