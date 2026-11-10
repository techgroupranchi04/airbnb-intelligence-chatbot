# Engineering Task Board & Work Breakdown Structure (WBS)
## Project 1: Airbnb Listing Intelligence Chatbot (Beck Holiday Homes)

- **Assigned Engineer:** Abhishek
- **Target Cadence:** 15 Working Days
- **Baseline Date:** Day 1
- **Status:** COMPLETED — ALL 6 PHASES (M1 TO M6) FULLY DELIVERED

---

## 1. 15-Day Milestone Roadmap

| Milestone | Checkpoint Target | Target Day | Review Deliverable / Outcome | Status |
| :--- | :--- | :--- | :--- | :--- |
| **M1** | Requirements & Traceability Baseline | Day 2 | Baselined SRS, RTM, Data Dictionary, and Task Board. | **DONE** |
| **M2** | Linux & DGX Spark Inference Readiness | Day 4 | Architecture design, API schemas, local DGX Spark/vLLM configuration, and latency baseline. | **DONE** |
| **M3** | Ingestion, Validation & Vector Indexing | Day 7 | Ingestion pipeline, Pydantic validators, ChromaDB chunking & indexing with zero duplicates. | **DONE** |
| **M4** | Property-Aware RAG Engine & Citations | Day 11 | Prompt engine, property isolation filter, citation generator, review theme analyzer. | **DONE** |
| **M5** | Web Chat UI, Context & Error Handling | Day 13 | Interactive web UI, multi-turn session memory, fallback error handling, and comparisons. | **DONE** |
| **M6** | Final Evaluation, Runbook & Release | Day 15 | 10 benchmark test evaluations, Docker Compose deployment, Runbook, and handover. | **DONE** |

---

## 2. Detailed Task Breakdown

| Task ID | Phase | Task Description | Owner | Est. (Hrs) | Target Day | Status | Dependencies |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TASK-REQ-01** | Phase 1 | Problem statement, scope & boundary definition | Abhishek | 4 | Day 1 | **DONE** | None |
| **TASK-REQ-02** | Phase 1 | Functional requirements specification (FR-01 to FR-14) | Abhishek | 6 | Day 1 | **DONE** | TASK-REQ-01 |
| **TASK-REQ-03** | Phase 1 | Non-functional requirements specification (NFR-01 to NFR-06)| Abhishek | 4 | Day 2 | **DONE** | TASK-REQ-02 |
| **TASK-REQ-04** | Phase 1 | Requirements Traceability Matrix (RTM) construction | Abhishek | 4 | Day 2 | **DONE** | TASK-REQ-03 |
| **TASK-REQ-05** | Phase 1 | Data Dictionary & schema provenance definition | Abhishek | 3 | Day 2 | **DONE** | TASK-REQ-02 |
| **TASK-REQ-06** | Phase 1 | SDLC Evidence Checklist & baseline sign-off | Abhishek | 2 | Day 2 | **DONE** | TASK-REQ-04 |
| **TASK-DES-01** | Phase 2 | System architecture & component interaction diagram | Abhishek | 6 | Day 3 | **DONE** | TASK-REQ-06 |
| **TASK-DES-02** | Phase 2 | API contract & Pydantic schema specifications | Abhishek | 5 | Day 3 | **DONE** | TASK-DES-01 |
| **TASK-DES-03** | Phase 2 | Metadata filtering & vector indexing design | Abhishek | 4 | Day 4 | **DONE** | TASK-DES-01 |
| **TASK-DES-04** | Phase 2 | DGX Spark inference configuration & failover design | Abhishek | 5 | Day 4 | **DONE** | TASK-DES-02 |
| **TASK-COD-01** | Phase 3 | Pydantic data models & raw ingestion validators | Abhishek | 6 | Day 5 | **DONE** | TASK-DES-02 |
| **TASK-COD-02** | Phase 3 | Deterministic chunker & metadata extraction engine | Abhishek | 6 | Day 6 | **DONE** | TASK-COD-01 |
| **TASK-COD-03** | Phase 3 | ChromaDB client & metadata-filtered retriever | Abhishek | 8 | Day 7 | **DONE** | TASK-COD-02 |
| **TASK-COD-04** | Phase 3 | LLM client (DGX Spark HTTP client with local fallback) | Abhishek | 6 | Day 8 | **DONE** | TASK-DES-04 |
| **TASK-COD-05** | Phase 3 | Grounded prompt generator & citation tracker | Abhishek | 8 | Day 9 | **DONE** | TASK-COD-04 |
| **TASK-COD-06** | Phase 3 | Review insight analyzer & multi-property comparator | Abhishek | 8 | Day 10 | **DONE** | TASK-COD-05 |
| **TASK-COD-07** | Phase 3 | FastAPI application routes & session memory manager | Abhishek | 8 | Day 11 | **DONE** | TASK-COD-06 |
| **TASK-COD-08** | Phase 3 | Lightweight Web Chat UI with property selector & citations| Abhishek | 8 | Day 12 | **DONE** | TASK-COD-07 |
| **TASK-TST-01** | Phase 4 | Automated unit test suite (ingestion, isolation, chunks) | Abhishek | 8 | Day 12 | **DONE** | TASK-COD-07 |
| **TASK-TST-02** | Phase 4 | Automated Section 1.6 benchmark evaluation runner | Abhishek | 8 | Day 13 | **DONE** | TASK-TST-01 |
| **TASK-TST-03** | Phase 4 | Cross-property leakage stress test & isolation verification | Abhishek | 4 | Day 13 | **DONE** | TASK-TST-02 |
| **TASK-TST-04** | Phase 4 | Latency profiling & DGX Spark resource observations | Abhishek | 4 | Day 14 | **DONE** | TASK-TST-03 |
| **TASK-DOC-01** | Phase 5 | Operations Runbook, Deployment & Troubleshooting Guide | Abhishek | 6 | Day 14 | **DONE** | TASK-TST-04 |
| **TASK-REL-01** | Phase 6 | Multi-stage Dockerfile & Docker Compose packaging | Abhishek | 6 | Day 15 | **DONE** | TASK-DOC-01 |
| **TASK-REL-02** | Phase 6 | Clean environment deployment verification & demo script | Abhishek | 4 | Day 15 | **DONE** | TASK-REL-01 |
| **TASK-DOC-01** | Phase 5 | Operations Runbook, Deployment & Troubleshooting Guide | Abhishek | 6 | Day 14 | TODO | TASK-TST-04 |
| **TASK-REL-01** | Phase 6 | Multi-stage Dockerfile & Docker Compose packaging | Abhishek | 6 | Day 15 | TODO | TASK-DOC-01 |
| **TASK-REL-02** | Phase 6 | Clean environment deployment verification & demo script | Abhishek | 4 | Day 15 | TODO | TASK-REL-01 |

