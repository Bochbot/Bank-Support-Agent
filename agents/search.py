"""Agent 2: Knowledge Base Search and Answer Generation using GPT-4o-mini.

Retrieves relevant chunks from the Phase 1 ChromaDB knowledge base and generates
an answer using the retrieved context. Returns both the chunks (for Agent 3
validation) and the generated answer.
"""

import time
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from agents.state import AgentState

# Load environment variables
load_dotenv()

# Initialize vector store ONCE at module level (loaded when module is imported)
# This avoids recreating the vector store on every query
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    api_key=os.getenv("OPENAI_API_KEY")
)

vector_store = Chroma(
    collection_name="banking_kb",
    embedding_function=embeddings,
    persist_directory="./knowledge_base/data/chroma_db"
)

# Initialize LLM once at module level
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


def agent_2_search(state: AgentState) -> dict:
    """Agent 2: Search ChromaDB knowledge base and generate answer.

    Performs two operations:
    1. Retrieves top 3 most relevant chunks from Phase 1 ChromaDB
    2. Generates an answer using GPT-4o-mini with retrieved context

    Args:
        state: AgentState containing reformulated_query from Agent 1

    Returns:
        Dictionary with retrieved_chunks (list of Documents), answer (str),
        and updated timings

    Example:
        >>> state = {
        ...     "question": "customer wants to know about fees",
        ...     "reformulated_query": "fee schedule wire transfers checking",
        ...     "timings": {}
        ... }
        >>> result = agent_2_search(state)
        >>> len(result["retrieved_chunks"])
        3
        >>> "fee" in result["answer"].lower()
        True
    """
    start = time.perf_counter()

    # Use module-level vector store (already loaded)
    # Retrieve top 3 chunks using reformulated query
    results = vector_store.similarity_search_with_score(
        state["reformulated_query"],
        k=3
    )

    # Extract documents (Agent 3 needs these for validation)
    retrieved_chunks = [doc for doc, score in results]

    # Format context string for answer generation
    context = "\n\n---\n\n".join([
        f"Source: {doc.metadata.get('source', 'unknown')}, "
        f"Page: {doc.metadata.get('page', 'N/A')}\n{doc.page_content}"
        for doc in retrieved_chunks
    ])

    # Generate answer using module-level LLM (already initialized)
    answer_prompt = f"""You are a helpful banking customer service assistant.

User question: "{state['reformulated_query']}"

Retrieved information from knowledge base:
{context}

Instructions:
- Answer the question using ONLY the information provided above
- Be concise and specific (2-3 sentences maximum)
- If the information doesn't fully answer the question, say what you CAN answer
- Cite the source document name (e.g., "According to fee_schedule.pdf...")

Answer:"""

    # Invoke LLM and extract answer
    answer = llm.invoke(answer_prompt).content.strip()

    # Calculate timing in milliseconds
    duration_ms = (time.perf_counter() - start) * 1000

    # Return state updates with both chunks and answer
    return {
        "retrieved_chunks": retrieved_chunks,
        "answer": answer,
        "timings": {**state.get("timings", {}), "agent_2_ms": round(duration_ms, 2)}
    }
