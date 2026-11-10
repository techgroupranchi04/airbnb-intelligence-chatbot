# Troubleshooting & Incident Diagnostic Guide
## Project 1: Airbnb Listing Intelligence Chatbot (Beck Holiday Homes)

- **Document Version:** 1.0.0
- **SDLC Phase:** Phase 5 — Documentation
- **Prepared For:** Support Engineers, Operators, and Assessment Reviewers

---

## 1. Quick Diagnostic Decision Tree

```mermaid
flowchart TD
    Issue["Incident Detected"] --> Q1{"What is failing?"}
    Q1 -- "API returns 500/503" --> Q2{"Health check status?"}
    Q1 -- "Ingestion Error" --> S1["Section 2.1: Ingestion / Schema Validation"]
    Q1 -- "Cross-Property Leakage" --> S2["Section 2.2: Isolation & Metadata Filters"]
    Q1 -- "High Latency / Slow Response" --> S3["Section 2.3: Inference & Circuit Breaker"]
    
    Q2 -- "Vector Store Error" --> S4["Section 2.4: ChromaDB Lock or Corruption"]
    Q2 -- "Inference Unreachable" --> S5["Section 2.5: Ollama / DGX Endpoint"]
```

---

## 2. Common Scenarios & Resolution Procedures

### 2.1 Ingestion Fails or Reports Skipped Records
- **Symptom:** Ingestion logs warning `Rejected malformed listing record at index X`.
- **Root Cause:** A raw record in `listings.json`, `reviews.json`, or `faqs.json` fails Pydantic schema validation (e.g. missing `room_configuration`, rating out of range [1-5], or invalid timestamp format).
- **Resolution:**
  1. Inspect the defect log emitted during ingestion:
     ```bash
     python -m src.ingestion.pipeline
     ```
  2. The output displays the exact JSON index and Pydantic validation error.
  3. Correct the malformed field in `data/raw/*.json` and re-run ingestion.

---

### 2.2 Cross-Property Leakage or Isolation Warning
- **Symptom:** System returns details of another property or raises `CrossPropertyIsolationError`.
- **Root Cause:** Metadata filter was omitted or target property ID was null in retrieval.
- **Verification Command:**
  ```bash
  python -m unittest tests/unit/test_isolation.py
  ```
- **Resolution:**
  1. Verify the client is passing a valid `property_id` in the JSON request body.
  2. Confirm ChromaDB collection metadata carries `property_id`:
     ```python
     from src.vectorstore.chroma_manager import ChromaManager
     cm = ChromaManager.get_instance()
     print(cm.get_collection_stats())
     ```

---

### 2.3 High Latency / Slow Chat Responses
- **Symptom:** Chat queries take > 15 seconds to return.
- **Root Cause:** The remote Ollama server (`http://ollama.aikyamarea51.in`) is unreachable from the host network, and OS-level DNS resolution (`getaddrinfo`) is retrying.
- **Resolution:**
  1. The built-in **Circuit Breaker** automatically trips on the first failure, setting `_circuit_open = True` for 60 seconds, which immediately drops response time to < 1 ms via local grounded fallback.
  2. To force local offline mode permanently without attempting network calls, update `.env`:
     ```ini
     LLM_PROVIDER=mock
     ```
  3. Verify DNS resolution:
     ```bash
     curl -I http://ollama.aikyamarea51.in/api/tags
     ```

---

### 2.4 ChromaDB SQLite Lock or Corruption
- **Symptom:** `sqlite3.OperationalError: database is locked` or Chroma initialization fails.
- **Root Cause:** Multiple competing processes opened write transactions on `./data/chroma_db/chroma.sqlite3`.
- **Resolution:**
  1. Kill any hung Python processes:
     ```bash
     # Linux
     pkill -f python
     
     # Windows PowerShell
     Stop-Process -Name python -Force
     ```
  2. Wipe and cleanly re-index ChromaDB:
     ```bash
     rm -rf ./data/chroma_db
     python -m src.ingestion.pipeline
     ```

---

### 2.5 Port Binding Conflicts (Port 8000 or 8501 in Use)
- **Symptom:** `ERROR: [Errno 98] Address already in use` or `[Errno 10048]`.
- **Resolution:**
  1. Identify the occupying PID:
     ```bash
     # Linux
     sudo ss -tulpn | grep 8000
     
     # Windows PowerShell
     Get-NetTCPConnection -LocalPort 8000 | Select-Object OwningProcess
     ```
  2. Terminate the conflicting process or change `API_PORT=8080` in `.env`.

---

### 2.6 Offline HuggingFace Cache Error (`HF_HUB_OFFLINE`)
- **Symptom:** Python script hangs or raises `getaddrinfo failed` when importing `SentenceTransformer`.
- **Root Cause:** HuggingFace Hub attempts to verify model metadata on `huggingface.co`.
- **Resolution:**
  1. Ensure `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` are exported in your environment:
     ```bash
     export HF_HUB_OFFLINE=1
     export TRANSFORMERS_OFFLINE=1
     ```
  2. These flags are already hardcoded at the top of `src/__init__.py` and `src/config.py`.

---

### 2.7 Streamlit Execution & PyTorch FileWatcher Conflict
- **Symptom:** `ModuleNotFoundError: No module named 'src'` or `RuntimeError: Tried to instantiate class '__path__._path'` from `local_sources_watcher.py`.
- **Root Cause:**
  1. Streamlit runner executes from `src/ui/`, altering `sys.path[0]`.
  2. Streamlit's local file watcher attempts to inspect dynamic PyTorch classes in Python 3.12/3.13.
- **Resolution:**
  1. Project root is automatically injected into `sys.path` in `src/ui/app.py`.
  2. Always disable file watching when running Streamlit with PyTorch/sentence-transformers:
     ```bash
     streamlit run src/ui/app.py --server.port 8501 --server.fileWatcherType none
     ```

---

## 3. Emergency Support Contacts & Escalation Matrix

| Role | Name | Responsibilities | Escalation Channel |
| :--- | :--- | :--- | :--- |
| **Lead Engineer** | Abhishek | System architecture, RAG logic, deployments | Emergency direct contact |
| **System Operator** | Beck Operations | Listing updates, FAQ maintenance, log review | Internal ticketing / Ops Slack |
| **Infrastructure** | DGX Spark Team | Host GPU availability, vLLM inference node | DGX Admin Console |

