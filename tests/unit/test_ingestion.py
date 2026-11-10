"""Unit tests for ingestion validation, normalization, and chunking (FR-01, FR-02, FR-03, FR-11)."""

import unittest
from src.ingestion.models import ListingRecord, ReviewRecord, FAQRecord, RoomConfiguration, Policies
from src.ingestion.validator import IngestionValidator
from src.ingestion.normalizer import DataNormalizer
from src.ingestion.chunker import SemanticChunker


class TestIngestionPipeline(unittest.TestCase):
    """Test suite covering data validation, defect logging, normalization, and semantic chunking."""

    def setUp(self):
        self.validator = IngestionValidator()
        self.normalizer = DataNormalizer()
        self.chunker = SemanticChunker()

    def test_valid_listing_validation(self):
        """Positive test: Valid listing record parses and validates cleanly."""
        raw_listing = [{
            "property_id": "prop_test_001",
            "name": "Alpine Haven",
            "property_type": "Chalet",
            "description": "Luxurious mountain chalet with alpine panoramic views.",
            "room_configuration": {"bedrooms": 3, "bathrooms": 2, "max_guests": 6},
            "amenities": ["Fireplace", "High-speed Wi-Fi", "Sauna"],
            "facilities": ["Heated driveway", "Ski gear locker"],
            "location_description": "Alpine Valley, 5 mins from ski gondola.",
            "check_in_time": "16:00",
            "check_out_time": "10:00",
            "house_rules": ["No smoking indoors", "Quiet hours after 22:00"],
            "policies": {"cancellation": "Full refund up to 7 days before check-in.", "pet_friendly": False},
            "source_file": "listings.json",
            "updated_at": "2026-10-15T10:00:00Z"
        }]
        valid, invalid = self.validator.validate_listings(raw_listing)
        self.assertEqual(len(valid), 1)
        self.assertEqual(len(invalid), 0)
        self.assertEqual(valid[0].property_id, "prop_test_001")
        self.assertEqual(valid[0].name, "Alpine Haven")

    def test_malformed_listing_rejection_and_defect_logging(self):
        """Negative test: Malformed listing is rejected and recorded in defect log (FR-01)."""
        malformed_listing = [{
            "property_id": "prop_invalid",
            # Missing name, property_type, description, room_configuration
            "amenities": ["Wi-Fi"]
        }]
        valid, invalid = self.validator.validate_listings(malformed_listing)
        self.assertEqual(len(valid), 0)
        self.assertEqual(len(invalid), 1)
        self.assertEqual(invalid[0]["identifier"], "prop_invalid")
        self.assertTrue(len(self.validator.defect_log) > 0)

    def test_invalid_review_rating_rejection(self):
        """Negative test: Review with rating out of bounds (e.g. 7/5) is rejected."""
        malformed_review = [{
            "review_id": "rev_bad_001",
            "property_id": "prop_test_001",
            "reviewer_name": "Test User",
            "rating": 7,  # Invalid: must be 1 to 5
            "review_date": "2026-09-01",
            "review_text": "Great stay but rating is out of bounds."
        }]
        valid, invalid = self.validator.validate_reviews(malformed_review)
        self.assertEqual(len(valid), 0)
        self.assertEqual(len(invalid), 1)

    def test_data_normalization_provenance_retention(self):
        """Test: Whitespace is trimmed while preserving identity, dates, and ratings (FR-02)."""
        review = ReviewRecord(
            review_id="rev_norm_001",
            property_id="prop_norm_001",
            reviewer_name="  John   Doe  ",
            rating=5,
            review_date="2026-08-15",
            review_text="  Exceptional   cabin with   gorgeous river views!  "
        )
        normalized = self.normalizer.normalize_review(review)
        self.assertEqual(normalized.reviewer_name, "John Doe")
        self.assertEqual(normalized.review_text, "Exceptional cabin with gorgeous river views!")
        self.assertEqual(normalized.rating, 5)
        self.assertEqual(normalized.review_date, "2026-08-15")

    def test_deterministic_chunking_and_deduplication(self):
        """Test: Semantic chunking generates deterministic hash IDs for idempotent reindexing (FR-03, FR-11)."""
        listing = ListingRecord(
            property_id="prop_dedup_001",
            name="Seaside Retreat",
            property_type="Villa",
            description="Spectacular villa on the dunes.",
            room_configuration=RoomConfiguration(bedrooms=2, bathrooms=2, max_guests=4),
            amenities=["Wi-Fi", "Pool"],
            facilities=["Private beach access"],
            location_description="Seaside dunes",
            check_in_time="15:00",
            check_out_time="11:00",
            house_rules=["No parties"],
            policies=Policies(cancellation="Flexible", pet_friendly=True),
            source_file="listings.json",
            updated_at="2026-10-20T12:00:00Z"
        )
        chunks_run_1 = self.chunker.chunk_listing(listing)
        chunks_run_2 = self.chunker.chunk_listing(listing)

        self.assertEqual(len(chunks_run_1), 4)  # overview, amenities, facilities, policies
        # IDs must be identical across runs
        for c1, c2 in zip(chunks_run_1, chunks_run_2):
            self.assertEqual(c1.chunk_id, c2.chunk_id)
            self.assertEqual(c1.property_id, "prop_dedup_001")


if __name__ == "__main__":
    unittest.main()

