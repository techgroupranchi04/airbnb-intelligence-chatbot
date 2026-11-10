"""Main RAG intelligence engine orchestrating retrieval, grounding, LLM inference, and citations."""

import time
from typing import Dict, Any, Optional, List

from src.vectorstore.retriever import PropertyAwareRetriever
from src.rag.prompt_templates import GROUNDED_SYSTEM_PROMPT, build_chat_user_prompt
from src.rag.citation_tracker import CitationTracker
from src.rag.llm_client import LLMClient
from src.rag.session_memory import SessionMemoryManager
from src.utils.logger import logger


class RAGEngine:
    """Core RAG engine managing retrieval, conversational context, prompt synthesis, and citation generation."""

    def __init__(
        self,
        retriever: Optional[PropertyAwareRetriever] = None,
        llm_client: Optional[LLMClient] = None,
        session_memory: Optional[SessionMemoryManager] = None
    ):
        self.retriever = retriever or PropertyAwareRetriever()
        self.llm_client = llm_client or LLMClient()
        self.session_memory = session_memory or SessionMemoryManager.get_instance()

    def process_query(
        self,
        query: str,
        property_id: Optional[str] = None,
        session_id: str = "default_session",
        temperature: Optional[float] = None,
        top_k: int = 4
    ) -> Dict[str, Any]:
        """
        Process a guest question with property isolation, prompt grounding, and citation tracking.
        """
        start_time = time.time()
        clean_query = query.strip()

        if not clean_query:
            return {
                "answer": "Please ask a question regarding one of our Beck Holiday Homes properties.",
                "property_id": property_id,
                "property_name": "None",
                "session_id": session_id,
                "citations": [],
                "latency_ms": 0.0,
                "retrieval_latency_ms": 0.0,
                "inference_provider": "none",
                "fallback_used": False
            }

        # 1. Resolve Property Context
        resolved_property_id = self.session_memory.resolve_property_id(
            session_id=session_id,
            explicit_property_id=property_id,
            query=clean_query
        )

        if not resolved_property_id:
            return {
                "answer": (
                    "Could you please specify which Beck Holiday Homes property you are inquiring about? "
                    "(Options: Sakura Tree, RiverGrove, or Doce Vida)"
                ),
                "property_id": None,
                "property_name": "Unspecified",
                "session_id": session_id,
                "citations": [],
                "latency_ms": 1.0,
                "retrieval_latency_ms": 0.0,
                "inference_provider": "heuristic",
                "fallback_used": False
            }

        # 2. Strict Property-Aware Retrieval
        context_chunks, retrieval_lat = self.retriever.retrieve(
            query=clean_query,
            property_id=resolved_property_id,
            top_k=top_k
        )

        # Extract Property Name
        property_name = "Beck Holiday Home"
        if context_chunks:
            property_name = context_chunks[0].get("metadata", {}).get("property_name", property_name)

        # 3. Construct Grounded Prompt
        user_prompt = build_chat_user_prompt(
            query=clean_query,
            property_name=property_name,
            property_id=resolved_property_id,
            context_chunks=context_chunks
        )

        # 4. LLM Generation
        answer, inference_lat, provider_used, fallback_used = self.llm_client.generate_chat_response(
            system_prompt=GROUNDED_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=temperature,
            context_chunks=context_chunks
        )

        # 5. Extract Citations
        citations = CitationTracker.from_chunks(context_chunks)

        # 6. Record Conversation Turn
        self.session_memory.record_turn(
            session_id=session_id,
            query=clean_query,
            answer=answer,
            property_id=resolved_property_id
        )

        total_latency_ms = round((time.time() - start_time) * 1000, 2)

        return {
            "answer": answer,
            "property_id": resolved_property_id,
            "property_name": property_name,
            "session_id": session_id,
            "citations": [c.model_dump() for c in citations],
            "latency_ms": total_latency_ms,
            "retrieval_latency_ms": retrieval_lat,
            "inference_provider": provider_used,
            "fallback_used": fallback_used
        }

