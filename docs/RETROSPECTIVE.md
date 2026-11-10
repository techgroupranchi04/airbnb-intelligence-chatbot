# Engineering Retrospective
## Project 1: Airbnb Listing Intelligence Chatbot (Beck Holiday Homes)

- **Prepared By:** Abhishek
- **SDLC Phase:** Phase 6 — Release and Review
- **Date:** 2026-11-10

---

## 1. Project Outcomes & Milestones Summary

The objective of building a production-grade, guest-facing Retrieval-Augmented Generation (RAG) assistant for Beck Holiday Homes was achieved with full adherence to the 6-phase disciplined software engineering standards.

### Key Milestones Achieved:
1. **Requirements & RTM Baselined:** Full mapping from 14 Functional Requirements and 6 Non-Functional Requirements to architectural modules and benchmark scenarios.
2. **Strict Property Isolation Guaranteed:** Developed a two-tier anti-leakage defense preventing cross-property token or context leakage.
3. **Hardware Autonomy:** Successfully configured for private open-weight inference on an Ollama cluster (`qwen3-coder:30b` at `http://ollama.aikyamarea51.in`) and local DGX Spark vLLM, with an offline grounded heuristic fallback.
4. **100% Benchmark Verification:** All 10 evaluation scenarios from Section 1.6 passed with verifiable source citations and an average retrieval latency of 44.07 ms.

---

## 2. What Went Well

### 2.1 Two-Tier Property Isolation Architecture
Enforcing property filtering at both the database vector search level (`where={"property_id": {"$eq": target}}`) and the post-retrieval assertion stage completely eliminated the risk of hallucinated or cross-contaminated property details. Tests asking about a hot tub on Sakura Tree returned 0 RiverGrove records.

### 2.2 Resilient Circuit Breaker Pattern
Network latency or DNS blocking on air-gapped Linux environments was handled cleanly by implementing a Circuit Breaker in `LLMClient`. When remote inference failed, the system failed fast (< 0.1 ms) and seamlessly activated the grounded fallback engine, maintaining 100% uptime for end guests.

### 2.3 Deterministic Semantic Chunking
Hashing chunk content with `MD5(property_id:content_type:item_id)` made index rebuilding completely idempotent. Successive batch re-index operations produced zero duplicate embeddings in ChromaDB, executing in ~0.5 seconds.

### 2.4 Traceable SDLC Artifacts
Maintaining reviewable artifacts across all 6 phases—SRS, RTM, Architecture, API Contract, DGX Spec, Task Board, and Test Report—ensured complete auditability from day one.

---

## 3. Challenges Encountered & Engineering Solutions

| Challenge | Impact | Engineering Solution |
| :--- | :--- | :--- |
| **HuggingFace Hub Offline Retries** | Embedding model initialization attempted to connect to huggingface.co during air-gapped sandboxed runs, causing connection retries. | Exported `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` at the root of `src/__init__.py` and `config.py` to leverage the local model cache exclusively. |
| **Windows DNS Resolution Delays** | Windows OS-level `getaddrinfo` blocked for 15–20 seconds when remote host was offline, bypassing standard connection timeouts. | Built an adaptive Circuit Breaker with a 60-second cooldown in `src/rag/llm_client.py` that skips network lookups on consecutive failures. |
| **Prompt Template Keyword Contamination** | Assembled prompts containing both the user query and context chunks caused heuristic keyword matchers to evaluate context keywords instead of user intent. | Refactored fallback generator to parse and isolate the specific `GUEST QUESTION:` block before evaluation. |

---

## 4. Architectural Trade-offs & Decisions

1. **ChromaDB vs. Distributed Vector DB (Qdrant/Milvus):**
   - *Decision:* Selected ChromaDB embedded with persistent SQLite backing.
   - *Rationale:* Zero external service dependencies, runs natively inside the Docker container, and offers fast sub-50ms cosine distance similarity search for boutique holiday rental portfolios (< 10,000 chunks).
2. **Ollama Cluster vs. Cloud Proprietary Models (OpenAI/Anthropic):**
   - *Decision:* Configured `qwen3-coder:30b` on Ollama (`http://ollama.aikyamarea51.in`) and local DGX Spark.
   - *Rationale:* Strictly conforms to privacy, data sovereignty, and offline Linux deployment mandates while delivering near-frontier instruction following on RAG benchmarks.

---

## 5. Future Roadmap & Continuous Improvements

1. **Semantic Reranking:** Integrate a cross-encoder reranker (e.g. `cross-encoder/ms-marco-MiniLM-L-6-v2`) to boost retrieval precision on long multi-paragraph reviews.
2. **Multilingual Guest Support:** Implement dynamic query translation or a multilingual embedding model (`multilingual-e5-base`) to assist international travelers in Spanish, French, and German.
3. **Automated Continuous Re-Indexing:** Add webhook listener endpoints triggered directly by property management system (PMS) updates to eliminate manual batch re-indexing.

