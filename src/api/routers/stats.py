"""Statistics endpoints for dashboard analytics.

Provides aggregated query log data for manager dashboard:
- Summary stats: total queries, confidence metrics, response times
- Document usage: queries per source document
- Low-confidence queries: queries below confidence threshold
- Agent timing breakdown: performance metrics per agent

All endpoints use synchronous 'def' (not 'async def') for SQLite operations.
"""

from fastapi import APIRouter
from sqlmodel import func, select

from src.api.database import SessionDep
from src.api.models import QueryLog

router = APIRouter(prefix="/api/stats", tags=["statistics"])


@router.get("/summary")
def get_summary_stats(session: SessionDep) -> dict:
    """Get aggregated summary statistics for all queries.

    Aggregates:
    - Total query count
    - Average confidence score (0.0-1.0)
    - Average response time in milliseconds
    - Min/max confidence scores

    Returns:
        dict: Summary statistics with total_queries, avg_confidence,
              avg_response_time_ms, min_confidence, max_confidence
    """
    # Build aggregation query
    statement = select(
        func.count(QueryLog.id).label("total_queries"),
        func.avg(QueryLog.confidence).label("avg_confidence"),
        func.avg(QueryLog.total_ms).label("avg_response_time_ms"),
        func.min(QueryLog.confidence).label("min_confidence"),
        func.max(QueryLog.confidence).label("max_confidence"),
    )

    result = session.exec(statement).one()

    # Unpack result tuple
    total_queries = result[0] or 0
    avg_confidence = result[1]
    avg_response_time_ms = result[2]
    min_confidence = result[3]
    max_confidence = result[4]

    # Handle empty database case
    if total_queries == 0:
        return {
            "total_queries": 0,
            "avg_confidence": 0.0,
            "avg_response_time_ms": 0,
            "min_confidence": None,
            "max_confidence": None,
        }

    # Return formatted results
    return {
        "total_queries": total_queries,
        "avg_confidence": round(avg_confidence, 2),
        "avg_response_time_ms": round(avg_response_time_ms),
        "min_confidence": round(min_confidence, 2),
        "max_confidence": round(max_confidence, 2),
    }


@router.get("/documents")
def get_document_stats(session: SessionDep) -> dict:
    """Get query count per source document.

    Groups queries by source_document and counts usage.
    Sorted by count descending (most used first).

    Returns:
        dict: {"documents": [{"source": str, "count": int}, ...]}
    """
    statement = (
        select(QueryLog.source_document, func.count().label("count"))
        .group_by(QueryLog.source_document)
        .order_by(func.count().desc())
    )

    results = session.exec(statement).all()

    return {
        "documents": [
            {"source": doc, "count": count}
            for doc, count in results
        ]
    }


@router.get("/low-confidence")
def get_low_confidence_queries(
    session: SessionDep, threshold: float = 0.5
) -> dict:
    """Get queries with confidence below threshold.

    Filters queries by confidence score and returns details.
    Sorted by timestamp descending (most recent first).

    Args:
        threshold: Confidence threshold (default 0.5, range 0.0-1.0)

    Returns:
        dict: {"threshold": float, "count": int, "queries": [QueryLog, ...]}
    """
    statement = (
        select(QueryLog)
        .where(QueryLog.confidence < threshold)
        .order_by(QueryLog.timestamp.desc())
    )

    results = session.exec(statement).all()

    return {
        "threshold": threshold,
        "count": len(results),
        "queries": [
            {
                "id": q.id,
                "question": q.question,
                "reformulated_query": q.reformulated_query,
                "answer": q.answer,
                "confidence": q.confidence,
                "source_document": q.source_document,
                "timestamp": q.timestamp.isoformat(),
                "total_ms": q.total_ms,
            }
            for q in results
        ],
    }


@router.get("/agent-timings")
def get_agent_timings(session: SessionDep) -> dict:
    """Get agent timing statistics for performance analysis.

    Aggregates min/avg/max timing for each agent and total pipeline.

    Returns:
        dict: Timing statistics with agent_1, agent_2, agent_3, total breakdowns
              Each containing min_ms, avg_ms, max_ms
    """
    statement = select(
        # Agent 1 (Reformulation) timing
        func.min(QueryLog.agent_1_ms).label("agent_1_min"),
        func.avg(QueryLog.agent_1_ms).label("agent_1_avg"),
        func.max(QueryLog.agent_1_ms).label("agent_1_max"),
        # Agent 2 (Search) timing
        func.min(QueryLog.agent_2_ms).label("agent_2_min"),
        func.avg(QueryLog.agent_2_ms).label("agent_2_avg"),
        func.max(QueryLog.agent_2_ms).label("agent_2_max"),
        # Agent 3 (Validation) timing
        func.min(QueryLog.agent_3_ms).label("agent_3_min"),
        func.avg(QueryLog.agent_3_ms).label("agent_3_avg"),
        func.max(QueryLog.agent_3_ms).label("agent_3_max"),
        # Total pipeline timing
        func.min(QueryLog.total_ms).label("total_min"),
        func.avg(QueryLog.total_ms).label("total_avg"),
        func.max(QueryLog.total_ms).label("total_max"),
    )

    result = session.exec(statement).one()

    # Handle empty database case
    if result[0] is None:
        return {
            "agent_1": {"min_ms": 0, "avg_ms": 0, "max_ms": 0},
            "agent_2": {"min_ms": 0, "avg_ms": 0, "max_ms": 0},
            "agent_3": {"min_ms": 0, "avg_ms": 0, "max_ms": 0},
            "total": {"min_ms": 0, "avg_ms": 0, "max_ms": 0},
        }

    # Unpack and format results
    return {
        "agent_1": {
            "min_ms": round(result[0]),
            "avg_ms": round(result[1]),
            "max_ms": round(result[2]),
        },
        "agent_2": {
            "min_ms": round(result[3]),
            "avg_ms": round(result[4]),
            "max_ms": round(result[5]),
        },
        "agent_3": {
            "min_ms": round(result[6]),
            "avg_ms": round(result[7]),
            "max_ms": round(result[8]),
        },
        "total": {
            "min_ms": round(result[9]),
            "avg_ms": round(result[10]),
            "max_ms": round(result[11]),
        },
    }
