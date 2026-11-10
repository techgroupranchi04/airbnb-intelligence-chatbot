"""Deterministic semantic chunker for listings, reviews, and FAQs."""

import hashlib
from typing import List
from src.ingestion.models import ListingRecord, ReviewRecord, FAQRecord, VectorChunk


class SemanticChunker:
    """Splits structured property records into retrieval-friendly semantic chunks with uniform metadata."""

    @staticmethod
    def generate_chunk_id(property_id: str, content_type: str, item_key: str) -> str:
        """Generate a deterministic MD5 hash for idempotent indexation."""
        raw_key = f"{property_id}:{content_type}:{item_key}"
        return hashlib.md5(raw_key.encode("utf-8")).hexdigest()

    def chunk_listing(self, listing: ListingRecord) -> List[VectorChunk]:
        """Split a listing into distinct logical chunks: overview, amenities, facilities, and policies."""
        chunks: List[VectorChunk] = []

        # 1. Listing Overview Chunk
        overview_text = (
            f"Property: {listing.name} (ID: {listing.property_id})\n"
            f"Type: {listing.property_type}\n"
            f"Description: {listing.description}\n"
            f"Location: {listing.location_description}\n"
            f"Capacity: {listing.room_configuration.max_guests} guests, "
            f"{listing.room_configuration.bedrooms} bedrooms, "
            f"{listing.room_configuration.bathrooms} bathrooms."
        )
        chunks.append(
            VectorChunk(
                chunk_id=self.generate_chunk_id(listing.property_id, "listing_overview", "0"),
                property_id=listing.property_id,
                property_name=listing.name,
                content_type="listing_overview",
                text_content=overview_text,
                source_file=listing.source_file,
                source_version="v1.0",
                date_or_timestamp=listing.updated_at,
                author_or_category="Official Listing"
            )
        )

        # 2. Listing Amenities Chunk
        amenities_text = (
            f"Property: {listing.name} (ID: {listing.property_id})\n"
            f"Verified In-Unit Amenities:\n"
            + "\n".join(f"- {amenity}" for amenity in listing.amenities)
        )
        chunks.append(
            VectorChunk(
                chunk_id=self.generate_chunk_id(listing.property_id, "listing_amenities", "0"),
                property_id=listing.property_id,
                property_name=listing.name,
                content_type="listing_amenities",
                text_content=amenities_text,
                source_file=listing.source_file,
                source_version="v1.0",
                date_or_timestamp=listing.updated_at,
                author_or_category="Official Listing"
            )
        )

        # 3. Listing Facilities Chunk
        facilities_list = listing.facilities if listing.facilities else ["None specified"]
        facilities_text = (
            f"Property: {listing.name} (ID: {listing.property_id})\n"
            f"Building and Grounds Facilities:\n"
            + "\n".join(f"- {facility}" for facility in facilities_list)
        )
        chunks.append(
            VectorChunk(
                chunk_id=self.generate_chunk_id(listing.property_id, "listing_facilities", "0"),
                property_id=listing.property_id,
                property_name=listing.name,
                content_type="listing_facilities",
                text_content=facilities_text,
                source_file=listing.source_file,
                source_version="v1.0",
                date_or_timestamp=listing.updated_at,
                author_or_category="Official Listing"
            )
        )

        # 4. Listing Policies & House Rules Chunk
        rules_str = "\n".join(f"- {rule}" for rule in listing.house_rules) if listing.house_rules else "None specified"
        policies_text = (
            f"Property: {listing.name} (ID: {listing.property_id})\n"
            f"Check-in Time: {listing.check_in_time}\n"
            f"Check-out Time: {listing.check_out_time}\n"
            f"Cancellation Policy: {listing.policies.cancellation}\n"
            f"Pet Friendly: {'Yes' if listing.policies.pet_friendly else 'No'}\n"
            f"House Rules:\n{rules_str}"
        )
        chunks.append(
            VectorChunk(
                chunk_id=self.generate_chunk_id(listing.property_id, "listing_policies", "0"),
                property_id=listing.property_id,
                property_name=listing.name,
                content_type="listing_policies",
                text_content=policies_text,
                source_file=listing.source_file,
                source_version="v1.0",
                date_or_timestamp=listing.updated_at,
                author_or_category="Official Listing"
            )
        )

        return chunks

    def chunk_review(self, review: ReviewRecord, property_name: str) -> VectorChunk:
        """Create a single semantic chunk for a guest review."""
        review_text = (
            f"Guest Review for {property_name} (ID: {review.property_id})\n"
            f"Reviewer: {review.reviewer_name} | Rating: {review.rating}/5 | Date: {review.review_date}\n"
            f"Feedback: {review.review_text}"
        )
        return VectorChunk(
            chunk_id=self.generate_chunk_id(review.property_id, "review", review.review_id),
            property_id=review.property_id,
            property_name=property_name,
            content_type="review",
            text_content=review_text,
            source_file="reviews.json",
            source_version="v1.0",
            date_or_timestamp=review.review_date,
            rating=review.rating,
            author_or_category=review.reviewer_name
        )

    def chunk_faq(self, faq: FAQRecord, property_name: str) -> VectorChunk:
        """Create a single semantic chunk for an owner FAQ entry."""
        faq_text = (
            f"Owner FAQ for {property_name} (ID: {faq.property_id})\n"
            f"Category: {faq.category}\n"
            f"Question: {faq.question}\n"
            f"Answer: {faq.answer}"
        )
        return VectorChunk(
            chunk_id=self.generate_chunk_id(faq.property_id, "faq", faq.faq_id),
            property_id=faq.property_id,
            property_name=property_name,
            content_type="faq",
            text_content=faq_text,
            source_file="faqs.json",
            source_version=faq.source_version,
            date_or_timestamp=faq.updated_at,
            author_or_category=faq.category
        )

