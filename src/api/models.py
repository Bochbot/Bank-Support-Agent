"""SQLModel database models matching Phase 2 AgentState schema.

Follows Pattern 1 (Multi-Model Separation) from 03-RESEARCH.md:
- QueryLogBase: Shared fields for all models
- QueryLog: Database table model (includes internal fields)
- QueryLogPublic: API response model (excludes internal timing breakdowns)
- QueryRequest: API input validation model

Field mapping from agents/state.py AgentState to QueryLog:
- AgentState.question → QueryLog.question
- AgentState.reformulated_query → QueryLog.reformulated_query
- AgentState.answer → QueryLog.answer (Agent 3 final output)
- AgentState.confidence → QueryLog.confidence (Agent 3 score, 0.0-1.0)
- AgentState.retrieved_chunks[0].metadata.source → QueryLog.source_document
- AgentState.timings → QueryLog.agent_1_ms, agent_2_ms, agent_3_ms, total_ms
"""

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class QueryLogBase(SQLModel):
    """Shared fields for query log models.

    These fields are common across database table, API responses, and inputs.
    """

    question: str = Field(index=True)
    reformulated_query: str
    answer: str
    confidence: float = Field(ge=0.0, le=1.0)
    source_document: str


class QueryLog(QueryLogBase, table=True):
    """Database table model for query logs.

    Includes all fields needed for analytics:
    - User-visible: question, answer, confidence, source
    - Internal: timing breakdowns per agent
    - System: id, timestamp
    """

    __tablename__ = "query_logs"

    id: Optional[int] = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=datetime.utcnow, index=True)
    agent_1_ms: float  # Agent 1 (Reformulation) timing
    agent_2_ms: float  # Agent 2 (Search) timing
    agent_3_ms: float  # Agent 3 (Validation) timing
    total_ms: float    # Total pipeline execution time


class QueryLogPublic(QueryLogBase):
    """Public API response model for query logs.

    Excludes internal timing breakdowns for cleaner API responses.
    Only shows total response time to external consumers.
    """

    id: int
    timestamp: datetime
    total_ms: float


class QueryRequest(SQLModel):
    """API input validation model for query requests.

    Minimal fields needed to execute a query:
    - question: Customer question (1-500 characters)
    """

    question: str = Field(min_length=1, max_length=500)
