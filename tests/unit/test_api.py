"""API route and schema integration tests (FR-12, FR-14)."""

import unittest
from fastapi import HTTPException
from src.config import get_settings
from src.api.schemas import ChatRequest, ComparisonRequest
from src.api.routes import list_properties, chat_endpoint, compare_endpoint
from src.api.admin_routes import verify_admin_key, get_vector_store_stats
from src.rag.engine import RAGEngine
from src.rag.comparator import PropertyComparator


class TestAPIEndpoints(unittest.TestCase):
    """Integration test suite covering REST API schemas, handlers, and operator security."""

    def setUp(self):
        self.settings = get_settings()

    def test_list_properties_endpoint(self):
        """Test listing authorized properties returns all 3 benchmark properties."""
        properties = list_properties(self.settings)
        self.assertEqual(len(properties), 3)
        pids = [p.property_id for p in properties]
        self.assertIn("prop_sakura_001", pids)
        self.assertIn("prop_rivergrove_002", pids)
        self.assertIn("prop_docevida_003", pids)

    def test_chat_endpoint_handler(self):
        """Test chat endpoint returns grounded answer, citations, and latencies."""
        req = ChatRequest(
            query="Does Sakura Tree have an elevator?",
            property_id="prop_sakura_001",
            session_id="test_api_session"
        )
        engine = RAGEngine()
        response = chat_endpoint(req, engine=engine)
        self.assertIn("elevator", response.answer.lower())
        self.assertEqual(response.property_id, "prop_sakura_001")
        self.assertTrue(len(response.citations) > 0)
        self.assertTrue(response.latency_ms > 0)

    def test_chat_endpoint_empty_query(self):
        """Test chat endpoint with empty query returns guidance."""
        req = ChatRequest(
            query="   ",
            property_id="prop_sakura_001"
        )
        engine = RAGEngine()
        response = chat_endpoint(req, engine=engine)
        self.assertIn("Please ask a question", response.answer)

    def test_compare_endpoint_handler(self):
        """Test comparison endpoint returns comparative attribute matrix."""
        req = ComparisonRequest(
            property_ids=["prop_rivergrove_002", "prop_docevida_003"],
            query="Compare these two properties for a family stay."
        )
        comparator = PropertyComparator()
        response = compare_endpoint(req, comparator=comparator)
        self.assertTrue(len(response.comparison_matrix.attributes) >= 5)
        self.assertIn("RiverGrove", response.summary)
        self.assertIn("Doce Vida", response.summary)

    def test_admin_auth_rejection(self):
        """Test operator endpoint rejects missing or invalid admin key with 401."""
        with self.assertRaises(HTTPException) as ctx:
            verify_admin_key(x_admin_key="invalid_token_999", settings=self.settings)
        self.assertEqual(ctx.exception.status_code, 401)

    def test_admin_auth_success(self):
        """Test operator endpoint succeeds with valid X-Admin-Key header."""
        res = verify_admin_key(x_admin_key=self.settings.ADMIN_API_KEY, settings=self.settings)
        self.assertTrue(res)

    def test_admin_stats_handler(self):
        """Test stats endpoint returns total indexed chunks and breakdown."""
        stats = get_vector_store_stats()
        self.assertIn("total_chunks", stats)
        self.assertTrue(stats["total_chunks"] >= 20)
        self.assertIn("chunks_by_property", stats)


if __name__ == "__main__":
    unittest.main()
