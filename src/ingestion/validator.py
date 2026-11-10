"""Ingestion validator enforcing data schemas and logging invalid records."""

import json
from typing import List, Dict, Any, Tuple
from pydantic import ValidationError

from src.ingestion.models import ListingRecord, ReviewRecord, FAQRecord
from src.utils.logger import logger


class IngestionValidator:
    """Validates raw JSON data records against formal Pydantic schemas."""

    def __init__(self):
        self.defect_log: List[Dict[str, Any]] = []

    def validate_listings(self, raw_records: List[Dict[str, Any]]) -> Tuple[List[ListingRecord], List[Dict[str, Any]]]:
        """Validate property listing records."""
        valid: List[ListingRecord] = []
        invalid: List[Dict[str, Any]] = []

        for idx, rec in enumerate(raw_records):
            try:
                record = ListingRecord(**rec)
                valid.append(record)
            except ValidationError as e:
                error_entry = {
                    "record_type": "listing",
                    "index": idx,
                    "identifier": rec.get("property_id", f"unknown_at_index_{idx}"),
                    "errors": e.errors(),
                }
                invalid.append(error_entry)
                self.defect_log.append(error_entry)
                logger.warning(f"Rejected malformed listing record at index {idx}: {e.errors()}")

        return valid, invalid

    def validate_reviews(self, raw_records: List[Dict[str, Any]]) -> Tuple[List[ReviewRecord], List[Dict[str, Any]]]:
        """Validate guest review records."""
        valid: List[ReviewRecord] = []
        invalid: List[Dict[str, Any]] = []

        for idx, rec in enumerate(raw_records):
            try:
                record = ReviewRecord(**rec)
                valid.append(record)
            except ValidationError as e:
                error_entry = {
                    "record_type": "review",
                    "index": idx,
                    "identifier": rec.get("review_id", f"unknown_at_index_{idx}"),
                    "errors": e.errors(),
                }
                invalid.append(error_entry)
                self.defect_log.append(error_entry)
                logger.warning(f"Rejected malformed review record at index {idx}: {e.errors()}")

        return valid, invalid

    def validate_faqs(self, raw_records: List[Dict[str, Any]]) -> Tuple[List[FAQRecord], List[Dict[str, Any]]]:
        """Validate owner FAQ records."""
        valid: List[FAQRecord] = []
        invalid: List[Dict[str, Any]] = []

        for idx, rec in enumerate(raw_records):
            try:
                record = FAQRecord(**rec)
                valid.append(record)
            except ValidationError as e:
                error_entry = {
                    "record_type": "faq",
                    "index": idx,
                    "identifier": rec.get("faq_id", f"unknown_at_index_{idx}"),
                    "errors": e.errors(),
                }
                invalid.append(error_entry)
                self.defect_log.append(error_entry)
                logger.warning(f"Rejected malformed FAQ record at index {idx}: {e.errors()}")

        return valid, invalid

