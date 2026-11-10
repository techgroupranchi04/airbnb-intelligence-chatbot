"""Full batch ingestion pipeline coordinating validation, normalization, chunking, and ChromaDB indexing."""

import json
import os
import time
from typing import Dict, Any, List, Optional

from src.config import get_settings
from src.ingestion.validator import IngestionValidator
from src.ingestion.normalizer import DataNormalizer
from src.ingestion.chunker import SemanticChunker
from src.ingestion.models import VectorChunk
from src.vectorstore.chroma_manager import ChromaManager
from src.utils.logger import logger


class IngestionPipeline:
    """Coordinates end-to-end ingestion from raw JSON files into the persistent vector store."""

    def __init__(self, raw_data_dir: Optional[str] = None):
        settings = get_settings()
        self.raw_data_dir = raw_data_dir or settings.DATA_RAW_DIR
        self.validator = IngestionValidator()
        self.normalizer = DataNormalizer()
        self.chunker = SemanticChunker()
        self.chroma_manager = ChromaManager.get_instance()

    def load_json_file(self, filename: str) -> List[Dict[str, Any]]:
        """Load JSON file from raw data directory."""
        file_path = os.path.join(self.raw_data_dir, filename)
        if not os.path.exists(file_path):
            logger.warning(f"File not found: {file_path}")
            return []
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading JSON file {file_path}: {e}")
            return []

    def run(self, reset: bool = False) -> Dict[str, Any]:
        """Execute complete ingestion workflow."""
        start_time = time.time()
        logger.info(f"Starting ingestion pipeline from {self.raw_data_dir} (reset={reset})")

        if reset:
            self.chroma_manager.reset_collection()

        # 1. Load Raw Records
        raw_listings = self.load_json_file("listings.json")
        raw_reviews = self.load_json_file("reviews.json")
        raw_faqs = self.load_json_file("faqs.json")

        # 2. Validate Records
        valid_listings, invalid_listings = self.validator.validate_listings(raw_listings)
        valid_reviews, invalid_reviews = self.validator.validate_reviews(raw_reviews)
        valid_faqs, invalid_faqs = self.validator.validate_faqs(raw_faqs)

        # Build property_id -> name map for review and FAQ metadata enrichment
        property_name_map: Dict[str, str] = {
            listing.property_id: listing.name for listing in valid_listings
        }

        # 3. Normalize & Chunk
        all_chunks: List[VectorChunk] = []

        # Process Listings
        for listing in valid_listings:
            normalized_listing = self.normalizer.normalize_listing(listing)
            listing_chunks = self.chunker.chunk_listing(normalized_listing)
            all_chunks.extend(listing_chunks)

        # Process Reviews
        for review in valid_reviews:
            normalized_review = self.normalizer.normalize_review(review)
            prop_name = property_name_map.get(review.property_id, review.property_id)
            review_chunk = self.chunker.chunk_review(normalized_review, prop_name)
            all_chunks.append(review_chunk)

        # Process FAQs
        for faq in valid_faqs:
            normalized_faq = self.normalizer.normalize_faq(faq)
            prop_name = property_name_map.get(faq.property_id, faq.property_id)
            faq_chunk = self.chunker.chunk_faq(normalized_faq, prop_name)
            all_chunks.append(faq_chunk)

        # 4. Upsert Chunks into ChromaDB
        indexed_count = self.chroma_manager.upsert_chunks(all_chunks)
        elapsed_sec = round(time.time() - start_time, 2)

        report = {
            "status": "success",
            "indexed_listings": len(valid_listings),
            "indexed_reviews": len(valid_reviews),
            "indexed_faqs": len(valid_faqs),
            "total_chunks_created": len(all_chunks),
            "total_chunks_indexed": indexed_count,
            "skipped_invalid_records": len(invalid_listings) + len(invalid_reviews) + len(invalid_faqs),
            "defect_log": self.validator.defect_log,
            "elapsed_time_sec": elapsed_sec,
        }

        logger.info(
            f"Ingestion completed in {elapsed_sec}s: {len(valid_listings)} listings, "
            f"{len(valid_reviews)} reviews, {len(valid_faqs)} FAQs -> {indexed_count} chunks indexed."
        )
        return report


if __name__ == "__main__":
    pipeline = IngestionPipeline()
    res = pipeline.run(reset=True)
    print(json.dumps(res, indent=2))

