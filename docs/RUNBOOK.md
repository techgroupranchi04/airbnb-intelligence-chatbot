# Operations & Deployment Runbook
## Project 1: Airbnb Listing Intelligence Chatbot (Beck Holiday Homes)

- **Document Version:** 1.0.0
- **SDLC Phase:** Phase 5 — Documentation
- **Prepared For:** Abhishek / System Operators / Evaluation Board
- **Platform:** Ubuntu 22.04 LTS / Debian Linux / DGX Spark

---

## 1. System Requirements & Prerequisites

### 1.1 Compute & OS Requirements
- **Operating System:** Ubuntu 22.04 LTS, Debian 12, or compatible Linux (Kernel 5.15+).
- **Processor:** 4+ CPU Cores (x86_64 or ARM64).
- **Memory (RAM):** Minimum 8 GB (16 GB recommended for local vector store and app runtime).
- **Disk Storage:** Minimum 10 GB free space on high-speed NVMe or SSD.
- **GPU (Optional for DGX Spark inference):** NVIDIA GPU with 16 GB+ VRAM and NVIDIA Container Toolkit installed.

### 1.2 Software Dependencies
- **Python:** 3.10, 3.11, or 3.13.
- **Docker Engine:** 24.0+ and Docker Compose v2+.
- **Git:** 2.30+.
- **Curl & Htop:** Standard utilities for health probing and process monitoring.

---

## 2. Clean Environment Setup Runbook (Step-by-Step)

### Step 1: Clone Repository & Create Virtual Environment
```bash
# Clone the repository
git clone <repository_url> airbnb-intelligence-chatbot
cd airbnb-intelligence-chatbot

# Provision isolated Python virtual environment
python3 -m venv venv
source venv/bin/activate

# Upgrade pip and install production dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 2: Configure Environment Variables
Copy the baseline environment template:
```bash
cp .env.example .env
```
Edit `.env` to verify configuration:
```ini
APP_ENV=production
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=false

# Vector DB
CHROMA_PERSIST_DIRECTORY=./data/chroma_db
EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2

# LLM Inference (Configured for active Ollama cluster or DGX Spark)
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://ollama.aikyamarea51.in
OLLAMA_MODEL=qwen3-coder:30b
LLM_API_BASE=http://ollama.aikyamarea51.in/v1
LLM_API_KEY=not-needed-for-local
LLM_MODEL_NAME=qwen3-coder:30b
LLM_TEMPERATURE=0.1
LLM_MAX_TOKENS=512

# Security & Admin
ADMIN_API_KEY=beck-admin-secret-2026
LOG_LEVEL=INFO
```

### Step 3: Run Initial Data Ingestion & Build Vector Index
Execute the idempotent ingestion pipeline to populate ChromaDB from raw JSON files:
```bash
python -m src.ingestion.pipeline
```
*Expected output:*
```
[INFO] Upserted 23 chunks into ChromaDB collection 'airbnb_listings'
[INFO] Ingestion completed in 0.5s: 3 listings, 6 reviews, 5 FAQs -> 23 chunks indexed.
```

### Step 4: Verify System Health
Run the automated evaluation suite to verify all 10 benchmark scenarios pass:
```bash
python -u tests/evaluation/run_evals.py
```
*Expected output:* `10/10 PASSED (100.0%)`

---

## 3. Persistent Service Management (Linux systemd)

To run the FastAPI gateway as a persistent background service with automatic restart on reboot:

### Step 1: Create systemd Unit File
Create `/etc/systemd/system/airbnb-chatbot.service`:
```ini
[Unit]
Description=Beck Holiday Homes Airbnb Listing Intelligence API
After=network.target

[Service]
Type=simple
User=appuser
Group=appgroup
WorkingDirectory=/opt/airbnb-intelligence-chatbot
Environment="PATH=/opt/airbnb-intelligence-chatbot/venv/bin"
EnvironmentFile=/opt/airbnb-intelligence-chatbot/.env
ExecStart=/opt/airbnb-intelligence-chatbot/venv/bin/uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --workers 2
Restart=always
RestartSec=5s
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

### Step 2: Enable & Start Service
```bash
sudo systemctl daemon-reload
sudo systemctl enable airbnb-chatbot.service
sudo systemctl start airbnb-chatbot.service
```

### Step 3: Inspect Service Health & Logs
```bash
# Check service status
sudo systemctl status airbnb-chatbot.service

# Stream live journal logs
journalctl -u airbnb-chatbot.service -f -n 50
```

---

## 4. Docker & Containerized Deployment

### 4.1 Build and Start with Docker Compose
```bash
cd docker
docker compose up -d --build
```

### 4.2 Inspect Container Logs & Status
```bash
# Check running containers
docker compose ps

# Follow container logs
docker compose logs -f chatbot-service

# Check health check status
curl -s http://localhost:8000/api/v1/health | jq .
```

---

## 5. Operational Maintenance Procedures

### 5.1 Re-Indexing After Data Updates
When property owners update listings, add FAQs, or publish new reviews:
1. Place updated files in `./data/raw/` (`listings.json`, `reviews.json`, `faqs.json`).
2. Trigger the operator re-index endpoint:
```bash
curl -X POST "http://localhost:8000/api/v1/admin/reindex?reset=true" \
     -H "X-Admin-Key: beck-admin-secret-2026"
```
Or execute via CLI:
```bash
python -m src.ingestion.pipeline
```

### 5.2 Vector Database Backup & Disaster Recovery
- **Backup:**
  ```bash
  tar -czvf chroma_backup_$(date +%F).tar.gz ./data/chroma_db/
  ```
- **Restore:**
  ```bash
  rm -rf ./data/chroma_db/
  tar -xzvf chroma_backup_YYYY-MM-DD.tar.gz
  sudo systemctl restart airbnb-chatbot.service
  ```

---

## 6. Resource Monitoring & Telemetry Commands

```bash
# CPU, Memory, and Thread monitor
htop

# Port bindings check
ss -tulpn | grep -E '8000|8501'

# Inspect Disk Space
df -h ./data/chroma_db

# NVIDIA GPU telemetry (on DGX Spark)
nvidia-smi -l 2
```

