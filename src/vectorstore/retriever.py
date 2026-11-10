"""Property-aware retriever with strict metadata isolation and anti-leakage guards."""

import time
from typing import List, Dict, Any, Optional, Tuple

from src.vectorstore.chroma_manager import ChromaManager
from src.utils.logger import logger


class CrossPropertyIsolationError(Exception):
    """Raised if a chunk belonging to an unauthorized property enters the retrieval context."""
    pass


class PropertyAwareRetriever:
    """Retrieves semantic chunks with strict property ID isolation filters."""

    def __init__(self, chroma_manager: Optional[ChromaManager] = None):
        self.chroma_manager = chroma_manager or ChromaManager.get_instance()

    def retrieve(
        self,
        query: str,
        property_id: Optional[str] = None,
        property_ids: Optional[List[str]] = None,
        content_type: Optional[str] = None,
        top_k: int = 4
    ) -> Tuple[List[Dict[str, Any]], float]:
        """
        Execute vector similarity search with strict metadata filtering.

        Returns:
            Tuple of (retrieved_chunks, retrieval_latency_ms)
        """
        start_time = time.time()
        where_clause: Dict[str, Any] = {}

        # 1. Build Property Filter
        if property_id:
            # Strict single-property isolation
            where_clause["property_id"] = {"$eq": property_id}
        elif property_ids and len(property_ids) > 0:
            # Multi-property comparison isolation
            if len(property_ids) == 1:
                where_clause["property_id"] = {"$eq": property_ids[0]}
            else:
                where_clause["property_id"] = {"$in": property_ids}

        # 2. Build Content Type Filter if specified
        if content_type:
            if where_clause:
                where_clause = {
                    "$and": [
                        where_clause,
                        {"content_type": {"$eq": content_type}}
                    ]
                }
            else:
                where_clause["content_type"] = {"$eq": content_type}

        # 3. Query ChromaDB Collection
        results = self.chroma_manager.collection.query(
            query_texts=[query],
            n_results=top_k,
            where=where_clause if where_clause else None,
            include=["documents", "metadatas", "distances"]
        )

        retrieval_latency_ms = round((time.time() - start_time) * 1000, 2)

        # 4. Parse Results & Enforce Anti-Leakage Assertion
        retrieved_chunks: List[Dict[str, Any]] = []

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        ids = results.get("ids", [[]])[0]

        for chunk_id, doc, meta, dist in zip(ids, documents, metadatas, distances):
            # Defensive post-retrieval verification
            chunk_prop_id = meta.get("property_id")
            if property_id and chunk_prop_id != property_id:
                error_msg = (
                    f"CRITICAL ISOLATION BREACH: Expected property '{property_id}', "
                    f"but retrieved chunk '{chunk_id}' belongs to '{chunk_prop_id}'!"
                )
                logger.error(error_msg)
                raise CrossPropertyIsolationError(error_msg)

            if property_ids and chunk_prop_id not in property_ids:
                error_msg = (
                    f"CRITICAL ISOLATION BREACH: Expected one of {property_ids}, "
                    f"but chunk belongs to '{chunk_prop_id}'!"
                )
                logger.error(error_msg)
                raise CrossPropertyIsolationError(error_msg)

            retrieved_chunks.append({
                "chunk_id": chunk_id,
                "text": doc,
                "metadata": meta,
                "distance": dist,
            })

        logger.debug(
            f"Retrieved {len(retrieved_chunks)} chunks for query='{query[:30]}...' "
            f"in {retrieval_latency_ms}ms (property_id={property_id})"
        )

        return retrieved_chunks, retrieval_latency_ms
