"""Unit tests for RAG engine components: citations, session memory, review analysis, and comparator."""

import unittest
from src.rag.citation_tracker import CitationTracker
from src.rag.session_memory import SessionMemoryManager
from src.rag.review_analyzer import ReviewAnalyzer
from src.rag.comparator import PropertyComparator


class TestRAGComponents(unittest.TestCase):
    """Test suite covering citation generation, multi-turn context memory, review sentiment, and comparison."""

    def test_citation_tracker_deduplication_and_provenance(self):
        """Test: Citations are formatted accurately with source provenance and no duplicates (FR-06)."""
        mock_chunks = [
            {
                "chunk_id": "chunk_amenities_1",
                "text": "Elevator in building, High-speed Wi-Fi, Air conditioning",
                "metadata": {
                    "content_type": "listing_amenities",
                    "property_id": "prop_sakura_001",
                    "property_name": "Sakura Tree",
                    "source_file": "listings.json",
                    "source_version": "v1.0",
                    "author_or_category": "Official Listing",
                    "date_or_timestamp": "2026-10-15T10:00:00Z"
                }
            },
            {
                "chunk_id": "chunk_amenities_1",  # Duplicate ID
                "text": "Elevator in building, High-speed Wi-Fi, Air conditioning",
                "metadata": {
                    "content_type": "listing_amenities",
                    "property_id": "prop_sakura_001",
                    "property_name": "Sakura Tree",
                    "source_file": "listings.json",
                    "source_version": "v1.0",
                    "author_or_category": "Official Listing",
                    "date_or_timestamp": "2026-10-15T10:00:00Z"
                }
            }
        ]
        citations = CitationTracker.from_chunks(mock_chunks)
        self.assertEqual(len(citations), 1, "Duplicate chunks must be deduplicated in citations")
        cit = citations[0]
        self.assertEqual(cit.citation_id, "cit_1")
        self.assertEqual(cit.property_id, "prop_sakura_001")
        self.assertEqual(cit.source_type, "listing_amenities")
        self.assertEqual(cit.source_file, "listings.json")
        self.assertIn("Elevator", cit.excerpt)

    def test_session_memory_pronoun_and_alias_resolution(self):
        """Test: Session memory retains context and resolves pronouns across turns (FR-09)."""
        memory = SessionMemoryManager()
        session_id = "test_guest_session_42"

        # Turn 1: Explicit property mention in query
        resolved_p1 = memory.resolve_property_id(
            session_id=session_id,
            explicit_property_id=None,
            query="Tell me about Doce Vida villa."
        )
        self.assertEqual(resolved_p1, "prop_docevida_003")
        memory.record_turn(session_id, "Tell me about Doce Vida villa.", "Doce Vida is a coastal villa.", resolved_p1)

        # Turn 2: Follow-up query using pronoun 'it' without property name
        resolved_p2 = memory.resolve_property_id(
            session_id=session_id,
            explicit_property_id=None,
            query="Does it have a balcony?"
        )
        self.assertEqual(resolved_p2, "prop_docevida_003", "Pronoun 'it' must resolve to active session property")

        # Turn 3: User switches property explicitly to Sakura Tree
        resolved_p3 = memory.resolve_property_id(
            session_id=session_id,
            explicit_property_id=None,
            query="What about Sakura Tree?"
        )
        self.assertEqual(resolved_p3, "prop_sakura_001", "Context must update when new property is named")

    def test_review_theme_analyzer_qualitative_sentiment(self):
        """Test: Review analyzer extracts themes without fabricating quantitative counts (FR-07)."""
        mock_reviews = [
            {
                "text": "Loved the peaceful riverside setting and the hot tub after long hikes.",
                "metadata": {"author_or_category": "Marcus L.", "rating": 5, "date_or_timestamp": "2026-08-12"}
            },
            {
                "text": "Quiet location, wonderful timber deck for outdoor grilling. Very clean.",
                "metadata": {"author_or_category": "Elena R.", "rating": 5, "date_or_timestamp": "2026-09-04"}
            }
        ]
        insights = ReviewAnalyzer.extract_themes_from_reviews(mock_reviews)
        self.assertEqual(insights["count_analyzed"], 2)
        positives = " ".join(insights["positive_themes"]).lower()
        self.assertTrue("peaceful" in positives or "quiet" in positives)
        self.assertTrue("hot tub" in positives or "deck" in positives)
        # Ensure reviewer citations are preserved
        self.assertEqual(len(insights["contributing_reviewers"]), 2)
        self.assertIn("Marcus L.", insights["contributing_reviewers"][0])

    def test_comparator_unknown_attribute_handling(self):
        """Test: Comparator marks missing attributes as 'Not supplied / Unknown' (FR-08)."""
        comparator = PropertyComparator()
        # Mock profile extraction with missing attribute
        profile_incomplete = comparator._extract_profile(
            property_id="prop_mock_999",
            chunks=[]
        )
        self.assertEqual(profile_incomplete["property_type"], "Not supplied / Unknown")
        self.assertEqual(profile_incomplete["amenities"], "Not supplied / Unknown")
        self.assertEqual(profile_incomplete["facilities"], "Not supplied / Unknown")


if __name__ == "__main__":
    unittest.main()

