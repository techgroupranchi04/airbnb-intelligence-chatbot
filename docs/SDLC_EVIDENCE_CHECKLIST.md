# SDLC Evidence Checklist & Audit Record
## Project 1: Airbnb Listing Intelligence Chatbot (Beck Holiday Homes)

- **Prepared For:** Abhishek / Engineering Assessment Review Board
- **Current Status:** Phase 2 Complete & Baselined
- **Last Updated:** 2026-11-10

---

## 1. SDLC Phase Evidence Register

| Phase | Required Evidence / Deliverable | Target Artifact | Status | Review Sign-Off |
| :--- | :--- | :--- | :---: | :--- |
| **1. Requirements** | Approved scope, use cases, functional (FR-01 to FR-14) & non-functional (NFR-01 to NFR-06) requirements, acceptance criteria, traceability matrix (RTM), and data dictionary. | `docs/REQUIREMENTS_SPECIFICATION.md`<br>`docs/RTM.md`<br>`docs/DATA_DICTIONARY.md`<br>`docs/TASK_BOARD.md` | **COMPLETE** | Baselined on Day 2 |
| **2. Design** | Architecture diagram, component responsibilities, data flow, API contracts, data/vector models, technology rationale, security, DGX Spark inference design, failure modes. | `docs/ARCHITECTURE.md`<br>`docs/API_CONTRACT.md`<br>`docs/DGX_SPARK_INFERENCE_SPEC.md`<br>`docker/docker-compose.yml`<br>`docker/Dockerfile` | **COMPLETE** | Baselined on Day 4 |
| **3. Coding** | Version-controlled source code, clean modular packages, strict Pydantic validation, error handling, prompt engine, ChromaDB integration, secrets isolation. | `src/ingestion/`<br>`src/vectorstore/`<br>`src/rag/`<br>`src/api/`<br>`src/ui/` | PENDING | Scheduled Day 5–11 |
| **4. Testing** | Test strategy, requirement-to-test mapping, unit tests, 10-scenario evaluation suite (`SCEN_01` to `SCEN_10`), cross-property isolation tests, defect log. | `tests/unit/`<br>`tests/evaluation/run_evals.py`<br>`docs/TEST_REPORT.md` | PENDING | Scheduled Day 12–14 |
| **5. Documentation** | README, setup instructions, environment config guide, API docs, deployment/runbook, troubleshooting guide, known limitations. | `README.md`<br>`docs/RUNBOOK.md`<br>`docs/TROUBLESHOOTING.md` | PENDING | Scheduled Day 14 |
| **6. Release & Review** | Reproducible Docker deployment, release checklist, working demonstration, known issues list, retrospective. | `docker/docker-compose.yml`<br>`docs/RELEASE_CHECKLIST.md`<br>`docs/RETROSPECTIVE.md` | PENDING | Scheduled Day 15 |

---

## 2. Phase 1 Audit Record

- **Audit Date:** Day 2 Checkpoint
- **Review Scope:** Phase 1 — Requirements Specification & Traceability
- **Items Verified:**
  1. **Problem Statement & Scope:** Clear definition of Beck Holiday Homes guest chatbot, explicit out-of-scope boundaries (no live scraping, no payment processing).
  2. **Data Constraints:** Ingestion of authorized datasets (`listings.json`, `reviews.json`, `faqs.json`) with strict schema provenance.
  3. **Functional Requirements:** Fully articulated FR-01 through FR-14, with unambiguous acceptance criteria and failure paths.
  4. **Non-Functional Requirements:** Defined NFR-01 through NFR-06 covering accuracy, grounding, zero cross-property leakage, latency, modularity, security, and reproducibility.
  5. **Traceability:** RTM maps all FRs and NFRs to use cases, architectural components, and Section 1.6 test scenarios (`SCEN_01` to `SCEN_10`).
  6. **Data Dictionary:** Formal specification of field types, constraints, and ChromaDB vector chunk metadata model.
  7. **Task Plan:** 15-day cadence breakdown and daily tasks with explicit estimates and ownership.

**Phase 1 Sign-off:** **PASSED**

---

## 3. Phase 2 Audit Record

- **Audit Date:** Day 4 Checkpoint
- **Review Scope:** Phase 2 — System Architecture, Data Flow & Technical Design
- **Items Verified:**
  1. **System Architecture & Data Flows:** End-to-end component interaction diagrams (Mermaid) for Ingestion, Strict Metadata Retrieval, Prompt Engine, and Presentation in `docs/ARCHITECTURE.md`.
  2. **API & Interface Contracts:** Formally documented REST contracts, Pydantic request/response schemas, status codes, and error envelopes in `docs/API_CONTRACT.md`.
  3. **DGX Spark Local Inference Specification:** Configuration for local vLLM serving with Mistral-7B-Instruct, latency profiles (<20ms retrieval, ~1.2s total), resource utilization caps, and heuristic fallback design in `docs/DGX_SPARK_INFERENCE_SPEC.md`.
  4. **Security & Data Isolation:** Two-tier isolation model (ChromaDB `where={"property_id": {"$eq": target}}` + post-retrieval verification).
  5. **Packaging & Deployment Design:** Multi-stage `docker/Dockerfile` with non-root security UID and `docker/docker-compose.yml` container topology.

**Phase 2 Sign-off:** **PASSED** (Ready to proceed to Phase 3: Coding).
