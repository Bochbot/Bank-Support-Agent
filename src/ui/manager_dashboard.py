"""
Manager Dashboard - Analytics interface for customer service management.

This dashboard allows managers to:
- View query statistics and trends
- Monitor system performance
- Identify low-confidence answers
- Track document usage
- Analyze representative activity
"""

import streamlit as st
import requests
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="Manager Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API configuration
API_BASE_URL = "http://localhost:8000"

# Custom CSS for dashboard styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f8f9fa;
        border-left: 4px solid #007bff;
        padding: 20px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .alert-card {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .danger-card {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    h1 {
        color: #212529;
    }
    h2 {
        color: #495057;
        margin-top: 30px;
    }
    h3 {
        color: #6c757d;
    }
</style>
""", unsafe_allow_html=True)


def fetch_summary_stats():
    """Fetch summary statistics from API."""
    try:
        response = requests.get(f"{API_BASE_URL}/api/stats/summary", timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error fetching summary stats: {str(e)}")
        return None


def fetch_document_stats():
    """Fetch document usage statistics from API."""
    try:
        response = requests.get(f"{API_BASE_URL}/api/stats/documents", timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error fetching document stats: {str(e)}")
        return None


def fetch_low_confidence_queries(threshold=0.5):
    """Fetch low-confidence queries from API."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/stats/low-confidence?threshold={threshold}",
            timeout=5
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error fetching low-confidence queries: {str(e)}")
        return None


def fetch_agent_timings():
    """Fetch agent timing statistics from API."""
    try:
        response = requests.get(f"{API_BASE_URL}/api/stats/agent-timings", timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error fetching agent timings: {str(e)}")
        return None


# Dashboard title
st.title("📊 Manager Dashboard")
st.markdown("Real-time analytics for customer service operations")

# Refresh button
col1, col2, col3 = st.columns([1, 1, 4])
with col1:
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.rerun()
with col2:
    auto_refresh = st.checkbox("Auto-refresh (30s)")

if auto_refresh:
    import time
    time.sleep(30)
    st.rerun()

# Fetch all data
summary_stats = fetch_summary_stats()
document_stats = fetch_document_stats()
low_confidence_data = fetch_low_confidence_queries()
agent_timings = fetch_agent_timings()

# Key Metrics Row
st.markdown("## 📈 Key Metrics")
if summary_stats:
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Queries",
            value=summary_stats.get("total_queries", 0),
            delta=None
        )

    with col2:
        avg_conf = summary_stats.get("avg_confidence", 0)
        st.metric(
            label="Average Confidence",
            value=f"{int(avg_conf * 100)}%",
            delta=None
        )

    with col3:
        avg_time = summary_stats.get("avg_response_time_ms", 0)
        st.metric(
            label="Avg Response Time",
            value=f"{int(avg_time / 1000)}s",
            delta=None
        )

    with col4:
        min_conf = summary_stats.get("min_confidence", 0)
        if min_conf and min_conf < 0.5:
            st.metric(
                label="Lowest Confidence",
                value=f"{int(min_conf * 100)}%",
                delta=f"Alert: Below 50%",
                delta_color="inverse"
            )
        else:
            st.metric(
                label="Lowest Confidence",
                value=f"{int(min_conf * 100) if min_conf else 0}%"
            )

# Document Usage Section
st.markdown("## 📚 Document Usage")
if document_stats and document_stats.get("documents"):
    docs_data = document_stats["documents"]

    # Create DataFrame for better display
    df_docs = pd.DataFrame(docs_data)

    # Document usage bar chart
    fig_docs = px.bar(
        df_docs,
        x="count",
        y="source",
        orientation="h",
        title="Queries by Source Document",
        labels={"count": "Number of Queries", "source": "Document"},
        color="count",
        color_continuous_scale="Blues"
    )
    fig_docs.update_layout(
        height=400,
        showlegend=False,
        yaxis={'categoryorder': 'total ascending'}
    )
    st.plotly_chart(fig_docs, use_container_width=True)

    # Document usage table
    with st.expander("📋 Detailed Document Statistics"):
        st.dataframe(
            df_docs,
            column_config={
                "source": st.column_config.TextColumn("Source Document"),
                "count": st.column_config.NumberColumn("Query Count"),
            },
            hide_index=True,
            use_container_width=True
        )
else:
    st.info("No document usage data available yet.")

# Confidence Distribution Section
st.markdown("## 🎯 Confidence Distribution")
if summary_stats:
    col1, col2 = st.columns(2)

    with col1:
        # Confidence gauge chart
        avg_conf = summary_stats.get("avg_confidence", 0) * 100
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=avg_conf,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Average Confidence Score"},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 50], 'color': "#f8d7da"},
                    {'range': [50, 80], 'color': "#fff3cd"},
                    {'range': [80, 100], 'color': "#d4edda"}
                ]
                # Threshold line removed - color bands already show ranges
            }
        ))
        fig_gauge.update_layout(height=300)
        st.plotly_chart(fig_gauge, use_container_width=True)

    with col2:
        # Confidence range metrics
        st.markdown("### Confidence Range")
        min_conf = summary_stats.get("min_confidence", 0)
        max_conf = summary_stats.get("max_confidence", 0)

        st.metric("Minimum", f"{int(min_conf * 100) if min_conf else 0}%")
        st.metric("Maximum", f"{int(max_conf * 100) if max_conf else 0}%")

        if min_conf and min_conf < 0.5:
            st.markdown('<div class="danger-card">⚠️ <strong>Alert:</strong> Some queries have confidence below 50%</div>', unsafe_allow_html=True)

# Performance Metrics Section
st.markdown("## ⚡ Performance Metrics")
if agent_timings:
    col1, col2 = st.columns(2)

    with col1:
        # Agent timing breakdown chart
        agents_df = pd.DataFrame({
            'Agent': ['Agent 1\n(Reformulation)', 'Agent 2\n(Search)', 'Agent 3\n(Validation)'],
            'Average (ms)': [
                agent_timings.get('agent_1', {}).get('avg_ms', 0),
                agent_timings.get('agent_2', {}).get('avg_ms', 0),
                agent_timings.get('agent_3', {}).get('avg_ms', 0)
            ]
        })

        fig_timing = px.bar(
            agents_df,
            x='Agent',
            y='Average (ms)',
            title='Average Response Time by Agent',
            color='Average (ms)',
            color_continuous_scale='Reds'
        )
        fig_timing.update_layout(height=350, showlegend=False)
        st.plotly_chart(fig_timing, use_container_width=True)

    with col2:
        # Detailed timing metrics
        st.markdown("### Timing Breakdown")

        total_avg = agent_timings.get('total', {}).get('avg_ms', 0)
        st.metric("Average Total Time", f"{int(total_avg)}ms")

        with st.expander("📊 Detailed Agent Statistics"):
            agent_1 = agent_timings.get('agent_1', {})
            st.markdown(f"**Agent 1 (Reformulation)**")
            st.write(f"- Average: {int(agent_1.get('avg_ms', 0))}ms")
            st.write(f"- Min: {int(agent_1.get('min_ms', 0))}ms")
            st.write(f"- Max: {int(agent_1.get('max_ms', 0))}ms")

            agent_2 = agent_timings.get('agent_2', {})
            st.markdown(f"**Agent 2 (Search)**")
            st.write(f"- Average: {int(agent_2.get('avg_ms', 0))}ms")
            st.write(f"- Min: {int(agent_2.get('min_ms', 0))}ms")
            st.write(f"- Max: {int(agent_2.get('max_ms', 0))}ms")

            agent_3 = agent_timings.get('agent_3', {})
            st.markdown(f"**Agent 3 (Validation)**")
            st.write(f"- Average: {int(agent_3.get('avg_ms', 0))}ms")
            st.write(f"- Min: {int(agent_3.get('min_ms', 0))}ms")
            st.write(f"- Max: {int(agent_3.get('max_ms', 0))}ms")

# Low Confidence Alerts Section
st.markdown("## 🚨 Low Confidence Alerts")
if low_confidence_data:
    threshold = low_confidence_data.get("threshold", 0.5)
    count = low_confidence_data.get("count", 0)
    queries = low_confidence_data.get("queries", [])

    if count > 0:
        st.markdown(f'<div class="alert-card">⚠️ Found <strong>{count}</strong> queries with confidence below {int(threshold * 100)}%</div>', unsafe_allow_html=True)

        # Display low-confidence queries
        for idx, query in enumerate(queries[:10], 1):  # Show max 10
            with st.expander(f"❗ Query #{query['id']} - Confidence: {int(query['confidence'] * 100)}%"):
                st.markdown(f"**Question:** {query['question']}")
                st.markdown(f"**Answer:** {query['answer']}")
                st.markdown(f"**Source:** {query['source_document']}")
                st.markdown(f"**Timestamp:** {query['timestamp']}")
                st.markdown(f"**Response Time:** {int(query['total_ms'])}ms")

        if count > 10:
            st.info(f"Showing 10 of {count} low-confidence queries. Full list available via API.")
    else:
        st.success("✅ No low-confidence queries found. All responses are above the threshold.")
else:
    st.info("No low-confidence query data available.")

# Footer
st.markdown("---")
st.markdown(
    '<div style="text-align: center; color: #6c757d; font-size: 12px;">'
    f'Dashboard last updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} | '
    'Data refreshes when page reloads'
    '</div>',
    unsafe_allow_html=True
)
