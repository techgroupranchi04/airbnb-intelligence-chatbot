"""FastAPI application initialization, middleware configuration, and health endpoints."""

import sys
import os
from pathlib import Path

# Ensure project root is at the head of sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Ensure offline flags are set before downstream ML imports
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.config import get_settings
from src.api.routes import router
from src.api.admin_routes import admin_router
from src.api.schemas import HealthResponse
from src.vectorstore.chroma_manager import ChromaManager
from src.ingestion.pipeline import IngestionPipeline
from src.utils.logger import logger

settings = get_settings()

app = FastAPI(
    title="Beck Holiday Homes - Listing Intelligence API",
    description="Authorized Retrieval-Augmented Generation (RAG) service for Beck Holiday Homes vacation rentals.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Attach Routers
app.include_router(router)
app.include_router(admin_router)


@app.on_event("startup")
def startup_event():
    """Verify vector index readiness on boot; automatically index if empty."""
    logger.info("Starting Beck Holiday Homes Listing Intelligence API...")
    try:
        manager = ChromaManager.get_instance()
        stats = manager.get_collection_stats()
        if stats["total_chunks"] == 0:
            logger.info("ChromaDB collection is empty. Executing initial batch ingestion...")
            pipeline = IngestionPipeline()
            pipeline.run(reset=False)
        else:
            logger.info(f"ChromaDB ready with {stats['total_chunks']} active chunks.")
    except Exception as e:
        logger.error(f"Startup initialization encountered error: {e}")


@app.get("/api/v1/health", response_model=HealthResponse, tags=["Observability"])
def health_check():
    """Verify application operational health, ChromaDB persistence, and inference config."""
    try:
        manager = ChromaManager.get_instance()
        stats = manager.get_collection_stats()
        vector_status = {"status": "connected", "total_chunks": stats["total_chunks"]}
    except Exception as e:
        vector_status = {"status": "error", "error": str(e)}

    return HealthResponse(
        status="healthy",
        version="1.0.0",
        vector_store=vector_status,
        llm_inference={
            "provider": settings.LLM_PROVIDER,
            "ollama_url": settings.OLLAMA_BASE_URL,
            "ollama_model": settings.OLLAMA_MODEL,
            "api_base": settings.LLM_API_BASE,
            "model_name": settings.LLM_MODEL_NAME
        }
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Uniform error envelope matching API contract."""
    logger.error(f"Unhandled exception on {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": str(exc),
                "details": None,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            }
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.main:app", host=settings.API_HOST, port=settings.API_PORT, reload=settings.DEBUG)

