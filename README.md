# Airbnb Listing Intelligence Chatbot (Beck Holiday Homes)
**Candidate / Engineer:** Abhishek  
**Assignment:** Project 1 — Airbnb Listing Intelligence Chatbot  
**Standard:** 6-Phase SDLC, Strict Metadata Isolation, Local DGX Spark Inference  

---

## 1. Project Directory Structure
```
airbnb-intelligence-chatbot/
├── data/
│   ├── raw/
│   │   ├── listings.json          # Benchmark listings (Sakura Tree, RiverGrove, Doce Vida)
│   │   ├── reviews.json           # Real guest reviews with sentiment & ratings
│   │   └── faqs.json              # Property-specific FAQs & conflict test cases
│   └── chroma_db/                 # Persistent vector store (generated on ingestion)
├── docs/
│   ├── SDLC_EVIDENCE_CHECKLIST.md # Full 6-phase audit trail
│   ├── RTM.md                     # Requirements Traceability Matrix (FR-01 to FR-14)
│   └── ARCHITECTURE.md            # System design, data flow & failure modes
├── src/
│   ├── ingestion/                 # Validator, normalizer, chunker & indexer
│   ├── vectorstore/               # ChromaDB client & metadata filtering
│   ├── rag/                       # Property-aware retriever, prompt engine & citations
│   ├── api/                       # FastAPI application, Pydantic schemas, endpoints
│   └── ui/                        # Lightweight guest-facing chat interface
├── tests/
│   ├── unit/                      # Unit tests for ingestion & isolation logic
│   └── evaluation/
│       ├── test_scenarios.json    # 10 benchmark scenarios (Section 1.6)
│       └── run_evals.py           # Automated evaluation runner & metric reporter
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── .env.example
├── requirements.txt
└── README.md
```

---

## 2. SDLC Execution Roadmap (15 Working Days)
- **Phase 1: Requirements (Days 1–2):** Baseline requirements, FR-01 to FR-14, RTM mapping, task board.
- **Phase 2: Design (Days 2–4):** Architecture diagrams, vector metadata model, API contract, DGX Spark inference configuration.
- **Phase 3: Coding (Days 5–11):** Ingestion pipeline, Chroma vector store with metadata filtering, prompt engine, citation generator, FastAPI gateway.
- **Phase 4: Testing (Days 12–14):** Unit tests, 10-scenario regression suite, cross-property leakage verification, latency benchmarks.
- **Phase 5 & 6: Docs & Release (Days 14–15):** Dockerized deployment, Runbook, evaluation report, and final review handover.

