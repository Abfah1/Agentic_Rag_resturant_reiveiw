import streamlit as st
import pandas as pd
from demo_system import DemoRAGSystem
from typing import List, Tuple
import numpy as np

try:
    from pypdf import PdfReader  # lightweight PDF text extractor
except Exception:
    PdfReader = None  # type: ignore

# Page configuration
st.set_page_config(
    page_title="Restaurant Recommendation Agent - Demo",
    page_icon="🍽️",
    layout="wide"
)

# Initialize session state
if 'demo_system' not in st.session_state:
    st.session_state.demo_system = DemoRAGSystem()

def display_menu_analysis():
    """Display menu analysis in a nice format"""
    analysis = st.session_state.demo_system.get_menu_analysis()
    
    # Convert to DataFrame for better display
    df_data = []
    for item_name, stats in analysis.items():
        df_data.append({
            'Menu Item': item_name,
            'Category': stats['category'],
            'Price': f"${stats['price']}",
            'Avg Rating': f"{stats['average_rating']:.1f}/5",
            'Total Reviews': stats['total_reviews'],
            'Positive Reviews': stats['positive_count'],
            'Negative Reviews': stats['negative_count']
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
    st.title("🍽️ Restaurant Recommendation Agent - Demo")
    st.markdown("**An intelligent agent that analyzes menu items and reviews to provide personalized recommendations**")
    
    # Sidebar for information
    with st.sidebar:
        st.header("ℹ️ About This Demo")
        st.markdown("""
        This is a **demo version** that shows how the agentic RAG system works:
        
        - **📊 Review Analysis**: Analyzes customer reviews and ratings
        - **🎯 Smart Recommendations**: Provides data-driven suggestions
        - **💰 Value Assessment**: Considers price-to-quality ratios
        - **🔍 Query Understanding**: Interprets different types of requests
        
        **Note**: This demo uses pre-processed data and doesn't require an API key.
        """)
        
        st.header("📋 Sample Queries")
        st.markdown("""
        Try asking:
        - "What's the best pasta dish?"
        - "I want something with mushrooms"
        - "What's the best value appetizer?"
        - "I'm looking for a dessert"
        - "Compare the main courses"
        """)
    
    # Main interface
    tab1, tab2, tab3, tab4 = st.tabs(["🤖 Chat with Agent", "📊 Menu Analysis", "ℹ️ How It Works", "📄 Ask your PDF"]) 
    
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
                with st.spinner("Analyzing reviews and generating recommendation..."):
                    response = st.session_state.demo_system.get_recommendations(prompt)
                st.markdown(response)
            
            # Add assistant response
            st.session_state.messages.append({"role": "assistant", "content": response})
    
    with tab2:
        display_menu_analysis()
    
    with tab3:
        st.subheader("🔧 How the Agentic RAG System Works")
        st.markdown("""
        ### 1. **Data Processing**
        - Menu items and customer reviews are structured and analyzed
        - Each dish gets a comprehensive profile with ratings and feedback
        
        ### 2. **Review Analysis**
        - **Sentiment Analysis**: Identifies positive and negative feedback
        - **Rating Aggregation**: Calculates average ratings and trends
        - **Pattern Recognition**: Finds common themes in customer feedback
        
        ### 3. **Query Understanding**
        - **Intent Recognition**: Understands what the user is looking for
        - **Context Matching**: Matches queries to relevant menu items
        - **Preference Detection**: Identifies dietary and taste preferences
        
        ### 4. **Recommendation Generation**
        - **Data-Driven**: Uses actual customer reviews and ratings
        - **Contextual**: Considers the specific query and preferences
        - **Reasoned**: Provides explanations for recommendations
        
        ### 5. **Response Formatting**
        - **Structured Output**: Clear, organized recommendations
        - **Evidence-Based**: Includes specific customer quotes
        - **Actionable**: Provides clear next steps for the user
        """)
        
        st.subheader("📈 Sample Data Structure")
        st.markdown("""
        **Menu Item**: Spaghetti alla Carbonara
        - **Category**: Main Courses
        - **Price**: $22
        - **Average Rating**: 4.2/5
        - **Reviews**: 4 customer reviews
        - **Positive Reviews**: 3 highly positive
        - **Key Feedback**: "Authentic preparation", "Perfect texture", "Rich flavor"
        """)
        
        st.subheader("🎯 Key Features")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **Review Analysis:**
            - Sentiment scoring
            - Rating aggregation
            - Trend identification
            - Quality assessment
            """)
        
        with col2:
            st.markdown("""
            **Smart Recommendations:**
            - Context-aware suggestions
            - Price-value analysis
            - Dietary considerations
            - Preference matching
            """)

    with tab4:
        st.subheader("📄 Ask questions about your PDF")
        st.markdown("Upload a PDF. We'll extract text locally and answer using semantic search over the document.")

        # Initialize PDF store in session
        if "pdf_chunks" not in st.session_state:
            st.session_state.pdf_chunks = []  # List[str]
            st.session_state.pdf_embeddings = None  # np.ndarray | None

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
            # Lazy import to avoid overhead on demo path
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
            docs = st.session_state.pdf_embeddings  # shape: [N, D]
            # cosine similarity since vectors are normalized
            sims = (docs @ qv)
            top_idx = np.argsort(-sims)[:top_k]
            return [(int(i), float(sims[int(i)])) for i in top_idx]

        st.divider()
        st.markdown("### 💬 Ask about the uploaded PDF")
        q = st.text_input("Your question", placeholder="e.g., Summarize the key findings in section 2")
        if st.button("Answer from PDF", type="primary"):
            if not st.session_state.pdf_chunks:
                st.warning("Please upload a PDF first.")
            elif not q.strip():
                st.warning("Please enter a question.")
            else:
                with st.spinner("Searching your PDF..."):
                    results = search_chunks(q, top_k=5)
                if not results:
                    st.info("No results. Ensure a PDF is uploaded and contains extractable text.")
                else:
                    st.markdown("#### Top relevant excerpts")
                    for rank, (idx, score) in enumerate(results, start=1):
                        excerpt = st.session_state.pdf_chunks[idx]
                        st.markdown(f"**{rank}. (score: {score:.3f})**\n\n{excerpt[:750]}{'…' if len(excerpt) > 750 else ''}")
                    st.caption("Answers are retrieved from the most relevant passages in your document.")

if __name__ == "__main__":
    main()
