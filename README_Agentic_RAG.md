# 🍽️ Agentic RAG Restaurant Recommendation System

An intelligent recommendation system that uses **Gemini AI** and **local RAG** to analyze restaurant menu items and customer reviews, providing personalized suggestions based on review sentiment and popularity.

## 🌟 Features

- **🤖 Agentic AI**: Uses Gemini for intelligent reasoning and analysis
- **📚 Local RAG**: ChromaDB for local vector storage (no external dependencies)
- **📊 Review Analysis**: Analyzes customer reviews to understand dish quality and popularity
- **💡 Smart Recommendations**: Provides data-driven suggestions based on review sentiment
- **🎯 Personalized**: Considers dietary preferences, price sensitivity, and taste preferences
- **🖥️ Web Interface**: Beautiful Streamlit interface for easy interaction

## 🏗️ Architecture

```
User Query → Vector Search → Review Analysis → Gemini AI → Recommendation
     ↓              ↓              ↓              ↓            ↓
  Question    Relevant Menu    Sentiment      Reasoning    Personalized
              Items & Reviews  Analysis       & Context    Response
```

## 🚀 Quick Start

### 1. Setup
```bash
# Clone or download the project
cd restaurant-ragchatbot

# Run setup script
python setup.py
```

### 2. Get API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file:
```
GOOGLE_API_KEY=your_actual_api_key_here
```

### 3. Run the System

#### Option A: Web Interface (Recommended)
```bash
streamlit run streamlit_app.py
```

#### Option B: Command Line
```bash
python agentic_rag_system.py
```

## 📋 Sample Data

The system comes with sample data including:

- **4 Menu Items** across different categories
- **16 Customer Reviews** with ratings and detailed comments
- **Realistic Review Patterns** showing varying opinions and preferences

### Sample Menu Items:
- Spaghetti alla Carbonara ($22)
- Risotto ai Funghi Porcini ($26) 
- Bruschetta al Pomodoro ($12)
- Tiramisu ($12)

## 💬 Example Queries

Try asking the agent:

- *"What's the best pasta dish based on reviews?"*
- *"I want something with mushrooms, what do you recommend?"*
- *"What's the best value for money appetizer?"*
- *"I'm looking for a dessert that's not too sweet, what would you suggest?"*
- *"Compare the main course options and tell me which one is most popular"*
- *"What vegetarian options do you have?"*

## 🔧 Technical Details

### Dependencies
- **Google Generative AI**: Gemini model integration
- **LangChain**: RAG pipeline orchestration
- **ChromaDB**: Local vector database
- **Sentence Transformers**: Text embeddings
- **Streamlit**: Web interface

### Key Components

1. **AgenticRAGSystem**: Main class handling the RAG pipeline
2. **MenuItem**: Data structure for menu items with reviews
3. **Vector Store**: ChromaDB for semantic search
4. **Review Analysis**: Sentiment and popularity scoring
5. **Recommendation Engine**: AI-powered suggestion logic

## 📊 How It Works

1. **Document Processing**: Menu items and reviews are processed into structured documents
2. **Vector Embedding**: Text is converted to vectors using sentence transformers
3. **Local Storage**: Vectors are stored in ChromaDB for fast retrieval
4. **Query Processing**: User questions are analyzed and converted to vectors
5. **Semantic Search**: Relevant menu items and reviews are retrieved
6. **AI Analysis**: Gemini analyzes the context and reviews
7. **Recommendation**: Personalized suggestions are generated with reasoning

## 🎯 Use Cases

- **Restaurant Websites**: Interactive menu assistance
- **Food Delivery Apps**: Smart recommendation systems
- **Customer Service**: Automated menu consultation
- **Menu Optimization**: Understanding customer preferences
- **Marketing**: Identifying popular dishes and trends

## 🔮 Future Enhancements

- **Real-time Review Integration**: Connect to actual review platforms
- **Multi-language Support**: Handle reviews in different languages
- **Advanced Analytics**: Trend analysis and seasonal recommendations
- **Dietary Filtering**: Enhanced dietary restriction handling
- **Price Optimization**: Dynamic pricing recommendations

## 🛠️ Customization

### Adding Your Own Data
1. Modify the `create_sample_data()` method in `agentic_rag_system.py`
2. Add your menu items and reviews
3. Run the system to populate the vector database

### Adjusting AI Behavior
1. Modify the prompt template in `create_agent_prompt()`
2. Adjust temperature and other model parameters
3. Customize the recommendation logic

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

---

**Built with ❤️ using Gemini AI and LangChain**
