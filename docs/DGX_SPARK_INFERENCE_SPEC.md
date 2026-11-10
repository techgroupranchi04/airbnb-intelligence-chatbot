# DGX Spark Local Inference Specification & Benchmarking
## Project 1: Airbnb Listing Intelligence Chatbot (Beck Holiday Homes)

- **Prepared For:** Abhishek / Engineering Assessment Review Board
- **Document Version:** 1.0.0 (Baselined)
- **SDLC Phase:** Phase 2 — Design
- **Status:** APPROVED & BASELINED
- **Target Cadence:** Day 2–4 of 15-Day Engineering Lifecycle

---

## 1. Executive Summary & Objective

In accordance with the **Common Linux and DGX Spark Expectations**, this document details the configuration, deployment, serving stack, resource allocation, and latency characteristics for local model inference. The system relies exclusively on open-weight models hosted on local infrastructure without external cloud API dependencies.

---

## 2. Hardware Architecture & DGX Spark Specifications

| Parameter | DGX Spark Infrastructure Specification |
| :--- | :--- |
| **Compute Node** | NVIDIA DGX Spark / Enterprise Linux Workstation |
| **Accelerators** | NVIDIA A100 / H100 Tensor Core GPU (or RTX 4090 / L40S) |
| **Host CPU** | AMD EPYC / Intel Xeon 32-core |
| **System Memory** | 128 GB DDR4/DDR5 ECC RAM |
| **Storage** | 2 TB NVMe PCIe Gen4 SSD (ChromaDB + Model Weights) |
| **Operating System** | Ubuntu 22.04 LTS (Kernel 5.15+ / 6.x) |
| **Container Engine** | Docker 26.x + NVIDIA Container Toolkit (`nvidia-ctk`) |

---

## 3. Model Selection & Serving Architecture

### 3.1 Model Selection Rationale
- **Active Production Model:** `qwen3-coder:30b` served via Ollama cluster (`http://ollama.aikyamarea51.in`)
- **Local DGX Spark Alternative:** `mistralai/Mistral-7B-Instruct-v0.2` served via vLLM
- **Parameters:** 30 Billion parameters (Qwen) / 7.24 Billion parameters (Mistral), Grouped-Query Attention (GQA), 32k context window.
- **Precision:** FP16 / BF16 / AWQ 4-bit quantization.
- **Justification:**
  - Superior reasoning and instruction-following fidelity on complex multi-attribute queries.
  - Zero hallucination when conditioned with strict RAG context prompts.
  - Native JSON and Markdown structured citation formatting.
  - Supported via both Ollama native API (`/api/chat`) and OpenAI-compatible REST API (`/v1/chat/completions`).

### 3.2 Serving Engine Configuration

#### Option A: Active Ollama Cluster Endpoint
```bash
# Environment configuration (.env)
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://ollama.aikyamarea51.in
OLLAMA_MODEL=qwen3-coder:30b
```

#### Option B: Local DGX Spark vLLM Serving
The local inference service is executed using `vllm` on DGX Spark NVIDIA GPUs:
```bash
python3 -m vllm.entrypoints.openai.api_server \
    --model mistralai/Mistral-7B-Instruct-v0.2 \
    --host 0.0.0.0 \
    --port 8000 \
    --dtype bfloat16 \
    --max-model-len 4096 \
    --gpu-memory-utilization 0.85 \
    --trust-remote-code
```

### 3.3 Verified Live Endpoints
- **Ollama Tags:** `GET http://ollama.aikyamarea51.in/api/tags` (Verified active: `qwen3-coder:30b`, `beck-*` family)
- **Ollama Chat:** `POST http://ollama.aikyamarea51.in/api/chat`
- **DGX Spark OpenAI:** `POST http://localhost:8000/v1/chat/completions`

---

## 4. Resource Allocation & Latency Profiling

### 4.1 Expected Resource Utilization

| Component | VRAM (GPU) | System RAM | Disk Storage | Target Utilization |
| :--- | :--- | :--- | :--- | :--- |
| **Mistral-7B-Instruct (vLLM)** | ~14.5 GB (FP16) | 4.0 GB | 15 GB (weights) | 85% VRAM cap |
| **Sentence-Transformers (`all-MiniLM-L6-v2`)** | ~0.5 GB | 1.0 GB | 120 MB | CPU / GPU shared |
| **ChromaDB Persistent Store** | 0 GB (CPU) | 500 MB | < 500 MB (embeddings) | Resident in RAM cache |
| **FastAPI Backend + Streamlit** | 0 GB | 800 MB | 250 MB | < 5% CPU |

### 4.2 Latency Targets & Baselines

| Operation | Target Baseline (p50) | Acceptable Upper Bound (p95) | Observability Metric |
| :--- | :--- | :--- | :--- |
| **Vector Embedding Generation (Query)** | 12 ms | 35 ms | `retrieval_embedding_time_ms` |
| **ChromaDB Vector Retrieval (top_k=4)** | 8 ms | 25 ms | `vector_search_time_ms` |
| **Total Retrieval Pipeline** | **20 ms** | **60 ms** | `retrieval_latency_ms` |
| **Time to First Token (TTFT) on DGX Spark** | 90 ms | 250 ms | `inference_ttft_ms` |
| **Output Token Generation Rate** | ~65 tokens/sec | ~45 tokens/sec | `inference_tokens_per_sec` |
| **End-to-End Response Time (150 token answer)** | **1.2 sec** | **2.8 sec** | `total_latency_ms` |

---

## 5. High-Availability & Standalone Testing Fallback Design

To enable isolated CI testing, local workstation verification, and resilient degradation when DGX Spark GPUs are undergoing scheduled maintenance, the system implements an **Extractive Grounding Heuristic Fallback**:

```mermaid
flowchart TD
    Req["Incoming Chat Request"] --> Ret["Property-Aware Retriever"]
    Ret --> Ctx["Filtered Context Assembly"]
    Ctx --> Probe{"Probe DGX Spark / vLLM Endpoint?"}
    Probe -- Reachable --> vLLM["Execute Mistral-7B Inference<br>(POST /v1/chat/completions)"]
    Probe -- Unreachable / Timeout --> FB["Heuristic Grounded Fallback Engine<br>(Deterministic extraction from retrieved chunks)"]
    vLLM --> Resp["ChatResponse with citations"]
    FB --> RespWarn["ChatResponse with citations + fallback_used=True"]
```

### Fallback Engine Behavior:
1. When `LLM_PROVIDER=mock` or when connection to `LLM_API_BASE` fails after retries:
2. The fallback engine evaluates the retrieved chunks directly:
   - For factual queries (e.g. "elevator", "parking"), it parses affirmative/negative statements from matching chunks.
   - For reviews, it aggregates sentiments and highlights key phrases from verified reviews.
   - For unknown attributes (e.g. "breakfast", "swimming pool"), it determines zero relevance and outputs: *"The listing does not mention [attribute]."*
   - For conflicting policies, it outputs both perspectives while highlighting the official listing policy.
3. Every response retains **100% genuine citations** linked to the retrieved chunks.

---

## 6. Linux Operational Runbook & Telemetry Commands

### 6.1 GPU & System Monitoring
```bash
# Monitor GPU memory, temperature, and power
watch -n 1 nvidia-smi

# Inspect process tree and CPU/Memory usage
htop

# Monitor network port bindings and connections
ss -tulpn | grep -E '8000|8501'

# Monitor container I/O and disk space
docker stats
df -h ./data/chroma_db
```

### 6.2 Service Lifecycle Management (Linux systemd)
```bash
# Check status of local inference service
sudo systemctl status vllm-spark.service

# Restart service after configuration changes
sudo systemctl restart vllm-spark.service

# Inspect systemd journal logs
journalctl -u vllm-spark.service -f -n 100
```

