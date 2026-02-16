"""Query endpoint router with Phase 2 pipeline execution and database logging.

Follows patterns from 03-RESEARCH.md:
- Pattern 2: SessionDep dependency injection for database operations
- Pattern 5: Use 'def' (not 'async def') for synchronous pipeline.invoke()

This endpoint connects the Phase 2 LangGraph pipeline to FastAPI, executing
the 3-agent RAG pipeline and logging all results to SQLite for analytics.
"""

from datetime import datetime
from time import perf_counter

from fastapi import APIRouter, HTTPException

from agents.graph import pipeline
from src.api.database import SessionDep
from src.api.models import QueryLog, QueryRequest
from src.api.schemas import QueryResponse, TimingsBreakdown

# Create router with /api prefix
router = APIRouter(prefix="/api", tags=["query"])


@router.post("/query", response_model=QueryResponse)
def execute_query(request: QueryRequest, session: SessionDep) -> QueryResponse:
    """Execute Phase 2 agent pipeline and log results to database.

    This endpoint orchestrates:
    1. Pipeline execution: 3-agent RAG pipeline (Agent 1 → Agent 2 → Agent 3)
    2. Database logging: Persist query + results for dashboard analytics
    3. Response formatting: Return structured JSON with answer, confidence, timing

    Note: Uses synchronous 'def' (not 'async def') because pipeline.invoke()
    is synchronous. FastAPI will run this in a threadpool automatically.
    See Pattern 5 and Pitfall 3 from 03-RESEARCH.md.

    Args:
        request: QueryRequest with customer question
        session: Database session (injected via SessionDep)

    Returns:
        QueryResponse with answer, confidence, timing, and source reference

    Raises:
        HTTPException: 500 if pipeline execution fails
    """
    start_time = perf_counter()
    timestamp = datetime.utcnow()

    try:
        # Execute Phase 2 pipeline
        result = pipeline.invoke({
            "question": request.question,
            "timings": {}
        })

        # Calculate total execution time
        total_ms = (perf_counter() - start_time) * 1000

        # Extract source document from first retrieved chunk
        # retrieved_chunks contains LangChain Document objects with metadata
        source_document = result["retrieved_chunks"][0].metadata.get("source", "unknown")

        # Create database log entry
        log_entry = QueryLog(
            question=result["question"],
            reformulated_query=result["reformulated_query"],
            answer=result["answer"],
            confidence=result["confidence"],
            source_document=source_document,
            agent_1_ms=result["timings"]["agent_1_ms"],
            agent_2_ms=result["timings"]["agent_2_ms"],
            agent_3_ms=result["timings"]["agent_3_ms"],
            total_ms=total_ms,
            timestamp=timestamp,
        )

        # Persist to database
        session.add(log_entry)
        session.commit()
        session.refresh(log_entry)

        # Build API response
        return QueryResponse(
            question=result["question"],
            reformulated_query=result["reformulated_query"],
            answer=result["answer"],
            confidence=result["confidence"],
            confidence_explanation=result["confidence_explanation"],
            source_document=source_document,
            timings=TimingsBreakdown(
                agent_1_ms=result["timings"]["agent_1_ms"],
                agent_2_ms=result["timings"]["agent_2_ms"],
                agent_3_ms=result["timings"]["agent_3_ms"],
            ),
            total_ms=total_ms,
            timestamp=timestamp,
        )

    except Exception as e:
        # Log error to database for debugging
        error_log = QueryLog(
            question=request.question,
            reformulated_query="",
            answer=f"Error: {str(e)}",
            confidence=0.0,
            source_document="error",
            agent_1_ms=0.0,
            agent_2_ms=0.0,
            agent_3_ms=0.0,
            total_ms=(perf_counter() - start_time) * 1000,
            timestamp=timestamp,
        )
        session.add(error_log)
        session.commit()

        # Return HTTP 500 error
        raise HTTPException(status_code=500, detail=str(e))
