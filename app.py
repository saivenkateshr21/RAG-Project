import streamlit as st
import pandas as pd
import re
from query import EnhancedRAGQuery

# Page configuration
st.set_page_config(
    page_title="Placement Analysis RAG",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for a professional look
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .title-text {
        color: #1E3A8A;
        font-family: 'Inter', sans-serif;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    .subtitle-text {
        color: #4B5563;
        font-family: 'Inter', sans-serif;
        margin-bottom: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Cache the RAG initialization to prevent reloading on every rerun
@st.cache_resource
def initialize_rag_system():
    """Initialize and cache the RAG system to optimize memory usage"""
    rag = EnhancedRAGQuery()
    rag.initialize_models()
    rag.load_vectorstore()
    return rag

# Session state initialization for the RAG system
if 'rag' not in st.session_state:
    with st.spinner("Initializing AI Models... This may take a moment."):
        st.session_state.rag = initialize_rag_system()

def main():
    # Header Section
    st.markdown('<h1 class="title-text">📊 Placement Analysis Portal</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle-text">Interactive Search & Retrieval for Student Placement Documents</p>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.header("Search Parameters")
        k_value = st.slider("Depth of Search (k)", min_value=1, max_value=15, value=5)
        threshold = st.slider("Relevance Score Threshold", min_value=0.0, max_value=1.0, value=0.1, step=0.05)
        
        st.divider()
        st.markdown("### Supported Departments")
        st.info("CSE, IT, EEE, ECE, MECH, CIVIL, MBA")
        
        if st.button("Reset Session"):
            st.session_state.clear()
            st.rerun()

    # Main Search Input
    query_text = st.text_input("Enter your query (e.g., 'How many placed in TCS in CSE?')", placeholder="Type here...")

    if query_text:
        with st.spinner("Analyzing documents..."):
            # Reuse backend logic
            query_info = st.session_state.rag.query_preprocessing(query_text)
            documents = st.session_state.rag.retrieve_documents(query_info["original"], k=k_value)
            
            if documents:
                documents = st.session_state.rag.rerank_documents(query_info["original"], documents)
                relevant_lines = st.session_state.rag.extract_relevant_lines(documents, query_info)
                
                # Layout Results
                col1, col2 = st.columns([1, 1])
                
                with col1:
                    st.metric("Records Found", len(relevant_lines))
                
                with col2:
                    st.success(f"Search Analysis Complete")
                    if query_info["departments"]:
                        st.write(f"**Filtering by Department:** {', '.join(query_info['departments']).upper()}")
                    if query_info["companies"]:
                        st.write(f"**Filtering by Company:** {', '.join(query_info['companies'])}")
                    if query_info["years"]:
                        st.write(f"**Filtering by Year:** {', '.join(query_info['years'])}")

                # Results Display
                if relevant_lines:
                    st.subheader("📋 Filtered Records")
                    
                    # Convert to DataFrame for professional table display
                    data = []
                    for item in relevant_lines:
                        # Simple CSV split attempt (assuming row format: Year, ID, Dept, RollNum, Name, Company)
                        parts = item['line'].split(',')
                        if len(parts) >= 5:
                            data.append(parts)
                        else:
                            data.append([item['line']])
                    
                    df = pd.DataFrame(data)
                    st.dataframe(df, use_container_width=True, hide_index=True)
                    
                    # Source Information
                    with st.expander("🔍 View Search Technical Breakdown"):
                        st.write("**Key terms identified:**", query_info['key_terms'])
                        st.write("**Query Type:**", query_info['question_type'])
                        st.write("**Top Retrieved Chunks:**")
                        for i, doc in enumerate(documents[:3]):
                             st.text_area(f"Chunk {i+1}", doc['content'], height=100)
                else:
                    st.warning("No relevant records found. Try adjusting the search parameters or check your keywords.")
            else:
                st.error("No documents matched the search criteria.")

if __name__ == "__main__":
    main()
