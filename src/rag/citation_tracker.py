"""Citation tracker and source reference formatter."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class Citation(BaseModel):
    """Verifiable source citation model pointing to retrieved evidence."""
    citation_id: str = Field(description="Unique identifier for the citation (e.g. cit_1)")
    source_type: str = Field(description="Content type: listing_amenities, review, faq, etc.")
    property_id: str = Field(description="Property ID")
    property_name: str = Field(description="Human-readable property name")
    source_file: str = Field(description="Originating source file")
    source_version: str = Field(default="v1.0", description="Source document version")
    author_or_category: str = Field(default="", description="Reviewer or category")
    date_or_timestamp: str = Field(description="Date or timestamp of record")
    rating: Optional[int] = Field(default=None, description="Rating if review")
    excerpt: str = Field(description="Relevant snippet of supporting text")


class CitationTracker:
    """Extracts, formats, and deduplicates citations from retrieved vector chunks."""

    @staticmethod
    def from_chunks(chunks: List[Dict[str, Any]], max_excerpt_len: int = 180) -> List[Citation]:
        """Convert a list of retrieved chunk dictionaries into structured Citations."""
        citations: List[Citation] = []
        seen_chunks = set()

        for idx, chunk in enumerate(chunks, start=1):
            chunk_id = chunk.get("chunk_id", f"chunk_{idx}")
            if chunk_id in seen_chunks:
                continue
            seen_chunks.add(chunk_id)

            meta = chunk.get("metadata", {})
            text = chunk.get("text", "")

            # Truncate excerpt cleanly
            excerpt = text.strip()
            if len(excerpt) > max_excerpt_len:
                excerpt = excerpt[:max_excerpt_len] + "..."

            rating_val = meta.get("rating")
            if rating_val is not None and rating_val < 0:
                rating_val = None

            citations.append(
                Citation(
                    citation_id=f"cit_{idx}",
                    source_type=meta.get("content_type", "unknown_source"),
                    property_id=meta.get("property_id", "unknown_property"),
                    property_name=meta.get("property_name", "Unknown Property"),
                    source_file=meta.get("source_file", "raw_data"),
                    source_version=meta.get("source_version", "v1.0"),
                    author_or_category=meta.get("author_or_category", ""),
                    date_or_timestamp=meta.get("date_or_timestamp", ""),
                    rating=rating_val,
                    excerpt=excerpt
                )
            )

        return citations

