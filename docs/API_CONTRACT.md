# API Contract & Interface Specification
## Project 1: Airbnb Listing Intelligence Chatbot (Beck Holiday Homes)

- **Prepared For:** Abhishek / Engineering Assessment Review Board
- **Document Version:** 1.0.0 (Baselined)
- **SDLC Phase:** Phase 2 — Design
- **Status:** APPROVED & BASELINED
- **Target Cadence:** Day 2–4 of 15-Day Engineering Lifecycle

---

## 1. Overview & Base Configuration

The Beck Holiday Homes Chatbot API exposes standard RESTful endpoints operating over HTTP/1.1 or HTTP/2 with JSON payloads.

- **Base URL:** `http://<host>:<port>/api/v1`
- **Default Port:** `8000`
- **Content-Type:** `application/json`
- **Authentication:** Standard endpoints are public guest-facing; administrative endpoints (`/admin/*`) require the `X-Admin-Key` header.

---

## 2. Pydantic Data Models & Schemas

### 2.1 Core Chat Request (`ChatRequest`)
```json
{
  "query": "Does Sakura Tree have an elevator?",
  "property_id": "prop_sakura_001",
  "session_id": "sess_guest_98234",
  "temperature": 0.1,
  "top_k": 4
}
```

| Field | Type | Required | Default | Description |
| :--- | :--- | :---: | :---: | :--- |
| `query` | string | Yes | — | Guest question (min length 1, max length 1000). |
| `property_id` | string | No | null | Target property ID. If null, session memory resolves active property. |
| `session_id` | string | No | uuid4 | Session identifier for multi-turn conversational context. |
| `temperature` | float | No | 0.1 | LLM sampling temperature (0.0 to 1.0). |
| `top_k` | integer | No | 4 | Number of supporting chunks to retrieve (1 to 10). |

---

### 2.2 Citation Model (`Citation`)
```json
{
  "citation_id": "cit_1",
  "source_type": "listing_amenities",
  "property_id": "prop_sakura_001",
  "property_name": "Sakura Tree",
  "source_file": "listings.json",
  "source_version": "v1.0",
  "author_or_category": "Official Listing",
  "date_or_timestamp": "2026-10-15T10:00:00Z",
  "rating": null,
  "excerpt": "Amenities include: Elevator in building, High-speed Wi-Fi, Air conditioning..."
}
```

---

### 2.3 Core Chat Response (`ChatResponse`)
```json
{
  "answer": "Yes, Sakura Tree has an elevator in the building according to the official listing amenities.",
  "property_id": "prop_sakura_001",
  "property_name": "Sakura Tree",
  "session_id": "sess_guest_98234",
  "citations": [
    {
      "citation_id": "cit_1",
      "source_type": "listing_amenities",
      "property_id": "prop_sakura_001",
      "property_name": "Sakura Tree",
      "source_file": "listings.json",
      "source_version": "v1.0",
      "author_or_category": "Official Listing",
      "date_or_timestamp": "2026-10-15T10:00:00Z",
      "rating": null,
      "excerpt": "Elevator in building"
    }
  ],
  "latency_ms": 118.5,
  "retrieval_latency_ms": 14.2,
  "inference_provider": "dgx_spark",
  "fallback_used": false
}
```

---

### 2.4 Comparison Request (`ComparisonRequest`)
```json
{
  "property_ids": ["prop_rivergrove_002", "prop_docevida_003"],
  "query": "Compare RiverGrove and Doce Vida for a family stay.",
  "session_id": "sess_comp_123"
}
```

---

### 2.5 Comparison Response (`ComparisonResponse`)
```json
{
  "summary": "Comparison between RiverGrove and Doce Vida for a family stay...",
  "comparison_matrix": {
    "attributes": [
      {
        "attribute_name": "Property Classification",
        "values": {
          "prop_rivergrove_002": "Cottage / Cabin",
          "prop_docevida_003": "Coastal Villa"
        }
      },
      {
        "attribute_name": "Max Guests / Capacity",
        "values": {
          "prop_rivergrove_002": "6 guests (3 bedrooms, 2 baths)",
          "prop_docevida_003": "8 guests (4 bedrooms, 3 baths)"
        }
      },
      {
        "attribute_name": "Pet Friendly",
        "values": {
          "prop_rivergrove_002": "Yes (Allowed)",
          "prop_docevida_003": "No (Strictly Prohibited)"
        }
      },
      {
        "attribute_name": "Key Guest Highlights",
        "values": {
          "prop_rivergrove_002": "River dock fishing, timber deck, private hot tub.",
          "prop_docevida_003": "Ocean views, rooftop terrace, beach proximity."
        }
      },
      {
        "attribute_name": "Known Guest Caveats",
        "values": {
          "prop_rivergrove_002": "Weak mobile reception (Wi-Fi available).",
          "prop_docevida_003": "Weekend coastal street noise, Wi-Fi drops in rear bedroom."
        }
      }
    ]
  },
  "citations": [],
  "latency_ms": 210.4
}
```

---

## 3. REST API Endpoints Specification

### 3.1 `GET /api/v1/health`
- **Description:** Verifies service health, ChromaDB connection, and LLM inference endpoint status.
- **Response `200 OK`:**
  ```json
  {
    "status": "healthy",
    "version": "1.0.0",
    "vector_store": {
      "status": "connected",
      "total_chunks": 18
    },
    "llm_inference": {
      "provider": "dgx_spark",
      "endpoint": "http://localhost:8000/v1",
      "status": "reachable"
    }
  }
  ```

---

### 3.2 `GET /api/v1/properties`
- **Description:** Lists all indexed properties available for selection in the chat UI.
- **Response `200 OK`:**
  ```json
  [
    {
      "property_id": "prop_sakura_001",
      "name": "Sakura Tree",
      "property_type": "Apartment",
      "bedrooms": 2,
      "max_guests": 4
    },
    {
      "property_id": "prop_rivergrove_002",
      "name": "RiverGrove",
      "property_type": "Cottage / Cabin",
      "bedrooms": 3,
      "max_guests": 6
    },
    {
      "property_id": "prop_docevida_003",
      "name": "Doce Vida",
      "property_type": "Coastal Villa",
      "bedrooms": 4,
      "max_guests": 8
    }
  ]
  ```

---

### 3.3 `POST /api/v1/chat`
- **Description:** Primary conversational question-answering endpoint with property-aware retrieval.
- **Request Body:** `ChatRequest`
- **Response `200 OK`:** `ChatResponse`
- **Error Responses:**
  - `400 Bad Request`: Empty query or invalid property ID format.
  - `404 Not Found`: Target property ID not found in indexed collection.
  - `503 Service Unavailable`: Both primary inference and fallback engine unavailable.

---

### 3.4 `POST /api/v1/compare`
- **Description:** Generates a structured multi-property comparative breakdown across verified attributes and review sentiments.
- **Request Body:** `ComparisonRequest`
- **Response `200 OK`:** `ComparisonResponse`

---

### 3.5 `POST /api/v1/admin/reindex`
- **Description:** Triggers an idempotent re-indexing of all raw datasets (`listings.json`, `reviews.json`, `faqs.json`).
- **Headers:** `X-Admin-Key: <secret_key>`
- **Response `200 OK`:**
  ```json
  {
    "status": "success",
    "indexed_listings": 3,
    "indexed_reviews": 6,
    "indexed_faqs": 5,
    "total_chunks_created": 18,
    "skipped_invalid_records": 0,
    "elapsed_time_sec": 1.42
  }
  ```

---

### 3.6 `GET /api/v1/admin/stats`
- **Description:** Returns diagnostic telemetry and vector store index metrics.
- **Headers:** `X-Admin-Key: <secret_key>`
- **Response `200 OK`:**
  ```json
  {
    "total_properties": 3,
    "chunks_by_property": {
      "prop_sakura_001": 5,
      "prop_rivergrove_002": 7,
      "prop_docevida_003": 6
    },
    "chunks_by_content_type": {
      "listing_overview": 3,
      "listing_amenities": 3,
      "listing_facilities": 3,
      "listing_policies": 3,
      "review": 6,
      "faq": 5
    },
    "uptime_seconds": 3600
  }
  ```

---

## 4. Global Error Response Specification (`ErrorResponse`)

Whenever an endpoint fails or rejects an input, a uniform error envelope is returned:
```json
{
  "error": {
    "code": "PROPERTY_NOT_FOUND",
    "message": "Property with ID 'prop_unknown_999' does not exist in the indexed database.",
    "details": null,
    "timestamp": "2026-11-10T16:15:00Z"
  }
}
```

