"""Administrative REST routes for operator ingestion trigger and vector store stats."""

from fastapi import APIRouter, Header, HTTPException, Depends
from typing import Optional

from src.config import get_settings, Settings
from src.api.schemas import ReindexResponse
from src.ingestion.pipeline import IngestionPipeline
from src.vectorstore.chroma_manager import ChromaManager
from src.utils.logger import logger

admin_router = APIRouter(prefix="/api/v1/admin", tags=["Operator Administration"])


def verify_admin_key(
    x_admin_key: Optional[str] = Header(None, alias="X-Admin-Key"),
    settings: Settings = Depends(get_settings)
):
    """Enforce operator authorization key on admin endpoints."""
    if not x_admin_key or x_admin_key != settings.ADMIN_API_KEY:
        logger.warning("Unauthorized access attempt to operator endpoint")
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid or missing X-Admin-Key header.")
    return True


@admin_router.post("/reindex", response_model=ReindexResponse, dependencies=[Depends(verify_admin_key)])
def trigger_reindex(reset: bool = True):
    """Operator endpoint to trigger ingestion and rebuild the persistent vector index."""
    try:
        pipeline = IngestionPipeline()
        report = pipeline.run(reset=reset)
        return ReindexResponse(
            status=report["status"],
            indexed_listings=report["indexed_listings"],
            indexed_reviews=report["indexed_reviews"],
            indexed_faqs=report["indexed_faqs"],
            total_chunks_created=report["total_chunks_created"],
            total_chunks_indexed=report["total_chunks_indexed"],
            skipped_invalid_records=report["skipped_invalid_records"],
            elapsed_time_sec=report["elapsed_time_sec"]
        )
    except Exception as e:
        logger.error(f"Re-indexing failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Reindexing execution failed: {str(e)}")


@admin_router.get("/stats", dependencies=[Depends(verify_admin_key)])
def get_vector_store_stats():
    """Retrieve diagnostic index statistics from ChromaDB."""
    try:
        manager = ChromaManager.get_instance()
        stats = manager.get_collection_stats()
        return stats
    except Exception as e:
        logger.error(f"Failed to fetch stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch vector store stats: {str(e)}")

