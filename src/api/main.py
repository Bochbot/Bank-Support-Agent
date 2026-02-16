"""FastAPI application with CORS middleware and database initialization.

Follows patterns from 03-RESEARCH.md:
- Pattern 3: CORS configured before routes for Streamlit integration
- Pattern 4: Lifespan events for database table creation
- Pattern 5: Use 'def' (not 'async def') for synchronous operations
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlmodel import SQLModel

from src.api.config import get_settings
from src.api.database import engine
from src.api.routers import query, stats


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager.

    Startup:
    - Create database tables if they don't exist
    - Seed sample queries for demo if database is empty

    Shutdown: Cleanup resources (not needed for SQLite)
    """
    # Startup: initialize database tables
    SQLModel.metadata.create_all(engine)

    # Seeding disabled - use real queries for accurate timing data
    # from scripts.seed_database import seed_sample_queries
    # seed_sample_queries()

    yield
    # Shutdown: cleanup (no action needed for SQLite)
    pass


# Create FastAPI application with lifespan events
app = FastAPI(
    title="Customer Support Agent API",
    description="RAG-based customer support system with LangGraph pipeline",
    version="1.0.0",
    lifespan=lifespan,
)

# Load settings
settings = get_settings()

# Configure CORS middleware BEFORE adding routes (Pattern 3, Pitfall 2 mitigation)
# CRITICAL: Use explicit origin list (not wildcard) with allow_credentials=True
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,  # Explicit list: ["http://localhost:8501"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register routers
app.include_router(query.router)
app.include_router(stats.router)

# Mount static files for PDF documents
app.mount(
    "/documents",
    StaticFiles(directory="knowledge_base/documents/pdfs"),
    name="documents"
)


# Health check endpoint
# Note: Use 'def' not 'async def' for endpoints with sync operations (Pattern 5)
@app.get("/health")
def health_check():
    """Health check endpoint.

    Returns:
        dict: Health status
    """
    return {"status": "healthy"}
