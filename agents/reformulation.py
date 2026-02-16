"""Agent 1: Query Reformulation using GPT-4o-mini.

Implements the Rewrite-Retrieve-Read pattern by reformulating raw customer
questions into optimized search queries for the banking knowledge base.
"""

import time
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from agents.state import AgentState

# Load environment variables
load_dotenv()


def agent_1_reformulate(state: AgentState) -> dict:
    """Agent 1: Reformulate customer question as optimized search query.

    Takes a raw customer question (e.g., "customer wants to know about fees")
    and reformulates it as a concise search query optimized for semantic
    similarity search in the banking knowledge base.

    Args:
        state: AgentState containing the question field

    Returns:
        Dictionary with reformulated_query and updated timings

    Example:
        >>> state = {"question": "customer wants to know about fees", "timings": {}}
        >>> result = agent_1_reformulate(state)
        >>> result["reformulated_query"]
        "fee schedule wire transfers checking accounts"
    """
    start = time.perf_counter()

    # Initialize GPT-4o-mini with deterministic output
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # Reformulation prompt following Rewrite-Retrieve-Read pattern
    prompt = f"""You are a query reformulation expert for a banking knowledge base.

Customer question: "{state['question']}"

Your task: Reformulate this question as a concise search query optimized for semantic similarity search.

Guidelines:
- Extract the core information need (remove conversational filler like "customer wants to know")
- Use specific banking terminology (e.g., "fee schedule" not "costs")
- Focus on nouns and key concepts (not full sentences)
- If the question is vague, make reasonable assumptions about common banking needs
- Keep it under 15 words

Example transformations:
- "customer wants to know about fees" → "fee schedule wire transfers checking accounts"
- "how do I open an account?" → "account opening requirements process documentation"
- "what documents do I need for a loan?" → "loan application required documents eligibility"

Return ONLY the reformulated query, no explanation."""

    # Invoke LLM and extract reformulated query
    reformulated_query = llm.invoke(prompt).content.strip()

    # Calculate timing in milliseconds
    duration_ms = (time.perf_counter() - start) * 1000

    # Return state updates (don't mutate in-place)
    return {
        "reformulated_query": reformulated_query,
        "timings": {**state.get("timings", {}), "agent_1_ms": round(duration_ms, 2)}
    }
