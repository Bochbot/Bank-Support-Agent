"""LangGraph state schema for the RAG agent pipeline."""

from typing_extensions import TypedDict


class AgentState(TypedDict):
    """Typed state schema for LangGraph StateGraph.

    State flows through the pipeline as agents update specific fields:
    - Agent 1 (Reformulation): Updates reformulated_query and timings
    - Agent 2 (Search): Updates retrieved_chunks, answer, and timings
    - Agent 3 (Validation): Updates confidence, confidence_explanation, and timings
    """

    question: str                       # Input: raw customer question
    reformulated_query: str             # Agent 1 output: optimized search query
    retrieved_chunks: list              # Agent 2 output: list of Document objects
    answer: str                         # Agent 2 output: generated answer text
    confidence: float                   # Agent 3 output: confidence score (0.0 to 1.0)
    confidence_explanation: str         # Agent 3 output: explanation of confidence
    timings: dict                       # Per-agent timing in milliseconds
