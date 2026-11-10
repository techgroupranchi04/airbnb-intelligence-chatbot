"""Streamlit web interface for Beck Holiday Homes Listing Intelligence Chatbot."""

import sys
import os
from pathlib import Path

# Ensure project root is at the head of sys.path so 'src' can be imported anywhere
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Ensure offline flags are set before downstream ML imports
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import streamlit as st
import time
import json
from typing import List, Dict, Any

from src.config import get_settings
from src.rag.engine import RAGEngine
from src.rag.comparator import PropertyComparator
from src.vectorstore.chroma_manager import ChromaManager
from src.ingestion.pipeline import IngestionPipeline

# Page Configuration
st.set_page_config(
    page_title="Beck Holiday Homes | Listing Intelligence",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #1E3A8A; margin-bottom: 0.2rem; }
    .sub-header { font-size: 1.1rem; color: #4B5563; margin-bottom: 1.5rem; }
    .badge { display: inline-block; padding: 0.25rem 0.6rem; border-radius: 9999px; font-size: 0.8rem; font-weight: 600; }
    .badge-blue { background-color: #DBEAFE; color: #1E40AF; }
    .citation-box { background-color: #F9FAFB; border-left: 4px solid #3B82F6; padding: 0.75rem; border-radius: 4px; margin-top: 0.5rem; font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_components():
    """Initialize singleton engines."""
    settings = get_settings()
    engine = RAGEngine()
    comparator = PropertyComparator()
    chroma_manager = ChromaManager.get_instance()
    return engine, comparator, chroma_manager, settings


rag_engine, comparator, chroma_manager, settings = load_components()

# Available Benchmark Properties
PROPERTIES = {
    "prop_sakura_001": {
        "name": "Sakura Tree",
        "type": "Apartment",
        "details": "2 Bed, 2 Bath | Max 4 Guests | City Center High-Rise"
    },
    "prop_rivergrove_002": {
        "name": "RiverGrove",
        "type": "Cottage / Cabin",
        "details": "3 Bed, 2 Bath | Max 6 Guests | Riverside Nature Cabin with Hot Tub"
    },
    "prop_docevida_003": {
        "name": "Doce Vida",
        "type": "Coastal Villa",
        "details": "4 Bed, 3 Bath | Max 8 Guests | Ocean-View Villa near Sunset Beach"
    }
}

# Sidebar
with st.sidebar:
    st.image("https://images.unsplash.com/photo-1564013799919-ab600027ffc6?auto=format&fit=crop&w=300&q=80", use_container_width=True)
    st.title("🏡 Beck Holiday Homes")
    st.caption("Listing Intelligence & Guest Assistance")
    st.divider()

    mode = st.radio("Select Operational Mode:", ["Property Q&A", "Compare Properties", "Operator Admin"], index=0)
    st.divider()

    if mode == "Property Q&A":
        st.subheader("Active Listing")
        selected_prop_id = st.selectbox(
            "Target Property:",
            options=list(PROPERTIES.keys()),
            format_func=lambda x: f"{PROPERTIES[x]['name']} ({PROPERTIES[x]['type']})"
        )
        prop_info = PROPERTIES[selected_prop_id]
        st.info(f"**{prop_info['name']}**\n\n{prop_info['details']}")

    elif mode == "Compare Properties":
        st.subheader("Comparison Selection")
        selected_prop_ids = st.multiselect(
            "Select Properties to Compare:",
            options=list(PROPERTIES.keys()),
            default=["prop_rivergrove_002", "prop_docevida_003"],
            format_func=lambda x: PROPERTIES[x]["name"]
        )

    st.divider()
    # Telemetry Badge
    stats = chroma_manager.get_collection_stats()
    st.caption(f"**Index Status:** {stats['total_chunks']} active chunks")
    st.caption(f"**Inference:** `{settings.LLM_PROVIDER}` (`{settings.OLLAMA_MODEL}`)")


# Main View: Mode 1 - Property Q&A
if mode == "Property Q&A":
    st.markdown(f"<div class='main-header'>Chat: {PROPERTIES[selected_prop_id]['name']}</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Ask questions regarding amenities, policies, check-in, or past guest reviews.</div>", unsafe_allow_html=True)

    # Initialize Session History
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display History
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("citations"):
                with st.expander(f"📚 Supporting Citations ({len(msg['citations'])})"):
                    for c in msg["citations"]:
                        st.markdown(f"**[{c['source_type']}] {c['property_name']}** — *Source: {c['source_file']} ({c['source_version']})*")
                        if c.get("author_or_category"):
                            st.caption(f"Author / Category: {c['author_or_category']}")
                        st.markdown(f"> \"{c['excerpt']}\"")
                        st.divider()

    # User Input
    if user_query := st.chat_input("Ask a question about this property..."):
        # Append User Message
        st.session_state.messages.append({"role": "user", "content": user_query})
        with st.chat_message("user"):
            st.markdown(user_query)

        # Generate Assistant Response
        with st.chat_message("assistant"):
            with st.spinner("Retrieving verified facts & generating response..."):
                response = rag_engine.process_query(
                    query=user_query,
                    property_id=selected_prop_id,
                    session_id="streamlit_user_session"
                )

                st.markdown(response["answer"])

                # Render Citations
                citations = response.get("citations", [])
                if citations:
                    with st.expander(f"📚 Supporting Citations ({len(citations)}) — Retrieved in {response['retrieval_latency_ms']}ms"):
                        for c in citations:
                            st.markdown(f"**[{c['source_type']}] {c['property_name']}** — *{c['source_file']} ({c['source_version']})*")
                            if c.get("author_or_category"):
                                st.caption(f"Author / Category: {c['author_or_category']} | Date: {c['date_or_timestamp']}")
                            st.markdown(f"> \"{c['excerpt']}\"")
                            st.divider()

                # Add to history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response["answer"],
                    "citations": citations
                })


# Main View: Mode 2 - Property Comparison
elif mode == "Compare Properties":
    st.markdown("<div class='main-header'>Multi-Property Comparison</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Side-by-side comparison across verified listing attributes and guest sentiments.</div>", unsafe_allow_html=True)

    if len(selected_prop_ids) < 2:
        st.warning("Please select at least two properties from the sidebar to generate a comparative analysis.")
    else:
        if st.button("Generate Comparison Matrix", type="primary"):
            with st.spinner("Analyzing property facts & guest feedback..."):
                comp_result = comparator.compare_properties(property_ids=selected_prop_ids)

                st.subheader("Executive Summary")
                st.write(comp_result["summary"])

                st.subheader("Comparison Matrix")
                matrix_data = comp_result["comparison_matrix"]["attributes"]

                # Build Markdown Table
                header_cols = ["Attribute"] + [PROPERTIES[pid]["name"] for pid in selected_prop_ids]
                table_md = "| " + " | ".join(header_cols) + " |\n"
                table_md += "| " + " | ".join(["---"] * len(header_cols)) + " |\n"

                for row in matrix_data:
                    row_vals = [row["attribute_name"]] + [row["values"].get(pid, "Not supplied") for pid in selected_prop_ids]
                    table_md += "| " + " | ".join(row_vals) + " |\n"

                st.markdown(table_md)

                with st.expander(f"📚 Comparison Citations ({len(comp_result['citations'])})"):
                    for c in comp_result["citations"]:
                        st.markdown(f"**[{c['source_type']}] {c['property_name']}** — *{c['source_file']}*")
                        st.markdown(f"> \"{c['excerpt']}\"")


# Main View: Mode 3 - Operator Admin
elif mode == "Operator Admin":
    st.markdown("<div class='main-header'>Operator Administration & Telemetry</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Rebuild vector indexes, inspect chunk distributions, and view defect logs.</div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Vector Database Statistics")
        stats = chroma_manager.get_collection_stats()
        st.metric("Total Indexed Chunks", stats["total_chunks"])
        st.json(stats["chunks_by_property"])

    with col2:
        st.subheader("Trigger Re-Indexing")
        st.write("Idempotently ingest and rebuild vector embeddings from raw JSON files.")
        if st.button("Execute Ingestion Pipeline (Reset=True)", type="primary"):
            with st.spinner("Running ingestion and embedding pipeline..."):
                pipeline = IngestionPipeline()
                report = pipeline.run(reset=True)
                st.success(f"Ingestion successful! Indexed {report['total_chunks_indexed']} chunks in {report['elapsed_time_sec']}s.")
                st.json(report)

