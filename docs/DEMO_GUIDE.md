# Demo Guide: Airbnb Listing Intelligence Chatbot

## 1. What this project does

This project is a property-aware Airbnb assistant for Beck Holiday Homes. It helps guests ask questions about a single listing, compare multiple properties, and receive answers grounded in the hotel listing data, guest reviews, and host FAQs.

The system is designed around three core principles:

- Strict property isolation: a query for one property should never pull in details from another property.
- Evidence-grounded answers: every answer is built from listing, review, or FAQ records.
- Honest handling of missing information: if a fact is absent from the data, the system says so instead of guessing.

## 2. Demo objective

The goal of the demo is to show:

1. The app answers property-specific guest questions.
2. It cites supporting evidence from verified source records.
3. It can compare multiple listings side by side.
4. It refuses to invent information when the listing does not mention something.
5. It keeps each property’s data isolated from the others.

## 3. Properties included in the demo

The benchmark dataset includes three sample properties:

- Sakura Tree — `prop_sakura_001`
- RiverGrove — `prop_rivergrove_002`
- Doce Vida — `prop_docevida_003`

These are the properties users can select in the UI and the property IDs used in API calls.

## 4. Recommended demo setup

### 4.1 Prerequisites

- Python 3.10+
- A terminal with internet access to install dependencies
- Optional: local Docker for deployment preview

### 4.2 Create the environment

From the repository root:

```bash
python -m venv .venv
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Then install dependencies:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Create the environment configuration:

```bash
copy .env.example .env
```

On macOS/Linux:

```bash
cp .env.example .env
```

## 5. Start the app

### 5.1 Build the vector index

```bash
python -m src.ingestion.pipeline
```

This loads the raw data, validates it, chunks it, and inserts it into ChromaDB.

### 5.2 Start the FastAPI backend

```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

Check the backend is running:

```bash
curl http://localhost:8000/api/v1/health
```

### 5.3 Start the UI

In a second terminal:

```bash
streamlit run src/ui/app.py --server.port 8501
```

Open:

- http://localhost:8501

## 6. Demo flow for a live presentation

### Scenario A: Single-property Q&A

Use the Streamlit app and select `Sakura Tree`.

Ask:

> Does Sakura Tree have an elevator?

Expected behavior:

- The app returns a grounded answer such as: “Yes, Sakura Tree has an elevator in the building.”
- Supporting citations appear below the answer.
- The response is based only on the Sakura Tree dataset.

Key talking point:

- This demonstrates property-specific retrieval and answer grounding.

### Scenario B: Missing-information handling

Ask:

> Does Sakura Tree include complimentary breakfast?

Expected behavior:

- The system responds that the listing does not mention complimentary breakfast.
- It does not hallucinate a free breakfast that is not in the data.

Key talking point:

- This demonstrates honest handling of missing facts and false premises.

### Scenario C: Multi-property comparison

In the UI switch to `Compare Properties`.

Select:

- Sakura Tree
- RiverGrove
- Doce Vida

Then click `Generate Comparison Matrix`.

Expected behavior:

- The app returns a side-by-side matrix comparing beds, baths, max guests, amenities, and guest-review themes.
- Missing info is shown as “Not supplied” or “Unknown” rather than guessed.

Key talking point:

- The comparison engine is still grounded in verified source data.

### Scenario D: False-premise rejection

Ask:

> Does RiverGrove have a swimming pool?

Expected behavior:

- The app answers that RiverGrove does not have a swimming pool and instead highlights the outdoor hot tub.

Key talking point:

- This shows that the system avoids answering a wrong assumption with confidence.

### Scenario E: Review theme synthesis

Ask:

> What do guests appreciate most about RiverGrove?

Expected behavior:

- The answer should mention peaceful riverside setting, scenic deck, hot tub, and clean property experience.
- The response includes citations to review text and listing details.

Key talking point:

- The chatbot can summarize guest sentiment from review data without inventing customer opinions.

## 7. API demo commands

If you want to demo the backend without the UI, use these calls.

### List available properties

```bash
curl http://localhost:8000/api/v1/properties
```

### Ask a single-property question

```bash
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Does Sakura Tree have an elevator?",
    "property_id": "prop_sakura_001",
    "session_id": "demo-01"
  }'
```

### Compare properties

```bash
curl -s -X POST http://localhost:8000/api/v1/compare \
  -H "Content-Type: application/json" \
  -d '{
    "property_ids": ["prop_sakura_001", "prop_rivergrove_002", "prop_docevida_003"],
    "query": "Compare these listings for a vacation stay."
  }'
```

## 8. Demo script you can present live

Use this as your presentation narrative:

> “This project is a production-style Airbnb listing assistant for a property management brand. It answers guest questions from authorized listing data, host FAQs, and reviews. The system is designed to enforce property isolation so that one property’s details never leak into another property’s chat experience. Every answer is traceable to a source, and if the data is missing, we explicitly say so.”

Then walk through the UI:

1. Select one property.
2. Ask a question about amenities or policies.
3. Open the citations panel.
4. Show how the answer is evidence-based.
5. Switch to Compare Properties.
6. Show the comparison matrix.
7. Ask a false-premise question and show the system declines to fabricate.

## 9. What to emphasize during the demo

- The project is not a generic chatbot: it is property-aware.
- It prevents cross-property data leakage.
- The bot answers from authorized source records.
- It handles uncertainty truthfully.
- The project is structured as a clean modular RAG pipeline with ingestion, vector storage, retrieval, and API/UI layers.

## 10. Troubleshooting

### Backend fails to start

Check the Python environment:

```bash
python --version
pip list | findstr streamlit
```

Then verify the configuration file exists:

```bash
ls .env
```

### ChromaDB is empty

Rebuild the index:

```bash
python -m src.ingestion.pipeline
```

### UI cannot find backend

Verify the API is running on port 8000:

```bash
curl http://localhost:8000/api/v1/health
```

## 11. Suggested 3-minute live demo sequence

1. Show the property selector and explain the three properties.
2. Ask: “Does Sakura Tree have an elevator?”
3. Show the evidence citations.
4. Ask: “Does RiverGrove have a swimming pool?”
5. Show the false-premise handling.
6. Switch to Compare Properties and show the matrix.
7. Close with: “This is a grounded, property-aware assistant with explainable answers.”

## 12. Success criteria for the demo

The demo is successful when:

- The user sees a clean, readable chat interface.
- The answer is fact-based and tied to citations.
- The model does not answer a question with unsupported data.
- The comparison screen shows structured, comparable results.
- The system is clearly scoped to the selected property and not a general-purpose Airbnb assistant.
