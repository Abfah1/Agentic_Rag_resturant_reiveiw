import os
from dotenv import load_dotenv

load_dotenv()

# Gemini API Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Vector Database Configuration
VECTOR_DB_PATH = "./vector_db"
COLLECTION_NAME = "restaurant_menu_reviews"

# Model Configuration
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
GEMINI_MODEL = "gemini-1.5-flash"

# RAG Configuration
TOP_K_RESULTS = 5
SIMILARITY_THRESHOLD = 0.7
