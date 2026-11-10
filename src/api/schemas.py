"""API request and response schemas conforming strictly to docs/API_CONTRACT.md."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000, description="Guest question")
    property_id: Optional[str] = Field(default=None, description="Target property ID")
    session_id: str = Field(default="guest_session_default", description="Conversational session ID")
    temperature: Optional[float] = Field(default=0.1, ge=0.0, le=1.0)
    top_k: int = Field(default=4, ge=1, le=10)


class CitationSchema(BaseModel):
    citation_id: str
    source_type: str
    property_id: str
    property_name: str
    source_file: str
    source_version: str
    author_or_category: str
    date_or_timestamp: str
    rating: Optional[int] = None
    excerpt: str


class ChatResponse(BaseModel):
    answer: str
    property_id: Optional[str]
    property_name: Optional[str]
    session_id: str
    citations: List[CitationSchema]
    latency_ms: float
    retrieval_latency_ms: float
    inference_provider: str
    fallback_used: bool


class ComparisonRequest(BaseModel):
    property_ids: List[str] = Field(min_length=2, description="List of property IDs to compare")
    query: Optional[str] = Field(default="Compare selected properties for a vacation stay.")
    session_id: str = Field(default="guest_comp_default")


class AttributeRow(BaseModel):
    attribute_name: str
    values: Dict[str, str]


class ComparisonMatrix(BaseModel):
    attributes: List[AttributeRow]


class ComparisonResponse(BaseModel):
    summary: str
    comparison_matrix: ComparisonMatrix
    citations: List[CitationSchema]
    latency_ms: float


class PropertyInfo(BaseModel):
    property_id: str
    name: str
    property_type: str
    bedrooms: int
    bathrooms: int
    max_guests: int
    location: str


class HealthResponse(BaseModel):
    status: str
    version: str
    vector_store: Dict[str, Any]
    llm_inference: Dict[str, Any]


class ReindexResponse(BaseModel):
    status: str
    indexed_listings: int
    indexed_reviews: int
    indexed_faqs: int
    total_chunks_created: int
    total_chunks_indexed: int
    skipped_invalid_records: int
    elapsed_time_sec: float

