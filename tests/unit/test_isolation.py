"""Unit tests for strict property isolation and anti-leakage guards (FR-04, NFR-02)."""

import unittest
from src.vectorstore.retriever import PropertyAwareRetriever, CrossPropertyIsolationError
from src.vectorstore.chroma_manager import ChromaManager


class TestPropertyIsolation(unittest.TestCase):
    """Test suite ensuring zero cross-property data leakage."""

    @classmethod
    def setUpClass(cls):
        cls.retriever = PropertyAwareRetriever()
        cls.chroma = ChromaManager.get_instance()

    def test_single_property_strict_isolation(self):
        """Test: Retrieval strictly filters on target property_id (FR-04)."""
        target_property = "prop_sakura_001"
        chunks, latency = self.retriever.retrieve(
            query="tell me about this place",
            property_id=target_property,
            top_k=5
        )
        self.assertTrue(len(chunks) > 0)
        for chunk in chunks:
            chunk_pid = chunk["metadata"]["property_id"]
            self.assertEqual(
                chunk_pid,
                target_property,
                f"Isolation breach: retrieved chunk belonging to {chunk_pid} while filtering for {target_property}"
            )

    def test_anti_leakage_on_overlapping_amenities(self):
        """Test: Asking for RiverGrove's hot tub while filtering for Sakura Tree returns NO RiverGrove data (NFR-02)."""
        chunks, _ = self.retriever.retrieve(
            query="hot tub timber deck river access dock",
            property_id="prop_sakura_001",
            top_k=5
        )
        self.assertTrue(len(chunks) > 0)
        for chunk in chunks:
            self.assertEqual(chunk["metadata"]["property_id"], "prop_sakura_001")
            # Verify no RiverGrove content leaked
            self.assertNotEqual(chunk["metadata"]["property_id"], "prop_rivergrove_002")
            self.assertNotIn("RiverGrove", chunk["text"])

    def test_multi_property_comparison_boundary(self):
        """Test: Multi-property comparison retrieves chunks only for requested property IDs."""
        target_properties = ["prop_rivergrove_002", "prop_docevida_003"]
        chunks, _ = self.retriever.retrieve(
            query="family stay comparison",
            property_ids=target_properties,
            top_k=10
        )
        self.assertTrue(len(chunks) > 0)
        for chunk in chunks:
            chunk_pid = chunk["metadata"]["property_id"]
            self.assertIn(
                chunk_pid,
                target_properties,
                f"Unauthorized property chunk '{chunk_pid}' leaked into comparison context"
            )
            # Sakura Tree must NOT appear
            self.assertNotEqual(chunk_pid, "prop_sakura_001")


if __name__ == "__main__":
    unittest.main()

