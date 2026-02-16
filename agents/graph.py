"""LangGraph StateGraph for the 3-agent RAG pipeline.

Orchestrates sequential execution of:
- Agent 1 (Reformulation): Query optimization
- Agent 2 (Search): Knowledge base retrieval + answer generation
- Agent 3 (Validation): Confidence scoring

The StateGraph ensures typed state passing between agents with automatic
state merging for updated fields.
"""

from langgraph.graph import StateGraph, START, END
from agents.state import AgentState
from agents.reformulation import agent_1_reformulate
from agents.search import agent_2_search
from agents.validation import agent_3_validate


def create_pipeline():
    """Create and compile the 3-agent RAG pipeline.

    Returns:
        Compiled LangGraph pipeline that accepts AgentState and returns
        updated state after all three agents execute.

    Example:
        >>> pipeline = create_pipeline()
        >>> result = pipeline.invoke({
        ...     "question": "What are the wire transfer fees?",
        ...     "timings": {}
        ... })
        >>> "confidence" in result
        True
    """
    # Initialize StateGraph with AgentState schema
    graph = StateGraph(AgentState)

    # Add nodes for each agent
    graph.add_node("agent_1", agent_1_reformulate)
    graph.add_node("agent_2", agent_2_search)
    graph.add_node("agent_3", agent_3_validate)

    # Sequential edges: START → Agent 1 → Agent 2 → Agent 3 → END
    graph.add_edge(START, "agent_1")
    graph.add_edge("agent_1", "agent_2")
    graph.add_edge("agent_2", "agent_3")
    graph.add_edge("agent_3", END)

    # Compile and return
    return graph.compile()


# Create global pipeline instance for import
pipeline = create_pipeline()
