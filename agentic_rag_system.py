import os
import json
from typing import List, Dict, Any
from dataclasses import dataclass
import google.generativeai as genai
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
import pandas as pd
from config import *

# Configure Gemini
genai.configure(api_key=GOOGLE_API_KEY)

@dataclass
class MenuItem:
    name: str
    category: str
    price: float
    description: str
    ingredients: List[str]
    reviews: List[Dict[str, Any]]

class AgenticRAGSystem:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=GEMINI_MODEL,
            temperature=0.3,
            google_api_key=GOOGLE_API_KEY
        )
        self.embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={'device': 'cpu'}
        )
        self.vectorstore = None
        self.menu_items = []
        self.setup_vectorstore()
    
    def setup_vectorstore(self):
        """Initialize the vector store"""
        if os.path.exists(VECTOR_DB_PATH):
            self.vectorstore = Chroma(
                persist_directory=VECTOR_DB_PATH,
                embedding_function=self.embeddings
            )
        else:
            self.vectorstore = Chroma(
                persist_directory=VECTOR_DB_PATH,
                embedding_function=self.embeddings
            )
    
    def create_sample_data(self):
        """Create sample menu items with reviews"""
        sample_data = [
            {
                "name": "Spaghetti alla Carbonara",
                "category": "Main Courses",
                "price": 22.0,
                "description": "Al dente spaghetti tossed in a creamy sauce made with farm-fresh eggs, pecorino Romano cheese, and crispy pancetta.",
                "ingredients": ["spaghetti", "eggs", "pecorino romano", "pancetta", "black pepper"],
                "reviews": [
                    {"rating": 5, "comment": "Absolutely divine! The pancetta was perfectly crispy and the sauce was rich and creamy.", "user": "Foodie123"},
                    {"rating": 4, "comment": "Great pasta dish, very authentic Italian taste. A bit pricey but worth it.", "user": "ItalianLover"},
                    {"rating": 5, "comment": "Best carbonara I've had outside of Italy! The eggs were perfectly cooked.", "user": "PastaExpert"},
                    {"rating": 3, "comment": "Good but the sauce was a bit too salty for my taste.", "user": "TasteTester"}
                ]
            },
            {
                "name": "Risotto ai Funghi Porcini",
                "category": "Main Courses", 
                "price": 26.0,
                "description": "Arborio rice slowly cooked to creamy perfection with premium dried porcini mushrooms, white wine, and Parmigiano-Reggiano.",
                "ingredients": ["arborio rice", "porcini mushrooms", "white wine", "parmigiano-reggiano", "truffle oil"],
                "reviews": [
                    {"rating": 5, "comment": "Incredible risotto! The mushrooms were so flavorful and the texture was perfect.", "user": "MushroomFan"},
                    {"rating": 4, "comment": "Very good risotto, though I wish there were more mushrooms.", "user": "RisottoLover"},
                    {"rating": 5, "comment": "Worth every penny! The truffle oil makes it absolutely heavenly.", "user": "LuxuryDiner"},
                    {"rating": 2, "comment": "Too expensive for what you get. The rice was a bit undercooked.", "user": "BudgetDiner"}
                ]
            },
            {
                "name": "Bruschetta al Pomodoro",
                "category": "Appetizers",
                "price": 12.0,
                "description": "Toasted artisanal bread topped with a blend of ripe Roma tomatoes, fresh basil, and extra virgin olive oil.",
                "ingredients": ["artisanal bread", "roma tomatoes", "basil", "olive oil", "balsamic vinegar"],
                "reviews": [
                    {"rating": 5, "comment": "Perfect starter! The tomatoes were so fresh and the bread was perfectly toasted.", "user": "StarterFan"},
                    {"rating": 4, "comment": "Simple but delicious. Great way to start the meal.", "user": "AppetizerLover"},
                    {"rating": 3, "comment": "Good but nothing special. Expected more for the price.", "user": "ValueSeeker"},
                    {"rating": 5, "comment": "Amazing! The balsamic vinegar really makes it pop.", "user": "FlavorHunter"}
                ]
            },
            {
                "name": "Tiramisu",
                "category": "Desserts",
                "price": 12.0,
                "description": "Layers of coffee-soaked ladyfingers and creamy mascarpone cheese, dusted with premium cocoa powder.",
                "ingredients": ["ladyfingers", "mascarpone cheese", "coffee", "cocoa powder", "eggs", "sugar"],
                "reviews": [
                    {"rating": 5, "comment": "Outstanding tiramisu! Perfect balance of coffee and sweetness.", "user": "DessertQueen"},
                    {"rating": 4, "comment": "Very good tiramisu, though I prefer it a bit more coffee-forward.", "user": "CoffeeLover"},
                    {"rating": 5, "comment": "Best tiramisu in the city! The mascarpone was so creamy.", "user": "SweetTooth"},
                    {"rating": 2, "comment": "Too sweet for my taste and the ladyfingers were too soggy.", "user": "SubtleTaste"}
                ]
            }
        ]
        
        for item_data in sample_data:
            menu_item = MenuItem(
                name=item_data["name"],
                category=item_data["category"],
                price=item_data["price"],
                description=item_data["description"],
                ingredients=item_data["ingredients"],
                reviews=item_data["reviews"]
            )
            self.menu_items.append(menu_item)
    
    def create_documents(self):
        """Create documents for vector storage"""
        documents = []
        
        for item in self.menu_items:
            # Create a comprehensive document for each menu item
            content = f"""
            Menu Item: {item.name}
            Category: {item.category}
            Price: ${item.price}
            Description: {item.description}
            Ingredients: {', '.join(item.ingredients)}
            
            Reviews:
            """
            
            for review in item.reviews:
                content += f"""
                Rating: {review['rating']}/5
                Comment: {review['comment']}
                User: {review['user']}
                ---
                """
            
            # Calculate average rating
            avg_rating = sum(r['rating'] for r in item.reviews) / len(item.reviews)
            content += f"\nAverage Rating: {avg_rating:.1f}/5"
            
            doc = Document(
                page_content=content,
                metadata={
                    "name": item.name,
                    "category": item.category,
                    "price": item.price,
                    "avg_rating": avg_rating,
                    "review_count": len(item.reviews)
                }
            )
            documents.append(doc)
        
        return documents
    
    def populate_vectorstore(self):
        """Populate the vector store with menu and review data"""
        if not self.menu_items:
            self.create_sample_data()
        
        documents = self.create_documents()
        
        # Split documents into smaller chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        split_docs = text_splitter.split_documents(documents)
        
        # Add to vector store
        self.vectorstore.add_documents(split_docs)
        self.vectorstore.persist()
        print(f"Added {len(split_docs)} documents to vector store")
    
    def create_agent_prompt(self):
        """Create a specialized prompt for the agentic system"""
        return PromptTemplate(
            input_variables=["context", "question"],
            template="""
            You are an expert restaurant recommendation agent. Your job is to analyze menu items and their reviews to provide the best recommendations.

            Context from menu and reviews:
            {context}

            User Question: {question}

            Instructions:
            1. Analyze the reviews for each menu item mentioned in the context
            2. Consider factors like: average rating, review sentiment, price value, popularity
            3. Provide specific recommendations with reasoning
            4. If comparing items, highlight the pros and cons of each
            5. Consider the user's preferences and dietary needs if mentioned
            6. Be conversational and helpful

            Your response:
            """
        )
    
    def query_agent(self, question: str) -> str:
        """Query the agentic RAG system"""
        # Retrieve relevant documents
        retriever = self.vectorstore.as_retriever(
            search_kwargs={"k": TOP_K_RESULTS}
        )
        
        # Get relevant context
        docs = retriever.get_relevant_documents(question)
        context = "\n\n".join([doc.page_content for doc in docs])
        
        # Create the agent prompt
        prompt = self.create_agent_prompt()
        
        # Create the chain
        chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True
        )
        
        # Get response
        result = chain({"query": question})
        
        return result["result"]
    
    def get_menu_analysis(self) -> Dict[str, Any]:
        """Get comprehensive analysis of all menu items"""
        analysis = {}
        
        for item in self.menu_items:
            avg_rating = sum(r['rating'] for r in item.reviews) / len(item.reviews)
            positive_reviews = [r for r in item.reviews if r['rating'] >= 4]
            negative_reviews = [r for r in item.reviews if r['rating'] <= 2]
            
            analysis[item.name] = {
                "average_rating": avg_rating,
                "total_reviews": len(item.reviews),
                "positive_review_count": len(positive_reviews),
                "negative_review_count": len(negative_reviews),
                "price": item.price,
                "category": item.category
            }
        
        return analysis

def main():
    """Main function to demonstrate the system"""
    print("Initializing Agentic RAG Restaurant Recommendation System...")
    
    # Initialize the system
    rag_system = AgenticRAGSystem()
    
    # Populate with sample data
    print("Creating sample menu and review data...")
    rag_system.populate_vectorstore()
    
    # Example queries
    queries = [
        "What's the best pasta dish based on reviews?",
        "I want something with mushrooms, what do you recommend?",
        "What's the best value for money appetizer?",
        "I'm looking for a dessert that's not too sweet, what would you suggest?",
        "Compare the main course options and tell me which one is most popular"
    ]
    
    print("\nTesting the agentic system...")
    for query in queries:
        print(f"\nQuery: {query}")
        print("Response:")
        response = rag_system.query_agent(query)
        print(response)
        print("-" * 80)
    
    # Show menu analysis
    print("\nMenu Analysis Summary:")
    analysis = rag_system.get_menu_analysis()
    for item_name, stats in analysis.items():
        print(f"{item_name}: {stats['average_rating']:.1f}/5 ({stats['total_reviews']} reviews) - ${stats['price']}")

if __name__ == "__main__":
    main()
