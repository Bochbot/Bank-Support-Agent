"""
Representative Interface - Streamlit UI for customer service representatives.

This interface allows representatives to:
- Ask customer questions and get answers from the RAG system
- View confidence scores with color-coded badges
- See source document references
- View full source documents
- Track reformulated queries
"""

import streamlit as st
import requests
from datetime import datetime
import time

# Page configuration
st.set_page_config(
    page_title="Customer Service Assistant",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# API configuration
API_BASE_URL = "http://localhost:8000"

# Custom CSS for confidence badges and styling
st.markdown("""
<style>
    .confidence-badge {
        display: inline-block;
        padding: 8px 16px;
        border-radius: 20px;
        font-weight: bold;
        font-size: 16px;
        margin: 10px 0;
    }
    .confidence-high {
        background-color: #28a745;
        color: white;
    }
    .confidence-medium {
        background-color: #ffc107;
        color: black;
    }
    .confidence-low {
        background-color: #dc3545;
        color: white;
    }
    .answer-box {
        background-color: #f8f9fa;
        border-left: 4px solid #007bff;
        padding: 20px;
        border-radius: 5px;
        margin: 20px 0;
        color: #212529;
    }
    .source-info {
        background-color: #e9ecef;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
        color: #212529;
    }
    .reformulated-query {
        background-color: #fff3cd;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
        border-left: 4px solid #ffc107;
        color: #212529;
    }
    .timing-info {
        font-size: 12px;
        color: #6c757d;
        margin-top: 10px;
    }
</style>
""", unsafe_allow_html=True)


def get_confidence_badge(confidence: float) -> str:
    """Generate HTML for confidence badge with color coding."""
    percentage = int(confidence * 100)

    if confidence > 0.8:
        badge_class = "confidence-high"
        label = "High Confidence"
    elif confidence >= 0.5:
        badge_class = "confidence-medium"
        label = "Medium Confidence"
    else:
        badge_class = "confidence-low"
        label = "Low Confidence"

    return f'<span class="confidence-badge {badge_class}">{label}: {percentage}%</span>'


def format_document_name(source: str) -> str:
    """Convert file path to human-readable document title."""
    # Remove .pdf extension and replace underscores with spaces
    name = source.replace('.pdf', '').replace('_', ' ')
    # Capitalize each word
    return ' '.join(word.capitalize() for word in name.split())


def get_document_url(source: str) -> str:
    """Get the URL to view the source document."""
    return f"{API_BASE_URL}/documents/{source}"


def query_api(question: str) -> dict:
    """Send question to FastAPI backend and return response."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/query",
            json={"question": question},
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error communicating with API: {str(e)}")
        return None


# Main UI
st.title("💬 Customer Service Assistant")
st.markdown("Ask questions about Bank of America products and services to help your customers.")

# Question input
st.markdown("### Customer Question")
question = st.text_area(
    "Enter the customer's question:",
    height=100,
    placeholder="Example: What are the fees for wire transfers?",
    key="question_input"
)

# Submit button
col1, col2 = st.columns([1, 5])
with col1:
    submit_button = st.button("🔍 Get Answer", type="primary", use_container_width=True)

# Process query when button is clicked
if submit_button and question:
    with st.spinner("⏳ Processing your question..."):
        # Show reformulation status
        status_placeholder = st.empty()
        status_placeholder.info("🔄 Agent 1: Reformulating query...")

        # Call API
        start_time = time.time()
        result = query_api(question)
        elapsed_time = time.time() - start_time

        status_placeholder.empty()

        if result:
            # Display reformulated query
            st.markdown("### 🔄 Reformulated Query")
            st.markdown(f'<div class="reformulated-query"><strong>Optimized search:</strong> {result["reformulated_query"]}</div>', unsafe_allow_html=True)

            # Display answer
            st.markdown("### 💡 Answer")
            st.markdown(f'<div class="answer-box">{result["answer"]}</div>', unsafe_allow_html=True)

            # Display confidence badge
            st.markdown("### 📊 Confidence Score")
            st.markdown(get_confidence_badge(result["confidence"]), unsafe_allow_html=True)

            # Show confidence explanation if available
            if "confidence_explanation" in result:
                with st.expander("ℹ️ Why this confidence score?"):
                    st.write(result["confidence_explanation"])

            # Display source information
            st.markdown("### 📄 Source Document")
            source_name = format_document_name(result["source_document"])
            st.markdown(f'<div class="source-info"><strong>Source:</strong> {source_name}</div>', unsafe_allow_html=True)

            # Link to view full document in new tab
            doc_url = get_document_url(result["source_document"])
            st.markdown(f'<a href="{doc_url}" target="_blank" style="display: inline-block; padding: 10px 20px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px; margin: 10px 0;">📖 View Full Document</a>', unsafe_allow_html=True)

            # Display timing information
            st.markdown("### ⏱️ Performance")
            timings = result["timings"]
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Agent 1 (Reformulation)", f"{timings['agent_1_ms']:.0f}ms")
            with col2:
                st.metric("Agent 2 (Search)", f"{timings['agent_2_ms']:.0f}ms")
            with col3:
                st.metric("Agent 3 (Validation)", f"{timings['agent_3_ms']:.0f}ms")
            with col4:
                st.metric("Total Time", f"{result['total_ms']:.0f}ms")

            # Store in session state for history
            if "query_history" not in st.session_state:
                st.session_state.query_history = []

            st.session_state.query_history.append({
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "question": question,
                "answer": result["answer"],
                "confidence": result["confidence"],
                "source": source_name
            })

elif submit_button:
    st.warning("⚠️ Please enter a question before submitting.")

# Sidebar for query history
if "query_history" in st.session_state and st.session_state.query_history:
    with st.sidebar:
        st.markdown("## 📜 Query History")
        st.markdown(f"*{len(st.session_state.query_history)} queries in this session*")

        for idx, query in enumerate(reversed(st.session_state.query_history[-5:])):
            with st.expander(f"🕐 {query['timestamp']}", expanded=False):
                st.markdown(f"**Q:** {query['question'][:50]}...")
                st.markdown(f"**Confidence:** {int(query['confidence'] * 100)}%")
                st.markdown(f"**Source:** {query['source']}")

# Footer
st.markdown("---")
st.markdown(
    '<div class="timing-info">💡 Tip: Use specific questions for better results. '
    'Example: "What are the fees?" → "What are the wire transfer fees?"</div>',
    unsafe_allow_html=True
)
