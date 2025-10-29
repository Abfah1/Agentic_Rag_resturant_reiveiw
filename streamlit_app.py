import streamlit as st
import pandas as pd
from agentic_rag_system import AgenticRAGSystem
import os
from config import GOOGLE_API_KEY
from typing import List, Tuple
import numpy as np

try:
    from pypdf import PdfReader  # for PDF text extraction
except Exception:
    PdfReader = None  # type: ignore

# Page configuration
st.set_page_config(
    page_title="Restaurant Recommendation Agent",
    page_icon="🍽️",
    layout="wide"
)

# Initialize session state
if 'rag_system' not in st.session_state:
    st.session_state.rag_system = None
if 'initialized' not in st.session_state:
    st.session_state.initialized = False

def initialize_system():
    """Initialize the RAG system"""
    if not GOOGLE_API_KEY:
        st.error("Please set your GOOGLE_API_KEY in the .env file or environment variables")
        return False
    
    try:
        with st.spinner("Initializing Agentic RAG System..."):
            st.session_state.rag_system = AgenticRAGSystem()
            st.session_state.rag_system.populate_vectorstore()
            st.session_state.initialized = True
        return True
    except Exception as e:
        st.error(f"Error initializing system: {str(e)}")
        return False

def display_menu_analysis():
    """Display menu analysis in a nice format"""
    if not st.session_state.rag_system:
        return
    
    analysis = st.session_state.rag_system.get_menu_analysis()
    
    # Convert to DataFrame for better display
    df_data = []
    for item_name, stats in analysis.items():
        df_data.append({
            'Menu Item': item_name,
            'Category': stats['category'],
            'Price': f"${stats['price']}",
            'Avg Rating': f"{stats['average_rating']:.1f}/5",
            'Total Reviews': stats['total_reviews'],
            'Positive Reviews': stats['positive_review_count'],
            'Negative Reviews': stats['negative_review_count']
        })
    
    df = pd.DataFrame(df_data)
    
    # Sort by rating
    df['Rating_Num'] = df['Avg Rating'].str.extract('(\d+\.\d+)').astype(float)
    df = df.sort_values('Rating_Num', ascending=False)
    df = df.drop('Rating_Num', axis=1)
    
    st.subheader("📊 Menu Analysis")
    st.dataframe(df, use_container_width=True)
    
    # Show top rated items
    st.subheader("🏆 Top Rated Items")
    top_items = df.head(3)
    for idx, row in top_items.iterrows():
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"**{row['Menu Item']}**")
            with col2:
                st.metric("Rating", row['Avg Rating'])
            with col3:
                st.metric("Price", row['Price'])

def main():
    st.title("🍽️ Restaurant Recommendation Agent")
    st.markdown("An intelligent agent that analyzes menu items and reviews to provide personalized recommendations")
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        if not GOOGLE_API_KEY:
            st.error("⚠️ Google API Key not found")
            st.info("Please set your GOOGLE_API_KEY in the .env file")
            return
        
        st.success("✅ Google API Key configured")
        
        if st.button("🔄 Reinitialize System", type="secondary"):
            st.session_state.initialized = False
            st.session_state.rag_system = None
            st.rerun()
    
    # Initialize system if not done
    if not st.session_state.initialized:
        if st.button("🚀 Initialize System", type="primary"):
            if initialize_system():
                st.success("System initialized successfully!")
                st.rerun()
    
    if not st.session_state.initialized:
        st.info("👆 Click 'Initialize System' to start the recommendation agent")
        return
    
    # Main interface
    tab1, tab2, tab3, tab4 = st.tabs(["🤖 Chat with Agent", "📊 Menu Analysis", "ℹ️ About", "📄 Ask your PDF"]) 
    
    with tab1:
        st.subheader("💬 Ask the Agent")
        st.markdown("Ask questions about menu items, get recommendations, or compare dishes based on reviews!")
        
        # Chat interface
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        # Display chat history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask about menu items, reviews, or get recommendations..."):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Get agent response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    response = st.session_state.rag_system.query_agent(prompt)
                st.markdown(response)
            
            # Add assistant response
            st.session_state.messages.append({"role": "assistant", "content": response})
    
    with tab2:
        display_menu_analysis()
    
    with tab3:
        st.subheader("ℹ️ About This System")
        st.markdown("""
        This is an **Agentic RAG (Retrieval-Augmented Generation)** system that combines:
        
        - **🤖 Gemini AI** for intelligent reasoning and response generation
        - **📚 Local Vector Database** (ChromaDB) for storing menu and review data
        - **🔍 Semantic Search** for finding relevant information
        - **📊 Review Analysis** for data-driven recommendations
        
        ### Key Features:
        - Analyzes customer reviews to understand dish popularity and quality
        - Provides personalized recommendations based on preferences
        - Compares menu items with detailed reasoning
        - Considers price-to-value ratios
        - Handles dietary preferences and restrictions
        
        ### How it Works:
        1. **Document Processing**: Menu items and reviews are processed and stored as vectors
        2. **Query Understanding**: Your questions are analyzed to understand intent
        3. **Information Retrieval**: Relevant menu items and reviews are retrieved
        4. **AI Analysis**: Gemini analyzes the data and provides intelligent recommendations
        5. **Response Generation**: Contextual, helpful responses are generated
        
        ### Sample Questions to Try:
        - "What's the best pasta dish based on reviews?"
        - "I want something vegetarian, what do you recommend?"
        - "Which appetizer gives the best value for money?"
        - "Compare the main courses and tell me which is most popular"
        - "I'm looking for a dessert that's not too sweet"
        """)

    with tab4:
        st.subheader("📄 Ask questions about your PDF")
        st.markdown("Upload a PDF. We'll index it locally and retrieve the most relevant passages to answer your question.")

        if "pdf_chunks" not in st.session_state:
            st.session_state.pdf_chunks = []
            st.session_state.pdf_embeddings = None

        uploaded = st.file_uploader("Upload a PDF", type=["pdf"], accept_multiple_files=False)

        def chunk_text(text: str, chunk_size: int = 1200, overlap: int = 200) -> List[str]:
            chunks: List[str] = []
            start = 0
            while start < len(text):
                end = min(len(text), start + chunk_size)
                chunk = text[start:end]
                chunks.append(chunk)
                if end == len(text):
                    break
                start = max(end - overlap, 0)
            return [c.strip() for c in chunks if c.strip()]

        def embed_chunks(chunks: List[str]) -> np.ndarray:
            from ragmenu.embeddings import Embedder
            embedder = Embedder()
            vectors = embedder.encode_docs(chunks)
            return np.array(vectors, dtype=np.float32)

        if uploaded is not None:
            if PdfReader is None:
                st.error("PDF support requires 'pypdf'. Install with: pip install pypdf")
            else:
                with st.spinner("Extracting text from PDF..."):
                    try:
                        reader = PdfReader(uploaded)
                        pages = [p.extract_text() or "" for p in reader.pages]
                        full_text = "\n\n".join(pages)
                    except Exception as e:
                        st.error(f"Failed to read PDF: {e}")
                        full_text = ""
                if full_text.strip():
                    chunks = chunk_text(full_text)
                    with st.spinner("Indexing PDF chunks..."):
                        embeddings = embed_chunks(chunks)
                        st.session_state.pdf_chunks = chunks
                        st.session_state.pdf_embeddings = embeddings
                    st.success(f"Indexed {len(chunks)} chunks from the uploaded PDF.")
                else:
                    st.warning("No extractable text found in the PDF.")

        def search_chunks(query: str, top_k: int = 5) -> List[Tuple[int, float]]:
            if not st.session_state.pdf_chunks or st.session_state.pdf_embeddings is None:
                return []
            from ragmenu.embeddings import Embedder
            qv = np.array(Embedder().encode_queries([query])[0], dtype=np.float32)
            docs = st.session_state.pdf_embeddings
            sims = (docs @ qv)
            top_idx = np.argsort(-sims)[:top_k]
            return [(int(i), float(sims[int(i)])) for i in top_idx]

        st.divider()
        st.markdown("### 💬 Ask about the uploaded PDF")
        q = st.text_input("Your question", placeholder="e.g., What are the main conclusions?")
        if st.button("Answer from PDF", type="primary"):
            if not st.session_state.pdf_chunks:
                st.warning("Please upload a PDF first.")
            elif not q.strip():
                st.warning("Please enter a question.")
            else:
                with st.spinner("Retrieving relevant passages..."):
                    results = search_chunks(q, top_k=5)
                if not results:
                    st.info("No results. Ensure a PDF is uploaded and contains extractable text.")
                else:
                    st.markdown("#### Top relevant excerpts")
                    for rank, (idx, score) in enumerate(results, start=1):
                        excerpt = st.session_state.pdf_chunks[idx]
                        st.markdown(f"**{rank}. (score: {score:.3f})**\n\n{excerpt[:750]}{'…' if len(excerpt) > 750 else ''}")
                    st.caption("Context retrieved using semantic search over your document.")

if __name__ == "__main__":
    main()
