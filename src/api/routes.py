"""Guest-facing REST routes for chat, properties, and multi-property comparison."""

import os
import json
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException, Depends

from src.config import get_settings, Settings
from src.api.schemas import (
    ChatRequest, ChatResponse,
    ComparisonRequest, ComparisonResponse,
    PropertyInfo
)
from src.rag.engine import RAGEngine
from src.rag.comparator import PropertyComparator
from src.utils.logger import logger

router = APIRouter(prefix="/api/v1", tags=["Guest Services"])

# Singletons
_rag_engine = None
_comparator = None


def get_rag_engine() -> RAGEngine:
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGEngine()
    return _rag_engine


def get_comparator() -> PropertyComparator:
    global _comparator
    if _comparator is None:
        _comparator = PropertyComparator()
    return _comparator


@router.get("/properties", response_model=List[PropertyInfo])
def list_properties(settings: Settings = Depends(get_settings)):
    """Return summary information for all authorized listing properties."""
    listings_path = os.path.join(settings.DATA_RAW_DIR, "listings.json")
    if not os.path.exists(listings_path):
        raise HTTPException(status_code=404, detail="Listing data file not found.")

    try:
        with open(listings_path, "r", encoding="utf-8") as f:
            raw_listings = json.load(f)

        properties = []
        for l in raw_listings:
            room_cfg = l.get("room_configuration", {})
            properties.append(
                PropertyInfo(
                    property_id=l["property_id"],
                    name=l["name"],
                    property_type=l["property_type"],
                    bedrooms=room_cfg.get("bedrooms", 1),
                    bathrooms=room_cfg.get("bathrooms", 1),
                    max_guests=room_cfg.get("max_guests", 1),
                    location=l.get("location_description", "")
                )
            )
        return properties
    except Exception as e:
        logger.error(f"Error reading properties: {e}")
        raise HTTPException(status_code=500, detail="Failed to load property listings.")


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest, engine: RAGEngine = Depends(get_rag_engine)):
    """Process guest query with property isolation and return grounded answer with citations."""
    try:
        result = engine.process_query(
            query=request.query,
            property_id=request.property_id,
            session_id=request.session_id,
            temperature=request.temperature,
            top_k=request.top_k
        )
        return ChatResponse(**result)
    except Exception as e:
        logger.error(f"Chat execution failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Chat generation failed: {str(e)}")


@router.post("/compare", response_model=ComparisonResponse)
def compare_endpoint(request: ComparisonRequest, comparator: PropertyComparator = Depends(get_comparator)):
    """Compare two or more properties across verified attributes and review highlights."""
    if len(request.property_ids) < 2:
        raise HTTPException(status_code=400, detail="Comparison requires at least two property IDs.")

    try:
        result = comparator.compare_properties(
            property_ids=request.property_ids,
            query=request.query or "Compare selected properties for a vacation stay."
        )
        return ComparisonResponse(
            summary=result["summary"],
            comparison_matrix=result["comparison_matrix"],
            citations=result["citations"],
            latency_ms=result["retrieval_latency_ms"]
        )
    except Exception as e:
        logger.error(f"Comparison execution failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(e)}")

