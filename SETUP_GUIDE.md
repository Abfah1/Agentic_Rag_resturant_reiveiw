# 🚀 Setup Guide - Agentic RAG Restaurant Recommendation System

## 📋 Quick Start (Demo Version)

The easiest way to get started is with the demo version that doesn't require any API keys:

### 1. Run the Command Line Demo
```bash
python demo_system.py
```

### 2. Run the Web Interface Demo
```bash
streamlit run demo_streamlit_app.py
```
Then open your browser to: http://localhost:8501

---

## 🔧 Full System Setup (With Gemini AI)

For the complete agentic RAG system with Gemini AI:

### 1. Install Dependencies
```bash
pip install google-generativeai langchain langchain-google-genai chromadb sentence-transformers pandas numpy streamlit python-dotenv
```

### 2. Get Google API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the key

### 3. Set Up Environment
Create a `.env` file in the project root:
```
GOOGLE_API_KEY=your_actual_api_key_here
```

### 4. Run the Full System
```bash
# Command line version
python agentic_rag_system.py

# Web interface
streamlit run streamlit_app.py
```

---

## 📁 Project Structure

```
restaurant-ragchatbot/
├── agentic_rag_system.py      # Full RAG system with Gemini
├── demo_system.py             # Demo version (no API key needed)
├── streamlit_app.py           # Full web interface
├── demo_streamlit_app.py      # Demo web interface
├── config.py                  # Configuration settings
├── requirements.txt           # Python dependencies
├── setup.py                   # Setup script
└── README_Agentic_RAG.md      # Detailed documentation
```

---

## 🎯 What You Get

### Demo Version Features:
- ✅ Review analysis and rating aggregation
- ✅ Smart recommendations based on customer feedback
- ✅ Price-value analysis
- ✅ Interactive web interface
- ✅ No API key required

### Full Version Features:
- ✅ Everything in demo version
- ✅ Gemini AI for advanced reasoning
- ✅ Local vector database (ChromaDB)
- ✅ Semantic search capabilities
- ✅ Advanced query understanding
- ✅ Context-aware responses

---

## 💬 Example Queries

Try asking the system:
- "What's the best pasta dish based on reviews?"
- "I want something with mushrooms, what do you recommend?"
- "What's the best value for money appetizer?"
- "I'm looking for a dessert that's not too sweet, what would you suggest?"
- "Compare the main course options and tell me which one is most popular"

---

## 🔍 How It Works

1. **Data Processing**: Menu items and reviews are structured and analyzed
2. **Review Analysis**: Sentiment analysis and rating aggregation
3. **Query Understanding**: Intent recognition and context matching
4. **Recommendation Generation**: Data-driven suggestions with reasoning
5. **Response Formatting**: Clear, actionable recommendations

---

## 🛠️ Troubleshooting

### Common Issues:

**Unicode Error on Windows:**
- The demo versions avoid Unicode characters for Windows compatibility

**API Key Issues:**
- Make sure your `.env` file is in the project root
- Verify the API key is correct and active
- Check that the key has proper permissions

**Import Errors:**
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Try using the demo versions first to test functionality

**Streamlit Issues:**
- If port 8501 is busy, Streamlit will automatically use the next available port
- Check the terminal output for the correct URL

---

## 📞 Support

If you encounter any issues:
1. Try the demo version first to verify basic functionality
2. Check that all dependencies are properly installed
3. Verify your API key is correct (for full version)
4. Check the terminal output for specific error messages

---

**Happy coding! 🍽️🤖**
