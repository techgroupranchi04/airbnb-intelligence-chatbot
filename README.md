# Airbnb Listing Intelligence Chatbot (Beck Holiday Homes)
**Candidate / Engineer:** Abhishek  
**Assignment:** Project 1 — Airbnb Listing Intelligence Chatbot  
**Standard:** 6-Phase Disciplined SDLC, Strict Metadata Isolation, Local/Private LLM Inference  
**Current Status:** Phase 1, Phase 2 & Phase 3 **COMPLETE** | Phase 4 in progress  

---

## 1. Project Overview & Business Purpose

The **Airbnb Listing Intelligence Chatbot** is a production-grade, guest-facing Retrieval-Augmented Generation (RAG) assistant built for **Beck Holiday Homes**. It provides accurate, factual answers to prospective and confirmed guests inquiring about holiday rental properties, verified amenities, house rules, arrival policies, and past guest review themes.

### Key Capabilities:
- **Strict Property-Aware Isolation:** Zero cross-property data leakage. Single-property queries apply database-level metadata filters (`property_id = target_id`) and verify chunk ownership post-retrieval.
- **Evidence-Grounded Answers:** Answers are generated strictly from authorized listings, guest reviews, and host FAQs without hallucinations.
- **Verifiable Source Citations:** Every answer references exact source types, property IDs, reviewer names, dates, or policy versions.
- **Honest Handling of Missing Information & False Premises:** Frank admissions when an amenity or policy is not documented (e.g., complimentary breakfast or swimming pool).
- **Multi-Property Comparison Matrix:** Side-by-side comparative breakdowns across verified attributes, marking missing fields as `"Not supplied / Unknown"`.
- **Flexible LLM Backend:** Multi-provider inference client connecting to:
  - **Live Ollama cluster:** `http://ollama.aikyamarea51.in` serving `qwen3-coder:30b`.
  - **Local DGX Spark / vLLM:** OpenAI-compatible API serving `Mistral-7B-Instruct`.
  - **Grounded Heuristic Fallback:** Offline deterministic synthesis engine for disconnected CI/testing.

---

## 2. SDLC Evidence & Compliance Dashboard

| SDLC Phase | Required Evidence | Target Artifact | Status | Audit Sign-Off |
| :--- | :--- | :--- | :---: | :--- |
| **1. Requirements** | Approved scope, use cases, FR-01–FR-14, NFR-01–NFR-06, RTM, and data dictionary. | [`docs/REQUIREMENTS_SPECIFICATION.md`](docs/REQUIREMENTS_SPECIFICATION.md)<br>[`docs/RTM.md`](docs/RTM.md)<br>[`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md)<br>[`docs/TASK_BOARD.md`](docs/TASK_BOARD.md) | **COMPLETE** | Baselined Day 2 (Commit `24b42f6`) |
| **2. Design** | System architecture, data flows, API contracts, DGX Spark inference spec, Docker topology. | [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)<br>[`docs/API_CONTRACT.md`](docs/API_CONTRACT.md)<br>[`docs/DGX_SPARK_INFERENCE_SPEC.md`](docs/DGX_SPARK_INFERENCE_SPEC.md)<br>[`docker/Dockerfile`](docker/Dockerfile)<br>[`docker/docker-compose.yml`](docker/docker-compose.yml) | **COMPLETE** | Baselined Day 4 (Commit `d5c6993`) |
| **3. Coding** | Modular codebase, Pydantic validation, ChromaDB store, RAG prompt engine, FastAPI routes, Streamlit UI. | [`src/config.py`](src/config.py)<br>[`src/ingestion/`](src/ingestion/)<br>[`src/vectorstore/`](src/vectorstore/)<br>[`src/rag/`](src/rag/)<br>[`src/api/`](src/api/)<br>[`src/ui/`](src/ui/) | **COMPLETE** | Baselined Day 11 (Commit `8c49e63`) |
| **4. Testing** | Unit tests, 10 benchmark scenarios, cross-property isolation tests, defect log. | `tests/unit/`<br>`tests/evaluation/run_evals.py`<br>`docs/TEST_REPORT.md` | PENDING | Scheduled Day 12–14 |
| **5. Documentation** | README, setup instructions, Runbook, API docs, troubleshooting guide. | `README.md`<br>`docs/RUNBOOK.md`<br>`docs/TROUBLESHOOTING.md` | PENDING | Scheduled Day 14 |
| **6. Release & Review** | Docker Compose deployment, release checklist, working demonstration, retrospective. | `docker/docker-compose.yml`<br>`docs/RELEASE_CHECKLIST.md`<br>`docs/RETROSPECTIVE.md` | PENDING | Scheduled Day 15 |

---

## 3. Repository Architecture & Directory Structure

```
airbnb-intelligence-chatbot/
├── data/
│   ├── raw/
│   │   ├── listings.json          # Benchmark listings (Sakura Tree, RiverGrove, Doce Vida)
│   │   ├── reviews.json           # Verified guest reviews with sentiment & ratings
│   │   └── faqs.json              # Host policy clarifications & conflict test cases
│   └── chroma_db/                 # Persistent vector store (23 chunks indexed)
├── docker/
│   ├── Dockerfile                 # Multi-stage production container with non-root UID
│   └── docker-compose.yml         # Container topology for app and vLLM
├── docs/
│   ├── SDLC_EVIDENCE_CHECKLIST.md # Official audit trail & phase sign-offs
│   ├── REQUIREMENTS_SPECIFICATION.md # Full SRS (Problem statement, FR-01 to FR-14, NFRs)
│   ├── RTM.md                     # Requirements Traceability Matrix
│   ├── DATA_DICTIONARY.md         # Data schema & ChromaDB chunk metadata model
│   ├── ARCHITECTURE.md            # System architecture, data flows & failure modes
│   ├── API_CONTRACT.md            # REST API contracts & Pydantic schemas
│   ├── DGX_SPARK_INFERENCE_SPEC.md# Inference hardware, vLLM/Ollama setup & latencies
│   └── TASK_BOARD.md              # 15-day task plan & work breakdown structure
├── src/
│   ├── config.py                  # Pydantic Settings & environment variables
│   ├── utils/
│   │   └── logger.py              # Centralized logging without PII leakage
│   ├── ingestion/
│   │   ├── models.py              # Pydantic schemas for listings, reviews, FAQs, chunks
│   │   ├── validator.py           # IngestionValidator logging malformed records
│   │   ├── normalizer.py          # DataNormalizer preserving dates, ratings, provenance
│   │   ├── chunker.py             # SemanticChunker generating deterministic MD5 chunk IDs
│   │   └── pipeline.py            # End-to-end ingestion pipeline & deduplication
│   ├── vectorstore/
│   │   ├── chroma_manager.py      # Persistent ChromaDB client & collection manager
│   │   └── retriever.py           # PropertyAwareRetriever with metadata isolation filters
│   ├── rag/
│   │   ├── prompt_templates.py    # Strict system prompts forbidding hallucinations
│   │   ├── citation_tracker.py    # Citation extraction & source reference formatting
│   │   ├── llm_client.py          # Multi-provider client (Ollama, vLLM, grounded fallback)
│   │   ├── review_analyzer.py     # Qualitative positive/negative theme synthesis
│   │   ├── comparator.py          # Multi-property attribute matrix generator
│   │   ├── session_memory.py      # Conversational memory & pronoun resolution
│   │   └── engine.py              # Unified RAG orchestrator
│   ├── api/
│   │   ├── schemas.py             # REST request & response models
│   │   ├── routes.py              # /properties, /chat, /compare endpoints
│   │   ├── admin_routes.py        # /admin/reindex, /admin/stats endpoints
│   │   └── main.py                # FastAPI application entrypoint
│   └── ui/
│       └── app.py                 # Streamlit web application
├── tests/
│   ├── unit/                      # Unit test suites (ingestion, isolation, API)
│   └── evaluation/
│       ├── test_scenarios.json    # 10 benchmark scenarios (Section 1.6)
│       └── run_evals.py           # Automated evaluation runner & reporter
├── .env.example                   # Baseline environment configuration template
├── .gitignore                     # Git ignore rules for secrets, DB, and caches
├── requirements.txt               # Python package dependencies
└── README.md                      # Primary project documentation
```

---

## 4. Quickstart & Installation Guide

### 4.1 Prerequisites
- Python 3.10+ (tested on Python 3.10, 3.11, 3.13)
- Ubuntu Linux / Debian or Windows 10/11
- Ollama or vLLM inference server (or use built-in offline fallback)

### 4.2 Environment Configuration
Copy the template configuration file:
```bash
cp .env.example .env
```

Ensure `.env` contains:
```ini
# Environment
APP_ENV=development
API_HOST=0.0.0.0
API_PORT=8000

# Vector Database
CHROMA_PERSIST_DIRECTORY=./data/chroma_db
EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2

# LLM Inference (Active Ollama Endpoint)
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://ollama.aikyamarea51.in
OLLAMA_MODEL=qwen3-coder:30b
LLM_API_BASE=http://ollama.aikyamarea51.in/v1
LLM_API_KEY=not-needed-for-local
LLM_MODEL_NAME=qwen3-coder:30b
LLM_TEMPERATURE=0.1
LLM_MAX_TOKENS=512

# Admin Security
ADMIN_API_KEY=beck-admin-secret-2026
LOG_LEVEL=INFO
```

### 4.3 Ingestion & Index Rebuilding
Execute the batch ingestion pipeline to validate raw datasets and build vector embeddings in ChromaDB:
```bash
python -m src.ingestion.pipeline
```
*Expected Output:* Indexes 23 semantic chunks across Sakura Tree, RiverGrove, and Doce Vida in ~0.5 seconds with 0 skipped records.

### 4.4 Running the FastAPI Backend
Start the REST API server:
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```
- Interactive OpenAPI documentation: `http://localhost:8000/docs`
- Health probe: `http://localhost:8000/api/v1/health`

### 4.5 Running the Web Chat Interface
Launch the Streamlit guest interface:
```bash
streamlit run src/ui/app.py --server.port 8501
```
Navigate to `http://localhost:8501` to chat, select properties, run comparisons, and inspect source citations.

---

## 5. REST API Endpoints Summary

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :---: |
| `GET` | `/api/v1/health` | Health probe (ChromaDB status, active LLM provider) | No |
| `GET` | `/api/v1/properties` | List all available holiday properties | No |
| `POST` | `/api/v1/chat` | Property-aware conversational Q&A with citations | No |
| `POST` | `/api/v1/compare` | Multi-property side-by-side comparison matrix | No |
| `POST` | `/api/v1/admin/reindex` | Trigger batch ingestion and index rebuild | `X-Admin-Key` |
| `GET` | `/api/v1/admin/stats` | Retrieve vector store statistics and chunk breakdown | `X-Admin-Key` |

---

## 6. Property Isolation Verification

To verify that cross-property leakage is prevented:
```python
from src.vectorstore.retriever import PropertyAwareRetriever

retriever = PropertyAwareRetriever()
chunks, latency = retriever.retrieve("hot tub", property_id="prop_sakura_001")
for c in chunks:
    assert c["metadata"]["property_id"] == "prop_sakura_001"
```
Even though *RiverGrove* features an outdoor hot tub, asking about a hot tub on *Sakura Tree* retrieves **exclusively Sakura Tree records**. RiverGrove's data is never loaded into context.

---

## 7. Demo Guide

For a concise live presentation and walkthrough of the app, use the demo guide at [`docs/DEMO_GUIDE.md`](docs/DEMO_GUIDE.md).

## 8. Handover Notes & Review Protocol

- All requirements are traced in [`docs/RTM.md`](docs/RTM.md).
- Detailed schemas are registered in [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md).
- DGX Spark and Ollama configuration is profiled in [`docs/DGX_SPARK_INFERENCE_SPEC.md`](docs/DGX_SPARK_INFERENCE_SPEC.md).
- SDLC phase compliance sign-offs are tracked in [`docs/SDLC_EVIDENCE_CHECKLIST.md`](docs/SDLC_EVIDENCE_CHECKLIST.md).
