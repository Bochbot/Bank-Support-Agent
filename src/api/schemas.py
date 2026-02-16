"""API response schemas for query endpoint.

Separate from database models (models.py) per Pattern 1 from 03-RESEARCH.md.
These schemas are shaped for API consumers (dashboard/UI) while database models
are optimized for storage and analytics.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class TimingsBreakdown(BaseModel):
    """Structured timing breakdown for per-agent execution metrics.

    Used within QueryResponse to provide detailed performance data for
    dashboard analytics and performance monitoring.
    """

    agent_1_ms: float = Field(description="Agent 1 (Reformulation) execution time in milliseconds")
    agent_2_ms: float = Field(description="Agent 2 (Search) execution time in milliseconds")
    agent_3_ms: float = Field(description="Agent 3 (Validation) execution time in milliseconds")


class QueryResponse(BaseModel):
    """API response model for query execution results.

    Maps Phase 2 AgentState output to API-friendly JSON structure with all
    fields needed by dashboard UI and analytics consumers.

    Example JSON response:
    {
        "question": "What are the wire transfer fees?",
        "reformulated_query": "wire transfer fees domestic international incoming outgoing",
        "answer": "Wire transfer fees vary by type...",
        "confidence": 0.95,
        "confidence_explanation": "High confidence - exact fee amounts found in source",
        "source_document": "fee_schedule.pdf",
        "timings": {
            "agent_1_ms": 832.5,
            "agent_2_ms": 6175.3,
            "agent_3_ms": 4914.2
        },
        "total_ms": 11922.0,
        "timestamp": "2026-02-16T01:45:32.123456"
    }
    """

    question: str = Field(description="Original customer question")
    reformulated_query: str = Field(description="Agent 1 optimized search query")
    answer: str = Field(description="Final answer from Agent 3")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score (0.0-1.0)")
    confidence_explanation: str = Field(description="Agent 3 confidence reasoning")
    source_document: str = Field(description="Primary source document referenced")
    timings: TimingsBreakdown = Field(description="Per-agent execution breakdown")
    total_ms: float = Field(description="Total pipeline execution time")
    timestamp: datetime = Field(description="Query execution timestamp")
