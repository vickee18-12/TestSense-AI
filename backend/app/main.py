import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.report_routes import router as report_router
from app.services.report_analysis_service import ReportAnalysisService

logger = logging.getLogger(__name__)


def create_app(
    analysis_service: ReportAnalysisService | None = None,
) -> FastAPI:

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Use an injected service in tests, or create one for the application.
        service = (
            analysis_service
            if analysis_service is not None
            else ReportAnalysisService()
        )
        app.state.report_analysis_service = service

        try:
            yield
        finally:
            # Only close resources created and owned by this application.
            if analysis_service is None:
                try:
                    service.embedding_service.vector_store.close()
                except Exception:
                    logger.exception("Failed to close the ChromaDB vector store.")

    app = FastAPI(
        title="TestSense AI",
        description=("Multimodal RAG-Based Intelligent Test Failure Analysis Platform"),
        version="0.1.0",
        lifespan=lifespan,
    )

    app.include_router(report_router)

    @app.get("/")
    async def root():
        return {
            "message": "Welcome to TestSense AI",
            "status": "running",
            "version": "0.1.0",
        }

    @app.get("/health")
    async def health_check():
        return {
            "status": "healthy",
            "application": "TestSense AI",
        }

    return app


app = create_app()
