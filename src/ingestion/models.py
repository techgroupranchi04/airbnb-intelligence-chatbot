"""Data validation models for ingestion and vector store chunk representation."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class RoomConfiguration(BaseModel):
    bedrooms: int = Field(ge=1, description="Number of bedrooms")
    bathrooms: int = Field(ge=1, description="Number of bathrooms")
    max_guests: int = Field(ge=1, description="Maximum guest capacity")


class Policies(BaseModel):
    cancellation: str = Field(min_length=3, description="Cancellation policy terms")
    pet_friendly: bool = Field(description="Whether pets are permitted")


class ListingRecord(BaseModel):
    property_id: str = Field(min_length=3, description="Unique property identifier")
    name: str = Field(min_length=1, description="Listing title")
    property_type: str = Field(min_length=1, description="Type of property")
    description: str = Field(min_length=10, description="Detailed overview text")
    room_configuration: RoomConfiguration
    amenities: List[str] = Field(min_length=1, description="In-unit amenities")
    facilities: List[str] = Field(default_factory=list, description="Property/building facilities")
    location_description: str = Field(min_length=5, description="Location and neighborhood description")
    check_in_time: str = Field(pattern=r"^\d{2}:\d{2}$", description="Standard check-in time (HH:MM)")
    check_out_time: str = Field(pattern=r"^\d{2}:\d{2}$", description="Standard check-out time (HH:MM)")
    house_rules: List[str] = Field(default_factory=list, description="House rules and conduct expectations")
    policies: Policies
    source_file: str = Field(default="listings.json")
    updated_at: str = Field(description="ISO 8601 update timestamp")


class ReviewRecord(BaseModel):
    review_id: str = Field(min_length=3, description="Unique review identifier")
    property_id: str = Field(min_length=3, description="Foreign key mapping to listing")
    reviewer_name: str = Field(min_length=1, description="Reviewer name")
    rating: int = Field(ge=1, le=5, description="Guest rating from 1 to 5")
    review_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="Submission date (YYYY-MM-DD)")
    review_text: str = Field(min_length=5, description="Verbatim guest feedback")


class FAQRecord(BaseModel):
    faq_id: str = Field(min_length=3, description="Unique FAQ identifier")
    property_id: str = Field(min_length=3, description="Foreign key mapping to listing")
    category: str = Field(min_length=1, description="FAQ category")
    question: str = Field(min_length=5, description="Guest question")
    answer: str = Field(min_length=5, description="Official host answer")
    source_version: str = Field(default="v1.0", description="FAQ version string")
    updated_at: str = Field(description="ISO 8601 update timestamp")


class VectorChunk(BaseModel):
    """Uniform semantic chunk representation stored in ChromaDB."""
    chunk_id: str = Field(description="Unique deterministic chunk hash")
    property_id: str = Field(description="Target property ID")
    property_name: str = Field(description="Target property name")
    content_type: str = Field(
        description="Type: listing_overview, listing_amenities, listing_facilities, listing_policies, review, faq"
    )
    text_content: str = Field(description="Semantic text to embed and retrieve")
    source_file: str = Field(description="Originating raw filename")
    source_version: str = Field(default="v1.0", description="Originating document version")
    date_or_timestamp: str = Field(description="Associated date or update timestamp")
    rating: Optional[int] = Field(default=None, description="Rating if review chunk")
    author_or_category: Optional[str] = Field(default=None, description="Reviewer name or FAQ category")

    def to_metadata(self) -> Dict[str, Any]:
        """Convert chunk attributes to ChromaDB-compatible metadata dictionary."""
        return {
            "chunk_id": self.chunk_id,
            "property_id": self.property_id,
            "property_name": self.property_name,
            "content_type": self.content_type,
            "source_file": self.source_file,
            "source_version": self.source_version,
            "date_or_timestamp": self.date_or_timestamp,
            "rating": self.rating if self.rating is not None else -1,
            "author_or_category": self.author_or_category or "",
        }

