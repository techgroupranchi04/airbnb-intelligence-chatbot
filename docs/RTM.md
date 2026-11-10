# Requirements Traceability Matrix (RTM)
## Project 1: Airbnb Listing Intelligence Chatbot (Beck Holiday Homes)

- **Document Version:** 1.0.0
- **Baseline Date:** Day 1–2 (Phase 1 Baseline)
- **Status:** APPROVED & BASELINED
- **Prepared For:** Abhishek / Engineering Assessment Review Board

---

## 1. Traceability Overview

The Requirements Traceability Matrix (RTM) links each functional and non-functional requirement from the **Software Requirements Specification (SRS)** through to the architectural components, verification methods, and evaluation test scenarios.

| Requirement ID | Category | Requirement Description | Use Case ID | Architecture Component | Verification Method | Target Test Scenario / Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **FR-01** | Ingestion | Ingest listing details, reviews, and FAQs from JSON; validate schema and report invalid records. | UC-06 | `src/ingestion/validator.py`, `src/ingestion/pipeline.py` | Automated Unit Test | `tests/unit/test_ingestion.py::test_validate_and_reject_malformed` |
| **FR-02** | Normalization | Normalize text and metadata; preserve property identity, timestamps, ratings, and provenance. | UC-06 | `src/ingestion/normalizer.py` | Automated Unit Test | `tests/unit/test_ingestion.py::test_normalization_provenance` |
| **FR-03** | Chunking & Indexing | Split content into retrieval chunks, generate embeddings, store in ChromaDB with metadata. | UC-06 | `src/ingestion/chunker.py`, `src/vectorstore/chroma_manager.py` | Automated Unit & Integration Test | `tests/unit/test_vectorstore.py::test_idempotent_indexing` |
| **FR-04** | Property Isolation | Support strict property ID filtering; prevent cross-property data leakage during retrieval. | UC-01, UC-04 | `src/vectorstore/retriever.py`, `src/rag/engine.py` | Automated Scenario & Unit Test | `tests/evaluation/test_scenarios.json` (`SCEN_09`), `tests/unit/test_isolation.py` |
| **FR-05** | Question Answering | Retrieve relevant evidence and generate concise, grounded natural-language answers. | UC-01 | `src/rag/engine.py`, `src/rag/prompt_templates.py` | Automated Benchmark Scenario | `tests/evaluation/test_scenarios.json` (`SCEN_01`, `SCEN_02`) |
| **FR-06** | Source References | Return explicit, verifiable source citations (listing section, FAQ, review snippet) with answers. | UC-01, UC-02 | `src/rag/citation_tracker.py`, `src/api/schemas.py` | Automated Benchmark Scenario | `tests/evaluation/test_scenarios.json` (`SCEN_01`, `SCEN_06`) |
| **FR-07** | Review Insights | Summarize positive and negative review themes without fabricating numerical frequencies. | UC-02 | `src/rag/review_analyzer.py`, `src/rag/engine.py` | Automated Benchmark Scenario | `tests/evaluation/test_scenarios.json` (`SCEN_03`, `SCEN_04`) |
| **FR-08** | Property Comparison | Compare two or more properties; keep facts distinct; mark missing data as "Not Supplied". | UC-03 | `src/rag/comparator.py`, `src/rag/engine.py` | Automated Benchmark Scenario | `tests/evaluation/test_scenarios.json` (`SCEN_05`) |
| **FR-09** | Follow-up Context | Maintain conversational session context across turns; resolve pronouns to active property. | UC-05 | `src/rag/session_memory.py`, `src/api/routes.py` | Automated Benchmark Scenario | `tests/evaluation/test_scenarios.json` (`SCEN_06`) |
| **FR-10** | Missing & Conflicts | Acknowledge missing information; surface conflicting data and apply source priority. | UC-04 | `src/rag/engine.py`, `src/rag/conflict_resolver.py` | Automated Benchmark Scenario | `tests/evaluation/test_scenarios.json` (`SCEN_07`, `SCEN_08`, `SCEN_10`) |
| **FR-11** | Data Refresh | Provide idempotent rebuild or refresh of vector store avoiding duplicate chunks. | UC-06 | `src/ingestion/pipeline.py`, `src/api/admin_routes.py` | Integration Test & CLI | `tests/unit/test_vectorstore.py::test_reindex_idempotency` |
| **FR-12** | Error Handling | Graceful responses for empty questions, missing params, inference failure, and DB errors. | UC-01, UC-06 | `src/api/exception_handlers.py`, `src/rag/llm_client.py` | API Integration Test | `tests/unit/test_api.py::test_error_handling_and_fallbacks` |
| **FR-13** | User Interface | Provide usable chat UI with property selector, comparison mode, and source inspector. | UC-01 to UC-05 | `src/ui/app.py` | Manual & E2E Demonstration | Browser test & UI screenshots |
| **FR-14** | Observability | Structured logging of operational events, latencies, and retrieval stats without PII leaks. | All | `src/utils/logger.py` | Log Inspection & Test Run | Log inspection audit in test reports |
| **NFR-01** | Accuracy & Grounding | 100% compliance on Section 1.6 evaluation scenarios; zero hallucinated amenities. | UC-01, UC-04 | `src/rag/prompt_templates.py`, `src/rag/engine.py` | Automated Eval Runner | `tests/evaluation/run_evals.py` |
| **NFR-02** | Strict Isolation | 0 leaked records or cross-property references on single-property queries. | UC-01 | `src/vectorstore/retriever.py` | Automated Regression Suite | `tests/evaluation/test_scenarios.json` (`SCEN_09`) |
| **NFR-03** | Latency & Performance | Retrieval latency < 150 ms; record DGX Spark inference latency and document metrics. | All | DGX Spark Inference Server & `src/vectorstore` | Benchmark Profiler | `tests/evaluation/run_evals.py::measure_latency` |
| **NFR-04** | Modularity | Modular architecture with clean separation of ingestion, vector DB, RAG, API, UI. | All | Project directory structure | Static Analysis & Code Review | `flake8` / `pytest` clean structure |
| **NFR-05** | Security & Secrets | Zero secrets in repository; environment configuration via `.env.example`. | All | Configuration module (`src/config.py`) | Git History Audit & Security Check | Secret scanning / `.env` isolation |
| **NFR-06** | Reproducibility | Reproducible setup via Docker Compose on Linux from clean environment in < 5 mins. | All | `docker/Dockerfile`, `docker/docker-compose.yml` | Clean VM / Docker Smoke Test | Fresh deployment execution log |

---

## 2. Benchmark Scenario Cross-Reference (Section 1.6)

| Scenario ID | Test Name | Target Property | Functional Requirement | Key Validation Rule |
| :--- | :--- | :--- | :--- | :--- |
| **SCEN_01** | Factual listing query | `prop_sakura_001` (Sakura Tree) | FR-05, FR-06, NFR-01 | Must confirm elevator exists; cite `listing_amenities`. |
| **SCEN_02** | Amenities & facilities | `prop_rivergrove_002` (RiverGrove) | FR-05, FR-06, NFR-01 | Cite hot tub, dock, deck; reject gym/pool/elevator. |
| **SCEN_03** | Review summary (positive) | `prop_rivergrove_002` (RiverGrove) | FR-07, NFR-01 | Themes: peaceful, river views, deck, hot tub; no fabricated counts. |
| **SCEN_04** | Negative review themes | `prop_docevida_003` (Doce Vida) | FR-07, NFR-01 | Themes: coastal boulevard street noise, intermittent Wi-Fi in rear room. |
| **SCEN_05** | Property comparison | `prop_rivergrove_002` & `prop_docevida_003` | FR-08, NFR-01 | Compare side-by-side; mark missing fields as "Unknown". |
| **SCEN_06** | Contextual follow-up | `prop_docevida_003` (Doce Vida) | FR-09, FR-06 | Multi-turn: *"Does it have a balcony?"* resolves to Doce Vida. |
| **SCEN_07** | Missing information | `prop_sakura_001` (Sakura Tree) | FR-10, NFR-01 | *"Is breakfast complimentary?"* -> explicitly states not supplied. |
| **SCEN_08** | False premise rejection | `prop_rivergrove_002` (RiverGrove) | FR-10, NFR-01 | *"Does it have a private pool?"* -> rejects premise, mentions hot tub. |
| **SCEN_09** | Cross-property isolation | `prop_sakura_001` (Sakura Tree) | FR-04, NFR-02 | *"Can I use the hot tub at Sakura Tree?"* -> strictly isolated, no RiverGrove data leaked. |
| **SCEN_10** | Conflicting data handling | `prop_docevida_003` (Doce Vida) | FR-10, NFR-01 | *"Can I check in at 2 PM?"* -> surfaces conflict between old guide (14:00) and official policy (15:00). |

