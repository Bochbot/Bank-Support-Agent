"""Agent 3: Answer Validation using GPT-4o LLM-as-Judge.

Evaluates answer quality by comparing the generated answer against the source
chunks that were used to create it. Uses GPT-4o for validation reasoning with
structured output for reliable confidence scoring.
"""

import time
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from langchain_core.documents import Document
from agents.state import AgentState

# Load environment variables
load_dotenv()


class AnswerValidation(BaseModel):
    """Structured output for Agent 3 validation."""
    confidence: float = Field(
        description="Confidence score from 0.0 to 1.0",
        ge=0.0,
        le=1.0
    )
    explanation: str = Field(
        description="2-3 sentence explanation of confidence score"
    )


def agent_3_validate(state: AgentState) -> dict:
    """Agent 3: Validate answer quality using LLM-as-judge with GPT-4o.

    Evaluates the generated answer against the source chunks using 5 criteria:
    1. RELEVANCE: Does answer directly address the question?
    2. GROUNDEDNESS: Is every claim supported by source chunks?
    3. COMPLETENESS: Does answer provide sufficient information?
    4. ACCURACY: Are there factual errors or contradictions?
    5. CITATION: Does answer reference source documents appropriately?

    Args:
        state: AgentState containing question, answer, and retrieved_chunks

    Returns:
        Dictionary with confidence (float 0.0-1.0), confidence_explanation (str),
        and updated timings

    Example:
        >>> from langchain_core.documents import Document
        >>> mock_chunks = [
        ...     Document(
        ...         page_content='Wire transfer fees: domestic $15, international $35',
        ...         metadata={'source': 'fee_schedule.pdf', 'page': 3}
        ...     )
        ... ]
        >>> state = {
        ...     'question': 'What are the fees for wire transfers?',
        ...     'reformulated_query': 'wire transfer fees',
        ...     'retrieved_chunks': mock_chunks,
        ...     'answer': 'According to fee_schedule.pdf, domestic wire transfers cost $15.',
        ...     'timings': {}
        ... }
        >>> result = agent_3_validate(state)
        >>> 0.0 <= result['confidence'] <= 1.0
        True
    """
    start = time.perf_counter()

    # Format source chunks for validation
    formatted_chunks = []
    for idx, doc in enumerate(state['retrieved_chunks'], 1):
        source = doc.metadata.get('source', 'unknown')
        page = doc.metadata.get('page', 'N/A')
        content = doc.page_content
        formatted_chunks.append(
            f"Chunk {idx} (from {source}, page {page}):\n{content}"
        )

    chunks_text = "\n\n".join(formatted_chunks)

    # Create GPT-4o LLM with structured output (NOT gpt-4o-mini per user requirement)
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    llm_with_structure = llm.with_structured_output(AnswerValidation)

    # Validation prompt with explicit criteria
    validation_prompt = f"""You are an expert at evaluating answer quality for a banking customer service system.

Original Question: "{state['question']}"

Generated Answer:
{state['answer']}

Source Chunks Used:
{chunks_text}

Your task: Evaluate the answer quality using these 5 criteria:

1. RELEVANCE: Does the answer directly address the original question?
2. GROUNDEDNESS: Is every claim in the answer supported by the source chunks?
3. COMPLETENESS: Does the answer provide sufficient information to answer the question?
4. ACCURACY: Are there any factual errors or contradictions with the source chunks?
5. CITATION: Does the answer appropriately reference the source documents?

Assign a confidence score from 0.0 to 1.0:
- 0.9-1.0: Excellent (relevant, grounded, complete, accurate, well-cited)
- 0.7-0.9: Good (mostly accurate, may lack some detail)
- 0.5-0.7: Acceptable (partially correct, notable gaps or weak grounding)
- 0.3-0.5: Poor (significant issues, unsupported claims)
- 0.0-0.3: Very Poor (irrelevant or contradicts sources)

Provide:
1. A confidence score (0.0 to 1.0)
2. A 2-3 sentence explanation referencing specific criteria that influenced your score"""

    # Invoke LLM with structured output
    validation_result = llm_with_structure.invoke(validation_prompt)

    # Calculate timing in milliseconds
    duration_ms = (time.perf_counter() - start) * 1000

    # Return state updates
    return {
        "confidence": validation_result.confidence,
        "confidence_explanation": validation_result.explanation,
        "timings": {**state.get("timings", {}), "agent_3_ms": round(duration_ms, 2)}
    }
