# Software Requirements Specification (SRS)
## Project 1: Airbnb Listing Intelligence Chatbot (Beck Holiday Homes)

- **Prepared For:** Abhishek / Engineering Assessment Review Board
- **Organization:** Beck Holiday Homes
- **Document Version:** 1.0.0 (Baselined)
- **SDLC Phase:** Phase 1 — Requirements
- **Status:** APPROVED & BASELINED
- **Target Cadence:** Day 1–2 of 15-Day Engineering Lifecycle

---

## 1. Executive Summary & Problem Statement

### 1.1 Problem Statement
Prospective guests seeking vacation rental bookings through Beck Holiday Homes encounter friction when evaluating properties, comparing layouts, checking nuanced house rules, understanding location realities, and distilling historical guest sentiments. Generic search tools and standard listing cards often fail to answer specific contextual queries (e.g., *"Does the underground parking fit an oversized SUV?"* or *"Are there noise issues at night?"*).

Furthermore, conventional generative AI chatbots frequently hallucinate non-existent amenities (e.g., inventing swimming pools or complimentary breakfasts) or leak data across distinct rental properties. 

### 1.2 Purpose & Primary Outcome
The **Airbnb Listing Intelligence Chatbot** is a production-grade, guest-facing Retrieval-Augmented Generation (RAG) system that:
1. Ingests, validates, normalizes, and indexes authorized property listings, verified guest reviews, and property-specific owner FAQs.
2. Provides natural-language answers strictly grounded in retrieved evidence.
3. Completely isolates property-specific context, preventing cross-property data leakage unless the user explicitly requests a multi-property comparison.
4. Transparently communicates missing, unknown, or conflicting information rather than fabricating answers.
5. Provides verifiable source citations (pointing to specific listing sections, FAQ items, or historical review snippets) for every factual assertion.

---

## 2. Project Scope

### 2.1 In-Scope
- **Data Ingestion & Validation Pipeline:** Ingestion of structured files (JSON/CSV) for property listings, guest reviews, and owner FAQs with strict schema validation and error reporting.
- **Data Normalization & Provenance:** Normalization of textual fields, preservation of property IDs, timestamps, source versions, and review metrics.
- **Deterministic Chunking & Metadata-Enriched Vector Indexing:** Multi-tier chunking preserving document boundaries and metadata (property ID, source category, timestamp, rating).
- **Property-Aware Retrieval Engine:** Metadata-filtered similarity search guaranteeing that single-property queries only retrieve data belonging to that target property.
- **Grounded Answer Generation & Citation Tracking:** Strict system prompt engineering and context bounding to eliminate hallucinations and output verifiable source references.
- **Review Insight & Sentiment Synthesis:** Qualitative summarization of guest likes, dislikes, and recurring themes without fabricating quantitative counts.
- **Multi-Property Comparison Matrix:** Comparison of two or more properties across overlapping attributes, explicitly marking absent data as "Not Supplied / Unknown".
- **Multi-turn Conversational Context:** Conversational memory maintaining the active property context across follow-up queries while allowing dynamic context switching.
- **Conflicting & Missing Information Resolution:** Explicit conflict detection (e.g., old guide vs. updated listing policy) and honest admission of missing facts.
- **Operational CLI & Operator Endpoints:** Secure index refresh/rebuild commands preventing duplicate records.
- **FastAPI Backend & Lightweight Web Chat UI:** RESTful API contracts and an accessible web chat interface with property selection and citation inspection.
- **Linux & DGX Spark Containerized Deployment:** Standalone Docker Compose deployment supporting local open-weight LLM inference (e.g., Mistral-7B-Instruct / Llama-3 via vLLM/Ollama OpenAI-compatible endpoint).

### 2.2 Out-of-Scope (Deferred / Excluded)
- Live unauthorized scraping of Airbnb web endpoints or reverse engineering of private APIs.
- End-to-end payment processing, credit card collection, or booking calendar transactions.
- Automated guest review posting or direct writes to Airbnb host accounts.
- Proprietary closed-source cloud LLM dependencies (the system must run autonomously on DGX Spark / local Linux hardware).

---

## 3. Assumptions and Dependencies

### 3.1 Assumptions
1. **Authorized Datasets:** Ingestion relies on static, host-supplied datasets (`listings.json`, `reviews.json`, `faqs.json`) representing properties managed by Beck Holiday Homes.
2. **Stable Property Identifiers:** Each property possesses an immutable identifier (e.g., `prop_sakura_001`, `prop_rivergrove_002`, `prop_docevida_003`).
3. **Local Inference Availability:** DGX Spark infrastructure or a local Linux host provides an OpenAI-compatible API endpoint (e.g., vLLM or Ollama) serving open-weight models (e.g., `mistralai/Mistral-7B-Instruct-v0.2`). For disconnected testing and CI, an offline mock engine is provided.
4. **Hardware Footprint:** Target Linux deployment host has at least 16 GB RAM and sufficient storage for Docker images and ChromaDB persistence.

### 3.2 Dependencies
- **Runtime:** Python 3.10+ on Ubuntu Linux / Debian.
- **Embedding Framework:** `sentence-transformers` (`all-MiniLM-L6-v2` or equivalent 384-dim model).
- **Vector Database:** `chromadb` (embedded persistent storage).
- **API Framework:** `fastapi` and `uvicorn`.
- **Validation Engine:** `pydantic` v2.
- **Containerization:** Docker Engine 24.0+ & Docker Compose v2+.

---

## 4. System Actors & Stakeholders

| Actor | Role & Responsibilities |
| :--- | :--- |
| **Prospective Guest** | End user seeking information regarding listing amenities, house rules, check-in policies, guest experiences, or property comparisons. |
| **Property Operator / Admin** | Beck Holiday Homes administrator responsible for updating listing files, adding FAQs, refreshing indexes, and inspecting system logs. |
| **Evaluating Assessor** | Technical assessor evaluating SDLC compliance, test coverage, cross-property isolation, Docker deployment, and DGX Spark inference benchmarks. |
| **Automated CI/Test Suite** | Pytest runner executing automated unit tests, isolation verifications, and Section 1.6 benchmark scenario evaluations. |

---

## 5. User Stories & Use Cases

### UC-01: Factual Listing Inquiry
- **As a** prospective guest,
- **I want to** ask direct factual questions about a specific property (e.g., elevators, parking clearance, kitchen amenities),
- **So that** I know exactly what to expect before booking.
- **Acceptance Criteria:**
  - System answers using only facts verified in the selected property's listing data.
  - The answer cites the exact section/field (e.g., `listing_amenities` or `listing_facilities`).
  - No information from other properties is cited or implied.

### UC-02: Review Experience Synthesis
- **As a** prospective guest,
- **I want to** know what past guests liked or disliked about a property,
- **So that** I can assess property quality and identify potential caveats.
- **Acceptance Criteria:**
  - System identifies genuine recurring themes (e.g., deck views, hot tub enjoyment, street noise, Wi-Fi drops).
  - System does NOT invent exact frequency counts (e.g., *"10 out of 12 guests"*) unless mathematically verified.
  - Citations include reviewer names, dates, or review snippets.

### UC-03: Multi-Property Comparison
- **As a** prospective guest,
- **I want to** compare two or more specific properties (e.g., RiverGrove vs. Doce Vida for a family vacation),
- **So that** I can make an informed choice between different holiday styles.
- **Acceptance Criteria:**
  - Attributes (room count, location type, amenities, policies, review tone) are compared side-by-side.
  - Facts for each property remain distinct and attributed to the proper property ID.
  - If an attribute is missing for one property, it is explicitly flagged as *"Not supplied / Unknown"* rather than assumed absent.

### UC-04: Honest Handling of Missing or False Information
- **As a** prospective guest,
- **I want the** chatbot to frankly admit when an amenity or policy is not documented,
- **So that** I am not misled by fabricated answers.
- **Acceptance Criteria:**
  - If asked about an unmentioned amenity (e.g., *"Is breakfast complimentary?"* or *"Does RiverGrove have a pool?"*), the system states that no such information is provided or that the facility is not available.
  - False premises are explicitly corrected without adopting the false assertion.

### UC-05: Multi-Turn Context Resolution
- **As a** prospective guest chatting naturally,
- **I want to** ask follow-up questions (e.g., *"Does it have a balcony?"*) without repeating the property name each time,
- **So that** the conversation feels natural and cohesive.
- **Acceptance Criteria:**
  - System retains session state and resolves pronouns ("it", "this cabin", "the apartment") to the currently active property ID.
  - User can explicitly change the active property at any turn.

### UC-06: Operator Data Ingestion & Index Refresh
- **As a** property administrator,
- **I want to** ingest updated listing files and trigger index rebuilds or incremental refreshes,
- **So that** new policies or FAQs are immediately available to guests without duplicate indexing.
- **Acceptance Criteria:**
  - Ingestion pipeline validates inputs against Pydantic schemas, logs invalid records, and generates deterministic chunk IDs to prevent duplicate vector entries.

---

## 6. Functional Requirements (FR-01 to FR-14)

### FR-01: Data Ingestion Pipeline
- **Description:** Ingest listing details, guest reviews, and owner FAQs from structured formats (`.json`).
- **Inputs:** `listings.json`, `reviews.json`, `faqs.json`.
- **Validation Rules:** Validate mandatory fields (e.g., `property_id`, `name`, `room_configuration`, `amenities`, `review_text`, `rating`, `question`, `answer`).
- **Error Handling:** Report malformed, missing-field, or invalid-type records in an ingestion audit log without halting overall batch ingestion.

### FR-02: Data Normalization & Provenance Tracking
- **Description:** Normalize textual fields (strip extraneous whitespace, standardize casing for category keys) while strictly preserving `property_id`, `review_date`, `rating`, `reviewer_name`, `source_file`, `source_version`, and `updated_at`.
- **Rule:** Never discard meaningful review nuances or truncate owner policy clarifications.

### FR-03: Chunking & Metadata Vector Indexing
- **Description:** Chunk listing sections, individual reviews, and FAQ pairs into discrete, retrieval-friendly units. Embed using a dense vector embedding model and store in persistent ChromaDB.
- **Metadata Fields:** Every chunk must attach:
  - `chunk_id` (deterministic hash of `property_id:content_type:source_id`)
  - `property_id` (string)
  - `property_name` (string)
  - `content_type` (`listing_overview`, `listing_amenities`, `listing_facilities`, `listing_policies`, `review`, `faq`)
  - `source_file` (string)
  - `source_version` (string)
  - `updated_at` / `review_date` (ISO date string)
  - `rating` (float/int, where applicable)

### FR-04: Property-Aware Retrieval & Isolation
- **Description:** Support strict metadata filtering by `property_id`.
- **Isolation Constraint:** For single-property queries, retrieval vector queries MUST include a strict ChromaDB metadata filter `{"property_id": {"$eq": active_property_id}}`. Cross-property leakage is treated as a fatal retrieval error.

### FR-05: Grounded Natural-Language Question Answering
- **Description:** Synthesize evidence-based answers strictly using retrieved chunks.
- **Grounding Rule:** System instructions forbid introducing external knowledge about vacation rentals. Answers must be direct, concise, and professional.

### FR-06: Verifiable Source Citations
- **Description:** Every answer must explicitly return the supporting source citations.
- **Format:** Citations must specify:
  - Source type (`Listing - Amenities`, `FAQ - Arrival & Check-in`, `Review - Marcus L. (2026-08-12)`)
  - Exact property ID and name
  - Supporting excerpt or snippet
- **Rule:** Fabricated or phantom citations are prohibited.

### FR-07: Review Insight & Sentiment Extraction
- **Description:** Extract and synthesize recurring guest feedback themes (both positive experiences and negative pain points).
- **Rule:** Clearly separate qualitative themes from quantitative claims. Disallow statements like *"75% of guests complained"* unless raw review counts explicitly support it.

### FR-08: Multi-Property Comparative Analysis
- **Description:** Compare two or more selected properties across key dimensions (capacity, amenities, location style, check-in/out, house rules, guest feedback).
- **Unknown Handling:** If a comparative attribute is missing in Property A but present in Property B, Property A's column/entry must state *"Not supplied / Unknown"*.

### FR-09: Multi-Turn Conversation Memory & Property Resolution
- **Description:** Maintain conversational history across turns within a session.
- **Resolution Rule:** If a user refers to "it", "the place", or "there", resolve the reference to the active session property. If the user mentions a new property name, update the active property and notify the user.

### FR-10: Unknown & Conflicting Information Handling
- **Description:** When queried about an unrecorded attribute, or when evidence is ambiguous, the system must explicitly state the information is not established.
- **Conflict Resolution Rule:** When two sources disagree (e.g., an older guide vs. an updated policy FAQ), surface the discrepancy and prioritize the newest authoritative source (`source_version` / `updated_at`).

### FR-11: Idempotent Index Refresh & Ingestion Management
- **Description:** Operator can trigger `/api/v1/admin/reindex` or execute the ingestion CLI.
- **Constraint:** Ingestion must be idempotent: repeated runs over unmodified data must overwrite or ignore existing identical chunk hashes rather than creating duplicate embeddings.

### FR-12: Robust Application Error Handling
- **Description:** Graceful degradation across all failure modes:
  - Empty or gibberish input: return helpful prompt guidance.
  - LLM inference service offline / connection refused: return informative 503 error with actionable diagnostic message.
  - Vector database corruption / disk full: log detailed traceback and return clean HTTP 500.

### FR-13: Accessible Web Chat Interface
- **Description:** Provide a clean, usable web interface allowing:
  - Property selection dropdown (or "Compare Properties" mode).
  - Conversational message thread.
  - Collapsible / expandable source citations panel.
  - Clear visual distinction between chatbot text and source evidence.

### FR-14: Security, Observability & Diagnostic Logging
- **Description:** Structured logging (timestamp, log level, endpoint, latency, retrieved chunk count, property context).
- **Privacy Rule:** No personal guest data (e.g., email, phone, full tokenized prompt containing PII) written to unencrypted plain logs.

---

## 7. Non-Functional Requirements (NFR-01 to NFR-06)

| ID | Category | Requirement Specification | Metric / Target |
| :--- | :--- | :--- | :--- |
| **NFR-01** | **Accuracy & Grounding** | All factual property claims must directly map to indexed chunks. Zero hallucinated amenities or policies tolerated across Section 1.6 benchmarks. | 100% pass rate on 10 evaluation scenarios (`tests/evaluation/test_scenarios.json`). |
| **NFR-02** | **Strict Property Isolation** | Zero cross-property data leakage when querying a single property. Vector queries strictly filter on `property_id`. | 0 leaked tokens/chunks across all single-property test suites. |
| **NFR-03** | **Performance & Latency** | Vector retrieval latency must remain below 150 ms. End-to-end inference latency on local DGX Spark (7B model) recorded and reported. | Retrieval < 150 ms; Total response time documented with baseline p50/p95. |
| **NFR-04** | **Modularity & Maintainability** | Clean separation of concerns: ingestion, vector store, RAG engine, FastAPI layer, and UI in isolated packages. | Clean Pydantic schemas, typing throughout, modular unit tests. |
| **NFR-05** | **Security & Secrets** | Zero API keys or credentials stored in git. Environment configuration managed via `.env`. Operator refresh endpoints secured. | No secrets in repo; `.env.example` baseline. |
| **NFR-06** | **Reproducibility & Deployment** | One-command startup via Docker Compose on standard Linux. Complete runbook and setup guide for fresh environments. | Clean clone to working app in < 5 minutes via `docker compose up`. |

---

## 8. Verification & Acceptance Criteria Summary

Phase 1 Requirements will be deemed accepted when:
1. The Problem Statement, In-Scope/Out-of-Scope boundaries, and Use Cases are approved.
2. All 14 Functional Requirements (FR-01 to FR-14) and 6 Non-Functional Requirements (NFR-01 to NFR-06) have unambiguous acceptance criteria.
3. The Requirements Traceability Matrix (RTM) maps every requirement to architectural modules and the 10 benchmark test scenarios.
4. The 15-day task plan and daily milestone deliverables are established.

