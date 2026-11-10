"""Data normalization engine preserving property identity, ratings, dates, and provenance."""

import re
from typing import List
from src.ingestion.models import ListingRecord, ReviewRecord, FAQRecord


class DataNormalizer:
    """Cleans and standardizes raw text fields while preserving all factual content."""

    @staticmethod
    def clean_text(text: str) -> str:
        """Strip redundant whitespace, normalize unicode spaces, and retain punctuation."""
        if not text:
            return ""
        # Collapse multiple whitespace characters into single space
        cleaned = re.sub(r"\s+", " ", text.strip())
        return cleaned

    def normalize_listing(self, listing: ListingRecord) -> ListingRecord:
        """Normalize textual fields of a listing record."""
        listing.name = self.clean_text(listing.name)
        listing.property_type = self.clean_text(listing.property_type)
        listing.description = self.clean_text(listing.description)
        listing.location_description = self.clean_text(listing.location_description)
        listing.amenities = [self.clean_text(a) for a in listing.amenities if a.strip()]
        listing.facilities = [self.clean_text(f) for f in listing.facilities if f.strip()]
        listing.house_rules = [self.clean_text(r) for r in listing.house_rules if r.strip()]
        listing.policies.cancellation = self.clean_text(listing.policies.cancellation)
        return listing

    def normalize_review(self, review: ReviewRecord) -> ReviewRecord:
        """Normalize review text while strictly preserving review_date, rating, and reviewer_name."""
        review.reviewer_name = self.clean_text(review.reviewer_name)
        review.review_text = self.clean_text(review.review_text)
        return review

    def normalize_faq(self, faq: FAQRecord) -> FAQRecord:
        """Normalize FAQ question and answer."""
        faq.category = self.clean_text(faq.category)
        faq.question = self.clean_text(faq.question)
        faq.answer = self.clean_text(faq.answer)
        return faq

