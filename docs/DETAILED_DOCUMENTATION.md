## Agentic RAG Restaurant Chatbot — Comprehensive Documentation

This document provides an end-to-end overview of the project: what it does, how it works, how to run it, and how to extend it. It consolidates and expands information from the existing `README.md`, `README_Agentic_RAG.md`, `TECHNICAL_DOCS.md`, and setup guides.

### Table of Contents
- Overview and Value
- Architecture and Data Flow
- Components and Code Structure
- Setup and Running
- Configuration and Environment
- Data Model and Vector Store
- API and Public Interfaces
- Streamlit Apps (Demo and Full)
- Development, Testing, and Linting
- Deployment Options
- Troubleshooting and FAQs
- Roadmap and Extensions

---

### Overview and Value

The Agentic RAG Restaurant Chatbot analyzes menu items and customer reviews to deliver context-aware recommendations. It combines:
- Google Gemini (via `google-generativeai`) for reasoning and response generation
- Local RAG with ChromaDB for fast, private semantic retrieval
- Sentence Transformers for embeddings
- A review analysis layer for sentiment and popularity signals
- Streamlit apps for a polished, interactive UI

Primary use cases:
- Interactive assistant for restaurant menus
- Smart, explainable recommendations powered by actual reviews
- Educational reference for building modern agentic RAG systems

---

### Architecture and Data Flow

High-level pipeline:
```
User Query → Vector Search → Review Analysis → Gemini AI → Recommendation
     ↓              ↓              ↓              ↓            ↓
  Question    Relevant Menu    Sentiment      Reasoning    Personalized
              Items & Reviews  Analysis       & Context    Response
```

Conceptual diagram (see `assets/model-diagram.png`):
- Query Processing: intent and entity hints
- Vector Retrieval: semantic search over menu/review documents
- Review Analysis: sentiment, rating aggregation, common themes
- LLM Reasoning: Gemini synthesizes context and produces responses

---

### Components and Code Structure

Key files:
- `agentic_rag_system.py`: Full agentic RAG pipeline wired to Gemini
- `demo_system.py`: Simplified, local demo (no API key required)
- `streamlit_app.py`: Full Streamlit app using Gemini + local RAG
- `demo_streamlit_app.py`: Demo Streamlit app (no API key)
- `config.py` and `ragmenu/`: Configuration and modular RAG building blocks
- `data/`: Sample menu and reviews

Representative responsibilities:
- Ingestion: transform menu items and reviews into `Document` objects
- Embedding: generate vectors via sentence transformers
- Storage: persist vectors in local ChromaDB collections
- Retrieval: top‑K semantic matches for a given query
- Reasoning: Gemini integrates retrieved context with review insights
- Response: structured, helpful recommendations with justifications

---

### Setup and Running

Minimal steps:
1) Install dependencies
```
pip install -r requirements.txt
```
2) (Full system) Provide a Google API key in `.env`
```
GOOGLE_API_KEY=your_api_key_here
```
3) Run
```
# Command-line (demo)
python demo_system.py

# Command-line (full)
python agentic_rag_system.py

# Web apps
streamlit run demo_streamlit_app.py
streamlit run streamlit_app.py
```

See also: `SETUP_GUIDE.md` and `README.md` for alternative paths and examples.

---

### Configuration and Environment

Environment variables (full system):
```
GOOGLE_API_KEY=your_gemini_api_key
```

Selected configuration knobs in `config.py`:
- Vector DB path and collection names
- Embedding model (e.g., `all-MiniLM-L6-v2`)
- Gemini model (e.g., `gemini-1.5-flash`)
- Retrieval parameters (`TOP_K_RESULTS`, similarity thresholds)

---

### Data Model and Vector Store

Document schema (conceptual):
```
Document {
  page_content: "Menu + reviews + analysis",
  metadata: {
    name: str,
    category: str,
    price: float,
    avg_rating: float,
    review_count: int
  }
}
```

Vector store: ChromaDB collection holding embeddings for each document chunk. Retrieval uses cosine similarity, returning the most relevant items for downstream reasoning.

---

### API and Public Interfaces

Core class (full system): `AgenticRAGSystem`
- `create_sample_data()` → populate in-memory menu items
- `create_documents()` → convert items to `Document`s with metadata
- `populate_vectorstore()` → embed and store in ChromaDB
- `query_agent(question: str)` → retrieve, reason, respond
- `get_menu_analysis()` → aggregate insights across items

Demo interface:
- `get_recommendations(query: str)` → pattern‑based, no external API

---

### Streamlit Apps (Demo and Full)

`demo_streamlit_app.py`
- Quick, dependency‑light showcase
- Best for onboarding, no API key required

`streamlit_app.py`
- Full Gemini + RAG experience
- Chat interface, contextual answers, richer analysis

---

### Development, Testing, and Linting

Recommended workflows:
- Create virtual environment and pin dependencies with `requirements.txt`
- Run demo scripts to validate ingestion/retrieval without API keys
- Add unit tests around ingestion, ranking, and retrieval logic (see `ragmenu/`)
- Keep configuration centralized and typed where possible

---

### Deployment Options

Local / Desktop:
- Run Streamlit apps locally (default port 8501)

Containerized:
- Minimal Dockerfile can run `streamlit_app.py` exposing port 8501

Cloud (examples):
- Google Cloud Run, AWS Lambda (container), Azure Container Instances
- External vector DBs (e.g., Pinecone) for shared state at scale

Performance considerations:
- Adjust `TOP_K_RESULTS`, enable caching layers
- Consider GPU for faster embedding generation
- Batch queries and reuse retrieved context when possible

---

### Troubleshooting and FAQs

Common issues:
- Missing dependencies → `pip install -r requirements.txt`
- API key errors → ensure `.env` is present and readable
- Vector store corruption → clear local DB and repopulate
- Streamlit port busy → Streamlit will pick the next port; check terminal

FAQ snippets:
- Can I run without an API key? Yes—use the demo CLI/app.
- Can I bring my own menu data? Yes—modify `create_sample_data()` or add new ingest paths.
- Is internet required? Demo: no. Full Gemini flow: yes.

---

### Roadmap and Extensions

Planned enhancements:
- Real‑time review ingestion from external platforms
- Multi‑language embeddings and responses
- Advanced analytics (trends, seasonal dynamics)
- Dietary filters and allergen awareness
- Response and embedding caches for latency reduction

---

### Credits and License

Built with Gemini, LangChain, ChromaDB, Sentence Transformers, and Streamlit. Licensed under MIT (see `LICENSE`).


