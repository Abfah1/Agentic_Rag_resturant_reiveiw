#!/usr/bin/env python3
"""
Demo version of the Agentic RAG Restaurant Recommendation System
This version works without requiring a Gemini API key for demonstration purposes
"""

import os
from typing import List, Dict, Any
from dataclasses import dataclass
import pandas as pd

@dataclass
class MenuItem:
    name: str
    category: str
    price: float
    description: str
    ingredients: List[str]
    reviews: List[Dict[str, Any]]

class DemoRAGSystem:
    def __init__(self):
        self.menu_items = []
        self.create_sample_data()
    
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
    
    def analyze_reviews(self, item_name: str) -> Dict[str, Any]:
        """Analyze reviews for a specific menu item"""
        item = next((item for item in self.menu_items if item.name == item_name), None)
        if not item:
            return {}
        
        ratings = [review['rating'] for review in item.reviews]
        avg_rating = sum(ratings) / len(ratings)
        positive_reviews = [r for r in item.reviews if r['rating'] >= 4]
        negative_reviews = [r for r in item.reviews if r['rating'] <= 2]
        
        return {
            "average_rating": avg_rating,
            "total_reviews": len(item.reviews),
            "positive_count": len(positive_reviews),
            "negative_count": len(negative_reviews),
            "price": item.price,
            "category": item.category
        }
    
    def get_recommendations(self, query: str) -> str:
        """Get recommendations based on query (simplified demo version)"""
        query_lower = query.lower()
        
        if "pasta" in query_lower or "carbonara" in query_lower:
            carbonara_stats = self.analyze_reviews("Spaghetti alla Carbonara")
            return f"""
            Based on customer reviews, I recommend the **Spaghetti alla Carbonara**!
            
            **Why this dish:**
            - Average Rating: {carbonara_stats['average_rating']:.1f}/5 stars
            - {carbonara_stats['positive_count']} out of {carbonara_stats['total_reviews']} reviews are highly positive
            - Price: ${carbonara_stats['price']}
            
            **What customers say:**
            - "Absolutely divine! The pancetta was perfectly crispy and the sauce was rich and creamy."
            - "Best carbonara I've had outside of Italy! The eggs were perfectly cooked."
            - "Great pasta dish, very authentic Italian taste."
            
            This dish consistently receives high praise for its authentic preparation and quality ingredients.
            """
        
        elif "mushroom" in query_lower or "risotto" in query_lower:
            risotto_stats = self.analyze_reviews("Risotto ai Funghi Porcini")
            return f"""
            For mushroom lovers, I recommend the **Risotto ai Funghi Porcini**!
            
            **Why this dish:**
            - Average Rating: {risotto_stats['average_rating']:.1f}/5 stars
            - {risotto_stats['positive_count']} out of {risotto_stats['total_reviews']} reviews are highly positive
            - Price: ${risotto_stats['price']}
            
            **What customers say:**
            - "Incredible risotto! The mushrooms were so flavorful and the texture was perfect."
            - "Worth every penny! The truffle oil makes it absolutely heavenly."
            - "Very good risotto, though I wish there were more mushrooms."
            
            This dish is praised for its rich mushroom flavor and perfect creamy texture.
            """
        
        elif "appetizer" in query_lower or "starter" in query_lower or "value" in query_lower:
            bruschetta_stats = self.analyze_reviews("Bruschetta al Pomodoro")
            return f"""
            For the best value appetizer, I recommend the **Bruschetta al Pomodoro**!
            
            **Why this dish:**
            - Average Rating: {bruschetta_stats['average_rating']:.1f}/5 stars
            - {bruschetta_stats['positive_count']} out of {bruschetta_stats['total_reviews']} reviews are highly positive
            - Price: ${bruschetta_stats['price']} (great value!)
            
            **What customers say:**
            - "Perfect starter! The tomatoes were so fresh and the bread was perfectly toasted."
            - "Amazing! The balsamic vinegar really makes it pop."
            - "Simple but delicious. Great way to start the meal."
            
            This appetizer offers excellent value with fresh ingredients and authentic preparation.
            """
        
        elif "dessert" in query_lower or "sweet" in query_lower or "tiramisu" in query_lower:
            tiramisu_stats = self.analyze_reviews("Tiramisu")
            return f"""
            For dessert, I recommend the **Tiramisu**!
            
            **Why this dish:**
            - Average Rating: {tiramisu_stats['average_rating']:.1f}/5 stars
            - {tiramisu_stats['positive_count']} out of {tiramisu_stats['total_reviews']} reviews are highly positive
            - Price: ${tiramisu_stats['price']}
            
            **What customers say:**
            - "Outstanding tiramisu! Perfect balance of coffee and sweetness."
            - "Best tiramisu in the city! The mascarpone was so creamy."
            - "Very good tiramisu, though I prefer it a bit more coffee-forward."
            
            This classic Italian dessert is consistently praised for its perfect balance and creamy texture.
            """
        
        else:
            # General recommendation based on highest rated items
            all_stats = {}
            for item in self.menu_items:
                stats = self.analyze_reviews(item.name)
                all_stats[item.name] = stats
            
            # Sort by rating
            sorted_items = sorted(all_stats.items(), key=lambda x: x[1]['average_rating'], reverse=True)
            
            return f"""
            Based on customer reviews, here are our top recommendations:
            
            **1. {sorted_items[0][0]}** - {sorted_items[0][1]['average_rating']:.1f}/5 stars (${sorted_items[0][1]['price']})
            **2. {sorted_items[1][0]}** - {sorted_items[1][1]['average_rating']:.1f}/5 stars (${sorted_items[1][1]['price']})
            **3. {sorted_items[2][0]}** - {sorted_items[2][1]['average_rating']:.1f}/5 stars (${sorted_items[2][1]['price']})
            **4. {sorted_items[3][0]}** - {sorted_items[3][1]['average_rating']:.1f}/5 stars (${sorted_items[3][1]['price']})
            
            All our dishes are highly rated by customers! Would you like more details about any specific dish?
            """
    
    def get_menu_analysis(self) -> Dict[str, Any]:
        """Get comprehensive analysis of all menu items"""
        analysis = {}
        
        for item in self.menu_items:
            stats = self.analyze_reviews(item.name)
            analysis[item.name] = stats
        
        return analysis

def main():
    """Main function to demonstrate the system"""
    print("=" * 60)
    print("RESTAURANT RECOMMENDATION SYSTEM DEMO")
    print("=" * 60)
    print("This is a demo version that shows how the system analyzes")
    print("menu items and reviews to provide recommendations.")
    print("=" * 60)
    
    # Initialize the system
    rag_system = DemoRAGSystem()
    
    # Show menu analysis
    print("\nMENU ANALYSIS:")
    print("-" * 40)
    analysis = rag_system.get_menu_analysis()
    for item_name, stats in analysis.items():
        print(f"{item_name}: {stats['average_rating']:.1f}/5 ({stats['total_reviews']} reviews) - ${stats['price']}")
    
    # Example queries
    queries = [
        "What's the best pasta dish based on reviews?",
        "I want something with mushrooms, what do you recommend?",
        "What's the best value for money appetizer?",
        "I'm looking for a dessert that's not too sweet, what would you suggest?",
        "Compare the main course options and tell me which one is most popular"
    ]
    
    print("\n" + "=" * 60)
    print("DEMO QUERIES AND RESPONSES")
    print("=" * 60)
    
    for i, query in enumerate(queries, 1):
        print(f"\n{i}. QUERY: {query}")
        print("-" * 50)
        response = rag_system.get_recommendations(query)
        print(response)
        print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
