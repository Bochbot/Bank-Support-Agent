# Customer Service Support System

A multi-agent RAG system for bank customer service representatives, built with Claude Code.

## Overview

This system uses three AI agents working together to provide accurate answers from a banking knowledge base:

1. **Agent 1 (Reformulation)** - Optimizes customer questions for better search results
2. **Agent 2 (Search)** - Retrieves relevant information from the knowledge base and generates answers
3. **Agent 3 (Validation)** - Evaluates answer quality and provides confidence scores

## Features

- ✅ **Knowledge Base**: 8 banking documents (account opening, loans, fees, credit cards, branches, app help, wire transfers, investments)
- ✅ **Multi-Agent Pipeline**: LangGraph orchestration with GPT-4o-mini and GPT-4o
- ✅ **FastAPI Backend**: RESTful API with automatic OpenAPI documentation
- ✅ **SQLite Database**: Query logging and statistics tracking
- ✅ **Rep UI**: Streamlit interface for customer service representatives
- ✅ **Manager Dashboard**: Analytics and performance monitoring
- ✅ **Optimized Performance**: ~5 second average response time

## Quick Start

### Prerequisites

- Python 3.10 or higher
- OpenAI API key

### Installation

1. **Clone or extract the repository**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**

   Create a `.env` file in the project root:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

4. **Run the application**

   **Windows:**
   ```bash
   start_all.bat
   ```

   **Mac/Linux:**
   ```bash
   bash start_all.sh
   ```

   Or start services individually:
   ```bash
   # Terminal 1 - FastAPI Backend
   uvicorn src.api.main:app --port 8000

   # Terminal 2 - Rep UI
   streamlit run src/ui/rep_interface.py --server.port 8501

   # Terminal 3 - Manager Dashboard
   streamlit run src/ui/manager_dashboard.py --server.port 8502
   ```

### Access the Application

After starting the servers:

- **FastAPI Backend**: http://localhost:8000
  - API Documentation: http://localhost:8000/docs
  - Health Check: http://localhost:8000/health

- **Representative Interface**: http://localhost:8501
  - Ask customer questions
  - View answers with confidence scores
  - Access source documents

- **Manager Dashboard**: http://localhost:8502
  - View query statistics
  - Monitor system performance
  - Track low-confidence answers

## Project Structure

```
Customer-Support-Agent/
├── agents/                    # Multi-agent pipeline
│   ├── reformulation.py      # Agent 1: Query reformulation
│   ├── search.py             # Agent 2: Knowledge base search
│   ├── validation.py         # Agent 3: Answer validation
│   ├── graph.py              # LangGraph orchestration
│   └── state.py              # Shared state schema
├── knowledge_base/           # Banking documents and RAG system
│   ├── documents/pdfs/       # 8 banking PDF documents
│   └── data/chroma_db/       # ChromaDB vector store
├── src/
│   ├── api/                  # FastAPI backend
│   │   ├── main.py          # Application entry point
│   │   ├── routers/         # API endpoints
│   │   ├── models.py        # Database models
│   │   └── schemas.py       # Request/response schemas
│   └── ui/                   # Streamlit interfaces
│       ├── rep_interface.py      # Representative UI
│       └── manager_dashboard.py  # Analytics dashboard
├── scripts/
│   └── seed_database.py      # Database seeding (disabled)
├── data/
│   └── queries.db           # SQLite database
├── .env                      # Environment variables (create this)
├── requirements.txt          # Python dependencies
└── README.md                # This file
```

## How It Works

### Multi-Agent Pipeline

```
User Question
    ↓
Agent 1: Reformulation
    ├─ Input: Raw customer question
    ├─ Process: Identify intent, optimize for search
    └─ Output: Reformulated search query
    ↓
Agent 2: Search
    ├─ Input: Reformulated query
    ├─ Process: ChromaDB vector search → GPT-4o-mini answer generation
    └─ Output: Answer + source document + retrieved chunks
    ↓
Agent 3: Validation
    ├─ Input: Answer + source chunks
    ├─ Process: GPT-4o reference-based validation
    └─ Output: Confidence score (0.0-1.0) + explanation
    ↓
Final Response to Representative
```

### Performance

- **Average Response Time**: ~5 seconds
  - Agent 1 (Reformulation): ~0.7s
  - Agent 2 (Search): ~2.3s (optimized with vector store caching)
  - Agent 3 (Validation): ~1.9s

### Database Schema

**QueryLog Table:**
- `id`: Primary key
- `timestamp`: Query execution time
- `question`: Original customer question
- `reformulated_query`: Agent 1 output
- `answer`: Final answer text
- `confidence`: Confidence score (0.0-1.0)
- `source_document`: Reference document
- `agent_1_ms`, `agent_2_ms`, `agent_3_ms`: Per-agent timing
- `total_ms`: Total pipeline execution time

## API Endpoints

### Query Endpoints

**POST /api/query**
- Execute the agent pipeline with a question
- Returns answer, confidence score, source reference, and timings

**GET /health**
- Health check endpoint

### Statistics Endpoints

**GET /api/stats/summary**
- Total queries, average confidence, response times

**GET /api/stats/documents**
- Query count per source document

**GET /api/stats/low-confidence?threshold=0.5**
- Queries with confidence below threshold

**GET /api/stats/agent-timings**
- Performance metrics for each agent

## Development

### Running Tests

The system includes verification steps for each component. To test manually:

1. **Test the API**
   ```bash
   curl -X POST http://localhost:8000/api/query \
     -H "Content-Type: application/json" \
     -d '{"question": "What are wire transfer fees?"}'
   ```

2. **Check Statistics**
   ```bash
   curl http://localhost:8000/api/stats/summary
   ```

### Troubleshooting

**ChromaDB not found:**
- Ensure the knowledge base exists at `./knowledge_base/data/chroma_db`
- If missing, the vector store was not initialized during Phase 1

**API returns 500 errors:**
- Check that your OpenAI API key is valid in `.env`
- Verify all dependencies are installed

**Slow response times:**
- First query after startup may be slower due to vector store loading
- Subsequent queries should average ~5 seconds

**Empty dashboard:**
- Use the Rep UI to ask some questions first
- The database needs queries to display statistics

## Technology Stack

- **Language Models**: GPT-4o-mini (Agents 1&2), GPT-4o (Agent 3)
- **Embeddings**: OpenAI text-embedding-3-small
- **Vector Store**: ChromaDB
- **Orchestration**: LangGraph
- **Backend**: FastAPI + SQLModel
- **Database**: SQLite
- **Frontend**: Streamlit
- **PDF Processing**: PyMuPDF4LLM


## License

This is a take-home assignment project for demonstration purposes.